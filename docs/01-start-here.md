# 1. Start here

*Audience: everyone. No technical background needed. Reading time: 10 minutes.*

## The problem

Most architecture lives in slides, wiki pages and diagrams drawn by hand. They start accurate and then drift:

- The diagram says the database is only reachable from the API. Someone adds a reporting tool that connects directly. Nobody updates the diagram.
- The security standard says "all connections must use TLS 1.2 or higher". A reviewer checks this by reading a diagram, once, at design time.
- A new architect joins and cannot tell which diagram is current, or whether the system still matches it.

The common result: architecture documents describe what someone *intended* two years ago, and compliance reviews are manual and slow.

## The idea

**Write the architecture down as structured text that both people and programs can read.** Then use programs to
draw it, check it against rules, and compare versions. That is all "Architecture-as-Code" means.

CALM is one open standard for doing this, run by FINOS (the Fintech Open Source Foundation, a Linux Foundation
project for financial services). It is a file format plus command-line tools. It is not a product you buy.

## What it looks like

A tiny model, as a person would read it:

> *There is an **Operator** (a person). They talk over **HTTPS** to a **Reverse proxy**, which forwards to the **Dashboard**.
> The Dashboard is **read-only**. When something must change, the Dashboard asks the **Worker**, and the Worker may only
> reach the **Docker engine** through a **Guard** that inspects every request.*

CALM stores that as a file of **nodes** (the boxes) and **relationships** (the arrows). The tools turn the file into this
diagram, and can check it against rules:

![labctl rendered from its CALM model](img/labctl.png)

This diagram was not drawn. It was produced by running `calm docify` on a 33-line model. **(tested)**

## Three questions it answers

| Question | CALM's answer | Everyday analogy |
|---|---|---|
| **What is the system?** | The **model**: nodes, relationships, flows | The floor plan |
| **What must be true of it?** | The **rules**: controls and patterns | The building code |
| **Is it true?** | The **checks**: validate, diff, drift | The inspector |

Most teams already have a floor plan (their diagrams). CALM adds the building code and the inspector, in a form a
computer can apply on every change.

## What it is not

Being clear about this saves a lot of disappointment:

| It is not | Because |
|---|---|
| A drawing tool | You edit text (or use the VS Code extension). Diagrams are generated. |
| A scanner of live systems | `calm validate` checks the *written* architecture against the rules. It does not look at servers, clouds or code. Comparing the model with reality needs extra scripting (page 8). |
| A replacement for policy tools | Azure Policy, Checkov, OPA and similar tools check real configuration. CALM says *which* controls apply to *which* component, and links to them. |
| Finished | Core tooling is active and the CLI is at 1.74, but the Hub, VS Code extension and validation server are all below 1.0. Expect change. |

## Why an architect would care

- **Reviews get faster.** A rule such as "connections must use mTLS" is checked by a machine in seconds, so reviewers spend their time on judgement.
- **Diagrams stop lying.** They are generated from the model, so they match it. The model is kept honest by checks in the delivery pipeline.
- **Reuse.** A good design (a "pattern") can be handed to many teams as a starting point, and checked afterwards.
- **Traceability.** Which systems use component X? Which have control Y? Which changed this quarter? These become searches, not meetings.
- **Audit evidence.** Every change is in version control, with who and why.

## Why one might not

- It costs effort to write and maintain models. The payoff comes from checks and reuse, not from the pictures alone.
- It is a young standard. You are betting on community direction.
- Value depends on a team keeping the model current. Without an automated check against the real system, models can go stale just as diagrams do.

## Where to go next

- Want the picture of how all the parts relate: [2. How it fits together](02-how-it-fits-together.md).
- Want to know what to do on Monday: [9. Adoption](09-adoption-and-operating-model.md).
