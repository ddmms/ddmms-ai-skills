# `elephant-goldfish` — AI Skills & Rules Group for Antigravity

This directory contains a self-contained capability group of **AI Skills**, **Execution Rules**, and **Upstream Synchronizers** for the **Elephant/Goldfish** software engineering workflow, grounded in [`ddmms/elephant-goldfish`](https://github.com/ddmms/elephant-goldfish/tree/ddmms) (`ddmms` branch) and [`alinelena/ai-rules`](https://github.com/alinelena/ai-rules), inspired by [Dave Rensin's Elephant/Goldfish pattern](https://drensin.medium.com/elephants-goldfish-and-the-new-golden-age-of-software-engineering-c33641a48874).

- **Elephant**: Your primary Antigravity session carrying full institutional context (`AGENTS.md`, recent turns, architectural history).
- **Goldfish**: A fresh subagent spawned via `invoke_subagent` with **zero prior conversation history**, receiving only the seed, problem doc, design doc, or diff to prevent anchoring.

---

## What Is Included

### 1. Skills Group (`elephant-goldfish/skills/`)

| Skill | Slash Command | Capabilities & Scope |
| :--- | :--- | :--- |
| **`eg-brainstorm`** | `/eg-brainstorm` | Spawns parallel divergent goldfish across distinct lenses (technical, business, UX, contrarian, prior art), runs optional contrarian sweep, and synthesizes a ranked concepts brief. |
| **`eg-prd`** | `/eg-prd` | Grounds in the codebase (Wave 1 goldfish), surfaces and fills requirement gaps via `ask_question`, runs parallel research goldfish (Wave 2), and synthesizes a structured PRD. |
| **`eg-fix-bug`** | `/eg-fix-bug` | Produces a Problem Doc, runs an independent goldfish diagnosis check (without leaking the elephant's hypothesis), captures the bug as a failing test first, fixes it, and runs the test gate. |
| **`eg-new-feature`** | `/eg-new-feature` | Enforces a strict **no-code gate** until a Design Doc passes a three-goldfish check (Comprehension + Critic + Readiness), then implements layer by layer, reviews, and runs the test gate. |
| **`eg-precommit-review`** | `/eg-precommit-review` | Runs sequential pre-flight checks (lint, typecheck, tests) and spawns an unanchored independent reviewer goldfish loop (hard cap: 5 rounds) on the pending diff. |

### 2. Multi-Agent Execution Rules (`elephant-goldfish/rules/`)

- `elephant-goldfish-rules.md` / `AGENTS.md`: Enforces Antigravity tool mapping (`invoke_subagent`, `ask_question`, `run_command`, `write_file`/`edit_file`, `search_web`), strict Elephant/Goldfish context asymmetry, the no-code gate, runtime stack resolution for `[BOOTSTRAP: ...]` placeholders, and the no-auto-commit policy.

### 3. Update Mechanism (`elephant-goldfish/update.sh` and `elephant-goldfish/scripts/update_skills.py`)

Synchronizes `VERSION` and the 5 `skills/eg-*/SKILL.md` files from:
- **Upstream GitHub Repository**: [`https://github.com/ddmms/elephant-goldfish`](https://github.com/ddmms/elephant-goldfish) (branch `ddmms`)

---

## How to Install into a Target Project

```bash
# Copy skills into .agents/skills/
cp -r ddmms-ai-skills/elephant-goldfish/skills/* <project>/.agents/skills/

# Copy execution rules into .agents/rules/
cp ddmms-ai-skills/elephant-goldfish/rules/elephant-goldfish-rules.md <project>/.agents/rules/
```

When used directly without running a stack-adaptation bootstrap, any `[BOOTSTRAP: ...]` placeholders in the skills are resolved automatically at runtime from the target project's `AGENTS.md`, `pyproject.toml`, `package.json`, or CI configs.

---

## How to Update Skills

```bash
# Check upstream for updates without modifying files:
./elephant-goldfish/update.sh --check

# Apply updates from GitHub (branch ddmms):
./elephant-goldfish/update.sh

# Update from a local checkout:
./elephant-goldfish/update.sh --repo /path/to/local/elephant-goldfish
```
