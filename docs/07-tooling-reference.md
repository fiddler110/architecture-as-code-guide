# 7. Tooling reference

*Audience: engineers and platform teams. Reading time: 15 minutes, then use as a reference.*
*Version: `@finos/calm-cli` 1.74.4. Requires Node.js 22.18 or later.*

## Install **(tested)**

```sh
npm install -g @finos/calm-cli        # or: brew install calm-cli
calm --version
```
We installed it locally in a project folder (`npm install @finos/calm-cli`) and called `./node_modules/.bin/calm`. **Pin the version in CI**: the CLI released about six times in the last two weeks.

## Commands

| Command | Purpose | Key inputs | Exit code | Tested |
|---|---|---|---|---|
| `validate` | Check an architecture against the CALM schema, and optionally against a pattern | `-a` architecture, `-p` pattern, `-u` url map, `--strict`, `-f json\|junit\|pretty`, `-o file` | 1 on errors; with `--strict` also on warnings | yes |
| `generate` | Create an architecture skeleton from a pattern | `-p` pattern, `-o` output, `--option-choices` (skip prompts) | non-zero on failure | yes |
| `docify` | Produce a doc site or Markdown from a model and template | `-a`, `-o`, `-t` template or `-d` dir, `--export-diagrams svg\|png`, `--browser-path`, `--c4-mapping`, `--scaffold`, `--clear-output-directory` | | yes |
| `template` | Produce arbitrary files (code, config, reports) from a model using a template bundle | `-b` bundle, `-t`, `-d`, `-a`, `-o` | | no |
| `diff` | Compare two architectures, two patterns, or two timeline moments | `-a`, `-b`, `--timeline --from --to`, `-f json\|summary` | | yes |
| `timeline` | Build a timeline from a list of architecture files | `-a file1 file2 ...`, `-o` | | yes |
| `init-config` | Create `~/.calm.json` (for example to allow remote hosts) | `--allowed-remote-hosts` | | no |
| `init-ai` | Add AI-assistant guidance for CALM to a git repository | | | no |
| `hub` | Push, pull and list documents in a CALM Hub | | | no |
| `workspace` | Track related documents and version them for Hub | | | no |

### `validate` in detail

| You pass | It checks |
|---|---|
| `-a` only | The architecture against the CALM schema: required fields, types, closed lists such as `protocol`, and that relationships reference existing nodes |
| `-a` and `-p` | The above, plus the architecture against the pattern, including the control configs against their requirement schemas |
| `-p` only | That the pattern itself is a valid pattern |
| `--timeline` | That a timeline file is valid |

Output is JSON by default with `jsonSchemaValidationOutputs` and `spectralSchemaValidationOutputs` lists, each issue carrying `severity`, `message`, `path` and the line and character range. Use `-f pretty` for people and `-f junit` for CI test reports **(junit not tested)**.

### URL mapping and remote hosts **(tested)**

Rules refer to schemas by URL (for example `https://controls.example.invalid/...`). Two safe ways to resolve them:

1. **Map URLs to local files** with `-u map.json`: `{ "<url>": "<path relative to map.json>" }`.
2. **Allow a host** with `calm init-config --allowed-remote-hosts controls.example.com`. Without either, the CLI **refuses** to fetch from unlisted hosts, with an explanatory message. This is a deliberate safeguard against pulling schemas from untrusted servers. Only allowlist hosts you control.

## VS Code extension **(not tested)**

"CALM Tools", publisher FINOS, id `FINOS.calm-vscode-plugin`, version 0.9.x. Provides a tree of nodes, relationships and flows, search, live preview (docify, template and model tabs), schema validation as you type, ELK or Dagre layout, and timeline navigation. Best entry point for architects who do not want to hand-edit JSON.

## CALM Hub **(not tested)**

A registry for architectures, patterns, flows, standards, ADRs, interfaces and controls, with versions, namespaces and entitlements. Pre-1.0 (0.10.x). Self-hostable with MongoDB (default) or standalone NitriteDB. Hosted instance: hub.calm.finos.org.

Use it when: many teams must reference the same controls and patterns by stable URL, you need access control, or you want a browser visualiser with timeline and version comparison. It ships seeded control sets (FINOS SDLC common controls and AI-governance controls). Skip it for a pilot: a git repository plus a URL map is enough.

## Other components in the upstream repo **(not tested)**

| Component | What it is |
|---|---|
| `calm-server` | HTTP validation server, for validating without installing the CLI |
| `calm-widgets` | The widget library used by docify |
| `calm-diagram` | Diagram rendering, including icon packs for AWS, Azure, GCP, Kubernetes |
| `calm-docusaurus-plugin` | Embed CALM documentation in a Docusaurus site |
| `calm-ai` / `init-ai` | AI-assistant skills for discovering and authoring architectures |
| `calm-hub-extensions` | Plug-ins that add views to the Hub |

## What is not in the toolbox

No reader for Terraform, Azure, AWS or Kubernetes state, no code scanner, no runtime monitor. See page 8.
