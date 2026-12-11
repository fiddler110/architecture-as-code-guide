# Glossary

Plain-language definitions. "Page" refers to this documentation set.

| Term | Plain meaning | Page |
|---|---|---|
| **Architecture** (in CALM) | One JSON file describing one system: nodes, relationships, flows, controls | 3 |
| **Architecture as Code (AasC)** | Keeping architecture in version-controlled, machine-readable files | 1 |
| **CALM** | Common Architecture Language Model: the FINOS standard for those files | 1 |
| **CALM Hub** | A registry server for architectures, patterns, controls and more, with versions and access control | 7 |
| **Boundary** | A dashed box in a diagram, drawn from a `composed-of` or `deployed-in` relationship | 3 |
| **Control** | One requirement attached to a node, relationship or flow, with a config showing how it is met | 4 |
| **Control domain** | The label a control sits under (for example `security`) | 4 |
| **Config** | The part of a control that states how the requirement is met | 4 |
| **Decorator** | Extra data attached to elements from outside the architecture file | 4 |
| **Docify** | The CLI command that generates a documentation site or Markdown from a model | 5 |
| **Drift** | Deployed reality moving away from the documented architecture | 8 |
| **Enforcement binding** | A check inside a control's config that runs against the repository (our extension) | 8 |
| **Flow** | An ordered list of steps, each using an existing relationship, describing a business process | 3 |
| **Focus view** | A diagram cut down to some nodes, flows or controls | 5 |
| **Highlight** | A node drawn in a different colour to draw attention | 5 |
| **Interface** | An endpoint on a node: host, port, URL or image | 3 |
| **Metadata** | Free-form facts on any element | 3 |
| **Moment** | One named version of an architecture within a timeline | 6 |
| **Node** | A thing in the architecture: service, database, person, network, device | 3 |
| **Node type** | The kind of node. A free text field; use a prefix convention for your own, such as `net:firewall` | 3 |
| **Pattern** | A JSON Schema describing the required shape of a whole architecture | 4 |
| **Relationship** | A link between nodes: `connects`, `interacts`, `composed-of`, `deployed-in` | 3 |
| **Requirement schema** | A JSON Schema stating what a control's config must contain. Owned centrally | 4 |
| **Runtime link** | Our metadata convention naming the real resource behind a node | 8 |
| **Standard** | A JSON Schema adding house properties (owner, cost centre) to core elements | 4 |
| **Timeline** | An ordered list of moments with a current one | 6 |
| **Unique ID** | A stable name for an element; everything else refers to it | 3 |
| **Validate** | Check a document against the CALM schema and, optionally, a pattern | 7 |
| **Widget** | A template call (`{{block-architecture ...}}`) that docify expands into a diagram or table | 5 |
| **FINOS** | The Fintech Open Source Foundation, a Linux Foundation project that hosts CALM | 1 |
| **C4** | A popular model of software architecture views: context, container, component, code | 5 |
| **ADR** | Architecture Decision Record: a short document recording a decision and why | 6 |
| **WAF** | Web application firewall | 12 |
| **JSON Schema** | A standard way of describing what a JSON document must look like. The basis of CALM validation | 4 |
