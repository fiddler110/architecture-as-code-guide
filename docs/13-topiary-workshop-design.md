# 13. Design: an "Architecture as Code" workshop for Topiary

*Audience: the Topiary maintainer and anyone authoring the pack. Status: **design only**. Nothing has been created in
`~/projects/Topiary`. Facts about Topiary come from its `docs/authoring.md`, `docs/workshops.md`, `ROADMAP.md`, the web-terminal and runner-pool Dockerfiles.
CALM behaviour marked **(tested)** was run on 2026-12-11.*

## Why it fits

Topiary's learning path already teaches the ingredients: Git and pull requests (1), OpenTofu against a practice `azurerm` cloud (4), and
policy as code with Rego and conftest in CI, including drift (6). An architecture-as-code workshop is the **design-time layer above those**:

| Workshop | Checks | Against |
|---|---|---|
| 6 `cloud-policy-as-code` | The **plan** (conftest on `tofu show -json`) | Cloud policy rules |
| New: `architecture-as-code` | The **design** (CALM patterns and controls), then the **repo and plan** against the design | Architecture and security requirements |

The story for students: *policy as code says what the cloud may do; architecture as code says what we intended to build,
and proves the code still matches.* Same PR workflow, same Forgejo, same runner pool.

A strong hook: **students sit inside the architecture they study.** `models/topiary.architecture.json` is already a CALM model of the lab stack
(gateway, allocator, web-terminal, git-server, networks). Lab 1 can ask "find the trust boundary that stops your terminal reaching the internet" and let them check their answer against a rule.

## Pack placement

| Setting | Proposed value | Reason |
|---|---|---|
| Pack name | `architecture-as-code` | Matches existing names |
| `WORKSHOP_TRACK` | `technology` | Alongside tofu and policy workshops (confirm against `./dojo list`) |
| `WORKSHOP_ORDER` | 8, or 7 if CTF-defend is renumbered | Learning path, after 1 and 4 |
| `MODULES` | `dojo-cloud runner-pool sensei` | Practice cloud, CI, help |
| Prerequisites | git-fundamentals, tofu-basics | Reuses PR and `tofu` fluency |
| Length | about 3½ h (talk 30 min, labs about 3 h) | Same scale as tofu-basics (2¼ h) and policy (5½ h) |
| Kind of pack | Content + modules, with its own terminal Dockerfile | Per `docs/authoring.md` section 1 |

Create with `./dojo new-workshop architecture-as-code --title "Architecture as Code" --modules "dojo-cloud runner-pool sensei" --terminal`, then `./dojo architecture-as-code --dry-run`.
(Command from the authoring guide. Not run.)

## Learning objectives

By the end, a student can:
1. Read a CALM model and its diagram, and say what is trusted and what is not.
2. Write a model of a small system (nodes, relationships, a flow) that validates.
3. Write a control with a requirement schema and watch a non-compliant design fail with an exact path.
4. Use a pattern to start a compliant design and to check one.
5. Gate a pull request on `validate`, then on repository enforcement checks, then on drift against OpenTofu state.
6. Explain what CALM cannot check, and what must complement it.

## Lab outline

Each lab follows Topiary's format: goal, numbered steps, expected output, checkpoints, and a "You see | Cause / fix" table whose first cell is the backticked message
(Sensei derives its error table from those). Timings are estimates.

| Lab | Title | What students do | Min |
|---|---|---|---|
| 0 | Setup | Fork, clone, `dojo prep 0`, confirm `calm --version` | 10 |
| 1 | Read the room | Render the Topiary lab stack model. Find the trust boundaries. Identify nodes carrying the "no internet, no docker.sock" invariants. | 15 |
| 2 | Your first model | Write nodes and relationships for the sample app (web, API, database running on Dojo Cloud). Validate, render. | 20 |
| 3 | Break it on purpose | Missing name, dangling relationship, protocol outside the list. Read the error paths. | 15 |
| 4 | Controls | Write a requirement schema (for example TLS minimum version, or "database not publicly reachable"). Add a config. Fail it, fix it. | 20 |
| 5 | Patterns | `calm generate` a skeleton from the facilitator's pattern, fill placeholders, validate against the pattern. Delete a required component and read the failure. | 20 |
| 6 | Views | Flow sequence diagram. `highlight-nodes` for trust boundaries. A custom palette. | 15 |
| 7 | The PR gate | Add a Forgejo workflow running `calm validate`. Open a PR that violates a control. Watch CI fail. Fix. | 25 |
| 8 | Enforcement in the repo | Bind a control to repository checks (forbidden import, who may hold a privilege). Plant a violation in a PR; CI catches it with file and line. | 25 |
| 9 | Drift against the cloud | Model the Dojo Cloud resources. Compare with `tofu show -json`. Someone (a bot or the facilitator) changes a resource out of band. | 25 |
| 10 | Capstone | "Find the uninspected path": a mini network model (internet, WAF, firewall, app, db) with one bypass relationship. Write the path rule, find and fix the bypass. | 25 |

