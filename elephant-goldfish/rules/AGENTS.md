# Working with Antigravity (Elephant/Goldfish Skills)

This project integrates the five **Elephant/Goldfish** workflow skills from [`ddmms/elephant-goldfish`](https://github.com/ddmms/elephant-goldfish/tree/ddmms), inspired by [Dave Rensin's Elephant/Goldfish pattern](https://drensin.medium.com/elephants-goldfish-and-the-new-golden-age-of-software-engineering-c33641a48874):

- **Elephant**: The working session with full context (`AGENTS.md`, recent turns, architectural history).
- **Goldfish**: A fresh subagent spawned via `invoke_subagent` (`TypeName: "self"` or `"research"`, `Model: "inherit"`) with **no prior context**, receiving only the seed, problem doc, design doc, or diff.

## Available Elephant/Goldfish Skills

| Intent | Slash Command / Trigger | Description |
| :--- | :--- | :--- |
| Early-stage concept design | `/eg-brainstorm` | Multiple goldfish in parallel generate divergent ideas across distinct lenses; all framing questions via `ask_question`. Hands off to `eg-prd` or `eg-new-feature`. |
| Product Requirements Doc | `/eg-prd` | Codebase grounding → structured gap-filling → parallel research goldfish → synthesized PRD. |
| Bug fix flow | `/eg-fix-bug` | Problem doc → goldfish diagnosis check → failing test → fix → `eg-precommit-review` → test gate. |
| Feature flow | `/eg-new-feature` | Scope confirm → design doc → three-goldfish design check (comprehension + critic + readiness) → implement → `eg-precommit-review` → test gate. |
| Independent diff review | `/eg-precommit-review` | Pre-flight checks + unanchored independent-reviewer loop (up to 5 rounds) on the pending diff. |

Each skill workflow stops short of committing. Authorize the commit explicitly when ready.
To sync skills with upstream `ddmms/elephant-goldfish` (`ddmms` branch): `./elephant-goldfish/update.sh`
