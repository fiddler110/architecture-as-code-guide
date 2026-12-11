# 5. Views and diagrams

*Audience: solution architects, and anyone who produces or consumes diagrams. Reading time: 20 minutes.*
*Everything here was run* **(tested)** *unless marked.*

**The principle:** the model is the source of truth, and diagrams are *views* of it. One model can produce many views for different audiences. You never edit a diagram.

## The pipeline from model to picture

```mermaid
flowchart LR
    m["architecture.json"] --> d["calm docify"]
    t["Template<br/>(Markdown with widgets)"] --> d
    d --> md["Markdown with<br/>Mermaid diagrams"]
    d -->|"--export-diagrams svg"| svg["SVG files<br/>(needs Chromium)"]
    svg -->|"headless browser screenshot"| png["PNG for slides"]
```

| Command | Output |
|---|---|
| `calm docify -a model.json -o out/site` | A Docusaurus site: index diagram, one page per node and per relationship, one page per flow |
| `calm docify -a model.json -t templates/views.md -o out/views` | One Markdown file produced from your own template |
| `... --export-diagrams svg --browser-path "$B"` | Adds rendered SVG files next to the Markdown (22 to 30 per project in our runs, about 2 seconds) |

`$B` is any Chromium-based browser. Playwright's copy works: `~/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome`.
Without `--export-diagrams`, you get Mermaid text that GitHub and many wikis render natively.

SVG to PNG: `"$B" --headless --no-sandbox --screenshot=out.png --window-size=1300,1000 file://$PWD/diagram.svg`.

## Widgets: the building blocks of a template

A template is a Markdown file with `{{widget ...}}` calls. `docify` replaces each with generated content.

| Widget | Produces | Tested |
|---|---|---|
| `block-architecture` | A Mermaid flowchart of nodes, relationships and boundaries | yes |
| `flow-sequence` | A sequence diagram for one flow | yes |
| `c4-diagram` | C4 context, container, component or deployment view | yes |
| `table` | Markdown tables of nodes, controls, metadata | read only |
| `list`, `related-nodes`, `json-viewer` | Lists, neighbours of a node, formatted JSON | read only |

### Block architecture: the main diagram

```
{{block-architecture this}}                                          whole architecture
{{block-architecture this focus-nodes="dashboard,worker,guard"}}     only these nodes
{{block-architecture this focus-flows="emergency-update"}}           only what one flow touches
{{block-architecture this focus-controls="SEC-DOCKER-01"}}           only elements carrying a control
{{block-architecture this highlight-nodes="guard,egress"}}           emphasise some nodes
{{block-architecture this render-interfaces=true}}                   show interfaces as small boxes
```

**Different audiences, different views:** an executive sees the whole thing once. A security review gets `focus-controls`. A runbook gets `focus-flows`. All from the same file.

### Colours

Colour comes through four roles only: **boundary, node, iface (interface), highlight**.

```
{{block-architecture this highlight-nodes="guard,egress" theme-colors='{
  "boundary":  {"fill":"#e3f2fd","stroke":"#1976d2"},
  "node":      {"fill":"#fff3e0","stroke":"#f57c00"},
  "iface":     {"fill":"#f3e5f5","stroke":"#7b1fa2"},
  "highlight": {"fill":"#ffcdd2","stroke":"#c62828","strokeWidth":"3px"}}'}}
```

![custom colours with the trust-boundary nodes highlighted](img/themed1.png)

| Setting | Values |
|---|---|
| `theme` | `light`, `dark`, `high-contrast-light`, `high-contrast-dark` |
| `theme-colors` | JSON with `boundary`, `node`, `iface`, `highlight`. Each needs `fill` and `stroke`. Optional `strokeDasharray`, `strokeWidth`, `fontSize`. With a `theme`, your values override it. Without, you must give all four. |

**Not available:** colouring by `node-type` (databases blue, people green) or by control status. For that, highlight different
sets in different views, or write a template that emits Mermaid `classDef` lines yourself. **(the template route is not tested)**

A practical convention: **highlight = "look here for the security argument"** (trust boundaries, the nodes carrying critical controls). Use it consistently across projects so reviewers learn to read it.

### Flow sequence diagrams

```
{{flow-sequence this flow-id="emergency-update"}}
```

Produces a sequence diagram with participants and numbered messages taken from the flow's transitions. The label is each transition's `description`, so write them as sentences a business reader can follow.

### C4 views

[C4](https://c4model.com) is a popular way to draw system context, containers and components. CALM maps node types to C4 kinds by default:

| CALM `node-type` | C4 kind |
|---|---|
| `actor` | person |
| `system` | software system |
| `service`, `database`, `webclient`, `data-asset`, `ldap` | container |
| `ecosystem` | enterprise boundary |
| `network` | deployment node |

```
{{c4-diagram this level="container" scope="labctl-system"}}
```

![C4 container view](img/c4.png)

**Gotcha, and it matters:** C4 comes from `composed-of` nesting. In our first flat labctl model the C4 view was a single box called
"Implicit software system". After adding a `labctl-system` node that is `composed-of` the six services, the container view was correct. Model the nesting if you want C4. **(tested)**
In the second image, nodes outside the system (the proxy, internet) still land in an "Implicit software system" box. Compose those too if you need a clean picture.
You can supply your own mapping for your own node types with `--c4-mapping` **(not tested)**.

## Writing a template

```
# Security review: {{title}}

## Trust boundaries
{{block-architecture this highlight-nodes="guard,egress"}}

## The emergency update flow
{{flow-sequence this flow-id="emergency-update"}}
```

Save as `templates/review.md` and run `calm docify -a model.json -t templates/review.md -o out/review --export-diagrams svg --browser-path "$B"`.
Prose is plain Markdown, so a template doubles as a document skeleton (a "solution architecture document").
`calm docify --scaffold` copies the default site templates for you to edit. **(not tested)**

## Other ways to see a model

| Tool | What you get | Tested |
|---|---|---|
| VS Code extension "CALM Tools" | Live preview as you type, element tree, validation squiggles | no |
| CALM Hub visualiser | Browser view with a CALM lens, a C4 lens, timeline and version compare | no |
| Mermaid in GitHub | Generated Markdown renders directly in a repository | yes |

## Tips for readable diagrams

- Keep a diagram to about 10 to 15 nodes. Use `focus-*` to cut down large models.
- Use `composed-of` boundaries for trust zones. They draw as dashed groups.
- Name nodes for their role, not their hostname.
- Long edge labels overlap in the default layout. Shorten the `description` on the relationship.
- Our Topiary model showed long edges across a wide diagram, because the default layout is automatic. You cannot position nodes by hand.
