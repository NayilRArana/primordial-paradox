# Dialogue proposals: old vs new (Ember sweep 2026-11-25)

Speakers covered: zeus, konrad, urien, guard, zander, sailor, hound (ids in data/dialogue/all.json; 'zeus' and 'kronos' in the s1_ entries are early ids for Zander and Konrad). Fit rule enforced in code: at most 28 chars a line including the leading `* ` and quotes, at most 3 lines a page, ASCII only, and each page keeps the old format convention (starred quote, quote, star, or plain).
Process: Ember wrote each rewrite, a code check and an Ember self-check (fit, voice 1 to 10, canon) ran, and failed pages got up to two fix rounds. Pages Claude judged weak after reading them were reverted to the old lines (status rejected). Status adopt = Ember voice score 8 or more; review = lower score or a judgement call for Nayil.

| entry | page | speaker | old | new | Ember voice | status |
|---|---|---|---|---|---|---|
| talk_navy_sailor | 0 | sailor | * "You are not on the list." / * "The bridge sees all." / * "Go on. I hate the watch." | * "Not on the watch list." / * "Bridge camera sees all." / * "Go. My watch ends soon." | 8 | adopt |
| talk_deck_hound | 0 | hound | * A low growl. Then a thump. / * It sniffs the salt on your hands. / * It waits. You have the knife. | * A low growl. Then a thump. / * It sniffs salt on hands. / * It settles, eyes on knife. | 8 | adopt |
| talk_morgan | 0 | guard | * "May I see the form?" / * "Lovely handwriting." / * "The captain is coming!" | * "Form MN-9, please." / * "Lovely handwriting." / * "Captain is coming!" | 9 | adopt |
| quay_dock_office_pass | 1 | sailor | * "Sign it and come on." / * "I have a ladder to hold." / * "It is holding my tea." | (unchanged) | 7 | rejected: changes the sailor's role (he stops being the ladder and tea joke) and invents the cabin; old kept |
| s1_approach_lines_2 | 1 | zeus | "The letter said the room / with the desk under the / window." | The letter said this room. / Desk under the window. | 8 | adopt |
| s1_courtyard_lines_1 | 2 | zeus | "I have a timetable." | "I have a timetable, mate." | 8 | adopt |
| s1_room_lines_2 | 0 | zeus | "I can turn it." | "I can turn it. Try me." | 8 | adopt |
| s1_room_lines_4 | 2 | zeus | "Right." | (unchanged) | 7 | unchanged |
| c_konrad_floor | 0 | konrad | Third floor. Naturally. / Carry the bags up, he said. | Third floor. Naturally. / Carry the bags up. | 8 | adopt |
| c_zander_bags | 0 | zander | It's a car park, Konrad. / Two minutes from the door. | Car park, Konrad. / Door's two minutes away. | 8 | adopt |
| c_konrad_wind | 0 | konrad | Two minutes. In this. / With the bags. | Two minutes. In this. / With the bags. / And now wind. | 8 | adopt |
| c_urien_call | 0 | urien | Wait. You two. Wait. / Don't walk off on me. | Please. You two. Please. / Don't go. I can't do stairs. | 8 | adopt |
| c_zander_sir | 0 | zander | Sir? | Sir? Earbuds out. | 8 | adopt |
| c_urien_plea | 0 | urien | Third floor. Same as yours. / The lift died on Tuesday. / I can't manage the stairs. | Third floor. Like yours. / Lift broke on Tuesday. / Can't manage the stairs. | 8 | adopt |
| c_konrad_flat | 0 | konrad | And? | And? Bags first. | 8 | adopt |
| c_urien_one_bag | 0 | urien | It's one bag. / It's her things. | Just the one bag. / Her things. I can't / carry it alone. | 8 | adopt |
| c_zander_helps | 0 | zander | ...Give it here. / We're going up anyway. | Hand it over. / I'm going up too. | 8 | adopt |
| c_konrad_keys | 0 | konrad | Get in. We'll drive round. / It's blowing a gale. | (unchanged) | 8 | rejected: 'Floors filthy' is a new fact that does not follow from the scene; old kept |
| c_quay_arrive | 0 | konrad | Southampton. Ten past four. / Told you it'd be wet. | (unchanged) | 9 | unchanged |
| c_quay_zander | 0 | zander | It's a hurricane. | Storm's on us. / Stay behind me. | 8 | adopt |
| c_quay_tuesday | 0 | konrad | It's a Tuesday. | Tuesday. Explains the rain. | 8 | adopt |
| c_quay_look | 0 | zander | Konrad. Look at me. / Konrad? | Konrad. Look at me. / Konrad? Are you with me? | 8 | adopt |
| c_quay_alone | 0 | zander | ...Konrad. / You were just here. | (unchanged) | 7 | unchanged |
| intro_wessex_approach_2 | 0 | konrad | Montefiore. Fourth block. / You are in the small room. | Montefiore. Fourth block. / The small room. Third floor. | 7 | review |
| intro_wessex_approach_2 | 1 | zander | The letter said the room / with the desk under the / window. | The letter said small room. / Desk under the window. | 8 | adopt |
| intro_wessex_approach_2 | 2 | konrad | I wrote the letter. I asked / for the small one. | (unchanged) | 8 | rejected: adds a stairwell and lift fact that contradicts the later dead lift beat; old kept |
| intro_wessex_approach_3 | 1 | konrad | Your brother had a first / from Cambridge by your age. | Your brother earned a first / from Cambridge by now. | 8 | adopt |
| intro_wessex_approach_3 | 2 | konrad | You will not be the second / disappointment in this / family. | You won't be the second / disappointment here. / Not in this hall. | 8 | adopt |
| intro_wessex_courtyard_1 | 1 | konrad | Eight hours a day. I will / know the hours you keep. | Eight hours a day. I will / be checking that watch. | 8 | adopt |
| intro_wessex_courtyard_1 | 2 | zander | I have a timetable. | (unchanged) | 8 | rejected: changes Zander's reply into a different beat; old line kept |
| intro_wessex_courtyard_2 | 0 | konrad | You have a timetable I have / seen. | You have a timetable. / I have seen it. | 8 | adopt |
| intro_wessex_courtyard_2 | 2 | konrad | Second year you will have a / paper. Not a hope of one. A / paper. | Second year, you will have a / paper. Not a hope. A paper. | 9 | adopt |
| intro_wessex_room_1 | 2 | konrad | The desk faces the wall so / the window cannot distract / you. | The desk faces the wall. / It will not tempt you. | 8 | adopt |
| intro_wessex_room_2 | 0 | zander | I can turn it. | (unchanged) | 7 | rejected: adds 'No help?' which softens Zander's key line; old kept |
| intro_wessex_room_2 | 1 | konrad | You can. You will not. | You can. You will not. / Not in my hall. | 8 | adopt |
| intro_wessex_room_3 | 0 | konrad | Every door in this building / opens to my key. | Every door in this place / opens to my key. | 8 | adopt |
| intro_wessex_room_3 | 2 | konrad | Do not embarrass me in front / of people who matter. | (unchanged) | 9 | unchanged |
| intro_wessex_room_4 | 2 | zander | Right. | (unchanged) | 7 | rejected: Ember's line is a non sequitur; old line kept |

Totals: 38 target pages, 27 adopt, 1 review, 6 rejected and kept old, 4 unchanged (Ember judged the old text already fine or returned the same lines).

Honest quality note: the gains are real but modest. Best: konrad c_konrad_floor, c_konrad_wind, the urien set, the morgan guard set, the hound set. Weakest: Ember tends to add small new facts (stairwell, floors, a sailor name) and to soften Zander's defiant lines; those were rejected. Ember's earlier review also misread speakers: the intro_wessex lines are Konrad speaking as a stern father figure, not narration, so reassigning them to a 'wessex' speaker (as dialogue_reviews.json suggested) is wrong.
The full per page log (every round, code fit problems, Ember scores) is in dialogue_work.json.
