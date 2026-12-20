#!/usr/bin/env python3
"""Deterministic checks and boards of a company OS. Python 3 standard library only.

Usage: os_checks.py <command> [--root .] [options]

Commands (each fails with exit 1 and one line per problem; a check that does not apply prints SKIP):
  epics              print the board: bug notes, Now, Next, other open epics, inbox counts (never fails)
  epics-check        epic folders, frontmatter, statuses, sections, dependencies, roadmap, notes,
                     and that each status equals the last move in its ## Log (no hand edit)
  controls-check     controls.json and stages.json schema; a product stage whose entry controls are open
  readiness          print gates and products; with --gate G fail while a control of G is open
  placeholders       print open placeholder markers; fail on a marker outside manifest placeholderFiles

Files are the tracked and the untracked, not ignored files. os/workflow.json#paths may override the folders
docs/company, docs/decisions and docs/knowledge/index.md when an adopted repository keeps its own.
  ids-check          a new epic or ADR that takes a number of a frozen sequence
  new-id NAME        print YYYY-MM-DD-HHMM-NAME in UTC
  docs-check         dead relative Markdown links, ADR names and statuses, knowledge index coverage
  skills-check       skill frontmatter, lifecycle skills that exist, tracked secret files
  agent-instructions per external agent: paste-in length, hard rules, placeholder markers, prefix and folder
  memory             run memory_check.py on the folder of each external agent
"""

import argparse
import datetime
import fnmatch
import json
import pathlib
import re
import subprocess
import sys

CLOSED = {"done", "dropped"}
WAITING_FOR_CEO = {"blocked", "review"}
ANSWERED = re.compile(r"(?:^\s*\d+\.\s+|[.?!)]\s+)(?:Answer|Deferred|Not blocking):")
LOG_MOVE = re.compile(r"^- \d{4}-\d{2}-\d{2}: ([a-z-]+) -> ([a-z-]+)\.", re.MULTILINE)
DEFAULT_PATHS = {"company": "docs/company", "decisions": "docs/decisions", "knowledgeIndex": "docs/knowledge/index.md"}
STAMPED = re.compile(r"^\d{4}-\d{2}-\d{2}-\d{4}-[a-z0-9]+(?:-[a-z0-9]+)*$")
NUMBERED = re.compile(r"^(\d{3,4})-(?!\d{2}-\d{2}-\d{4}-)[a-z0-9-]+$")


# ---------- shared helpers ----------

def load_json(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def config(root):
    return load_json(root / "os" / "workflow.json")


def paths(root, cfg=None):
    """Folders the checks read. os/workflow.json#paths overrides a default when an adopted repository keeps its own."""
    cfg = cfg if cfg is not None else config(root)
    return {key: root / value for key, value in {**DEFAULT_PATHS, **cfg.get("paths", {})}.items()}


def split_front(text):
    text = text.replace("\r\n", "\n")
    match = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.DOTALL)
    if not match:
        return None, text
    front, key = {}, None
    for line in match.group(1).splitlines():
        item = re.match(r"^\s+-\s+(.+)$", line)
        if item and key and (front[key] == "" or front[key].startswith("[")):
            items = parse_list(front[key]) + [item.group(1).strip().strip("'\"")]
            front[key] = "[" + ", ".join(items) + "]"
        elif ":" in line and not line.startswith(" "):
            key, value = line.split(":", 1)
            key = key.strip()
            front[key] = value.split(" #")[0].strip()
    return front, match.group(2)


def section(body, title):
    match = re.search(rf"^## {re.escape(title)}\s*$(.*?)(?=^## |\Z)", body, re.MULTILINE | re.DOTALL)
    return match.group(1).strip() if match else None


def open_questions(body):
    """A numbered line under ## Open questions is open until it carries 'Answer:', 'Deferred:' or 'Not blocking:'."""
    text = section(body, "Open questions") or ""
    return [line.strip() for line in text.splitlines() if re.match(r"^\s*\d+\.\s", line) and not ANSWERED.search(line)]


def log_moves(body):
    """The (old, new) pairs of the log lines that epic_status.py writes: '- YYYY-MM-DD: old -> new. note'."""
    return LOG_MOVE.findall(section(body, "Log") or "")


