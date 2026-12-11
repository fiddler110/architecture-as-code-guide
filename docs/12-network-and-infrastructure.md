# 12. Beyond code: network and infrastructure architecture

*Audience: network, infrastructure and security architects. Reading time: 20 minutes.*
*Everything below marked **(tested)** was run against `../models/network/network.architecture.json`.*

**The question:** how well does CALM work for a large design that is not tied to code, such as a path from an end user across
the internet, Cloudflare, a WAF, Azure and a data centre with firewalls and F5s?

**Short answer:** well for the **logical and security architecture** (zones, trust boundaries, mandatory inspection points,
paths, redundancy, ownership, controls). **Poorly for device-level network detail** (IP plans, VLANs, routes, rule sets) and
for pictures that must look like a network diagram. Use it for the first and keep your network tools for the second.

## The test model **(tested)**

20 nodes and 23 relationships, built from the topology described:

- Path A: End user, Internet, Cloudflare, Internet, WAF, Azure (gateway, app tier, ExpressRoute gateway), ExpressRoute circuit, data centre edge firewall, F5, internal firewall, backend app, database.
- Path B: Internet, **Carrier A** or **Carrier B**, edge firewall 1 or 2, F5, internal firewall, backend.
- Data centre: two edge firewalls and two F5s as active/standby pairs (with sync relationships), an internal firewall, backend servers.
- Two **flows** (one per path), with the hops described in business terms.

It validated first time, and rendered:

![whole network](img/network-full.png)

The full picture is tall because the layout is automatic. For reviews, cut it down with a focus view:

![carrier flow only](img/network-carrier-flow.png)

`{{block-architecture this focus-flows="carrier-ingress" highlight-nodes="dc-edge-fw-1,core-fw"}}` produced that view. One model, many views.

## What fits well

| Need | How CALM handles it | Tested |
|---|---|---|
| Your own device types (firewall, F5, WAF, CDN) | `node-type` is free text. We used `net:firewall`, `net:load-balancer`, `net:waf`, `net:cdn`, `net:gateway`. Pick a prefix convention and write it down. | yes |
| Zones and sites | `composed-of` draws dashed boundaries (Azure, Data centre) | yes |
| Several paths through shared parts | Separate **flows** over the same relationships. The carrier path reuses the F5 and internal firewall hops of path A by reference. | yes |
| Active/standby pairs | Two nodes plus a sync relationship, with `ha: active\|standby` in metadata | yes |
| Two carriers | Two nodes and parallel relationships. Path counting shows both. | yes |
| Ownership and zone facts | `metadata` on nodes (owner, zone, ha) | yes |
| A mandatory hop (WAF, firewall) | **Pattern** requiring the flow to contain that hop | yes, below |
| "Every route to the backend crosses a firewall" | Not a pattern. A small **graph check** over the model | yes, below |
| What changed in this design? | `calm diff` between two versions, `calm timeline` | yes (on labctl) |
| A control per device or link (for example "TLS 1.2+ at the F5") | Controls with requirement schemas on nodes and relationships | yes (on labctl) |
| Different views for different readers | `focus-flows`, `focus-nodes`, `highlight-nodes`, sequence diagrams | yes |

### Enforcing "traffic must pass the WAF" **(tested)**

A pattern can require that a named flow contains specific hops:

```json
"flows": { "type": "array", "contains": { "properties": { "unique-id": { "const": "user-to-app" },
   "transitions": { "type": "array", "allOf": [
      { "contains": { "properties": { "relationship-unique-id": { "const": "a5" } }, "required": ["relationship-unique-id"] } },
      { "contains": { "properties": { "relationship-unique-id": { "const": "a9" } }, "required": ["relationship-unique-id"] } } ] } } } }
```

Here `a5` is WAF to Azure gateway and `a9` is circuit to edge firewall. With both hops present: exit 0. With the WAF hop removed from the flow: exit 1.
Two details: CALM's own lint rule requires a pattern to declare `nodes` and `relationships` properties even if it only constrains flows (add them as plain `{"type":"array"}`), and the failure message is the unhelpful `must be equal to constant (expected "a5")`.

**Limit:** this checks that the *flow description* includes the hop. It does not prove that no other route exists. That needs the next check.

### Enforcing "every path crosses a firewall" **(tested)**

`models/network/paths.py` walks every simple path in the model between two nodes and requires each to pass through given node types or ids:

```sh
python3 paths.py --arch network.architecture.json --from enduser --to backend-db --must-pass-type net:firewall --must-pass-id core-fw
# 7 path(s) from enduser to backend-db      exit 0
```

We then added a temporary "vendor access" relationship from `f5-1` straight to `backend-app`, skipping the internal firewall:

