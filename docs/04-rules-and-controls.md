# 4. Rules and controls

*Audience: security architects, enterprise architects, and anyone who sets standards. Reading time: 25 minutes.*
*Controls and patterns below were run end to end* **(tested)**. *Standards and decorators come from the upstream docs* **(not tested)**.

This is the part of CALM that most people find confusing. There are four different ways to express "a rule", and they
do different jobs. Choose with this table.

## Which one do I use?

| You want to say... | Use a | It checks | Example |
|---|---|---|---|
| "This connection must use an approved protocol, with these parameters." | **Control** | The parameters one element declares | `SEC-DOCKER-01`: the guard inspects request bodies, with a cap of 1 MiB |
| "Any system of this kind must contain these components wired this way." | **Pattern** | The overall shape of a whole architecture | Worker to guard to engine, with the guard citing SEC-DOCKER-01 |
| "Every node must say who owns it and its cost centre." | **Standard** | That elements have certain properties in the right format | `costCenter` matches `^CC-[0-9]{4}$` |
| "Record deployment status or a threat model against elements, outside the architecture file." | **Decorator** | Extra data about elements, kept separately | A deployment record: status, start time, link to logs |

Rule of thumb: **control = one requirement on one element. Pattern = the shape of the whole thing. Standard = house style for fields. Decorator = notes in the margin.**

## How controls work

A control has two halves, kept in separate files so that central teams and project teams each own their part.

```mermaid
flowchart LR
    req["Requirement schema<br/>(security architects)<br/>says WHAT must be stated"] -->|"requirement-url"| ctrl
    cfg["Config<br/>(project team)<br/>says HOW it is met"] -->|"config (inline) or config-url"| ctrl
    ctrl["Control on a node,<br/>relationship or flow"] --> v{"calm validate"}
    v -->|"config satisfies schema"| ok["pass"]
    v -->|"does not"| fail["fail with the exact path"]
```

### The requirement (owned by the security architect)
A JSON Schema. `const` pins a value, `enum` lists allowed values, `maximum` and `minimum` bound numbers, `required` lists what must be stated.

```json
{
  "$id": "https://controls.example.invalid/security/docker-guard.requirement.json",
  "allOf": [ { "$ref": "https://calm.finos.org/release/1.2/meta/control-requirement.json" } ],
  "properties": {
    "control-id": { "const": "SEC-DOCKER-01" },
    "name": { "const": "Mediated container-engine access" },
    "inspects-request-body": { "const": true },
    "max-request-body-bytes": { "type": "integer", "maximum": 1048576 }
  },
  "required": ["control-id", "name", "description", "inspects-request-body", "max-request-body-bytes"]
}
```

### The config (owned by the project team)
Placed on the node. It can be written inline (`config`) or in a separate file (`config-url`). Both forms are valid upstream; we used inline. **(tested)**

```json
"controls": { "body-inspection": { "description": "Guard checks every request body",
  "requirements": [ { "requirement-url": "https://controls.example.invalid/security/docker-guard.requirement.json",
    "config": { "control-id": "SEC-DOCKER-01", "name": "Mediated container-engine access", "description": "...",
                "inspects-request-body": true, "max-request-body-bytes": 1048576 } } ] } }
```

`body-inspection` is the **control domain key** (a label such as `security`). Use letters, digits and hyphens.

### What failure looks like **(tested)**

Set `inspects-request-body` to `false` and run `calm validate -p governance/secure.pattern.json -a labctl.bad-control.json -u governance/url-map.json`:

```
ERROR control-requirement-validation: must be equal to constant
  path: /nodes/guard/controls/body-inspection/requirements/0/config/inspects-request-body
```

Exit code 1. That path is what a pipeline shows to the developer.

### Design advice for requirement schemas

- **One file per control, with a stable URL.** Changing a control later? Publish a new URL (`.../enc-01.v2.requirement.json`) so old architectures keep their meaning.
- **Make the control ID and name `const`.** A typo in the ID then fails validation instead of silently citing nothing.
- **Put parameters in the schema, not in prose.** "TLS 1.2 or higher" becomes `"minimum-tls-version": { "enum": ["1.2", "1.3"] }`.
- **Start with 3 to 5 controls**, ones reviewers check by hand today. Upstream's "Converting Your Controls to CALM" tutorial maps a catalogue (NIST SP 800-53 and similar) to this format.
- **Controls that are not about architecture** (staff training, HR processes) do not belong here.