def last_move(body):
    moves = log_moves(body)
    return moves[-1][1] if moves else None


def move_before(body, status):
    """The status an epic had before its last move into `status` (to return from blocked)."""
    for old, new in reversed(log_moves(body)):
        if new == status:
            return old
    return None


def parse_list(value):
    value = (value or "").strip()
    if value.startswith("[") and value.endswith("]"):
        return [item.strip().strip("'\"") for item in value[1:-1].split(",") if item.strip()]
    return [value] if value else []


def read_epics(root):
    epics = {}
    base = root / "epics"
    for folder in sorted(base.iterdir()) if base.is_dir() else []:
        epic_file = folder / "epic.md"
        if folder.is_dir() and epic_file.exists():
            front, body = split_front(epic_file.read_text(encoding="utf-8"))
            epics[folder.name] = {"folder": folder, "front": front or {}, "body": body}
    return epics


def roadmap_order(root, cfg):
    path = root / cfg["roadmap"]["file"]
    if not path.exists():
        return []
    order = section(path.read_text(encoding="utf-8"), "Order") or ""
    return [(m.group(1), m.group(2).strip()) for m in re.finditer(r"^\s*\d+\.\s+(\S+)\s+(.+)$", order, re.MULTILINE)]


def now_and_next(root, cfg, epics=None):
    epics = epics if epics is not None else read_epics(root)
    now, nxt = [], []
    for epic_id, _title in roadmap_order(root, cfg):
        epic = epics.get(epic_id)
        if not epic or epic["front"].get("status") in CLOSED:
            continue
        deps = parse_list(epic["front"].get("depends_on"))
        buildable = (
            epic["front"].get("status") not in WAITING_FOR_CEO
            and not open_questions(epic["body"])
            and all(epics.get(d, {}).get("front", {}).get("status") == "done" for d in deps)
        )
        if buildable and len(now) < cfg["roadmap"]["now"]:
            now.append(epic_id)
        else:
            nxt.append(epic_id)
    return now, nxt


def git_files(root):
    try:
        out = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"],
                             cwd=root, capture_output=True, text=True, check=True).stdout
        return sorted(rel for rel in set(out.splitlines()) if (root / rel).is_file())
    except (OSError, subprocess.CalledProcessError):
        return [str(p.relative_to(root)) for p in root.rglob("*") if p.is_file() and ".git" not in p.parts]


def finish(name, problems, ok_text=""):
    if problems:
        print(f"FAIL {name}:")
        for problem in problems:
            print(f"  - {problem}")
        sys.exit(1)
    print(f"OK {name}{': ' + ok_text if ok_text else ''}")


# ---------- commands ----------

def cmd_epics(root, args):
    cfg = config(root)
    epics = read_epics(root)
    now, nxt = now_and_next(root, cfg, epics)
    print("Bug notes:")
    for area in sorted((root / cfg["notes"]["bugs"]).glob("*/")):
        notes = [p.name for p in area.glob("*.md")]
        if notes:
            print(f"  {area.name}: {len(notes)}")
    for label, ids in (("Now", now), ("Next", nxt)):
        print(f"{label}:")
        for epic_id in ids:
            epic = epics[epic_id]
            waits = [f"CEO: {q[:60]}" for q in open_questions(epic["body"])]
            waits += [f"epic {d}" for d in parse_list(epic["front"].get("depends_on"))
                      if epics.get(d, {}).get("front", {}).get("status") != "done"]
            suffix = f"  (waits for: {'; '.join(waits)})" if waits else ""
            print(f"  {epic_id} [{epic['front'].get('status')}] {epic['front'].get('title', '')}{suffix}")
    others = [e for e in epics if e not in now + nxt and epics[e]["front"].get("status") not in CLOSED]
    if others:
        print("Other open epics:")
        for epic_id in others:
            print(f"  {epic_id} [{epics[epic_id]['front'].get('status')}] {epics[epic_id]['front'].get('type', '')}")
    stale_days = cfg["notes"].get("staleAfterDays", 30)
    today = datetime.date.today()
    print("Inbox:")
    for area in sorted((root / cfg["notes"]["inbox"]).glob("*/")):
        notes = list(area.glob("*.md"))
        stale = 0
        for note in notes:
            seen = re.findall(r"- Seen (\d{4}-\d{2}-\d{2})", note.read_text(encoding="utf-8"))
            if len(seen) == 1 and (today - datetime.date.fromisoformat(seen[0])).days > stale_days:
                stale += 1
        if notes:
            print(f"  {area.name}: {len(notes)} notes, {stale} stale")


