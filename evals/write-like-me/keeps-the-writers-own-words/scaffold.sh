#!/usr/bin/env bash
# Builds a small stored voice of a fictional blogger, and dictated material for a new post.
set -euo pipefail
V=writing-style/workshop
mkdir -p "$V/samples" "$V/pairs"
cat > "$V/samples/01.md" <<'EOF'
# The Peugeot, part one

Bought a 1978 Peugeot off a man in Leeds who said it had been "in the dry". It had not been in the dry. Got it home on the train, which was a whole business with the guard, and had it on the stand by six.

Seatpost is stuck, obviously. I've put penetrating oil down it and I'll leave that till Sunday and then I'll have a proper go with the big wrench and probably regret it. Bottom bracket turns but it sounds like someone eating cereal. The paint though. It's that metallic brown they only did for about two years and under forty years of chain muck it's nearly perfect, so I'm not respraying it, don't write in.

Wheels are scrap. Had a pair of Mavics put by for the Raleigh, which I'll now have to explain to the Raleigh.

Total so far is £45 plus the train plus a coffee I bought the guard. More when the seatpost moves.
EOF
cat > "$V/samples/02.md" <<'EOF'
# Cones

Someone emailed to ask how tight a wheel cone should be and I wrote three paragraphs back and then realised I'd not actually said. So.

You do it up till there's no play and then you undo it a bit. That's it really. When you clamp the wheel in the frame the skewer squashes the axle a tiny amount and takes up the slack, so if it's perfect on the bench it'll be tight on the bike, and tight cones eat themselves. I ruined a Campag hub that way in 2009 and I still think about it, mostly at night.

Buy the proper thin spanners. I used a normal 15mm ground down on the back step for years and it was fine until it wasn't. They're about twelve quid. The hub was a lot more than that.

Grease, new balls, don't bother reusing the old ones even if they look alright. They cost nothing and you're in there anyway.
EOF
cat > "$V/samples/03.md" <<'EOF'
# Not the seatpost

Seatpost hasn't moved. I've had oil in it for nine days, I've had it upside down, I've had the hairdryer on it, which got me a look from upstairs. Next is caustic soda, and I've read enough forum posts about caustic soda to know I should be doing it outside with goggles on and not on a Sunday.

So instead I did the brakes. They're Mafacs, the ones with about forty tiny parts, and I had them all laid out on a tea towel in order and then the cat walked over the tea towel. Anyway they're back together and there's one washer left. I've looked at the drawing and there's no washer. It stops fine.

New cables, new blocks, £18 the lot from the place on Kirkgate, where he also had an opinion about caustic soda.
EOF
cat > "$V/pairs/02.md" <<'EOF'
TARGET LENGTH: about 170 words
- Reader asked by email how tight wheel cones should be. First answer was long and missed the point
- Method: tighten until no play, then loosen slightly
- Reason: skewer compresses axle when clamped, removes slack. Perfect on bench means too tight on bike; tight cones wear out
- Destroyed a Campagnolo hub like this in 2009, still regrets it
- Buy thin cone spanners. Used a ground-down 15mm for years. About 12 pounds, less than the hub
- Grease, new bearings; do not reuse the old ones; cheap
EOF
cat > "$V/STYLE.md" <<'EOF'
# Voice: workshop (bicycle restoration blog)

## Corrections (from a rehearsal)

1. **Do not explain the joke.** I wrote "which was ironic, since...". Real: "which I'll now have to explain to the Raleigh." (3 of 3)
2. **Drop the subject at the start, but not every time.** "Bought a 1978 Peugeot", "Seatpost is stuck, obviously." (3 of 3)
3. **Run on with "and".** I cut the story into short sentences. Real: "I'll leave that till Sunday and then I'll have a proper go with the big wrench and probably regret it." (3 of 3)
4. **Stop on a practical fact, not on a lesson.** "It stops fine." "They cost nothing and you're in there anyway." (3 of 3)

## Who is talking

Someone in a shed who tells a friend what happened to a bicycle. Knows a lot, is a bit rude about their own work. British spelling, prices in pounds, brand names without explanation. No headings, no lists, no bold, no exclamation marks.

## Phrase bank

"anyway", "obviously", "So.", "a proper go", "don't write in", "fine until it wasn't", "That's it really", "a whole business", "put by for"
EOF
cat > material.md <<'EOF'
um, next is the bottom bracket, which I'm not looking forward to, it still sounds like cereal
okay so, new seatpost, 26.4 mil, fourteen quid, went in first time, I nearly cried
Colin from next door watched the entire thing over the wall with a mug
like, asked me was it legal, I said I'd find out
four hours, three refills, it fizzes like a very angry lemonade
you know, the post is aluminium so it just sort of ... it just sort of gives up, the frame's steel and couldn't care less
caustic soda, Saturday, in the yard, goggles on, bucket of water, vinegar for the splashes, very responsible
so yeah, one patch by the seat lug went pale, size of a 10p, sulked about it till Sunday
it's under the clamp, mostly
anyway, the seatpost's out
bought a tub of grease as well, I'll use it this time
EOF