Achievement challenges (`dojo challenge start cN` / `dojo check cN`) fit labs 5, 8, 9 and 10. As Topiary requires, never put challenge answers in a lab.

## Reusable material that already exists

From `~/Architecture`:

| Asset | Use in the pack |
|---|---|
| `models/topiary.architecture.json` | Lab 1 (render and read) |
| `models/labctl.architecture.json`, `governance/*` | Demos for labs 3 to 5 (or a smaller invented system, to avoid giving the answers) |
| `models/drift/enforce.py` (enforcement runner) | Lab 8 |
| `models/drift/drift.py` (compose and Terraform adapters) | Lab 9 (Terraform adapter needs testing, see below) |
| `models/network/paths.py` and `network.architecture.json` | Lab 10 capstone, simplified to 6 to 8 nodes |
| `docs/` pages 1 to 8 | Slide content and lab explanations |

From Topiary: Forgejo (PRs, `.forgejo/workflows`), runner pool (CI), Dojo Cloud (`azurerm`-compatible API and the offline provider mirror from `tofu-basics`),
the conftest-in-CI pattern from `cloud-policy-as-code`, Sensei, achievements, and demo bots (`content/bots/steps.sh`, tested with `--test N --fast`).

## What needs to be proven first (spikes)

These are the risks. Do them in order before writing any lab.

### Spike 1: getting `calm` into the terminal and the runners (highest risk)

| Fact | Source |
|---|---|
| CALM CLI needs Node 22.18 or later; our install is about 300 MB of `node_modules` | npm install, measured |
| Terminal image is Debian bookworm-slim with `python3`; tools are pinned and sha256-verified in the Dockerfile | `engine/web-terminal/Dockerfile` |
| The runner image is **Alpine**; `JOB_TOOLS` copies **static binaries only** from the terminal image, and fails the build if one does not run | `modules/runner-pool/pool/Dockerfile` |
| Runners already bake `python3` and `py3-flask` for a workflow to use | same file |
| Students have no internet at run time | Topiary invariant |

`calm` is a Node program, so it is not a static binary and `JOB_TOOLS` cannot carry it as it stands. Options:

| Option | Pros | Cons |
|---|---|---|
| A. Install Node and a pinned `@finos/calm-cli` in the workshop's terminal Dockerfile; install Node in the runner too | Real `calm`, same in terminal and CI | Needs a runner image change (a module, not `engine/`, but still shared: ask first). Big layer. |
| B. Build a single-file executable of the CLI (Node SEA, or a bundler) and treat it as a static-ish tool | Fits `JOB_TOOLS` | Alpine needs musl-compatible Node; unproven; the CLI loads templates and widgets from disk |
| C. Terminal runs real `calm`; CI runs Python equivalents (jsonschema over the same patterns and control schemas, plus our checks) | No runner change | Two implementations can disagree. Loses CALM's built-in lint rules unless reimplemented. |
| D. CI runs only the Python checks (enforcement, drift, paths); `calm validate` is a pre-push step in the terminal | Smallest change | Students could skip the pre-push step; weaker PR-gate story |

Recommendation: **try A first** (Alpine has a Node package, but it must reach 22.18 or later: check the version pinned for the base), fall back to C. Decide before labs 7 to 9 are written, since they depend on it.

Already tested: **validation, including pattern and control checks, runs fully offline** (inside a container with networking disabled, Node 26).
`docify` also completes offline but logs loader errors for control URLs that point at `calm.finos.org` (the output is still produced). Our own control URLs resolve through a URL map and do not hit the network.

### Spike 2: seeing diagrams without a browser