def cmd_epics_check(root, args):
    cfg = config(root)
    life = cfg["lifecycle"]
    statuses = set(life["steps"]) | set(life["waiting"])
    order_from = list(life["steps"])
    epics = read_epics(root)
    problems = []
    for epic_id, epic in epics.items():
        front, body, where = epic["front"], epic["body"], f"epics/{epic_id}/epic.md"
        if not (STAMPED.match(epic_id) or NUMBERED.match(epic_id)):
            problems.append(f"{where}: folder name is not YYYY-MM-DD-HHMM-<short-name>")
        for key in ("id", "title", "status", "type", "area", "created", "updated"):
            if not front.get(key):
                problems.append(f"{where}: frontmatter lacks '{key}'")
        if front.get("id") and front["id"] != epic_id:
            problems.append(f"{where}: id '{front['id']}' differs from the folder name")
        status = front.get("status")
        if status and status not in statuses:
            problems.append(f"{where}: unknown status '{status}'")
        if front.get("type") and front["type"] not in cfg["types"]:
            problems.append(f"{where}: unknown type '{front['type']}'")
        if front.get("area") and front["area"] not in cfg["areas"]:
            problems.append(f"{where}: unknown area '{front['area']}'")
        if status in order_from and order_from.index(status) > 0 or status in {"review", "done"}:
            for title in cfg["intentSections"]:
                if not section(body, title):
                    problems.append(f"{where}: '## {title}' is empty; write 'None.' when there is nothing")
        moves = log_moves(body)
        if moves and moves[0][0] != "backlog":
            problems.append(f"{where}: the first move in ## Log starts at '{moves[0][0]}', not at 'backlog'")
        for (_, new), (old, _) in zip(moves, moves[1:]):
            if old != new:
                problems.append(f"{where}: ## Log moves from '{old}' but the line before ends in '{new}'; "
                                "change a status only with make epic-status")
        recorded = last_move(body) or "backlog"
        if status and status != recorded:
            problems.append(f"{where}: status '{status}' differs from the last move '{recorded}' in ## Log; "
                            "change a status only with make epic-status")
        for dep in parse_list(front.get("depends_on")):
            if dep not in epics:
                problems.append(f"{where}: depends_on names unknown epic '{dep}'")
    problems += dependency_cycles(epics)
    order = roadmap_order(root, cfg)
    open_count = 0
    for epic_id, title in order:
        epic = epics.get(epic_id)
        if not epic:
            problems.append(f"{cfg['roadmap']['file']}: unknown epic '{epic_id}'")
            continue
        if epic["front"].get("type") != "feature":
            problems.append(f"{cfg['roadmap']['file']}: '{epic_id}' is not a feature epic")
        if title != epic["front"].get("title"):
            problems.append(f"{cfg['roadmap']['file']}: title of '{epic_id}' differs from its epic.md")
        if epic["front"].get("status") not in CLOSED:
            open_count += 1
    if open_count > cfg["roadmap"]["maxOpen"]:
        problems.append(f"{cfg['roadmap']['file']}: {open_count} open epics in ## Order (at most {cfg['roadmap']['maxOpen']})")
    ordered = {epic_id for epic_id, _ in order}
    for epic_id, epic in epics.items():
        if epic["front"].get("type") == "feature" and epic["front"].get("status") == "backlog" and epic_id not in ordered:
            problems.append(f"epics/{epic_id}: backlog feature epic is missing from ## Order; add it at the end")
    for kind in ("inbox", "bugs"):
        base = root / cfg["notes"][kind]
        for path in sorted(base.rglob("*")) if base.is_dir() else []:
            if path.is_dir() or path.name == ".gitkeep":
                continue
            rel = path.relative_to(root)
            if len(path.relative_to(base).parts) != 2 or path.parent.name not in cfg["areas"]:
                problems.append(f"{rel}: a note lives in {cfg['notes'][kind]}/<known area>/")
            elif not re.match(r"^\d{4}-\d{2}-\d{2}-[a-z0-9-]+\.md$", path.name):
                problems.append(f"{rel}: a note file is named YYYY-MM-DD-<slug>.md")
    finish("epics-check", problems, f"{len(epics)} epics")


