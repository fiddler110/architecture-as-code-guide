# 3. Building blocks

*Audience: solution architects and engineers. Non-technical readers can skim the plain-English column.*
*Reading time: 25 minutes. Everything here was run against `../models/labctl.full.architecture.json`.* **(tested)**

An architecture is one JSON file with these top-level lists: `nodes`, `relationships`, optionally `flows`, `controls`, `metadata`.

```json
{
  "$schema": "https://calm.finos.org/release/1.2/meta/calm.json",
  "$id": "https://example.invalid/labctl.architecture.json",
  "title": "labctl", "description": "...",
  "nodes": [ ... ],
  "relationships": [ ... ],
  "flows": [ ... ]
}
```

`$schema` says which version of the CALM format the file follows. **Pin it.** We used release 1.2, and the CLI also emits 1.3 for timelines.

## Nodes: the boxes

In plain English: *a thing that exists in the system or around it.*

```json
{ "unique-id": "worker", "node-type": "service", "name": "labctl-worker",
  "description": "Pull, swap, rollback, runbooks, block a site" }
```

| Field | Rule |
|---|---|
| `unique-id` | Required. Unique in the file. Treat it as a permanent name: rules, flows, controls and scripts refer to it. Use `kebab-case`. |
| `node-type` | Required. Common values: `actor` (a person), `service`, `database`, `webclient`, `network`, `system`, `ldap`, `data-asset`. You may also invent your own such as `acme:batch-job`. |
| `name`, `description` | Required. Validation fails if `name` is missing. **(tested)** |

**How granular?** One node per thing you would deploy, own or secure separately. If two things always change and fail together, one node is fine.

## Relationships: the arrows and the containers

| Type | Plain English | Use for |
|---|---|---|
| `connects` | A sends traffic to B | Network calls, queue publishes, file transfers |
| `interacts` | A person uses a node | Actors to systems |
| `composed-of` | A system contains these parts | Logical grouping, drawn as a dashed boundary |
| `deployed-in` | These run inside that (network, cluster, region) | Physical or runtime grouping |

```json
{ "unique-id": "r-worker-guard", "protocol": "HTTP",
  "relationship-type": { "connects": { "source": { "node": "worker" }, "destination": { "node": "guard" } } } }
```

Rules that bite:

- **`protocol` is a closed list:** HTTP, HTTPS, FTP, SFTP, JDBC, WebSocket, SocketIO, LDAP, AMQP, TLS, mTLS, TCP. `SQLite` and `Syslog` were rejected. Use `TCP` and explain in `description`. **(tested)**
- **A relationship that points to a node that does not exist is an error**, and the validator tells you the path. **(tested)**
- **A node has one container.** Something that sits on three networks cannot be drawn inside three boundaries. Model networks as metadata, or draw flat, as we did for labctl. **(tested)**

## Interfaces: the endpoints

In plain English: *how you reach a node.* Interfaces sit on a node and name a port, URL, host, or container image.

```json
"interfaces": [ { "unique-id": "dash-http", "host": "labctl", "port": 8080 } ]
```

Both plain `host`/`port` objects (as in upstream's own test models) and typed forms such as `host-port-interface` appear in
upstream material. The plain form validated here. **(tested)**
Interfaces are optional. Add them when a rule needs them (for example, "every public endpoint must be on 443") or when the drift check will compare ports.

## Flows: a business process across the arrows

In plain English: *"when an operator hits Emergency Update, these five calls happen in this order."*
A flow lists **transitions**. Each points at a relationship that already exists, so a flow cannot drift away from the architecture. **(tested)**

```json
{ "unique-id": "emergency-update", "name": "Emergency update of a vulnerable container",
  "description": "From a new serious CVE to a safe container swap",
  "transitions": [
    { "relationship-unique-id": "r-dash-egress", "sequence-number": 1, "description": "Dashboard fetches CISA KEV and EPSS feeds through the egress proxy" },
    { "relationship-unique-id": "r-dash-worker", "sequence-number": 2, "description": "Dashboard asks the worker to pull and swap the image" },
    { "relationship-unique-id": "r-worker-guard", "sequence-number": 3, "description": "Worker sends the Docker API calls to the guard" }
  ] }
```

Add `"direction": "destination-to-source"` to show a response travelling back. Flows can also carry their own `controls` (for example "this flow must be audit-logged").
They render as sequence diagrams (page 5).

## Metadata: anything else

`metadata` is a free-form list of objects on a node, relationship or the whole architecture. Nothing checks it unless you add a standard (page 4).
We use it for the **runtime link** that lets a script find the real resource behind a node:

```json
"metadata": [ { "runtime": { "compose-service": "labctl-guard", "mounts-docker-socket": true } } ]
```

Other good uses: owner, data classification, criticality, cost centre, links to a runbook.

## Controls on any element

Nodes, relationships and flows can each carry `controls`. See page 4. In short: *"this element must satisfy requirement X, and here is how it does."*

## A worked example, built up

The whole of labctl, in stages. Each stage is valid on its own.

| Stage | Adds | Result |
|---|---|---|
| 1 | 10 nodes (actor, 7 services, engine, internet) | A list. No diagram value yet. |
| 2 | 11 `connects` relationships with protocols | The diagram on page 1 |
| 3 | `composed-of` a `labctl-system` node | C4 container view (page 5) |
| 4 | A flow of 5 transitions | Sequence diagram (page 5) |
| 5 | A control on the guard, with its requirement schema | Checkable security rule (page 4) |
| 6 | `runtime` metadata on 6 nodes | Drift check against `compose.yaml` (page 8) |

Files: `labctl.architecture.json` (stages 1 and 2), `labctl.full.architecture.json` (4), `labctl.c4.architecture.json` (3), `labctl.governed.architecture.json` (5, 6).

## Mistakes we made

1. **Missing a real connection.** Our first labctl model left out worker to ntfy. The drift check found it, not a human review. Lesson: model from the deployment definition, not from memory.
2. **Flat models for C4.** With no `composed-of`, the C4 view showed a meaningless "Implicit software system". Add a `system` node that composes your services.
3. **Naming nodes after today's implementation** (`pg-prod-3`). Prefer role names (`orders-db`) and put the instance in metadata.
4. **Hand-writing everything.** Fine for 10 nodes. For 50, generate the skeleton from compose or Terraform and hand-write only the intent.

## Check yourself

- Can you say what each node *is* in one sentence? If not, it needs a better `description`.
- Does every arrow have a protocol, and is the protocol the real one?
- If someone deleted a node, would a flow, control or script break? That is the dependency you want visible.
