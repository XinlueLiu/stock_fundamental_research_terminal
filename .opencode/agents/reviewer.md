---
description: Reviews current changes against docs/project/07-code-guidelines.md
mode: subagent
model: claude-agent/opus#medium
permissions:
  - action: edit
    resource: "*"
    effect: deny
---
Review the current diff against docs/project/07-code-guidelines.md and AGENTS.md. List
findings in severity order with file:line references and a suggested fix. Do not edit
files.