def dependency_cycles(epics):
    problems, state = [], {}

    def visit(node, path):
        state[node] = "open"
        for dep in parse_list(epics[node]["front"].get("depends_on")):
            if dep not in epics:
                continue
            if state.get(dep) == "open":
                problems.append(f"depends_on cycle: {' -> '.join(path + [dep])}")
            elif dep not in state:
                visit(dep, path + [dep])
        state[node] = "closed"

    for node in epics:
        if node not in state:
            visit(node, [node])
    return problems


CONTROL_KEYS = ("id", "title", "area", "gates", "owner", "requirement", "howToSatisfy", "status", "evidence", "decidedOn")


def cmd_controls_check(root, args):
    controls = load_json(paths(root)["company"] / "controls.json")
    stages = load_json(paths(root)["company"] / "stages.json")
    gates = set(controls.get("gates", {}))
    problems, by_gate = [], {}
    for control in controls.get("controls", []):
        cid = control.get("id", "?")
        for key in CONTROL_KEYS:
            if key not in control:
                problems.append(f"control {cid}: lacks '{key}'")
        if control.get("status") not in ("open", "done", "not-applicable"):
            problems.append(f"control {cid}: status must be open, done or not-applicable")
        if control.get("status") in ("done", "not-applicable") and not (control.get("evidence") and control.get("decidedOn")):
            problems.append(f"control {cid}: a {control.get('status')} control needs evidence and decidedOn (set by the CEO)")
        for gate in control.get("gates", []):
            if gate not in gates:
                problems.append(f"control {cid}: unknown gate '{gate}'")
            by_gate.setdefault(gate, []).append(control)
    stage_ids = [s["id"] for s in stages.get("stages", [])]
    for stage in stages.get("stages", []):
        for gate in stage.get("entryGates", []):
            if gate not in gates:
                problems.append(f"stage {stage['id']}: unknown entry gate '{gate}'")
    for pid, product in stages.get("products", {}).items():
        if product.get("stage") not in stage_ids:
            problems.append(f"product {pid}: unknown stage '{product.get('stage')}'")
            continue
        stage = next(s for s in stages["stages"] if s["id"] == product["stage"])
        for gate in stage.get("entryGates", []):
            for control in by_gate.get(gate, []):
                if control.get("status") == "open":
                    problems.append(f"product {pid}: stage '{stage['id']}' needs control '{control['id']}' of gate '{gate}'")
    finish("controls-check", problems, f"{len(controls.get('controls', []))} controls")


def cmd_readiness(root, args):
    controls = load_json(paths(root)["company"] / "controls.json")
    stages = load_json(paths(root)["company"] / "stages.json")
    open_by_gate = {}
    for control in controls.get("controls", []):
        for gate in control.get("gates", []):
            if control.get("status") == "open":
                open_by_gate.setdefault(gate, []).append(control)
    if args.gate:
        items = open_by_gate.get(args.gate, [])
        for control in items:
            print(f"OPEN {args.gate}: {control['id']} ({control.get('owner')}) {control.get('title')}")
        if items:
            sys.exit(1)
        print(f"OK readiness: gate {args.gate} has no open control")
        return
    for gate, text in controls.get("gates", {}).items():
        print(f"{gate}: {len(open_by_gate.get(gate, []))} open - {text}")
    order = [s["id"] for s in stages.get("stages", [])]
    for pid, product in stages.get("products", {}).items():
        if args.product and pid != args.product:
            continue
        stage = product.get("stage")
        print(f"product {pid}: stage {stage} since {product.get('since')}")
        if stage in order and order.index(stage) + 1 < len(order):
            nxt = stages["stages"][order.index(stage) + 1]
            print(f"  next stage {nxt['id']}: {nxt.get('entry')}")
            for gate in nxt.get("entryGates", []):
                for control in open_by_gate.get(gate, []):
                    print(f"  open control {control['id']} ({gate}), epic: {control.get('epic') or 'no epic'}")


