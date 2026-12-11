# 6. Change over time

*Audience: architects who review changes, and teams who maintain models. Reading time: 10 minutes.*

An architecture changes. CALM gives you three ways to talk about that: **diff** (what changed), **timelines** (a named sequence of versions) and **ADR links** (why it changed).

## Diff: what changed between two versions **(tested)**

```sh
calm diff -a labctl.full.architecture.json -b labctl.full.v2.architecture.json -f summary
```

```
CALM architecture diff
Key: + added  - removed  ~ modified  ↔ renamed  = unchanged
Nodes:         +1  -0  ~0  ↔0  =10
Relationships: +1  -0  ~0  ↔0  =12
Flows:         +0  -0  ~0  =1

Nodes added:         - prometheus
Relationships added: - r-prom-dash
```

- `-f json` gives machine-readable output, handy for gating a pipeline ("fail if any node is removed").
- It also compares two patterns, and can compare moments inside a timeline (`--timeline file --from A --to B`).
- Use it in pull requests: attach the summary as a comment so reviewers see the *architectural* change, not just JSON line changes.

## Timelines: named versions **(tested)**

A timeline is an ordered list of **moments**, each pointing at an architecture file, and a `current-moment`.

```sh
calm timeline -a labctl.full.architecture.json labctl.full.v2.architecture.json -o labctl.timeline.json
calm validate --timeline labctl.timeline.json
```

Both ran cleanly. The generated ("implied") timeline has two moments named after the files, with the last as current.
For a useful record, write the timeline by hand ("explicit"): give each moment a meaningful `name`, a `valid-from` date, and ADR links; model future moments by omitting `valid-from`.

```json
{ "unique-id": "split-db", "node-type": "moment", "name": "Database separation",
  "description": "Move settlement data to its own database",
  "valid-from": "2026-09-01",
  "details": { "detailed-architecture": "arch-v2.json", "required-pattern": "patterns/three-tier.json" },
  "adrs": ["docs/adr/0007-separate-settlement-db.md"] }
```

Why this helps an architecture board:

- "What did production look like on 1 September?" is a file lookup.
- A moment can name the **pattern it must satisfy**, so each historical state is checked against the rules of its day.
- Planned future states can be modelled and validated before anyone builds them.

## ADR links: why it changed **(not tested)**

Architecture Decision Records can be linked from an architecture or a timeline moment (`adrs` lists paths or URLs).
Upstream's intermediate tutorial 10 covers this. The benefit: from a diagram element you can jump to the decision that created it.

## Suggested review routine

1. PR changes `architecture.json`.
2. CI runs `calm validate` against the pattern (page 8) and posts `calm diff -f summary`.
3. The architect reviews the *summary*, not the JSON.
4. On merge, `calm timeline` or a hand-edited timeline gets a new moment when the change is significant enough to name.
