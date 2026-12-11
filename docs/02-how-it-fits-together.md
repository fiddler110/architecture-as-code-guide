# 2. How it fits together

*Audience: everyone. Reading time: 10 minutes.*

CALM has many named concepts (node, relationship, interface, control, pattern, standard, flow, decorator, timeline, widget,
C4 mapping). Learn them as **five layers**, each answering one question. You can use the lower layers without the upper ones.

```mermaid
flowchart TB
    subgraph L5["5. Share: where do we keep it and how do we publish it?"]
        hub["CALM Hub<br/>(registry)"]
        tl["Timelines<br/>(versions with reasons)"]
        dec["Decorators<br/>(deployment, threat-model data)"]
    end
    subgraph L4["4. Show: how do people see it?"]
        docify["docify<br/>(doc site)"]
        widgets["widgets<br/>(diagrams, tables)"]
        c4["C4 views"]
    end
    subgraph L3["3. Check: is it right, and has it moved?"]
        validate["validate"]
        diff["diff"]
        drift["drift script<br/>(ours, not CALM's)"]
    end
    subgraph L2["2. Constrain: what must be true?"]
        controls["controls<br/>+ requirement schemas"]
        patterns["patterns"]
        standards["standards"]
    end
    subgraph L1["1. Describe: what is the system?"]
        nodes["nodes"]
        rels["relationships"]
        ifaces["interfaces"]
        flows["flows"]
        meta["metadata"]
    end
    L1 --> L2 --> L3 --> L4 --> L5
```

Every layer consumes the one beneath it. Everything in layer 1 is one JSON file (the **architecture**). Everything else
is either more JSON files (rules, decorators, timelines) or a command that reads those files.

## Which concept answers which question

| If you want to say or ask... | Use | Page |
|---|---|---|
| "This thing exists" | **Node** | 3 |
| "These two things talk, using HTTPS" | **Relationship** (`connects`) | 3 |
| "A person uses this" | Relationship (`interacts`) | 3 |
| "These services belong inside this system/network" | Relationship (`composed-of`, `deployed-in`) | 3 |
| "It listens on port 8080 / this URL / this image" | **Interface** | 3 |
| "Step 1 does A, then step 2 does B, for this business process" | **Flow** | 3 |
| "Who owns it, which cost centre, which environment" | **Metadata** (free-form) or a **Standard** (enforced) | 3, 4 |
| "This connection must use TLS 1.2 or higher" | **Control** with a requirement schema | 4 |
| "Every system of this kind must contain these parts, wired like this" | **Pattern** | 4 |
| "Every node must carry an owner and cost centre" | **Standard** | 4 |
| "Record that version 1.4 was deployed on Tuesday, without editing the architecture" | **Decorator** | 4 |
| "Give me a diagram / doc site" | `docify`, **widgets** | 5 |
| "Show it as C4 (context, container, component)" | **C4 mapping**, `c4-diagram` widget | 5 |
| "What changed between these two versions?" | `diff`, **Timeline** | 6 |
| "Does this architecture obey the rules?" | `validate` | 8 |
| "Does production still match the architecture?" | Not CALM. A drift script. | 8 |
| "Publish it for the whole organisation" | **Hub** | 7 |

## The life of one architecture

```mermaid
flowchart LR
    pattern["Security architects publish<br/>a pattern and controls"] --> gen["Team runs<br/>calm generate"]
    gen --> model["Team fills in<br/>architecture.json"]
    model --> pr["Pull request"]
    pr --> ci{"CI: calm validate<br/>against pattern"}
    ci -- fails --> model
    ci -- passes --> drift{"CI: drift check<br/>vs compose / Terraform"}
    drift -- drifted --> model
    drift -- matches --> merge["Merge"]
    merge --> docs["docify publishes<br/>diagrams and docs"]
    merge --> hub["Optionally push to Hub<br/>with a new version"]
```

Steps that exist in CALM: `generate`, `validate`, `docify`, the Hub push. The **drift check** is something you add (page 8).

## Two kinds of document

| Kind | Who writes it | Changes how often | Examples in `../models/` |
|---|---|---|---|
| **Architecture** (what this system is) | The project team | Often | `labctl.governed.architecture.json` |
| **Governance** (what any system must satisfy) | Security and enterprise architecture | Rarely, and versioned | `governance/docker-guard.requirement.json`, `governance/secure.pattern.json` |

Keeping these in separate repositories (or a Hub namespace) is what lets a central team set rules without owning every project.

## Common confusions

- **"Pattern" vs "architecture".** A pattern is a *template with rules*. An architecture is *one real system*. You validate an architecture *against* a pattern.
- **"Control" vs "pattern".** A control is *one requirement*, attached to one element. A pattern is *the whole shape*, and can require that certain controls are present.
- **"Validate" vs "scan".** Validate checks the *document*. Scanning checks the *system*. CALM does the first.
- **"Metadata" vs "standard".** Metadata is free text anyone can add. A standard makes certain properties mandatory and checks their format.
