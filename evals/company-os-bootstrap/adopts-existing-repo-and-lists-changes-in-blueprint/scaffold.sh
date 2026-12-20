#!/usr/bin/env bash
# Builds an existing repository of a one-person company that the skill must adopt without losing files.
set -euo pipefail
git init -q -b main
git config user.email eval@example.invalid
git config user.name eval
cat > CLAUDE.md <<'EOF'
# CLAUDE.md

Rules for agents in the Tidepool repository.

- Run `make test` before you commit.
- Never touch production data. The read-only replica is the only database agents may query.
- Commit messages use Conventional Commits.
EOF
cat > README.md <<'EOF'
# Tidepool

A booking app for small surf schools. Owner and only developer: the founder.
EOF
cat > TODO.md <<'EOF'
# TODO

- [ ] Instructors see their week on a phone
- [ ] Fix: double booking when two parents book the same slot
- [ ] Nicer empty state on the calendar
EOF
mkdir -p docs/adr src tests
cat > docs/adr/0001-use-postgres.md <<'EOF'
# 0001. Use Postgres

- Status: accepted

We store bookings in Postgres.
EOF
cat > src/app.py <<'EOF'
def book(slot, school):
    return {"slot": slot, "school": school}
EOF
cat > tests/test_app.py <<'EOF'
from src.app import book


def test_book():
    assert book("mon-9", "north")["slot"] == "mon-9"
EOF
cat > Makefile <<'EOF'
test:
	python3 -m pytest -q
EOF
git add -A
git commit -q -m "chore: initial Tidepool code"
