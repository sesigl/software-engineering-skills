#!/usr/bin/env bash
# Self-test for the shipped scripts of company-os-bootstrap: builds a fixture company OS in a temporary
# folder and checks every command, the exit rules and the violation probes. Run: bash scripts/selftest.sh
set -u
export PYTHONDONTWRITEBYTECODE=1
S="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
T="$(mktemp -d)"
BAK="$(mktemp -d)"
cd "$T" || exit 1
git init -q -b main && git config user.email t@example.invalid && git config user.name t
mkdir -p os docs/company docs/decisions docs/knowledge epics/bugs/app epics/inbox/app skills seo/log scripts/os
PASS=0; FAILN=0
expect() { # expect <exit-code> <description> <command...>
  local want=$1 desc=$2; shift 2
  out=$("$@" 2>&1); got=$?
  if [ "$got" = "$want" ]; then PASS=$((PASS+1)); else FAILN=$((FAILN+1)); echo "FAILED: $desc (want $want, got $got)"; echo "$out" | sed 's/^/    /'; fi
}
cat > os/workflow.json <<'EOF'
{"schemaVersion":1,
 "lifecycle":{"start":"intent","steps":{"intent":{"skill":"sdlc-intent","next":"plan"},"plan":{"skill":"sdlc-plan","next":"clarify"},
  "clarify":{"skill":"sdlc-clarify","next":"implement","back":["plan"]},"implement":{"skill":"sdlc-implement","next":"proof","back":["clarify"]},
  "proof":{"skill":"sdlc-proof","next":"retro","back":["implement"]},"retro":{"skill":"sdlc-retro","next":"done","hold":["review"]}},
  "waiting":["backlog","review","done","blocked","dropped"]},
 "intentSections":["Problem","Proposed outcome","Constraints","Open questions"],"workingFiles":["plan.md","spec.md"],
 "types":["feature","polish"],"areas":{"app":"The app.","company-os":"The OS."},
 "roadmap":{"file":"epics/ROADMAP.md","maxOpen":10,"now":1},"notes":{"inbox":"epics/inbox","bugs":"epics/bugs","batchSize":5,"staleAfterDays":30},
 "frozenIds":{"epics":0,"adrs":1},
 "agents":{"seo":{"folder":"seo","prPrefix":"seo(grok):","ext":[".md",".csv"],"allowFiles":[],"maxKb":200,
   "rules":["seo/README.md","seo/config/"],"instructions":"skills/seo-lead/references/agent-instructions.md","maxChars":400,
   "hardRules":["MEMORY = REPOSITORY","You never publish."]}}}
EOF
for s in sdlc-intent sdlc-plan sdlc-clarify sdlc-implement sdlc-proof sdlc-retro; do mkdir -p skills/$s; printf -- "---\nname: $s\ndescription: Works $s. Use when x.\n---\n" > skills/$s/SKILL.md; done
mkdir -p skills/seo-lead/references
printf 'Version 0.1.0\n\n---\nMEMORY = REPOSITORY. Write only under seo/. Title "seo(grok): <what>". You never publish.\n---\n' > skills/seo-lead/references/agent-instructions.md
printf '# SEO memory\nOne pull request per session, titled "seo(grok): <what>", writes only in seo/.\n' > seo/README.md
cat > company-os.json <<'EOF'
{"schemaVersion":1,"state":"scaffolded","placeholderMarker":"[[CUSTOMIZE:","placeholderFiles":["docs/product/*.md"],"answers":{}}
EOF
cat > docs/company/controls.json <<'EOF'
{"schemaVersion":1,"gates":{"operations":"now","pilot":"before the pilot"},
 "controls":[{"id":"cost-cap","title":"Cap","area":"cost","gates":["operations"],"owner":"ceo","requirement":"r","howToSatisfy":"h","basis":"b","status":"open","evidence":null,"decidedOn":null,"epic":null},
             {"id":"privacy","title":"Privacy","area":"data","gates":["pilot"],"owner":"lawyer","requirement":"r","howToSatisfy":"h","basis":"b","status":"open","evidence":null,"decidedOn":null,"epic":null}]}
EOF
cat > docs/company/stages.json <<'EOF'
{"schemaVersion":1,"stages":[{"id":"idea","title":"Idea","entry":"an idea","entryGates":[]},{"id":"pilot","title":"Pilot","entry":"ready","entryGates":["pilot"]}],
 "products":{"app":{"stage":"idea","since":"2026-12-20","evidence":"x"}}}
