# 8. In the pipeline: enforcement and drift

*Audience: security architects, platform engineers, and delivery leads. Reading time: 15 minutes.*
*The full walk-through with commands and output is in [`../GUIDE.md`](../GUIDE.md) sections 5 to 7.*

## Two different checks

```mermaid
flowchart LR
    subgraph design["Design time: CALM does this"]
        arch["Architecture<br/>(the document)"] -->|"calm validate -p pattern"| conf{"Conforms to<br/>patterns and controls?"}
    end
    subgraph deploy["Deployment time: you add this"]
        arch2["Architecture<br/>(the document)"] --> dr{"drift check"}
        real["compose.yaml / terraform show -json /<br/>cloud inventory"] --> dr
    end
    subgraph run["Run time: other tools"]
        policy["Azure Policy, Defender, Checkov, OPA,<br/>runtime scanners"]
    end
    conf -.-> dr
    dr -.-> policy
```

| Layer | Question | Provided by |
|---|---|---|
| **Conformance** | Does the documented design satisfy our rules? | `calm validate -p ... -a ...` **(tested)** |
| **Drift** | Does the deployment definition still match the documented design? | A script you write. We wrote `drift.py` as a proof of concept. **(tested on compose; Terraform on a fixture only)** |
| **Compliance of live configuration** | Is the running cloud actually configured securely? | Dedicated policy tools **(not tested here)**; CALM names the controls they should evidence |

Be honest with stakeholders: **"CALM validated" means "the architecture document is compliant", not "production is compliant".**

## Conformance gate

```sh
calm validate -p governance/secure.pattern.json -a architecture/labctl.json -u governance/url-map.json --strict
```
Fail the build on a non-zero exit code. Surface the error `path` to the developer. Output with `-f junit -o report.xml` for CI test reports.

Where to keep the governance files so projects cannot weaken them: in a separate repository owned by security architecture. CI checks it out (or fetches the URL) at a pinned version, rather than reading a copy from the project.

## Drift check: how it works **(tested)**

Each node that has a real counterpart gets a `runtime` entry in its metadata:

```json
"metadata": [ { "runtime": { "compose-service": "labctl-guard", "mounts-docker-socket": true, "reaches-external-network": false } } ]
```

`drift/drift.py` then reads `compose.yaml` and reports:

| Finding | Meaning |
|---|---|
| `MISSING` | A node maps to a service that is not deployed |
| `UNMODELLED` | A service is deployed that the architecture does not mention |
| `DRIFT` | A property differs: the dashboard now mounts the Docker socket, the model says it does not |
| `UNREACHABLE` | The model says A talks to B, but they share no network |
| `UNDOCUMENTED PATH` | A and B share an internal network but the model has no relationship |

On labctl's real `compose.yaml` it first reported one gap in our model (a missing worker to ntfy arrow). After fixing it: clean, exit 0.
We then injected four faults into a copy and **all four** were caught, exit 1:

```
DRIFT       node 'dashboard': mounts-docker-socket is True in deployment, model says False
MISSING     node 'egress' maps to 'labctl-egress', not deployed
UNMODELLED  debug-shell is deployed but not in the architecture
UNDOCUMENTED PATH  'guard' and 'dashboard' share a network but the model has no relationship
```

This is a **proof of concept in about 100 lines**, not a product. It compares structure and a short list of properties.
It does not read application code, and an untracked property cannot drift-alert.

## The enforcement layer: controls that check the repository **(tested)**

CALM validates the *document*. To make the document's controls bite on **code during development**, each control carries
an `enforcement` list: machine-runnable checks that are bound to the control, live in the architecture file, and run against the repo.

```mermaid
flowchart LR
    sec["Security architect owns the<br/>requirement schema"] -->|"pins mandatory checks"| ctrl
    team["Project team writes the config<br/>incl. enforcement bindings"] --> ctrl["Control in the<br/>architecture document"]
    ctrl -->|"calm validate"| doc{"Document valid and<br/>mandatory checks present?"}
    ctrl -->|"enforce.py --repo ."| code{"Repository obeys<br/>the checks?"}
    doc --> gate["PR gate"]
    code --> gate
```

Three check types are implemented in `models/drift/enforce.py`:

