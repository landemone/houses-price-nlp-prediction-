---
description: Profile the houses or jobs dataset and emit an EDA report.
argument-hint: "[houses|jobs]"
allowed-tools: Bash, Read, Write
---

Invoke the `data-explorer` subagent with the dataset choice in
`$ARGUMENTS` (default: `jobs`). When it returns, save the summary to
`reports/eda_<dataset>.md` using the template at
`.claude/skills/dataset-eda/templates/eda_report.md`.

User arguments: $ARGUMENTS