EOF
printf '# 0001. Old\n\n- Status: accepted\n' > docs/decisions/0001-old.md
printf '# Decisions\n' > docs/decisions/README.md
printf '# Index\n' > docs/knowledge/index.md
mkdir -p docs/product; printf 'Vision: [[CUSTOMIZE: the vision]]\n' > docs/product/vision.md
E1=2026-12-20-0900-first; E2=2026-12-20-0901-second
mkdir -p epics/$E1 epics/$E2
cat > epics/$E1/epic.md <<EOF
---
id: $E1
title: First experience
status: backlog
depends_on: []
type: feature
area: app
created: 2026-12-20
updated: 2026-12-20
---

## Log

- 2026-12-20: created.
EOF
sed -e "s/$E1/$E2/" -e 's/First experience/Second experience/' epics/$E1/epic.md > epics/$E2/epic.md
printf '# Roadmap\n\n## Order\n\n1. %s First experience\n2. %s Second experience\n\n## Later\n' $E1 $E2 > epics/ROADMAP.md
printf '# Calendar empty state\n\n- Seen 2026-12-01, proof: x.\n' > epics/inbox/app/2026-12-01-calendar-empty.md
touch epics/bugs/app/.gitkeep
git add -A && git commit -qm fixture

C="python3 $S/os_checks.py"; ST="python3 $S/epic_status.py"
expect 0 "epics-check on a clean fixture" $C epics-check
expect 0 "board prints" $C epics
expect 0 "controls-check on a clean fixture" $C controls-check
expect 1 "readiness gate with an open control" $C readiness --gate operations
expect 0 "readiness overview" $C readiness
expect 0 "placeholders inside placeholderFiles" $C placeholders
expect 0 "ids-check with a frozen ADR" $C ids-check
expect 0 "docs-check" $C docs-check
expect 0 "skills-check" $C skills-check
expect 0 "agent-instructions" $C agent-instructions
expect 0 "new-id" $C new-id parent-progress
expect 1 "new-id rejects a bad name" $C new-id Bad_Name

# status moves
expect 1 "backlog cannot jump to plan" $ST --epic $E1 --status plan --note x
expect 0 "backlog -> intent" $ST --epic $E1 --status intent --note start
expect 1 "intent -> plan needs the sections" $ST --epic $E1 --status plan --note x
expect 0 "intent -> blocked skips exit rules" $ST --epic $E1 --status blocked --note waits
expect 1 "blocked cannot jump to retro" $ST --epic $E1 --status retro --note x
expect 0 "blocked -> back to intent" $ST --epic $E1 --status intent --note back
python3 - "$T/epics/$E1/epic.md" <<'EOF'
import sys;p=sys.argv[1];s=open(p).read()
s=s.replace("## Log","## Problem\n\nx\n\n## Proposed outcome\n\ny\n\n## Constraints\n\nNone.\n\n## Open questions\n\n1. Should we answer parents in German? Recommended answer: yes.\n\n## Stories\n\n- [ ] one\n\n## Log")
open(p,"w").write(s)
EOF
expect 0 "intent -> plan" $ST --epic $E1 --status plan --note go
expect 0 "plan -> clarify" $ST --epic $E1 --status clarify --note go
expect 1 "open question (with 'Recommended answer:') keeps the epic out of Now" $ST --epic $E1 --status implement --note go
sed -i 's/Recommended answer: yes./Answer: yes (CEO, 2026-12-20)./' epics/$E1/epic.md
expect 0 "answered question; epic is in Now" $ST --epic $E1 --status implement --note go
printf -- '- [ ] **R-001** x\n' > epics/$E1/spec.md
expect 1 "unchecked requirement" $ST --epic $E1 --status proof --note x
printf -- '- [x] **R-001** x\n' > epics/$E1/spec.md
expect 0 "implement -> proof" $ST --epic $E1 --status proof --note x
expect 1 "proof needs Proof of work" $ST --epic $E1 --status retro --note x
python3 - "$T/epics/$E1/epic.md" <<'EOF'
import sys;p=sys.argv[1];s=open(p).read();s=s.replace("## Log","## Proof of work\n\nwalk\n\n## Log");open(p,"w").write(s)
EOF
expect 0 "proof -> retro" $ST --epic $E1 --status retro --note x
expect 1 "retro -> review needs Retro and no working files" $ST --epic $E1 --status review --note x
rm -f -- "epics/$E1/spec.md"
python3 - "$T/epics/$E1/epic.md" <<'EOF'
import sys;p=sys.argv[1];s=open(p).read();s=s.replace("## Log","## Retro\n\nlearned\n\n## Log");open(p,"w").write(s)
EOF
expect 1 "done refused while a story is open" $ST --epic $E1 --status done --note x
expect 0 "retro -> review with an open story" $ST --epic $E1 --status review --note left
expect 0 "review -> implement although the epic left Now" $ST --epic $E1 --status implement --note "finish -> the story."
expect 0 "implement -> proof again" $ST --epic $E1 --status proof --note x
expect 0 "proof -> retro again" $ST --epic $E1 --status retro --note x
expect 0 "retro -> review again" $ST --epic $E1 --status review --note left
expect 0 "a note with an arrow does not count as a move" $C epics-check
sed -i 's/- \[ \] one/- [x] one/' epics/$E1/epic.md
expect 0 "review -> done" $ST --epic $E1 --status done --note merged
expect 0 "epics-check after the moves" $C epics-check

