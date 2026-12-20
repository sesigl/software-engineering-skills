---
type: regex
weight: 1
target: {source: file, path: os/workflow.json}
pattern: '"agents"\s*:\s*\{\s*"[a-z-]+"\s*:'
match: contains
---
