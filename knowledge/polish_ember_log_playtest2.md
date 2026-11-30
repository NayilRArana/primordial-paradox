# Playtest 2 node log (2026-12-01)

## Ember vision ped_04_battle0
Prompt: pedestrian battle with a WI Lady on a quay: layout, overlaps, text clipping, readability, anything that looks like a bug.

1. ZANDER name is clipped at the left and bottom edges
2. Top black bar overlaps the skyline and the Z below it is clipped
3. WI Lady HP MERCY box overlaps the lamppost and right side background
4. Stray text reading 9 1 FROZEN overlaps the quay railing and pavement
5. Busy pink sky and rooftops behind the enemy hurt readability

## Ember vision ped_02_walk3
Prompt: overworld approach to a pedestrian (should show quay, player, NPC): what is visible, is the scene readable.

1. Quay is only a thin grey strip at mid screen with docks and lamps behind the boxes.
2. NPC lady is large and centred on the quay so she reads clearly.
3. Player is not in the overworld and appears only as a small blue icon in the menu.
4. Overlap of HP box and frozen text over the quay hurts readability.
5. Houses and ship backdrop suggest a port but compete with the busy UI.

## Ember vision ped_dealer_shop_down
Prompt: shop menu of a street dealer NPC (Quay Side Oddities): readability, strikethrough rows, cursor, message box, anything odd.

1. Gold 3 cannot buy anything priced 4 to 10, so the shop is fully blocked.
2. Strikethrough everywhere is clear but wastes the whole list with no affordable option.
3. Cursor sits on Wonky Roll Up while the description sounds like Mint Pouch, causing a mismatch.
4. Message box repeats the obvious with Not enough gold and no workaround or sell option.
5. HEAT and scroll arrow are clipped or unexplained, and the layout feels cramped.

## Ember vision ped_dealer_walk2
Prompt: overworld, player standing next to a brown-coated NPC (a street dealer) on a cobbled quay: is the NPC readable and distinct from the player.

1. Yes, the brown NPC stands out clearly against the grey cobbles.
2. The blue player sprite contrasts strongly in colour and avoids blending.
3. Both figures share a similar size and shape, so direction and facing matter.
4. Faces and hair are readable at this zoom despite small pixel detail.
5. Standing side by side, the pair reads as two distinct characters, not one.

## Gemini dealer
Prompt: Comic retro NES RPG, affectionate, safe for a competition judged by a general audience. Reply as 5 short numbered points, no dashes. Review this street dealer NPC copy on a Southampton quay: greetings 'Psst. Nice coat, eh?' / 'Rain again, innit?' / 'Chips smell lovely'; shop line 'One novelty, no receipt, no questions.'; stock: Special Brew Can, Wonky Roll Up, Mint Pouch, Fruity Disposable vape, Suspicious Roll (herbal joke cigarette), Mystery Mushrooms, Technicolour Blotter, Snow Day Powder. Is it funny, in voice, and is the tobacco/drug stock a risk for a competition? What to cut or rewrite?

ERROR AttributeError: 'NoneType' object has no attribute 'chat'

## Gemini ped
Prompt: Comic retro NES RPG, affectionate, safe for a competition judged by a general audience. Reply as 5 short numbered points, no dashes. Review pedestrian battle copy for a WI Lady (cake tin guarding) : reactions 'DEAR, HAVE SOME SPONGE', 'YOU MIND YOUR MANNERS', 'JAM FIRST, DEAR, PLEASE', 'HANDS OFF MY TIN', 'THAT SPONGE WAS PERFECT'; waiting line 'THE WI LADY GUARDS CAKE'; item message 'Dad's Good Knife hums. It is pleased with you.' shown when hitting her. Funny? Any tone problem hitting an old lady with a knife? Suggest fixes.

ERROR AttributeError: 'NoneType' object has no attribute 'chat'

## Gemini dealer
Prompt: Comic retro NES RPG, affectionate, safe for a competition judged by a general audience. Reply as 5 short numbered points, no dashes. Review this street dealer NPC copy on a Southampton quay: greetings 'Psst. Nice coat, eh?' / 'Rain again, innit?' / 'Chips smell lovely'; shop line 'One novelty, no receipt, no questions.'; stock: Special Brew Can, Wonky Roll Up, Mint Pouch, Fruity Disposable vape, Suspicious Roll (herbal joke cigarette), Mystery Mushrooms, Technicolour Blotter, Snow Day Powder. Is it funny, in voice, and is the tobacco/drug stock a risk for a competition? What to cut or rewrite?

ERROR TimeoutError: The read operation timed out

## Gemini ped
Prompt: Comic retro NES RPG, affectionate, safe for a competition judged by a general audience. Reply as 5 short numbered points, no dashes. Review pedestrian battle copy for a WI Lady (cake tin guarding) : reactions 'DEAR, HAVE SOME SPONGE', 'YOU MIND YOUR MANNERS', 'JAM FIRST, DEAR, PLEASE', 'HANDS OFF MY TIN', 'THAT SPONGE WAS PERFECT'; waiting line 'THE WI LADY GUARDS CAKE'; item message 'Dad's Good Knife hums. It is pleased with you.' shown when hitting her. Funny? Any tone problem hitting an old lady with a knife? Suggest fixes.

ERROR AIError: gemini answered 503: {
  "error": {
    "code": 503,
    "message": "This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.",
    "status": "

## Gemini dealer retry
Prompt: Retro NES comic RPG set on a Southampton quay, general audience competition. A street dealer NPC says 'Rain again, innit?' and 'One novelty, no receipt, no questions.' and sells Special Brew, roll ups, vapes, mushrooms, blotter, snow day powder. Funny and in voice? Is the drug stock a competition risk? 4 short numbered points, no dashes.

ERROR AIError: gemini answered 503: {
  "error": {
    "code": 503,
    "message": "This model is currently experiencing high demand. S

