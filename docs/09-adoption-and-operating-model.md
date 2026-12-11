# 9. Adoption and operating model

*Audience: enterprise architects, heads of architecture and security, delivery leads. Reading time: 15 minutes.*

Your stated aim: **use architecture-as-code for technology project design, embed security controls and an enforcement layer in the
architecture document, then validate the code in the repository against it during development.** This page turns that into an operating model.

## The target state

```mermaid
flowchart TB
    subgraph central["Central: architecture and security (owned, versioned, protected)"]
        cat["Control catalogue<br/>requirement schemas with<br/>mandatory enforcement bindings"]
        pat["Patterns<br/>(shapes + required controls)"]
        lib["Check library<br/>(graph checks, repo checks)"]
    end
    subgraph project["Per project (in the project repository)"]
        arch["architecture/*.json<br/>design, controls, enforcement"]
        code["Source, IaC, compose / Terraform"]
    end
    subgraph pipeline["Pipeline on every pull request"]
        v["calm validate vs pattern"]
        e["enforce: repo checks from the controls"]
        d["drift: model vs deployment definition"]
        g["graph policy: paths, zones"]
        r["docify: diagrams and docs"]
    end
    cat --> pat
    pat --> arch
    arch --> v & e & d & g & r
    code --> e & d
    lib --> e & g
    v & e & d & g --> gate{"Merge allowed?"}
```

## Roles

| Role | Responsibilities | Deliverables |
|---|---|---|
| **Architecture board / enterprise architect** | Chooses where CALM is mandatory, owns patterns, sets the model granularity | Pattern catalogue, naming and node-type conventions |
| **Security architect** | Translates policy into requirement schemas and mandatory checks, reviews exceptions | Control requirement schemas, enforcement bindings, check library |
| **Solution architect** | Designs the project in CALM, keeps it current, answers validation failures | `architecture/*.json`, flows, ADRs |
| **Engineer** | Fixes violations, proposes new checks, keeps `runtime` metadata correct | Code that passes |
| **Platform / DevOps** | Pins the CLI, runs the pipeline job, publishes docs | CI template, docs site |
| **Audit and risk** | Reads results and exceptions | CI reports, diff history |

A small **architecture-as-code guild** (one person from each of architecture, security and platform) should own the governance repository.

## Maturity ladder

| Level | You have | Effort | Value |
|---|---|---|---|
| 0 | Diagrams in slides | none | Baseline |
| 1 | **Models and generated diagrams** in the repo. `calm validate` against the base schema only. | days | Diagrams never lie; reviews diff text |
| 2 | **Patterns and controls**. Security requirements validated in CI. | 2 to 4 weeks for the first pattern | Policy checked at design time |
| 3 | **Enforcement bindings**: repo checks run from the controls. Drift against compose or Terraform. | 1 to 2 months | Design and code stay aligned |
| 4 | **Central registry** (CALM Hub or equivalent), versioned catalogue, adapters for live inventory and policy tools | months | Organisation-wide governance and evidence |

Start at 1 for every team, then bring one team to 3 as the proof. Do not roll out level 4 first. The Hub is pre-1.0.

## A pilot plan (8 weeks)

| Weeks | Do | Exit criterion |
|---|---|---|
| 1 | Pick one project with a clear security story and a willing team. Install the CLI, model it (10 to 20 nodes), render diagrams. | Team agrees the diagram is right |
| 2 to 3 | Choose 3 controls the reviewers check by hand. Write requirement schemas. Write one pattern. | `calm validate -p` passes and fails as expected on a deliberately broken copy |
| 4 to 5 | Add `enforcement` bindings for the controls that touch code. Add the drift check against the deployment definition. Run in report-only mode in CI. | Checks run on every PR, false positives understood |
| 6 | Make `validate` a required check. Triage and fix false positives. | Blocking check, no noise |
| 7 | Make enforcement and drift blocking. | Team sees real violations caught |
| 8 | Measure (below), write up, decide on expansion. | Decision with evidence |

## Measure it

| Measure | Why |
|---|---|
| Security review time before and after, for the pilot project | The headline benefit |
| Violations caught in CI that a manual review would have missed or caught late | Shows enforcement value |
| False-positive rate of the checks | Predicts developer trust |
| Model freshness: PRs that changed deployment config and the model together | Shows models stay live |
| Time to build the first model | Shows the real cost |

## Costs and risks

| Risk | Likelihood | Mitigation |
|---|---|---|
| Models go stale | High | Drift checks as required status; generate parts from source of truth |
| Young standard changes under you | Medium | Pin CLI and schema versions; wrap CALM in your own thin scripts; keep your catalogue as plain JSON Schema (portable) |
| Over-modelling | High | Cap at 10 to 20 nodes per file; link to detail rather than copying it |
| Developers see it as bureaucracy | Medium | Fast checks, clear messages with file and line, easy exception route |
| Teams weaken controls to pass | Medium | Mandatory checks pinned in the security-owned requirement schema (tested); protect the governance repository |
| Check scripts become unmaintained | Medium | Treat the check library as a product with an owner and tests |
| False assurance ("CALM validated" read as "secure") | High | Say plainly what is checked: the document and repository text, not live systems |

## Is it applicable to an enterprise?

**Yes, as a governance layer, with caveats.**

- **For:** open standard (Apache-2.0, FINOS), JSON and JSON Schema (portable, familiar, toolable), version-control-friendly, separates central rules from project models, controls map to existing catalogues, the Hub can run in your estate.
- **Against:** young (pre-1.0 Hub and extension), small community (about 500 stars), no built-in check of live systems, verbose files, no per-type diagram styling, enterprise adoption stories not verified in our research.
- **Fit:** large organisations with many delivery teams, a compliance function, and repeatable system types. Weaker where every system is bespoke and no central team will own patterns.

The value comes from **your rules, patterns and checks**, not from CALM itself. CALM provides the container, the schema validator and the tooling. The part that makes it useful is the governance content you write.

## What to decide first

1. Who owns the governance repository, and who can change a mandatory control?
2. What is the naming convention for `unique-id` and custom `node-type` values?
3. Which control catalogue do you map from (ISO 27001, NIST 800-53, internal)?
4. Which project types need which patterns, and where is a model mandatory?
5. What is the exception process, and who approves it?