## How patterns work

A pattern is a JSON Schema for a whole architecture. It can require nodes, relationships and controls.

```mermaid
flowchart LR
    p["Pattern<br/>(shape + required controls)"] -->|"calm generate"| skel["Skeleton architecture<br/>with [[ PLACEHOLDERS ]]"]
    skel -->|"team fills in"| arch["Architecture"]
    arch -->|"calm validate -p pattern -a arch"| result{"conforms?"}
```

**Generate** gives a team a compliant starting point **(tested)**: running `calm generate` on our pattern produced the three required
nodes with `[[ NAME ]]`, `[[ DESCRIPTION ]]` and `[[ REQUIREMENTS ]]` placeholders, and validation failed on it until they were filled. That is intended.

**Validate** checks an architecture against it **(tested)**:

| Architecture | Result |
|---|---|
| Complete, control config correct | exit 0 |
| Control config wrong | exit 1, path to the offending value |
| Guard node removed | exit 1, 9 errors, including `must be equal to constant (expected "guard")` |

### What patterns cannot do

- **They require things; they cannot forbid them.** "The worker must have no direct route to the engine" is not expressible. Use the drift check or a custom rule for those. **(tested: we could not write it)**
- **`prefixItems` is positional.** A pattern that lists node 0, node 1, node 2 expects them in that order. Keep fixed positions few and use `unique-id` constants; put optional extras in `items`.
- **Patterns that require many fixed ids are brittle.** If every team must name its node exactly `guard`, you have a naming standard, not a pattern. Decide whether you mean that.

## Standards **(not tested; from upstream docs)**

A standard is a JSON Schema that extends a core CALM element with house properties:

```json
{ "title": "Company Node Standard", "type": "object",
  "properties": { "costCenter": { "type": "string", "pattern": "^CC-[0-9]{4}$" },
                  "owner": { "type": "string" },
                  "environment": { "enum": ["development", "staging", "production"] } },
  "required": ["costCenter", "owner"] }
```

Use for ownership, classification and cost fields that every team must supply. Standards can also supply the schema for your control requirements, as the seeded FINOS SDLC controls do.

## Decorators **(not tested; from upstream docs)**

A decorator is a separate document that points at elements by `unique-id` and attaches typed data. The architecture file stays unchanged.

```json
{ "unique-id": "api-deploy-001", "type": "deployment", "target": ["my-architecture.json"],
  "target-type": ["architecture"], "applies-to": ["api-service"],
  "data": { "start-time": "2026-02-23T10:00:00Z", "status": "completed" } }
```

Good for facts that change often or come from other systems: deployment records, threat-model findings, business ownership.
Upstream publishes a deployment standard with Kubernetes, AWS, Azure and Google Cloud variants (draft). Decorators were introduced in schema 1.2; `$schema` and `target-type` in them arrive in 1.3, so pin your versions.

## An operating rhythm for security architects

1. **Choose the control** from your catalogue. Write its requirement schema. Review it like code.
2. **Publish** it at a stable URL (a repo, or CALM Hub).
3. **Write or update a pattern** that makes the control mandatory for systems of that type.
4. **Announce** the pattern version. Teams validate in CI (page 8).
5. **Review exceptions** from `metadata`, not from edited schemas. An exception is a node-level record with an owner and an expiry date. **(design suggestion, not tested)**

## Common questions

**Can a project weaken a control?** Not by editing the config, because it is validated against *your* schema. It can edit its own copy of the pattern, so keep patterns in a repository the project cannot change, and make CI fetch from there.

**Does this prove the system is secure?** No. It proves the *documentation* states a compliant design. Page 8 covers closing the gap to the real system.

**Do controls replace our GRC tool?** No. Put the GRC control ID in `control-id`, and let CALM answer "which components carry this control, and are they configured as required?".