```
9 path(s) from enduser to backend-db
VIOLATION path skips required hop: enduser -> internet-a -> cloudflare -> ... -> dc-edge-fw-1 -> f5-1 -> backend-app -> backend-db
VIOLATION path skips required hop: enduser -> internet-a -> carrier-a -> dc-edge-fw-1 -> f5-1 -> backend-app -> backend-db
exit 1
```

This is the kind of rule network security architects care most about, and it is a graph property, not a schema property. CALM does not
ship it. It is 25 lines of script, and it runs in the same pipeline as `calm validate`. Treat these checks as **a library your architecture team owns**: "all internet paths cross a firewall", "no path from DMZ to data tier skips the internal firewall", "every egress path crosses the proxy".

## What fits badly

| Need | Problem | Workaround |
|---|---|---|
| **Layer 2/3 detail**: IP ranges, VLANs, route tables, BGP peers | No concept of them. The schema offers `protocol` (a closed list) and interfaces with `host` and `port`. | Put them in `metadata`, or keep them in NetBox/IPAM and link by ID. Do not try to model addressing in CALM. |
| **Firewall rule sets and F5 virtual servers** | No rule model. Hundreds of rules would swamp the document. | Model the firewall as a node with controls ("default deny inbound", "only these zones"). Keep rules in the firewall manager and cite the policy ID. |
| **Protocol list is closed** | BGP, IPsec, GRE, ExpressRoute private peering, VPN are not in the list. We used `TCP` and described the real thing. | Use the nearest value and put the real protocol in `description` or metadata. A custom standard could widen this. **(not tested)** |
| **One container per node** | A device that straddles zones (an F5 with a DMZ leg and an internal leg) cannot be inside both boundaries. | Draw it in one zone and give the other leg as metadata, or model one node per leg. Zones that overlap cannot be drawn. |
| **Diagram control** | Layout is automatic: you cannot place nodes, route lines or show physical layout. Wide models become tall. | Focus views per flow. For board-level pictures, use CALM's output as the source and redraw by hand if needed, accepting that the hand version is not authoritative. |
| **Physical and geographic views** | No racks, sites on a map, cabling. | Not the tool for that. |
| **Time-varying state** (failover, which carrier is live) | The model is static. | Model both paths and say which is primary in the description or metadata. |
| **Scale** | 20 nodes was comfortable. Hundreds of devices as hand-written JSON is not. | Generate nodes from CMDB, NetBox or Terraform and hand-write only intent (zones, flows, controls). |

## Recommended approach: three levels of model

```mermaid
flowchart TB
    L1["Level 1: End-to-end logical view (one file)<br/>actors, internet, CDN/WAF, clouds, sites as single nodes<br/>flows, mandatory hops, ownership"]
    L2["Level 2: Per-site or per-provider view (one file each)<br/>Azure landing zone, data centre zones, firewalls, F5 pairs<br/>controls and enforcement"]
    L3["Level 3: Device and config detail<br/>stays in NetBox, firewall manager, Terraform, F5 AS3"]
    L1 -->|"details.detailed-architecture"| L2
    L2 -.->|"control-id and policy ID links"| L3
```

- **Level 1** is for architects and boards: 10 to 20 nodes. Includes the mandatory-hop patterns.
- **Level 2** is what we built above, split by owner so each team keeps its own file. A node at Level 1 points to its Level 2 file through `details.detailed-architecture`. **(feature documented upstream, not tested)**
- **Level 3** is not CALM's job. Link to it.

## Drift for infrastructure **(none tested for network devices)**

The pipeline idea from page 8 applies, but each source needs its own adapter:

| Source of truth | Adapter | Status |
|---|---|---|
| Terraform for Azure | `terraform show -json` | Adapter tested on a fixture only |
| Live Azure inventory | Azure Resource Graph export | Not built |
| Firewalls, F5 | Vendor APIs or config exports (for example F5 AS3 declarations) | Not built. Likely the best route is to compare declared config, not live devices. |
| Cloudflare | Terraform provider or API export | Not built |

Without adapters, the model is a **governed design record**, not a mirror of reality. That is still valuable, and for a design-time
exercise (which is what you described) it is the right starting point. Add adapters for the 3 to 5 properties that matter most (for example "the WAF only accepts Cloudflare ranges").

## Verdict

| Use CALM for | Do not use CALM for |
|---|---|
| End-to-end logical architecture and trust boundaries | IP addressing, VLANs, routing |
| Mandatory inspection points and zone rules, checked automatically | Firewall rule management |
| Multiple paths and redundancy, described once and viewed many ways | Pixel-perfect network diagrams |
| Controls per component with owners | Real-time network state |
| Change history and review of design changes | Replacing CMDB, IPAM or config management |

For the design you described, a **Level 1 and Level 2 model with flow-based views and a small library of path checks** is a good fit and is
achievable now. It will replace hand-drawn architecture diagrams, and give you the one thing they cannot: automated proof that the *design* never allows an uninspected path.
