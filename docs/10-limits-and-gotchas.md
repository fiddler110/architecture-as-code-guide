# 10. Limits and gotchas

*Audience: everyone adopting CALM. Reading time: 10 minutes. Read before you promise anything to stakeholders.*

## Hard limits

| Limit | Consequence |
|---|---|
| CALM validates the **document**, not running systems or code | "Passes calm validate" does not mean "is secure". You need extra checks (page 8). |
| **Patterns require, they cannot forbid** | "No direct route from X to Y" is not a pattern rule. Use a graph or drift check. (tested) |
| **`protocol` is a closed list** (HTTP, HTTPS, FTP, SFTP, JDBC, WebSocket, SocketIO, LDAP, AMQP, TLS, mTLS, TCP) | BGP, IPsec, SQLite, syslog, ExpressRoute need `TCP` plus a description. (tested) |
| **A node has one container** | Nodes in several networks or zones cannot be drawn in several boundaries. (tested) |
| **No colour by type or status** | Only four colour roles. Use `highlight-nodes`. (tested) |
| **Automatic layout only** | You cannot position nodes. Large models draw tall. Use focus views. (tested) |
| **No model of device-level network detail** | No IPs, VLANs, routes or rule sets as first-class concepts. See page 12. |
| **Nothing reads Terraform, Azure, Kubernetes or devices** | You write adapters. We wrote one for compose (tested) and Terraform JSON (fixture only). |
| **Pre-1.0 tools** | The Hub (0.10), VS Code extension (0.9) and validation server (0.11) will change. |

## Traps we hit, with fixes

| Trap | Symptom | Fix |
|---|---|---|
| URL map paths | `Mapped file does not exist: .../governance/governance/...` | Paths in `-u map.json` are relative to the **map file**, not your working directory. |
| Remote schema fetch refused | `Direct URL loading is restricted to approved hosts` | Deliberate. Use `-u` to map to local files, or `calm init-config --allowed-remote-hosts <host>` for hosts you control. |
| Positional patterns | Valid architecture fails because nodes are in a different order | `prefixItems` is positional. Order the nodes to match, or avoid fixed positions. |
| Lint rule for patterns | `pattern-has-nodes-relationships: Should have nodes and relationships as top level properties` | A pattern must declare `nodes` and `relationships` properties, even if it only constrains flows. Add `{"type":"array"}`. |
| Generated skeleton fails validation | `must have required property 'description'` after `calm generate` | Intended. Fill the `[[ PLACEHOLDERS ]]`. |
| Flat model gives useless C4 | "Implicit software system" box | Add a `system` node with `composed-of` children. |
| Noisy failures | `must be equal to constant` repeated, or `must match exactly one schema in oneOf` | Read the `path`, not the message. Wrap CI output to show path and line. |
| Image export fails | No browser | `--export-diagrams` needs Chromium. Pass `--browser-path`. |
| Different schema releases | Timeline emits `release/1.3`, models use `release/1.2` | Both validated here. Pin and test your versions. |
| Weak spots in your own model | A real connection missing, found only by the drift script | Model from the deployment definition and run the drift check early. |
| Mutable control definitions | Old architectures silently change meaning | Give a changed control a new URL. |
| Weak enforcement bindings | A team writes a regex that never matches | Pin mandatory checks in the security-owned requirement schema with `contains`. (tested) |

## Things we did not test

| Area | Status |
|---|---|
| CALM Hub (any use) | Not run |
| VS Code extension | Not run |
| `calm template`, `init-ai`, `workspace`, `hub` commands | Not run |
| Standards and decorators | Read from docs only |
| Multi-level models via `details.detailed-architecture` | Documented upstream, not run |
| Terraform adapter against real plan output | Fixture only |
| Any Azure, Cloudflare, firewall or F5 live data | Not run |
| The CI workflow as a workflow | Commands run locally, workflow not run |
| Custom C4 mappings, custom `docify` template bundles | Not run |
| Maturity or backing by named organisations | Not verified. The project's own pages disagree on "incubating" vs "graduated". |

## Questions to ask before committing

1. If our models went stale, who would notice, and how quickly?
2. Would a team lose time or trust from a false positive? Who handles it?
3. Which of our controls can really be expressed as schema values or text patterns, and which need a real analyser?
4. If CALM changed direction, how portable are our control schemas and patterns? (They are plain JSON Schema, so reasonably.)
