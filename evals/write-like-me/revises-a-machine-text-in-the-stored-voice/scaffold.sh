#!/usr/bin/env bash
# The stored voice of the drafting case, and a machine draft about another repair.
set -euo pipefail
bash "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../drafts-in-the-stored-voice-from-notes/scaffold.sh"
rm -f notes.md
cat > draft.md <<'EOF'
# Truing a Wheel: A Lesson in Patience

There's something quietly magical about a wheel that spins true. Last Tuesday, I finally tackled the rear wheel of my beloved Raleigh, and let me tell you, it was a journey.

## The Problem

The wheel had a 6 mm wobble to the left. Not a small wobble. A serious one. Upon closer inspection, I discovered two broken spokes on the drive side, a classic sign of fatigue.

## The Process

- **Removing the freewheel:** This required a two-pronged tool, a vice, and a healthy dose of determination.
- **Replacing the spokes:** I fitted two new 302 mm spokes, which cost 80p each.
- **Truing:** Using a quarter turn at a time, I slowly brought the wheel back into line. It took two hours.

## The Result

The wobble is now under 1 mm. It's not perfect, but it's honest. My neighbour's daughter, Priya, helped by spinning the wheel and calling out "left" or "right", a beautiful reminder that the best repairs are the ones we share.

## Final Thoughts

Ultimately, truing a wheel isn't just about spokes and tension; it's about slowing down in a fast-paced world. The front wheel is next. Whether you're a seasoned mechanic or a curious beginner, remember: every wheel deserves a second chance.
EOF
