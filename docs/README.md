# CALM for architects: documentation set

This set explains **Architecture-as-Code with CALM** (the FINOS Common Architecture Language Model) to architects with
different amounts of technical background. It is built from the upstream project's docs plus hands-on tests
on two real projects: labctl and Topiary.

Status labels used throughout: **(tested)** was run with `@finos/calm-cli` 1.74.4 on 2026-12-11.
**(not tested)** comes from the upstream docs or general knowledge. If a page does not say, it is a concept explanation.

**Intended use:** architectural design for technology projects, with security controls and an enforcement layer written
into the architecture document, then code in the repository validated against it during development. Pages 4, 8 and 9 cover that
end to end. Page 12 covers designs that are not tied to code.

## Pick your path

| You are | Read in this order | Time |
|---|---|---|
| **Enterprise or business architect**, no coding | 1 Start here, 2 How it fits together, 9 Adoption | 30 min |
| **Solution architect**, comfortable reading JSON | 1, 2, 3 Building blocks, 5 Views, 6 Change over time | 1.5 h |
| **Security architect** | 1, 2, 4 Rules and controls, 8 In the pipeline, 10 Limits | 1.5 h |
| **Engineer or platform team** | 3, 7 Tooling, 8 In the pipeline, 10 Limits, then `../GUIDE.md` | 2 h |
| **Network or infrastructure architect** | 1, 2, 12 Network and infrastructure, 8 In the pipeline, 10 Limits | 1.5 h |
| **Running a session for others** | 11 Workshop plan | 90 min |
| **Authoring the Topiary workshop** | 11, 13, then 4 and 8 | 1 h |

## Contents

| # | Page | Answers |
|---|---|---|
| 1 | [Start here](01-start-here.md) | What problem is this solving, and what is it not? |
| 2 | [How it fits together](02-how-it-fits-together.md) | The whole picture on one page, and which concept answers which question |
| 3 | [Building blocks](03-building-blocks.md) | Nodes, relationships, interfaces, flows, metadata, with a worked model |
| 4 | [Rules and controls](04-rules-and-controls.md) | Controls vs patterns vs standards vs decorators: which one do I use? |
| 5 | [Views and diagrams](05-views-and-diagrams.md) | How models become diagrams, colours, C4, sequence diagrams |
| 6 | [Change over time](06-change-over-time.md) | Diffs, timelines, decision records |
| 7 | [Tooling reference](07-tooling-reference.md) | Every CLI command, the VS Code extension, CALM Hub |
| 8 | [In the pipeline](08-in-the-pipeline.md) | Enforcing rules in CI, and detecting drift |
| 9 | [Adoption and operating model](09-adoption-and-operating-model.md) | Roles, a maturity ladder, a pilot plan, risks, enterprise fit |
| 10 | [Limits and gotchas](10-limits-and-gotchas.md) | What does not work, and the traps we hit |
| 11 | [Workshop plan](11-workshop.md) | A 90-minute session you can run |
| 12 | [Network and infrastructure](12-network-and-infrastructure.md) | How well does it model large, non-code designs such as Cloudflare, WAF, Azure and data centre paths? |
| 13 | [Topiary workshop design](13-topiary-workshop-design.md) | Design (not built) for an Architecture-as-Code workshop in Topiary, with the spikes to run first |
| 14 | [Control library and starter templates](14-control-library-and-templates.md) | Eight reusable security controls with enforcement, and a one-command scaffold for a project |
| | [Glossary](glossary.md) | Plain-language definitions |

Related files: [`../GUIDE.md`](../GUIDE.md) is the hands-on guide. [`../models/`](../models/) holds every example model, pattern,
control and script used in these pages.

## Why this set exists when upstream has docs

The upstream documentation (about 120,000 words) is accurate and detailed, but it is organised by feature and tool, which is
hard for a newcomer. Things we found while reading it and testing against it:

- It describes "three primary components" (nodes, relationships, metadata) and then introduces about eleven concepts. Newcomers cannot tell which matter first.
- Controls, standards, patterns and decorators overlap in the reader's mind, and no page says how to choose between them. Page 4 does.
- Examples mix schema release 1.2 and 1.3, and the control page shows `config-url` while an inline `config` also works (tested).
- The interfaces page lists named types such as `host-port-interface`, while upstream's own test models use plain `host` and `port` objects, which validated (tested).
- It does not say clearly what CALM **cannot** do, notably that it does not inspect running systems. Page 10 does.

This set keeps one running example (labctl) so that each concept builds on the last, and puts the honest limits up front.

## Example diagrams

| labctl | Topiary |
|---|---|
| ![labctl](img/labctl.png) | ![topiary](img/topiary.png) |