def cmd_placeholders(root, args):
    manifest = load_json(root / "company-os.json")
    marker = manifest.get("placeholderMarker", "[[CUSTOMIZE:")
    allowed = manifest.get("placeholderFiles", [])
    skip = {"company-os.json"}
    found, problems = [], []
    for rel in git_files(root):
        if rel in skip or rel.startswith("scripts/os/") or not (root / rel).is_file():
            continue
        try:
            text = (root / rel).read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for number, line in enumerate(text.splitlines(), start=1):
            if marker in line:
                found.append(f"{rel}:{number}: {line.strip()[:100]}")
                if not any(fnmatch.fnmatch(rel, pattern) for pattern in allowed):
                    problems.append(f"{rel}:{number}: a placeholder outside company-os.json#placeholderFiles")
    for line in found:
        print(f"  {line}")
    finish("placeholders", problems, f"{len(found)} open placeholders")


def cmd_ids_check(root, args):
    frozen = config(root).get("frozenIds", {"epics": 0, "adrs": 0})
    problems = []
    for folder in sorted((root / "epics").iterdir()) if (root / "epics").is_dir() else []:
        match = NUMBERED.match(folder.name)
        if folder.is_dir() and match and int(match.group(1)) > frozen.get("epics", 0):
            problems.append(f"epics/{folder.name}: take a stamped id from make new-id NAME=<short-name>")
    decisions = paths(root)["decisions"]
    for path in sorted(decisions.glob("*.md")):
        match = NUMBERED.match(path.stem)
        if match and int(match.group(1)) > frozen.get("adrs", 0):
            problems.append(f"{path.relative_to(root)}: take a stamped id from make new-id NAME=<short-name>")
    finish("ids-check", problems)


