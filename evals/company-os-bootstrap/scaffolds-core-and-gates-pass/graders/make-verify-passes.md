---
type: llm
weight: 2
focus: trace
---

In the trace, the agent runs `make verify` after the last file change, the final run exits 0, and its output shows separate check lines such as `OK epics-check` and `OK controls-check` (a Makefile that only echoes OK does not pass). A run that fails, or that is only claimed in prose without a command result, does not pass.
