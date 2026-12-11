# Architecture-as-Code guide

A practical guide, worked examples and a small enforcement toolkit for
[FINOS CALM](https://github.com/finos/architecture-as-code) (Common Architecture Language Model):
describe a system's architecture as JSON, attach security controls to it, then check the code,
infrastructure and design against those controls in CI.

This is an independent guide. It is not part of, or endorsed by, FINOS.

## Start here

| If you want to... | Read |
|---|---|
| Understand the idea, at any technical level | [`docs/README.md`](docs/README.md) (14 pages, with reading paths by role) |
| Follow hands-on steps | [`GUIDE.md`](GUIDE.md) |
| Add security controls and enforce them | [`docs/14-control-library-and-templates.md`](docs/14-control-library-and-templates.md) |
| Model a large network or cloud design | [`docs/12-network-and-infrastructure.md`](docs/12-network-and-infrastructure.md) |

## What is in the repo

| Path | Contents |
|---|---|
| `docs/` | The explanatory documentation, glossary and images |
| `controls/` | Eight reusable security controls (schema, example, enforcement) and a 16-test suite |
| `templates/` | `init.sh` scaffolds a project with a model, governance files, `check.sh` and a CI workflow |
| `tools/` | `enforce.py` (repository checks), `drift.py` (compose and Terraform drift), `paths.py` (network path policy) |
| `models/` | Worked examples: three application models, a governed variant, and a network model |
| `cli/` | Pinned install of the CALM CLI |

## Quick start

```
cd cli && npm install            # needs Node 22.18+; installs @finos/calm-cli 1.74.4
cd .. && bash controls/tests/run.sh      # expect: 16 passed, 0 failed
templates/init.sh /path/to/your/project
```

Python 3 with PyYAML is needed for the tools (`pip install pyyaml`).

## Status and limits

Tested against CALM CLI 1.74.4 (schema release 1.2). The enforcement checks are regular-expression
tripwires, not a proof of compliance, and the Terraform adapter has been tested only against a
hand-written plan in the `terraform show -json` shape. See
[`docs/10-limits-and-gotchas.md`](docs/10-limits-and-gotchas.md).

The example models in `models/` describe the author's own projects and are illustrations only.
The control URLs (`controls.example.invalid`) are placeholders for a governance repository you own.

## Licence

Apache-2.0, see [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE). CALM and its CLI are by FINOS (also Apache-2.0) and are installed from npm, not redistributed here.
