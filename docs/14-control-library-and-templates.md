# 14. Control library and starter templates

**Audience:** security architects (who own the controls) and project teams (who adopt them).
**Where the files live:** `controls/` (the library), `templates/` (the starter), `tools/` (the runners).

## The idea in one paragraph

A **control** here is more than a sentence in a document. It is three things bound together:
a *requirement schema* the security team owns, a *config* the project team fills in on the node
it applies to, and an *enforcement* list that says how a repository proves it complies. The
schema pins the checks that must exist, so a team can tighten a control but cannot quietly
weaken it. `calm validate` checks the design; `tools/enforce.py` checks the code.

## The eight controls

| ID | Says | Enforced by | Pinned by the schema (cannot be removed or weakened) |
|---|---|---|---|
| SEC-TLS-01 | Encryption in transit; minimum TLS 1.2 | `forbid-pattern` on disabled certificate verification | the exact "verification disabled" regex |
| SEC-DATA-01 | Data store has no public network access | `tf-attribute` on the Terraform plan | `public_network_access_enabled = false` |
| SEC-AUTHN-01 | Callers must authenticate | `require-pattern` for the auth decorator | at least one `require-pattern` |
| SEC-SECRET-01 | No secrets in source | `forbid-pattern` (keys) and `forbid-file` (`.env`, `*.pem`) | the key regex and the `**/.env` rule |
| SEC-LOG-01 | Audit logging; retention at least 90 days | `require-pattern` for the audit call | `retention-days >= 90`, at least one check |
| SEC-NET-01 | Internet paths cross an inspection point (for example a WAF) | `paths-must-traverse` over the model graph | at least one required hop type |
| SEC-LAYER-01 | A layer must not depend on another | `forbid-pattern` on imports | at least one `forbid-pattern` |
| SEC-PIN-01 | Images are pinned (tag, or digest) | `compose-images-pinned` | the check itself |

Each control has a tested example config in `controls/examples/`, and all eight are used in
the sample system at `controls/tests/fixture/repo/architecture/sample.architecture.json`.

## The seven check types

| Check | What it asserts |
|---|---|
| `forbid-pattern` | No file matching `paths` contains the regex |
| `require-pattern` | At least one file matching `paths` contains the regex |
| `forbid-file` | No file matches these globs |
| `compose-socket-holders` | Only modelled nodes may mount `docker.sock` |
| `compose-images-pinned` | Every compose image has a version tag (not `latest`) or a digest |
| `tf-attribute` | Every resource of a type in the `tofu show -json` plan has an attribute with the expected value |
| `paths-must-traverse` | Every path between two nodes in the model crosses the required hop types or ids |

Add a check type by adding a branch in `tools/enforce.py` and a shape in
`controls/schemas/enforcement.defs.json`. Nothing else changes.

## What was tested

`controls/tests/run.sh` runs 16 tests, all passing:

- the sample validates against all eight requirement schemas, and all 9 enforcement checks pass;
- **nine repository violations**, each planted in a scratch copy and caught under the right control
  (TLS verification off, database public in the plan, auth decorator removed, `.env` committed, cloud
  key committed, audit calls removed, UI importing the data layer, `:latest` image, a route that
  bypasses the WAF);
- **five document protections**, each rejected by `calm validate` (retention of 30 days, TLS minimum
  1.0, a mandatory check weakened, a control's enforcement emptied, a typo in a check name).

## Starter templates

`templates/init.sh <project-dir>` adds the scaffold to an existing project. It refuses to
overwrite anything. It creates:

| Path | Purpose |
|---|---|
| `architecture/architecture.json` | A system with a user, API and database; edit the `CHANGE ME` fields |
| `governance/` | Baseline pattern, requirement schemas, URL map, example configs |
| `tools/` | The enforcement runner, `add_control.py`, and the drift and path checks |
| `check.sh` | One command: validate, then enforce. Same command locally and in CI |
| `.github/workflows/architecture.yml` | The CI gate (move to `.forgejo/workflows` for Forgejo) |

Tested end to end on a scratch project: the scaffold passes as generated; adding controls with
`add_control.py` and leaving the code non-compliant fails the gate with the control ID; fixing
the code passes it; planting a cloud key fails it again with file and line.

```
templates/init.sh ~/projects/myapp
cd ~/projects/myapp
python3 tools/add_control.py --arch architecture/architecture.json \
    --element api --control SEC-AUTHN-01 --examples governance/examples
./check.sh
```

## Honest limits

- **Regex checks are tripwires, not proof.** `forbid-pattern` catches the common mistake. It will
  not catch an obfuscated one. For real assurance, bind a control to a proper analyser (Semgrep,
  Conftest) behind the same `enforcement` list. That is the next hardening step.
- **The control URLs are placeholders** (`controls.example.invalid`). In an organisation they should
  point at a governance repository that only the security team can merge to. That ownership is the
  real protection against weakening.
- **`add_control.py` copies a default config.** Paths such as `src/api/**/*.py` assume a layout, so
  edit them for the project.
- **Not run on a real Terraform plan yet.** `tf-attribute` is tested against a hand-written plan in the
  real `terraform show -json` shape. The Topiary spike will run it on real output.
- **Offline `docify` logs loader errors** for control URLs; validation is unaffected.
