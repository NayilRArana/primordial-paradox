# Battle equip UX decision, 2026-12-01

Asked Muse Ember (one plain text call). Gemini not asked (quota, usually 429).

Ember's advice: make the HELD line selectable, no sixth command, and make a swap end the turn.

Decision (differs from Ember on two points, reasons below):
- EQUIP is the sixth battle command, in the free slot of the two column grid (row 3, right). A sixth entry fits because
  ITEM sat alone in row 3. A visible command is more discoverable than a selectable status line, and it reuses the
  POWER and ITEM sub-list pattern (sub_stage), so the cursor, Z and X behave as the rest of the menu.
- A swap is FREE: it never spends the turn and may be done any number of times, because it has no cost to exploit. The
  player picks a weapon, returns to the command menu, and then FIGHTs or uses POWER. Charging the turn would punish the
  player for reading the list, and the weapon's real price is already its timing skill. Kirin and the corruption table
  read the equip flags at attack time, so they follow the swap with no extra code.
- EQUIP is refused (struck through, reason "nothing else to hold") when the active member owns only one weapon, so only
  Zander ever opens it today. High party command swaps never pick EQUIP.
- The list sits in the command band: up to three weapon rows (cursor triangle, E marks the held one), a "VS HELD ATK +4
  CRIT +3" line (the held one reads IN HAND NOW), a one line blurb, then "Z EQUIP  X BACK  E: HELD". The font sheet has
  no plus glyph, so the plus is painted. The HELD line under the menu updates as soon as Z is pressed, with menu_select.
- Strings live in data/items.json (equip_ui and equip_blurb); the sums are the pause menu's compare sums.
