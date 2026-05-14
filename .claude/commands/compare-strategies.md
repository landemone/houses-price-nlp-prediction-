---
description: Regenerate the Hybrid vs Unified comparison table and confusion matrices for the README.
allowed-tools: Bash, Read, Write, Edit
---

Delegate to the `ml-evaluator` subagent to run the full comparison, then
update the `## Resultados` section in `README.md` using
`.claude/skills/strategy-compare/templates/comparison_section.md`.

Do not commit. Print a diff of the README section that would change so the
user can approve.

User arguments: $ARGUMENTS
