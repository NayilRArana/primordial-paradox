# Dialogue rewrite v2 (Muse Ember proposal)

Proposal for Nayil's review. data/dialogue/all.json was NOT edited. Limits: 28 chars a line, 2 lines a box, British English, no dashes. Speakers: zeus (Zander), konrad and kronos (early id for Konrad), guard, urien, hound, sailor; 39 pages.

Ember calls: 39. Estimated tokens: about 11940 in, 480 out (chars/4, reasoning tokens not counted). Estimated cost at $0.10/1M in and $0.50/1M out: about $0.0014. Fits: 39 of 39.

Reviewer note: Ember sometimes drops sense or adds small facts (e.g. 'Hence the rain', 'Not hope'); fit is mechanical, quality still needs a human pick.

| id | page | speaker | old text | new text | fits |
|---|---|---|---|---|---|
| talk_navy_sailor | 0 | sailor | * "Not on the watch list." / * "Bridge camera sees all." / * "Go. My watch ends soon." | * "Not listed. Cam sees all" / * "Go. Watch ends soon." | yes |
| talk_deck_hound | 0 | hound | * A low growl. Then a thump. / * It sniffs salt on hands. / * It settles, eyes on knife. | * Grrr thump nose salt hands / * Sits, eyes on the knife. | yes |
| talk_morgan | 0 | guard | * "Form MN-9, please." / * "Lovely handwriting." / * "Captain is coming!" | * "Form MN-9. Nice writing." / * "Captain's coming!" | yes |
| quay_dock_office_pass | 1 | sailor | * "Sign it and come on." / * "I have a ladder to hold." / * "It is holding my tea." | * "Sign it. Come on." / * "Ladder holds my tea." | yes |
| s1_approach_lines_2 | 0 | kronos | "Montefiore. Fourth block. / You are in the small room." | "Montefiore. Block four. / You are in small room." | yes |
| s1_approach_lines_2 | 1 | zeus | The letter said this room. / Desk under the window. | Letter said this room, mate. / Desk's under the window. | yes |
| s1_approach_lines_2 | 2 | kronos | "I wrote the letter. I asked / for the small one." | "I wrote the letter. Asked / for the small one." | yes |
| s1_approach_lines_3 | 1 | kronos | "Your brother had a first / from Cambridge by your age." / "You will not be the second | "Brother: First, Cambridge" / "by your age. Not second." | yes |
| s1_approach_lines_3 | 2 | kronos | disappointment in this / family." | What a disappointment / this family is." | yes |
| s1_courtyard_lines_1 | 1 | kronos | "Eight hours a day. I will / know the hours you keep." | "Eight hours. Daily. I will / know your hours exactly." | yes |
| s1_courtyard_lines_1 | 2 | zeus | "I have a timetable, mate." | "Got my timetable, mate." | yes |
| s1_courtyard_lines_2 | 0 | kronos | "You have a timetable I have / seen." | "I have seen your / timetable." | yes |
| s1_courtyard_lines_2 | 2 | kronos | "Second year you will have a / paper. Not a hope of one. A / paper." | "Year two: a paper, yours." / "Not hope of one. A paper." | yes |
| s1_room_lines_1 | 2 | kronos | "The desk faces the wall so / the window cannot distract / you." | "Desk faces wall. No window / to distract you." | yes |
| s1_room_lines_2 | 0 | zeus | "I can turn it. Try me." | "Bet I can turn it. Try me." | yes |
| s1_room_lines_2 | 1 | kronos | "You can. You will not." | "You can. You will not." | yes |
| s1_room_lines_3 | 0 | kronos | "I built this. Every door / you walk through, I paid for / it." | "I built this. Each door / you use, I funded it." | yes |
| s1_room_lines_3 | 2 | kronos | "Do not embarrass me in / front of people who matter." | "Do not embarrass me" / "before folk who count." | yes |
| s1_room_lines_4 | 2 | zeus | "Right." | "Right." | yes |
| c_konrad_floor | 0 | konrad | Third floor. Naturally. / Carry the bags up. | Third floor. Obviously. / Carry bags upstairs. Now. | yes |
| c_konrad_wind | 0 | konrad | Two minutes. In this. / With the bags. / And now wind. | Two minutes. Get in this. / Take bags. Now wind. | yes |
| c_urien_call | 0 | urien | Please. You two. Please. / Don't go. I can't do stairs. | Please, you two, please. / Please stay. I can't climb. | yes |
| c_urien_plea | 0 | urien | Third floor. Like yours. / Lift broke on Tuesday. / Can't manage the stairs. | Third floor, like yours. / Lift broke Tue. Can't climb | yes |
| c_konrad_flat | 0 | konrad | And? Bags first. | And? / Bags first. | yes |
| c_urien_one_bag | 0 | urien | Just the one bag. / Her things. I can't / carry it alone. | Just the one bag, please. / Her things. Can't carry it. | yes |
| c_konrad_keys | 0 | konrad | Get in. We'll drive round. / It's blowing a gale. | Get in. We drive now. / Blowing a gale out there. | yes |
| c_quay_arrive | 0 | konrad | Southampton. Ten past four. / Told you it'd be wet. | Southampton. 10 past 4. / Told you this would be wet. | yes |
| c_quay_tuesday | 0 | konrad | Tuesday. Explains the rain. | Tuesday. Hence the rain. | yes |
| intro_wessex_approach_2 | 0 | konrad | Montefiore. Fourth block. / You are in the small room. | Montefiore. Block four. / Small room. You are in it. | yes |
| intro_wessex_approach_2 | 2 | konrad | I wrote the letter. I asked / for the small one. | Letter written. I asked for / the small one. | yes |
| intro_wessex_approach_3 | 1 | konrad | Your brother earned a first / from Cambridge by now. | Your brother earned a First / from Cambridge by now. | yes |
| intro_wessex_approach_3 | 2 | konrad | You won't be the second / disappointment here. / Not in this hall. | You will not be second / failure in this hall. | yes |
| intro_wessex_courtyard_1 | 1 | konrad | Eight hours a day. I will / be checking that watch. | Eight hours daily. I will / be on that watch. | yes |
| intro_wessex_courtyard_2 | 0 | konrad | You have a timetable. / I have seen it. | Stick to your timetable. / I have checked it. | yes |
| intro_wessex_courtyard_2 | 2 | konrad | Second year, you will have a / paper. Not a hope. A paper. | Second year, you will have / a paper. Not hope. A paper. | yes |
| intro_wessex_room_1 | 2 | konrad | The desk faces the wall. / It will not tempt you. | Desk faces the wall. / It won't tempt you. | yes |
| intro_wessex_room_2 | 1 | konrad | You can. You will not. / Not in my hall. | You can. You won't. / Not in my hall, ever. | yes |
| intro_wessex_room_3 | 0 | konrad | Every door in this place / opens to my key. | All doors in this place / open to my key. | yes |
| intro_wessex_room_3 | 2 | konrad | Do not embarrass me in front / of people who matter. | Do not shame me before / those who count. | yes |