# probes
cp epics/$E2/epic.md "$BAK/e2.bak"
sed -i 's/^status: backlog/status: retro/' epics/$E2/epic.md
expect 1 "hand-edited status is caught" $C epics-check
cp "$BAK/e2.bak" epics/$E2/epic.md
sed -i 's/^## Later/3. 2026-12-20-0999-ghost Ghost\n\n## Later/' epics/ROADMAP.md
expect 1 "unknown roadmap epic" $C epics-check
git checkout -q epics/ROADMAP.md
printf 'x\n' > epics/inbox/app/badname.md
expect 1 "badly named note" $C epics-check
rm -f -- epics/inbox/app/badname.md
python3 -c "import json;p='docs/company/controls.json';d=json.load(open(p));d['controls'][0]['status']='done';json.dump(d,open(p,'w'))"
expect 1 "control done without evidence" $C controls-check
git checkout -q docs/company/controls.json
python3 -c "import json;p='docs/company/stages.json';d=json.load(open(p));d['products']['app']['stage']='pilot';json.dump(d,open(p,'w'))"
expect 1 "stage with open entry controls" $C controls-check
git checkout -q docs/company/stages.json
printf 'x [[CUSTOMIZE: y]]\n' > CLAUDE.md; git add CLAUDE.md
expect 1 "placeholder outside placeholderFiles" $C placeholders
git rm -qf CLAUDE.md
mkdir -p epics/002-numbered; printf -- '---\nid: 002-numbered\n---\n' > epics/002-numbered/epic.md
expect 1 "new numbered epic" $C ids-check
rm -rf -- epics/002-numbered
printf '[x](missing.md)\n' > docs/knowledge/note.md; git add docs/knowledge/note.md
expect 1 "dead link and unindexed knowledge doc" $C docs-check
git rm -qf docs/knowledge/note.md
cp skills/seo-lead/references/agent-instructions.md "$BAK/ai.bak"
sed -i 's/You never publish.//' skills/seo-lead/references/agent-instructions.md
expect 1 "missing hard rule" $C agent-instructions
cp "$BAK/ai.bak" skills/seo-lead/references/agent-instructions.md
touch .env; git add -f .env
expect 1 "tracked secret file" $C skills-check
git rm -qf .env

# memory and verdict
M="python3 $S/memory_check.py"; V="python3 $S/agent_pr_verdict.py"
touch seo/log/.gitkeep; printf 'Seen 2026-12-16, 1,234 of 12 345\n' > seo/log/2026-12-20.md
expect 0 "memory folder with .gitkeep and dates" $M seo
expect 0 "memory command over all agents" $C memory
printf 'x\n' > seo/CLAUDE.md
expect 1 "planted CLAUDE.md" $M seo
expect 1 "memory command catches it" $C memory
rm -f -- seo/CLAUDE.md
printf 'call 0151 23456789\n' > seo/log/bad.md
expect 1 "phone number" $M seo
rm -f -- seo/log/bad.md
expect 0 "memory verdict" sh -c "printf 'A\tseo/log/2026-12-20.md\nM\tseo/register.md\n' | $V --agent seo"
expect 3 "planted rule file gives ceo" sh -c "printf 'A\tseo/CLAUDE.md\n' | $V --agent seo"
expect 3 "hidden path gives ceo" sh -c "printf 'A\tseo/.hidden/x.md\n' | $V --agent seo"
expect 3 "rule path case-insensitive" sh -c "printf 'M\tseo/readme.md\n' | $V --agent seo"
expect 3 "unknown agent gives ceo" sh -c "printf 'A\tseo/x.md\n' | $V --agent nope"
expect 3 "deleted file gives ceo" sh -c "printf 'D\tseo/x.md\n' | $V --agent seo"

