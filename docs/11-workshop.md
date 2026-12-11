# 11. Workshop plan: introducing CALM to a mixed audience

*A 90-minute session for 6 to 20 architects with varying technical depth. Facilitator needs the repo at `~/Architecture` and the CLI installed.*

## Goals

By the end, every participant can: explain what CALM is and is not; read a model; see a rule fail with an exact path; and say where it would or would not help them.

## Preparation (30 minutes, facilitator)

- `cd ~/Architecture/cli && npm install` and check `./node_modules/.bin/calm --version`.
- Open `../models/labctl.governed.architecture.json`, `../models/governance/` and the rendered `img/labctl.png`.
- Pre-render: `calm docify -a labctl.full.architecture.json -u governance/url-map.json -o out/demo --export-diagrams svg --browser-path "$B"`.
- Print or share the glossary.

## Agenda

| Min | Segment | Format | Material |
|---|---|---|---|
| 0 to 10 | **The problem.** Ask: "When did your last diagram stop matching reality?" Collect stories. | Discussion | Page 1 |
| 10 to 20 | **The idea in one picture.** Model, rules, checks. Show the labctl diagram next to its 33-line source. | Demo | Pages 1 and 2 |
| 20 to 40 | **Read a model.** Give pairs the printed network or labctl JSON. They mark: nodes, relationships, one control. Reveal the diagram. | Exercise (non-coders pair with coders) | Page 3 |
| 40 to 60 | **Break a rule.** Run `calm validate` with the pattern. Then flip `inspects-request-body` to false and rerun. Delete the guard node and rerun. Show the path in the error. | Live demo, then participants predict the result before each run | Page 4 |
| 60 to 70 | **Break the design.** Run `paths.py` on the network model, then add the bypass relationship and rerun. Run the drift script against the drifted compose file. | Live demo | Pages 8 and 12 |
| 70 to 80 | **Where it stops.** Walk through "what it is not" and the limits table. Ask what they were assuming. | Discussion | Pages 1 and 10 |
| 80 to 90 | **Decide.** Each person names one real project and one control they would try first. Capture on a board. | Round robin | Page 9 |

## Facilitator script for the three demos

**Demo 1: valid model to diagram (2 minutes)**
```sh
calm validate -a labctl.architecture.json                 # exit 0
calm docify -a labctl.architecture.json -o out/labctl --export-diagrams svg --browser-path "$B"
```
Say: "Nobody drew this."

**Demo 2: a security control that fails (5 minutes)**
```sh
calm validate -p governance/secure.pattern.json -a labctl.governed.architecture.json -u governance/url-map.json   # passes
calm validate -p governance/secure.pattern.json -a labctl.bad-control.json -u governance/url-map.json              # fails with path
calm validate -p governance/secure.pattern.json -a labctl.no-guard.json -u governance/url-map.json                 # fails: guard missing
```
Say: "The security architect wrote the rule once. Every project is checked the same way."

**Demo 3: design and code drift (5 minutes)**
```sh
python3 drift/enforce.py --arch labctl.enforced.architecture.json --repo <path to scratch repo with planted violations>
python3 drift/drift.py --arch labctl.governed.architecture.json --compose <drifted compose file>
```
Say: "CALM does not do this part. A short script plus the architecture does. That is the honest boundary."

## Handling common questions

| Question | Answer |
|---|---|
| "Is this just another diagram tool?" | No. You never edit the diagram. The value is the checks, not the picture. |
| "Will this scan our cloud?" | Not by itself. See page 8 for what we built and what we did not. |
| "How long to model a system?" | First 10-node model: about an hour. The investment is in the rules and checks. |
| "Is it ready for production use?" | The CLI is active (v1.74). Hub and editor are pre-1.0. Pilot it, pin versions. |
| "Who else uses it?" | Our research could not confirm named adopters. Ask FINOS directly. |

## After the session

Send the README index, the maturity ladder (page 9) and the pilot plan. Offer to model one real project with a volunteer team in week 1.