Topiary's base VS Code image deliberately does not include `mermaid-markdown-features` (no workshop used Mermaid), and `docs/authoring.md` and
`engine/web-terminal-vscode/vscode-extensions.md` describe the supported route: a per-workshop terminal Dockerfile that installs the extension from a pinned,
sha256-verified `.vsix` (their worked example is literally a `mermaid-as-code` workshop). That keeps the base image untouched. Chromium-based SVG export (`--export-diagrams`) is not needed; Mermaid in the preview is enough. Alternatives: pre-render PNGs into the lab content, or serve the docify site through the existing presentation server. **(none tested here)**

### Spike 3: the Terraform adapter against real `tofu show -json`

Our Terraform drift adapter has only been run on a **hand-written fixture**; we have no `tofu` here. Dojo Cloud is an `azurerm`-compatible API, so the workshop is an ideal place to test it against real plan and state output. Do this early:
write a tiny tofu config for the sample app, apply it against Dojo Cloud, run `tofu show -json`, and run the adapter. Fix the adapter for whatever the real output looks like (module nesting, `values` vs `planned_values`, sensitive values).

### Spike 4: the model for the sample app

Keep the student-facing model to 6 to 10 nodes. Choose resources that Dojo Cloud supports (see `tofu-basics` and `modules/dojo-cloud`): for example resource group, storage, a web app or VM, a database. Check the resource list before promising a lab.

## Pack contents to author

Per Topiary's required files:

| File | Content |
|---|---|
| `workshop.env` | Name, description, track, order, duration, `FORGEJO_ORG`/`REPO`, `MODULES`, overlay path |
| `README.md` | Technical reference |
| `FACILITATOR.md` | Run-of-show, honest status, timing table, troubleshooting |
| `content/slides/presentation.md` | Marp deck (derive from `docs/` pages 1, 2, 4, 8, 12). Keep each slide within 16:9 and run `workshops/assets/slide-overflow.sh` |
| `content/lab/README.md`, `lab0.md` to `lab10.md`, `cheat-sheet.md` | Labs |
| `content/sample-repo/` | App source, `architecture/` model, `governance/` (pattern and controls), tofu config, `.forgejo/workflows/architecture.yml` |
| `compose/terminal/Dockerfile` | Pinned calm (and Node), Mermaid extension, scripts |
| `compose/docker-compose.override.yml` | Runner tool wiring |
| `content/bots/steps.sh` | Bot that performs a full run for `--test` |
| `achievements/` | Challenges for labs 5, 8, 9, 10 |
| `sensei/answers.json`, `patterns.json` | Common errors: `must be equal to constant`, `Mapped file does not exist`, `pattern-has-nodes-relationships` (our gotchas, page 10) |
| `tests/` | Scripted lab tests |

Where should governance live? In the sample repo for simplicity. For realism, a **separate repo owned by "security"** that students cannot change (Forgejo supports multiple repos and branch protection), so lab 4 and 7 show the real separation of roles. That is a nice teaching moment: the student *cannot* weaken the control.

## Facilitator risks and mitigations

| Risk | Mitigation |
|---|---|
| Students bounce off JSON | Pair coders with non-coders in labs 1 to 3. Provide the VS Code extension's schema validation if it can be baked in (not tested). Offer ready-made snippets. |
| Noisy error messages | A Sensei pattern for each known error, and a "read the path, not the message" slide |
| Pre-1.0 tooling changes | Pin the CLI version and the schema release in the pack. Test with `./dojo test architecture-as-code` before each class. |
| Class size load | Node CLI start-up per student per validate is light, but test with a class-sized run, as Topiary does for other packs |
| Students think this is a scanner | Open with page 1's "what it is not", and make lab 9 show exactly where the design/reality gap is |

## Definition of done (following Topiary's own rules)

- `./dojo architecture-as-code --dry-run` passes, lint-repo passes.
- Bot run `--test 5 --fast` passes, and `./dojo stop` afterwards.
- A real stack check in a browser for the slides and one lab, as Topiary's CLAUDE.md requires ("a change is done when verified against a real stack").
- `ROADMAP.md` updated and a line in `RELEASES.md` once verified.
- Work on a feature branch. Nothing under `engine/` is edited without asking the maintainer.

## Suggested order of work

1. Spike 1 (packaging) and Spike 3 (real Terraform output). Half a day each.
2. Write the pack skeleton and labs 0 to 6 (no CI needed), verify with a dry run.
3. Labs 7 to 9 (CI, enforcement, drift) once Spike 1 is decided.
4. Capstone, bots, achievements, slides, facilitator guide.
5. Class-sized run.