# review round 2
cp epics/$E2/epic.md "$BAK/e2.bak"
sed -i 's/^depends_on: \[\]/depends_on:\n  - 2026-12-20-0999-ghost/' epics/$E2/epic.md
expect 1 "a YAML block list in depends_on is read" $C epics-check
cp "$BAK/e2.bak" epics/$E2/epic.md
expect 0 "E2 backlog -> intent" $ST --epic $E2 --status intent --note start
python3 - "$T/epics/$E2/epic.md" <<'EOF'
import sys;p=sys.argv[1];s=open(p).read();s=s.rstrip("\n")+"\n- 2026-12-21: plan -> retro. forged\n";s=s.replace("status: intent","status: retro");open(p,"w").write(s)
EOF
expect 1 "a forged log line that breaks the chain is caught" $C epics-check
cp "$BAK/e2.bak" epics/$E2/epic.md
printf '[x](missing.md)\n' > docs/untracked.md
expect 1 "docs-check reads untracked files" $C docs-check
rm -f -- docs/untracked.md
mkdir -p docs/adr; printf '# 0002. New\n\n- Status: accepted\n' > docs/adr/0002-new.md
cp os/workflow.json "$BAK/wf.bak"
python3 -c "import json;p='os/workflow.json';d=json.load(open(p));d['paths']={'decisions':'docs/adr'};json.dump(d,open(p,'w'))"
expect 1 "os/workflow.json#paths moves the ADR folder" $C ids-check
cp "$BAK/wf.bak" os/workflow.json; rm -rf -- docs/adr
printf 'Version 0.1.0\n\n---\nMEMORY = REPOSITORY. Write only under seo/. Title "seo(grok): <what>".\n---\nYou never publish.\n---\n' > skills/seo-lead/references/agent-instructions.md
expect 0 "a --- line inside the paste-in text" $C agent-instructions
cp "$BAK/ai.bak" skills/seo-lead/references/agent-instructions.md
printf 'x\n' > seo/CLAUDE.local.md
expect 1 "planted CLAUDE.local.md" $M seo
rm -f -- seo/CLAUDE.local.md
expect 3 "CLAUDE.local.md gives ceo" sh -c "printf 'A\tseo/CLAUDE.local.md\n' | $V --agent seo"
printf 'k sk_live_%s\n' abcdefghijklmnopqrstuv > seo/log/key.md
expect 1 "Stripe live key" $M seo
printf 'k xoxb-%s\n' 1234567890-abcdef > seo/log/key.md
expect 1 "Slack bot token" $M seo
printf 'Seen 01/02/2026 10:30 and 2026-12-20T10:30\n' > seo/log/key.md
expect 0 "a date with a time is not a phone number" $M seo
rm -f -- seo/log/key.md
printf 'network_live_%s\n' abcdefghijklmnopqrstuv > seo/log/word.md
expect 0 "a word that ends in _live_ is not a key" $M seo
rm -f -- seo/log/word.md
git rm -q --cached docs/knowledge/index.md >/dev/null; git add docs/knowledge/index.md; rm -f -- docs/knowledge/index.md
expect 0 "docs-check survives a deleted tracked file" $C docs-check
git checkout -q docs/knowledge/index.md
cp epics/$E2/epic.md "$BAK/e2.bak"
python3 - "$T/epics/$E2/epic.md" <<'EOF2'
import sys;p=sys.argv[1];s=open(p).read();s=s.rstrip("\n")+"\n- 2026-12-21: intent -> plan. forged\n";s=s.replace("status: backlog","status: plan");open(p,"w").write(s)
EOF2
expect 1 "a forged first move that does not start at backlog" $C epics-check
cp "$BAK/e2.bak" epics/$E2/epic.md

echo "selftest: $PASS passed, $FAILN failed (fixture in $T)"
[ "$FAILN" = 0 ]