| Check | Meaning | Example from labctl |
|---|---|---|
| `forbid-pattern` | No file matching `paths` (minus `exclude`) may contain `regex` | Dashboard must not `import worker`. Only `guard.py` may name `/var/run/docker.sock`. |
| `require-pattern` | At least one matching file must contain `regex` | Writes must go through the worker client |
| `compose-socket-holders` | Only services whose node is modelled with `mounts-docker-socket` may mount the socket | Dashboard mounting `docker.sock` is refused |

The binding sits inside the control config, so it is part of the architecture document:

```json
"config": { "control-id": "SEC-RO-01", "name": "Read-only user interface", "description": "...",
  "enforcement": [
    { "check": "forbid-pattern", "paths": ["dashboard/**/*.py"], "regex": "^\\s*(from|import)\\s+worker\\b",
      "message": "Dashboard must not import worker code" } ] }
```

**Results on the real labctl repository:**

| Run | Result |
|---|---|
| Real repo, 5 checks across 2 controls | `All 5 enforcement checks pass`, exit 0 |
| Scratch copy with 4 planted violations | All 4 caught, each with control ID, file and line, exit 1 |
| Typo in a check name (`forbid-patern`) | Rejected by `calm validate`, because the requirement schema defines the allowed check shapes |
| Team weakens a mandatory regex to `^never-matches$` | Rejected by `calm validate`, because the security-owned requirement schema uses `contains` to pin the mandatory check |

The planted violations were: the dashboard importing worker code, the dashboard making a POST to Docker, the worker naming the socket directly, and the dashboard mounting `docker.sock`.

**Why this split matters:** the security architect writes the requirement schema, including which checks are mandatory.
The team can add extra checks, but cannot remove or weaken the mandatory ones without failing `calm validate`. The message
when that happens is noisy (`must be equal to constant`, repeated), so tell developers to read the `path`, not the text.

**What an enforcement check is and is not.** These are pattern checks over source text and compose files. They are good for
architectural invariants (layer boundaries, forbidden imports, who may hold a privilege). They do not understand code
semantics. For deeper rules, bind the control to a real analyser instead: a Semgrep rule, an ArchUnit or import-linter test, a
Conftest policy on Terraform. The binding in the document would name the tool and rule ID, and the runner would call it. **(design suggestion, not tested)**

## Terraform and Azure

Not provided by CALM. Options, from cheapest to most thorough:

1. **Plan-time:** `terraform show -json plan.tfplan > plan.json`, then compare resources and properties with the model. Our adapter does this. We tested it against a **hand-written fixture** in the documented JSON shape (no Terraform binary here): it caught a storage account deployed with public network access while the model said off.
2. **Inventory-time:** export the live subscription (for example Azure Resource Graph via `az graph query`) to JSON and add a third adapter. **(not tested)**
3. **Policy tools:** keep Azure Policy, Defender for Cloud, Checkov or OPA as the real configuration enforcers. Use CALM's `control-id` to connect their findings to architecture elements. **(general knowledge, not tested here)**

Mapping in the model: `"runtime": { "terraform-address": "azurerm_storage_account.evidence", "min_tls_version": "TLS1_2" }`.

## A pipeline

```yaml
name: architecture
on: [pull_request]
jobs:
  calm:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: 22 }
      - run: npm install -g @finos/calm-cli@1.74.4
      - run: calm validate -p governance/secure.pattern.json -a architecture/labctl.json -u governance/url-map.json --strict
      - run: python3 drift/drift.py --arch architecture/labctl.json --compose compose.yaml
      - run: calm diff -a main/architecture/labctl.json -b architecture/labctl.json -f summary
```

*The workflow itself has not been run. `validate`, `drift.py` and `diff` were each run locally.*
Make the job a **required status check** so that a change to `compose.yaml` without a model update cannot merge.

## Rollout advice

| Stage | Mode | Why |
|---|---|---|
| Month 1 | Report only (job does not block) | Learn what fails and why, fix the patterns and false positives |
| Month 2 | Block on `validate` | Rules are stable, teams know the model |
| Month 3 | Block on drift | Teams trust the checker |

## Where this stops

- It cannot see application behaviour or authorisation logic. Keep unit and integration tests for those. In labctl, the guard's allowed and refused tests remain the real enforcement of its invariants.
- A model can be wrong in a way the drift check cannot see, if the checked properties are too few. Add properties when an incident reveals one.
- A team that wants to cheat can edit both the model and the deployment. Protect the governance repository, and review changes to `runtime` metadata.
