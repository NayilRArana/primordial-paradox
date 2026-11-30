# Tone direction, from Nayil's desk flashcard, 2026-11-17

Captured verbatim in intent so the flashcard could be thrown out. Not a spec yet, and nothing here
is to be built until Nayil says build.

The game should carry the vibe of a Wetherspoons or a British night club. The comedy is that register:
cheap pints, sticky carpet, someone's nan on the karaoke, a bouncer who has seen everything, the
ashtray outside.

Concrete ideas he named:

- Being drunk and high are status effects, not flavour text.
- Throw a beer can as an item: the can bursts, does damage, and makes the opponent drunk.

So the system shape this implies, left as questions rather than decisions:

- Drunk and high as first class statuses alongside MERCY and HP, each with a visible effect on a fight
  (accuracy, what a TALK option turns into, whether a SPARE lands) and a way out.
- Items with side effects on the target, not just damage: the beer can is the first, and the pattern
  should make the tenth easy to add through data, not code.
- The comedy belongs in the TALK surfacing the status, so a drunk enemy says something a sober one
  cannot. That is where the Wetherspoons register pays off in a system we already have.

Constraint that does not move: the NES budget. 256 by 240, 25 colours, and the same data driven
pipeline, so new statuses and items arrive as data and palette roles, not as new magic numbers.