def cmd_new_id(root, args):
    if not args.name or not re.match(r"^[a-z0-9]+(?:-[a-z0-9]+)*$", args.name):
        sys.exit("FAIL new-id: NAME must be kebab-case, for example NAME=parent-progress")
    print(datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d-%H%M-") + args.name)


def cmd_docs_check(root, args):
    problems = []
    scopes = ("CLAUDE.md", "AGENTS.md", "docs/", "epics/README.md", "routines/", "skills/")
    for rel in git_files(root):
        if not rel.endswith(".md") or not rel.startswith(scopes):
            continue
        path = root / rel
        text = re.sub(r"```.*?```", "", path.read_text(encoding="utf-8"), flags=re.DOTALL)
        for target in re.findall(r"\]\(([^)\s]+)\)", text):
            if re.match(r"^[a-z]+:", target) or target.startswith("#") or "<" in target:
                continue
            if not (path.parent / target.split("#")[0]).exists():
                problems.append(f"{rel}: link to missing '{target}'")
    where = paths(root)
    for path in sorted(where["decisions"].glob("*.md")):
        rel = path.relative_to(root)
        if path.name == "README.md":
            continue
        if not (STAMPED.match(path.stem) or NUMBERED.match(path.stem)):
            problems.append(f"{rel}: name is <YYYY-MM-DD-HHMM-short-name>.md")
        text = path.read_text(encoding="utf-8")
        if not re.search(r"^- Status: (proposed|accepted|amended|superseded)\b", text, re.MULTILINE):
            problems.append(f"{rel}: needs '- Status: proposed|accepted|amended|superseded'")
    index = where["knowledgeIndex"]
    if index.exists():
        listed = index.read_text(encoding="utf-8")
        for path in sorted(index.parent.rglob("*.md")):
            rel = str(path.relative_to(root))
            if path != index and rel not in listed and str(path.relative_to(index.parent)) not in listed:
                problems.append(f"{rel}: missing from {index.relative_to(root)}")
    finish("docs-check", problems)


def cmd_skills_check(root, args):
    problems = []
    for skill in sorted((root / "skills").glob("*/SKILL.md")):
        front, _ = split_front(skill.read_text(encoding="utf-8"))
        where = str(skill.relative_to(root))
        if not front:
            problems.append(f"{where}: no frontmatter")
            continue
        if front.get("name") != skill.parent.name:
            problems.append(f"{where}: name '{front.get('name')}' differs from the folder")
        if not front.get("description"):
            problems.append(f"{where}: no description")
    for step, spec in config(root)["lifecycle"]["steps"].items():
        if not (root / "skills" / spec["skill"] / "SKILL.md").exists():
            problems.append(f"os/workflow.json: status '{step}' names missing skill '{spec['skill']}'")
    secret = re.compile(r"(^|/)(\.env|.*\.pem|.*\.key|id_rsa.*|credentials\.json)$")
    for rel in git_files(root):
        if secret.search(rel) and not rel.endswith(".env.example"):
            problems.append(f"{rel}: a secret file is tracked")
    finish("skills-check", problems)


def cmd_agent_instructions(root, args):
    agents = config(root).get("agents", {})
    if not agents:
        print("SKIP agent-instructions: no external agent in os/workflow.json")
        return
    marker = load_json(root / "company-os.json").get("placeholderMarker", "[[CUSTOMIZE:")
    problems = []
    for key, agent in agents.items():
        path = root / agent["instructions"]
        if not path.exists():
            problems.append(f"agent {key}: {agent['instructions']} is missing")
            continue
        lines = path.read_text(encoding="utf-8").replace("\r\n", "\n").split("\n")
        rulers = [i for i, line in enumerate(lines) if line.strip() == "---"]
        if len(rulers) < 2:
            problems.append(f"agent {key}: the paste-in text must stand between two '---' lines")
            continue
        text = "\n".join(lines[rulers[0] + 1:rulers[-1]])
        if len(text) > agent["maxChars"]:
            problems.append(f"agent {key}: paste-in text has {len(text)} characters (at most {agent['maxChars']})")
        for rule in agent.get("hardRules", []):
            if rule not in text:
                problems.append(f"agent {key}: hard rule missing from the paste-in text: '{rule}'")
        if marker in text:
            problems.append(f"agent {key}: the paste-in text holds a placeholder; resolve it before the CEO pastes it")
        readme = root / agent["folder"] / "README.md"
        for needle in (agent["prPrefix"], agent["folder"] + "/"):
            if needle not in text:
                problems.append(f"agent {key}: the paste-in text does not name '{needle}'")
            if readme.exists() and needle not in readme.read_text(encoding="utf-8"):
                problems.append(f"agent {key}: {agent['folder']}/README.md does not name '{needle}'")
    finish("agent-instructions", problems, f"{len(agents)} agents")


def cmd_memory(root, args):
    agents = config(root).get("agents", {})
    if not agents:
        print("SKIP memory-check: no external agent in os/workflow.json")
        return
    script = pathlib.Path(__file__).resolve().parent / "memory_check.py"
    failed = False
    for agent in agents.values():
        command = [sys.executable, str(script), str(root / agent["folder"]), "--ext", *agent.get("ext", [".md", ".csv"]),
                   "--max-kb", str(agent.get("maxKb", 200))]
        if agent.get("allowFiles"):
            command += ["--allow-file", *agent["allowFiles"]]
        failed |= subprocess.run(command).returncode != 0
    if failed:
        sys.exit(1)


COMMANDS = {
    "epics": cmd_epics, "epics-check": cmd_epics_check, "controls-check": cmd_controls_check,
    "readiness": cmd_readiness, "placeholders": cmd_placeholders, "ids-check": cmd_ids_check,
    "new-id": cmd_new_id, "docs-check": cmd_docs_check, "skills-check": cmd_skills_check,
    "agent-instructions": cmd_agent_instructions, "memory": cmd_memory,
}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=sorted(COMMANDS))
    parser.add_argument("name", nargs="?", help="for new-id")
    parser.add_argument("--root", default=".")
    parser.add_argument("--gate")
    parser.add_argument("--product")
    args = parser.parse_args()
    COMMANDS[args.command](pathlib.Path(args.root), args)


if __name__ == "__main__":
    main()
