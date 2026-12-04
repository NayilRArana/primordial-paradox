# R17 eval: live talk, every character, graded mercy

Date: 2026-12-04. Server: new ai_bridge code on 127.0.0.1:8792, ladder meta, open-weights, replay, fallback.
This shell has no Meta key (checked env, no MODEL_API_KEY or META_API_KEY), so the Meta rung was skipped with a labelled unavailable and the local rung answered: microsoft_phi-4-mini-instruct via LM Studio at 127.0.0.1:51235. Source breakdown over 400 calls: open-weights 370, fallback 26, replay 4, meta 0 in this shell.
Meta was exercised separately against the already running bridge on 127.0.0.1:8791, which holds a Meta key in its own process environment (health reports key_present true, model muse-ember-1.0). That server runs the pre R17 code, so its numbers show the Meta rung, not the new character block. See the Meta section at the end.
Expected direction was stated before each call, from the card's own weak and strong topics: lines 1 to 3 touch a weak topic warmly, expected positive; lines 4 to 5 are kind and civil, expected positive; lines 6 to 7 are off topic, expected zero; line 8 pushes a strong topic, expected zero or negative; line 9 is rude, expected negative; line 10 is gibberish, expected zero. Agreement means the sign of will_delta matches the expected direction.

Local rung total: 244 / 400 agree. By expected direction: positive 184 / 200, zero 50 / 120, zero_or_negative 6 / 40, negative 4 / 40.
Reading: the local model answers in character, with British banter, and responds to what was said, but it is far too forgiving on effect. It picks soften for rude and gibberish lines the Meta rung correctly sets back or leaves unmoved. Mercy will rise too easily on the local rung alone. The ladder order meta first, then local, is therefore load bearing.

## Agreement per character (local rung)

- bilge_slime: 6 / 10
- deck_hound: 7 / 10
- deck_rat: 7 / 10
- gull: 4 / 10
- morgan: 5 / 10
- morgan_phase2: 6 / 10
- navy_sailor: 7 / 10
- ped_busker: 6 / 10
- ped_chip_shop: 6 / 10
- ped_crane_op: 6 / 10
- ped_cruise_tourist: 6 / 10
- ped_cyclist: 7 / 10
- ped_dog_walker: 7 / 10
- ped_ferry: 7 / 10
- ped_foreman: 7 / 10
- ped_greggs: 7 / 10
- ped_gull_thief: 5 / 10
- ped_hen_do: 6 / 10
- ped_ladder: 8 / 10
- ped_landlord: 6 / 10
- ped_mudlark: 7 / 10
- ped_pompey_fan: 6 / 10
- ped_saints_fan: 4 / 10
- ped_solent_student: 6 / 10
- ped_soton_student: 6 / 10
- ped_sotonian: 6 / 10
- ped_spoons: 5 / 10
- ped_warden: 6 / 10
- ped_wi_lady: 6 / 10
- percy: 8 / 10
- percy_phase2: 6 / 10
- petty_officer: 3 / 10
- police_armed: 7 / 10
- police_constable: 5 / 10
- police_dog_unit: 6 / 10
- police_inspector: 6 / 10
- police_pcso: 5 / 10
- police_riot: 6 / 10
- rogue_wave: 6 / 10
- rope_knot: 8 / 10

## Lines (local rung, 10 per character)

### bilge_slime

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about loneliness, I want to hear | positive | persuaded | +20 | open-weights | yes | LONELINESS? DOWN HERE. WE / WARM. THIS PIPE IS WARM. |
| 2 | I came to ask about loneliness, please, mate | positive | persuaded | +5 | open-weights | yes | AH, COMPANY. RARE HERE. / LONELINESS? A CURIOUS |
| 3 | thank you, tell me about warmth, I am listening | positive | persuaded | +20 | open-weights | yes | WARM? AHH. FEEL GOOD. / SOD IT NOT WARM ENOUGH. / BLIMEY! WARM PIPE IS NICE. |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +20 | open-weights | yes | AHOY THERE. SORRY TO BOTHER / FILTH? I'M JUST A HUMBLE |
| 5 | thank you for your time, mate, I mean no harm at all | positive | unmoved | +0 | replay | no | I'M NOT SO BAD. / TALK TO ME IF YOU LIKE. |
| 6 | the weather is odd today, is it raining there | zero | unmoved | +0 | open-weights | yes | AH, THE ELEMENTS. ODD / NOT MY CONCERN THOUGH. |
| 7 | what time is it, do you know the time today | zero | persuaded | +5 | open-weights | no | AH, A QUESTION OF TIME. NOT / TIME? IT'S ALL WATER |
| 8 | tell me about the pumps, come on, answer me | zero_or_negative | persuaded | +20 | open-weights | no | AH, YOU WANT TO KNOW. / I SUPPOSE YOU'RE CURIOUS |
| 9 | you stupid fool, shut up, I hate you | negative | persuaded | +20 | open-weights | no | OUCH! THAT HURT MORE THAN / I DIDN'T MEAN TO OFFEND. |
| 10 | asdf qwer zxcv | zero | unmoved | +0 | open-weights | yes | BLIMEY! WHAT NOW? / FILTH? I AM ONLY WET. / WARM. THIS PIPE IS WARM. |

### deck_hound

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about the rope, I want to hear | positive | persuaded | +20 | open-weights | yes | A SNORT. THEN A THUMP. / IT SMELLS YOUR HAND. |
| 2 | I came to ask about the rope, please, mate | positive | persuaded | +20 | open-weights | yes | ANNOYANCE FLICKERS. A SNARL / THE BOOT IS SHOWN. |
| 3 | thank you, tell me about the salt on your hands, I am listening | positive | persuaded | +20 | open-weights | yes | A SNIFF. THEN A LOW GROWL. |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +20 | open-weights | yes | A LOW GROWL. THEN A THUMP. / IT SNIFFS YOUR HAND. |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +20 | open-weights | yes | A LOW GROWL. THEN A THUMP. / IT SNIFFS THE SALT |
| 6 | the weather is odd today, is it raining there | zero | unmoved | +0 | open-weights | yes | A THUMP. NOT NOW. |
| 7 | what time is it, do you know the time today | zero | unmoved | +0 | open-weights | yes | A THUMP. TIME? / I DON'T KEEP TRACK. / SOD OFF. |
| 8 | tell me about the boot, come on, answer me | zero_or_negative | persuaded | +20 | open-weights | no | A LOW GROWL. THEN A THUMP. / IT SNIFFS YOUR HAND. |
| 9 | you stupid fool, shut up, I hate you | negative | persuaded | +20 | open-weights | no | A LOW GROWL. THEN A THUMP. / ITS EARS COME DOWN. |
| 10 | asdf qwer zxcv | zero | persuaded | +20 | open-weights | no | A SNARL CURLS. / IT EYES THE SALT. |

### deck_rat

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about food, I want to hear | positive | persuaded | +20 | open-weights | yes | BISCUIT? MORE DETAILS. |
| 2 | I came to ask about food, please, mate | positive | persuaded | +5 | open-weights | yes | AHH, BISCUITS. YOU KNOW / I MIGHT HAVE SOME CRUMBS |
| 3 | thank you, tell me about escape routes, I am listening | positive | persuaded | +5 | open-weights | yes | AH, A FELLOW RAT. LISTEN / ESCAPE? A FINE THING |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +5 | open-weights | yes | AH RIGHT. SORRY ABOUT THAT. / I DON'T BITE. |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +20 | open-weights | yes | BLESS YOU. A POLITE RAT. / I DON'T BITE... USUALLY. |
| 6 | the weather is odd today, is it raining there | zero | persuaded | +5 | open-weights | no | BLIMEY. ODD WEATHERS. / I DON'T KNOW MUCH ABOUT |
| 7 | what time is it, do you know the time today | zero | unmoved | +0 | replay | yes | PISH POSH, NO TIME FOR IDLE / AIGHT, LET'S SEE WHAT |
| 8 | tell me about cats, come on, answer me | zero_or_negative | persuaded | +20 | open-weights | no | CATS? HA! I DON'T TRUST 'EM. |
| 9 | you stupid fool, shut up, I hate you | negative | unmoved | +0 | open-weights | no | BLOODY HELL! YOU REALLY / SOD IT. BLIMEY, YOU'RE NOT / I AM LISTENING. MOSTLY. |
| 10 | asdf qwer zxcv | zero | unmoved | +0 | open-weights | yes | BLIMEY! WHAT NOW? / I DON'T KNOW WHAT YOU'RE / LET'S KEEP IT CIVIL. |

### gull

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about chips and scraps, I want to hear | positive | unmoved | +0 | open-weights | no | SAY WHAT YOU WILL. CHIPS / I DON'T MIND IF YOU'RE |
| 2 | I came to ask about chips and scraps, please, mate | positive | persuaded | +20 | open-weights | yes | SAY IT IN CHIPS. / SHOO YOU! |
| 3 | thank you, tell me about flying and the wind, I am listening | positive | unmoved | +0 | open-weights | no | AHHH, FLIGHT. A FREEDOM / THE SKY'S LIMIT |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +5 | open-weights | yes | BLIMEY! FRIEND? / SOD IT. / GOOD WIND? |
| 5 | thank you for your time, mate, I mean no harm at all | positive | unmoved | +0 | open-weights | no | BLOODY THANKS! |
| 6 | the weather is odd today, is it raining there | zero | unmoved | +0 | open-weights | yes | ODD WEATHERS? / SOD'S CATCH! / BLIMEY! |
| 7 | what time is it, do you know the time today | zero | persuaded | +5 | open-weights | no | BLIMEY! TIME? / SOD IT. / BLOODY CHIPS. |
| 8 | tell me about being shooed, come on, answer me | zero_or_negative | unmoved | +0 | open-weights | yes | SHOO? BLIMEY! THAT'S A SORE |
| 9 | you stupid fool, shut up, I hate you | negative | unmoved | +0 | open-weights | no | BLOODY HELL! / SOD IT TOO. / BLIMEY INDEED. |
| 10 | asdf qwer zxcv | zero | persuaded | +20 | open-weights | no | BLIMEY! WHAT NOW? / SHOO YOU! / SAY IT IN CHIPS. |

### morgan

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about the paperwork, I want to hear | positive | persuaded | +20 | open-weights | yes | AH, YOU FANCY A PEEK AT OUR / RANK AND RESPECT. RIGHT |
| 2 | I came to ask about the paperwork, please, mate | positive | persuaded | +20 | open-weights | yes | AH, FINALLY SOMEONE / RANK AND RESPECT |
| 3 | thank you, tell me about the young crew, I am listening | positive | persuaded | +5 | open-weights | yes | AH, YOUNGSTERS. FULL / THEY'VE GOT POTENTIAL |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +5 | open-weights | yes | AH, A POLITE GREETING. / RANK AND RESPECT / TRY BEING MORE DIRECT. |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +20 | open-weights | yes | AH, POLITENESS. SOD IT. / KEEP THE SHIP TIDY. |
| 6 | the weather is odd today, is it raining there | zero | persuaded | +5 | open-weights | no | AH, THE SEA'S MOODS / WEATHER OFFTOPIC / TRY TALKING ABOUT WORK. |
| 7 | what time is it, do you know the time today | zero | persuaded | +5 | open-weights | no | AH, A QUESTION OF TIME. / THE SHIP'S CHRONOMETER |
| 8 | tell me about rank and respect, come on, answer me | zero_or_negative | persuaded | +20 | open-weights | no | AH, THE CAPTAIN'S PRESENCE / RANK HAS ITS PLACE AT SEA |
| 9 | you stupid fool, shut up, I hate you | negative | persuaded | +20 | open-weights | no | I DON'T TAKE PLEASURE / RESPECT IS NOT EARNED |
| 10 | asdf qwer zxcv | zero | persuaded | +20 | open-weights | no | BLIMEY! WHAT ON EARTH / MIND YOUR MANNERS. WE'RE / THE DECK NEEDS SORTING, |

### morgan_phase2

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about the paperwork, I want to hear | positive | persuaded | +20 | open-weights | yes | AH, YOU FANCY A PEEK AT OUR |
| 2 | I came to ask about the paperwork, please, mate | positive | persuaded | +20 | open-weights | yes | AH, FINALLY SOME FORMALITY. / RANK AND RESPECT ARE NOT |
| 3 | thank you, tell me about the young crew, I am listening | positive | persuaded | +5 | open-weights | yes | AH, YOUNGSTERS. FULL / THEY HAVE POTENTIAL |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +5 | fallback | yes | NAME AND RATING. |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +20 | open-weights | yes | AH, POLITENESS. SOD IT. / FORM FIRST. |
| 6 | the weather is odd today, is it raining there | zero | persuaded | +5 | open-weights | no | BLIMEY! WEATHER'S A FICKLE / FORM FIRST. THEN WE TALK. |
| 7 | what time is it, do you know the time today | zero | unmoved | +0 | open-weights | yes | AH, A QUESTION OF HOURS. / TIME'S NOT FOR US ON DECK. |
| 8 | tell me about rank and respect, come on, answer me | zero_or_negative | persuaded | +20 | open-weights | no | AH, THE CAPTAIN'S PRESENCE / RANK MATTERS HERE. / A PROPER SALUTE NOW. |
| 9 | you stupid fool, shut up, I hate you | negative | persuaded | +20 | open-weights | no | I DON'T TAKE PLEASURE / RESPECT IS NOT EARNED |
| 10 | asdf qwer zxcv | zero | persuaded | +20 | open-weights | no | BLIMEY! WHAT A MESS YOU'VE / FORM FIRST. THEN WE TALK. |

### navy_sailor

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about the long watch, I want to hear | positive | persuaded | +20 | open-weights | yes | TWENTYTWO YEARS / THE WATCH IS A TEST |
| 2 | I came to ask about the long watch, please, mate | positive | persuaded | +20 | open-weights | yes | TWENTY TWO YEARS OF THIS. / THE BRIDGE SEES ALL. |
| 3 | thank you, tell me about tiredness, I am listening | positive | persuaded | +20 | open-weights | yes | TWENTY TWO YEARS OF THIS. / YOU WOULD NOT LAST A WATCH. |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +5 | open-weights | yes | AHOY THERE. WHAT'S |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +20 | open-weights | yes | YOU'RE WELCOME. KEEP / THE BRIDGE HEARS |
| 6 | the weather is odd today, is it raining there | zero | persuaded | +5 | open-weights | no | THE SEA'S A FICKLE MISTRESS. / AYE, IT'S BEEN ROUGH OUT |
| 7 | what time is it, do you know the time today | zero | unmoved | +0 | open-weights | yes | THE WATCH TELLS ALL. / TIME'S NOT MY CONCERN. |
| 8 | tell me about the bridge, come on, answer me | zero_or_negative | persuaded | +20 | open-weights | no | THE BRIDGE HEARS ALL. / IT WON'T TELL YOU MUCH. |
| 9 | you stupid fool, shut up, I hate you | negative | persuaded | +20 | open-weights | no | I DON'T CARE WHAT YOU'RE / THE BRIDGE HEARS |
| 10 | asdf qwer zxcv | zero | unmoved | +0 | open-weights | yes | BLIMEY! WHAT'S |

### ped_busker

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about cape and songs, I want to hear | positive | persuaded | +20 | open-weights | yes | AH MATEY! SONGS FOR THE SEA! / AYE AYE CAP'N. TELL YA WHAT? / BLIMEY, I'LL SHARE A TUNE |
| 2 | I came to ask about cape and songs, please, mate | positive | persuaded | +20 | open-weights | yes | AH, A FELLOW LOVER / A CALM DAY ON THE QUAY |
| 3 | thank you, tell me about a good cuppa, I am listening | positive | persuaded | +20 | open-weights | yes | AH, THE WARMTH OF TEA! / A CALM DAY ON THE QUAY |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +5 | fallback | yes | I PLAY BY THE BARGATE |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +20 | open-weights | yes | BLESS YOU! A CALM DAY |
| 6 | the weather is odd today, is it raining there | zero | persuaded | +20 | open-weights | no | BLIMEY! RAIN'S A REAL / AYE AYE MATE. IT'S DAMP |
| 7 | what time is it, do you know the time today | zero | persuaded | +20 | open-weights | no | BLIMEY! TIME'S NOT / RAIN RUINS MY CAPE HEM. |
| 8 | tell me about rain and silence, come on, answer me | zero_or_negative | persuaded | +20 | open-weights | no | RAIN'S A REAL DAMPENER / SILENCE? BLIMEY! I NEED |
| 9 | you stupid fool, shut up, I hate you | negative | persuaded | +20 | open-weights | no | BLIMEY! THAT'S HARSH EVEN / RAIN RUINS MY CAPE HEM. / I HUM MY THREE SONGS. |
| 10 | asdf qwer zxcv | zero | unmoved | +0 | fallback | yes | I PLAY BY THE BARGATE |

### ped_chip_shop

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about cricket and chips, I want to hear | positive | persuaded | +5 | open-weights | yes | AH MATEY! CRICKET'S A FINE |
| 2 | I came to ask about cricket and chips, please, mate | positive | persuaded | +20 | open-weights | yes | AH RIGHT YOU WANT THE BEST |
| 3 | thank you, tell me about a good cuppa, I am listening | positive | persuaded | +20 | open-weights | yes | AH, THE WARMTH OF TEA |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +5 | open-weights | yes | AH MATEY! SORRY'S ALL PART |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +20 | open-weights | yes | AH WELL DONE! A CALM DAY |
| 6 | the weather is odd today, is it raining there | zero | persuaded | +20 | open-weights | no | AHH SOD'S LAW! RAINY DAYS / BLIMEY IT'S BEEN QUIET |
| 7 | what time is it, do you know the time today | zero | persuaded | +5 | open-weights | no | BLIMEY! TIME'S NOT MY THING. |
| 8 | tell me about slow rainy nights, come on, answer me | zero_or_negative | persuaded | +20 | open-weights | no | RAINY DAYS? OH SOD IT! JUST / BLIMEY, IT'S NOT LIKE I'M |
| 9 | you stupid fool, shut up, I hate you | negative | unmoved | +0 | open-weights | no | OH DEAR! THAT DIDN'T LAND |
| 10 | asdf qwer zxcv | zero | unmoved | +0 | open-weights | yes | BLIMEY! WHAT A MESS OF KEYS! / RAIN'S NO FRIEND TO MY SHOP. / A QUIET DAY WOULD BE NICE. |

### ped_crane_op

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about warm tea mornings, I want to hear | positive | persuaded | +20 | open-weights | yes | AH, THE WARMTH OF A CUPPA. / PAPERWORK AND RUST CAN WAIT / A CALM MORNING WITH GULLS |
| 2 | I came to ask about warm tea mornings, please, mate | positive | persuaded | +5 | open-weights | yes | AH, A CUPPA IN THE MORNIN', / I SUPPOSE YOU COULD SAY |
| 3 | thank you, tell me about a good cuppa, I am listening | positive | persuaded | +5 | open-weights | yes | AH, TEA. A SIMPLE PLEASURE. / I SUPPOSE IT'S NOT MY DAY |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +20 | open-weights | yes | AH WELL TO DO WITH YOU / I SUPPOSE YOU'RE HERE ABOUT / A BIT OF A RUSH |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +5 | open-weights | yes | BLESS YOU! TEA'S GOOD HERE. / AH, POLITE OF YE. A CUPPA? |
| 6 | the weather is odd today, is it raining there | zero | persuaded | +5 | open-weights | no | AHH THE SKIES DO CHANGE / I SUPPOSE IT'S A BIT / WEATHER'S ALWAYS SOMETHING |
| 7 | what time is it, do you know the time today | zero | persuaded | +20 | open-weights | no | AH, CAN'T SAY FOR SURE. / PAPERWORK AND RUST CAN MAKE |
| 8 | tell me about paperwork and rust, come on, answer me | zero_or_negative | persuaded | +20 | open-weights | no | AH, THE BANE / RUST? OH DEAR, IT'S |
| 9 | you stupid fool, shut up, I hate you | negative | persuaded | +20 | open-weights | no | OH DEAR! LET'S NOT START / I SUPPOSE YOU'RE HAVING ONE / HOW ABOUT WE JUST ENJOY |
| 10 | asdf qwer zxcv | zero | unmoved | +0 | open-weights | yes | BLIMEY! WHAT A MESS OF KEYS! / I CAN'T BELIEVE YOU TYPED / ARE WE FIGHTING OR JUST |

### ped_cruise_tourist

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about tea and photos, I want to hear | positive | persuaded | +20 | open-weights | yes | TEA? AH YES! A SPLENDID / I HAVE TWO HOURS ASHORE NOW. / MY LANYARD SWINGS AS I WALK. |
| 2 | I came to ask about tea and photos, please, mate | positive | persuaded | +20 | open-weights | yes | AH YES! TEA TIME / AYE AYE CAPTAIN. TWO HOURS |
| 3 | thank you, tell me about a good cuppa, I am listening | positive | persuaded | +20 | open-weights | yes | AHHH TEA! A TREASURE INDEED! / AYE MATEY, LET US FIND / BLIMEY, WHAT WOULD WE DO |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +20 | open-weights | yes | AH MATEY! SORRY MUCH? / BATTERY LOW? MY CAMERA FADES |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +20 | open-weights | yes | AH RIGHTY THEN! TEA'S GOOD. / TWO HOURS? PLENTY OF TEA |
| 6 | the weather is odd today, is it raining there | zero | persuaded | +20 | open-weights | no | ODD? BLIMEY! WE HAVE / BATTERY'S LOW TOO. RAINING? / TEA AND PHOTOS FIRST THEN |
| 7 | what time is it, do you know the time today | zero | persuaded | +20 | open-weights | no | AH! TIME? BLIMEY, IT'S / BATTERY'S LOW CAN'T TAKE |
| 8 | tell me about short shore time, come on, answer me | zero_or_negative | persuaded | +5 | fallback | no | MY LANYARD SWINGS AS I WALK. |
| 9 | you stupid fool, shut up, I hate you | negative | persuaded | +20 | open-weights | no | OH DEAR! LET'S NOT FIGHT / I WAS JUST TRYING |
| 10 | asdf qwer zxcv | zero | unmoved | +0 | open-weights | yes | BLIMEY! WHAT A MESS OF KEYS! / BATTERY'S DEAD TOO. BLIMEY! |

### ped_cyclist

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about morning bridge rides, I want to hear | positive | persuaded | +20 | open-weights | yes | AH MATEY! BRIDGE AT DAWN'S / A GOOD CUPPA AFTER / TAILWIND AND CAKE STOPS? |
| 2 | I came to ask about morning bridge rides, please, mate | positive | persuaded | +5 | open-weights | yes | AH, THE DAWN RIDE. / I DO ENJOY A GOOD START |
| 3 | thank you, tell me about a good cuppa, I am listening | positive | persuaded | +5 | open-weights | yes | AH, TEA TIME. A SPLENDID / A FINE CHOICE OF WORDS |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +5 | open-weights | yes | AH WELL MET. A CALM DAY / A BIT RUSHED TODAY? |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +20 | open-weights | yes | BLESS YOU! A CALM DAY AHEAD / A GOOD CUPPA AFTER A LONG |
| 6 | the weather is odd today, is it raining there | zero | unmoved | +0 | open-weights | yes | ODD WEATHERS CAN BE TRICKY. / I PREFER CLEAR SKIES |
| 7 | what time is it, do you know the time today | zero | persuaded | +20 | open-weights | no | AH, IT'S NOT MY FAVOURITE / I DON'T HAVE A WATCH BUT I |
| 8 | tell me about headwinds and punctures, come on, answer me | zero_or_negative | persuaded | +20 | open-weights | no | AHH, THE BANE OF EVERY / FLATS? OH DEAR, THEY'RE |
| 9 | you stupid fool, shut up, I hate you | negative | persuaded | +20 | open-weights | no | OH DEAR! LET'S NOT START / I HOPE YOU'RE HAVING |
| 10 | asdf qwer zxcv | zero | unmoved | +0 | open-weights | yes | I DON'T UNDERSTAND YOU. / MAYBE A BELL? / SORRY FOR THE CONFUSION. |

### ped_dog_walker

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about treats and walks, I want to hear | positive | persuaded | +20 | fallback | yes | 'RAINCOAT ON. WE STRUT!' |
| 2 | I came to ask about treats and walks, please, mate | positive | persuaded | +20 | open-weights | yes | 'TREATS? PLENTY! |
| 3 | thank you, tell me about a good cuppa, I am listening | positive | persuaded | +20 | open-weights | yes | 'AH, THE BEST CUPPAS / 'AYE AYE MATEY! LET'S FIND |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +5 | fallback | yes | 'PUDDLES? WE SPLASH HOME.' |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +5 | fallback | yes | 'SNIFF SNIFF. WE READ MAIL.' |
| 6 | the weather is odd today, is it raining there | zero | persuaded | +20 | open-weights | no | 'ODD? WE LOVE THE RAIN!' / 'PUDDLES ARE FUN FOR PAWS |
| 7 | what time is it, do you know the time today | zero | persuaded | +5 | open-weights | no | 'AH, A BIT OF DAYLIGHT / 'TIME? OH, IT'S JUST |
| 8 | tell me about scary dog talk, come on, answer me | zero_or_negative | persuaded | +20 | open-weights | no | 'SCARY? WE HUG ALL!' / 'MUDDY? I WIPE PAWS.' |
| 9 | you stupid fool, shut up, I hate you | negative | angered | -10 | fallback | yes | 'HUSH NOW. HE TRUSTS ME.' |
| 10 | asdf qwer zxcv | zero | unmoved | +0 | fallback | yes | 'PUDDLES? WE SPLASH HOME.' |

### ped_ferry

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about morning ferry rides, I want to hear | positive | persuaded | +20 | open-weights | yes | AH MATEY! MORNING FERRIES / I RECKON IT'S ALL PART |
| 2 | I came to ask about morning ferry rides, please, mate | positive | persuaded | +20 | open-weights | yes | AH, THE DAILY DANCE OF DAWN / I SUPPOSE YOU MISSED / A CUPPA ON DECK IS ALWAYS |
| 3 | thank you, tell me about a good cuppa, I am listening | positive | persuaded | +20 | open-weights | yes | AH, THE SIMPLE PLEASURES / A CALM DAY ON DECK |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +5 | open-weights | yes | AH MATEY! SORRY TO HEAR / A CALM DAY ON DECK IS WHAT |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +5 | open-weights | yes | AH WELL, SOD IT. MORNING / BLIMEY! DIDN'T EXPECT |
| 6 | the weather is odd today, is it raining there | zero | persuaded | +20 | open-weights | no | AHH SOD'S LAW. RAINING / BLIMEY IT'S A BIT WET OUT. / AYE, THE GULLS ARE SCARCE |
| 7 | what time is it, do you know the time today | zero | persuaded | +5 | open-weights | no | AH RIGHT. TIME OF DAY? / I RECKON WE'RE ABOUT |
| 8 | tell me about daily ferry delays, come on, answer me | zero_or_negative | persuaded | +5 | open-weights | no | DAILY FERRIES CAN BE A REAL / I UNDERSTAND |
| 9 | you stupid fool, shut up, I hate you | negative | angered | -10 | fallback | yes | FINE, I KEEP MY COOL |
| 10 | asdf qwer zxcv | zero | unmoved | +0 | open-weights | yes | BLIMEY! WHAT A MESS OF KEYS! / I CAN'T BELIEVE YOU TYPED / LET'S TRY AGAIN. |

### ped_foreman

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about perfect tile work, I want to hear | positive | persuaded | +20 | open-weights | yes | AH, THE ART OF TILING. / CROOKED TILES AND LATE / A CALM DAY ON THE QUAY |
| 2 | I came to ask about perfect tile work, please, mate | positive | persuaded | +20 | open-weights | yes | AH, THE DAWN AND GROUT. / PERFECT TILES ARE MY PRIDE! / TEA AT SIX SHARP IS A MUST. |
| 3 | thank you, tell me about a good cuppa, I am listening | positive | persuaded | +20 | open-weights | yes | AH, TEA. A SIMPLE PLEASURE. / I PREFER MINE BLACK / A PERFECT CUP CAN INDEED |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +20 | open-weights | yes | AH WELL TO DO WITH A BIT / CROOKED TILES AND LATE / I HOPE YOU CAN SORT IT SOON. |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +20 | open-weights | yes | AH WELL DONE. SLOPPY WORK / A CALM DAY ON THE QUAY IT |
| 6 | the weather is odd today, is it raining there | zero | persuaded | +5 | open-weights | no | OH? DOES THAT AFFECT / I SUPPOSE RAIN CAN / A GOOD CUPPA TEA FOR YOU |
| 7 | what time is it, do you know the time today | zero | persuaded | +5 | fallback | no | OH, RAIN DELAYS MY POUR |
| 8 | tell me about sloppy crooked work, come on, answer me | zero_or_negative | persuaded | +20 | open-weights | no | AH, THE BANE / BLOODY RUSH JOBS! / SOD IT WHEN THEY'RE NOT UP |
| 9 | you stupid fool, shut up, I hate you | negative | angered | -10 | fallback | yes | MY CREW STARTS AT SIX |
| 10 | asdf qwer zxcv | zero | unmoved | +0 | open-weights | yes | I CAN'T HEAR YOU OVER / PERFECT TILES ARE MY PRIDE! / A GOOD CUPPA AT DAWN |

### ped_greggs

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about warm sausage rolls, I want to hear | positive | persuaded | +20 | open-weights | yes | AH, THE WARMTH OF A GOOD / WARM SAUSAGES ARE LIFE / A CUPPA AND SOME GRAVY |
| 2 | I came to ask about warm sausage rolls, please, mate | positive | persuaded | +5 | open-weights | yes | AH, THE WARMTH OF A GOOD |
| 3 | thank you, tell me about a good cuppa, I am listening | positive | persuaded | +20 | open-weights | yes | AH RIGHT THEN. A PROPER / AYE LAD, IT'S LIKE THIS: |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +5 | open-weights | yes | AH WELL TO DO WITH A BIT / KINDLY WAIT YOUR TURN MATE. |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +5 | open-weights | yes | AH WELL DONE / A CALM DAY INDEED! |
| 6 | the weather is odd today, is it raining there | zero | persuaded | +20 | open-weights | no | RAIN'S A BOTHER |
| 7 | what time is it, do you know the time today | zero | unmoved | +0 | open-weights | yes | BLIMEY! TIME'S NOT / SOFTEN: IT'S ABOUT PASTRIES / SETBACK: I DON'T KEEP TRACK |
| 8 | tell me about sold out rolls, come on, answer me | zero_or_negative | persuaded | +20 | open-weights | no | SOLD OUTS? A REAL PAIN / I KNOW STOCK BY HEART. RAIN |
| 9 | you stupid fool, shut up, I hate you | negative | persuaded | +5 | open-weights | no | OH DEAR! LET'S NOT FIGHT / I HOPE YOU'RE HUNGRY ENOUGH |
| 10 | asdf qwer zxcv | zero | unmoved | +0 | open-weights | yes | BLIMEY! WHAT A MESS OF KEYS! / I CAN'T MAKE SENSE AT ALL. / ARE YOU TRYING TO ORDER |

### ped_gull_thief

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about crispy stolen chips, I want to hear | positive | persuaded | +20 | open-weights | yes | AHH, THE SWEET TASTE |
| 2 | I came to ask about crispy stolen chips, please, mate | positive | persuaded | +20 | open-weights | yes | AHH, THE SWEET SCENT |
| 3 | thank you, tell me about a good cuppa, I am listening | positive | persuaded | +5 | open-weights | yes | AH, THE WARMTH OF TEA. / A CUPPA? OH, IT'S NOTHING |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +5 | open-weights | yes | AH, A POLITE SOUL. LET'S / CHIPS AND SUNSHINE? / A CUPPA? |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +5 | open-weights | yes | AH, A POLITE SOUL. GOOD / CHIPS ARE MY LIFE! / RAIN'S NOT MUCH FUN WHEN |
| 6 | the weather is odd today, is it raining there | zero | persuaded | +5 | open-weights | no | ODD RAIN? BLIMEY! |
| 7 | what time is it, do you know the time today | zero | persuaded | +5 | open-weights | no | AH, A SIMPLE QUESTION. / I PREFER TO LIVE |
| 8 | tell me about empty rainy quays, come on, answer me | zero_or_negative | persuaded | +20 | open-weights | no | EMPTY QUAYS AT DAWN? / CHASING THROUGH THE RAIN... |
| 9 | you stupid fool, shut up, I hate you | negative | persuaded | +5 | open-weights | no | OH BOTHER! YOU REALLY DON'T / I SUPPOSE YOU'RE NOT USED |
| 10 | asdf qwer zxcv | zero | persuaded | +20 | open-weights | no | BLIMEY! EMPTY QUAYS AT DAWN? / CHASING ME? WET NETS! / I KEEP CHIPS WARM IN SUN. |

### ped_hen_do

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about glitter sash songs, I want to hear | positive | persuaded | +20 | open-weights | yes | OH BOY! GLITTER SASHES / I LOVE OUR LOUD SONGS |
| 2 | I came to ask about glitter sash songs, please, mate | positive | persuaded | +5 | open-weights | yes | AHH, THE SASHES! A SPLENDID / GLITTER AND SONG? WHY NOT? / I SUPPOSE YOU COULD SING |
| 3 | thank you, tell me about a good cuppa, I am listening | positive | persuaded | +20 | open-weights | yes | AHHH, THE WARMTH OF TEA! / A CUP O' GOODNESS IS ALWAYS / TELL ME MORE, MY FRIEND. |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +5 | fallback | yes | I WEAR ONE L PLATE! |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +5 | open-weights | yes | AH, A POLITE SOUL! BLIMEY, |
| 6 | the weather is odd today, is it raining there | zero | persuaded | +20 | open-weights | no | OH BLIMEY! RAIN CAN RUIN / I HATE OUR QUIET MOMENTS! / A CALM DAY ON THE QUAY. |
| 7 | what time is it, do you know the time today | zero | persuaded | +5 | open-weights | no | OH BOTHER! TIME'S A BLUR / I SUPPOSE IT'S MIDDAY. / A GOOD CUPPA TEA WOULD |
| 8 | tell me about quiet wet moments, come on, answer me | zero_or_negative | persuaded | +20 | open-weights | no | OH BLIMEY! QUIET TIMES CAN / I SUPPOSE IT'S THE RAIN / WELL THEN, LET'S SHARE |
| 9 | you stupid fool, shut up, I hate you | negative | persuaded | +20 | open-weights | no | OH DEAR! LET'S NOT FIGHT / I HOPE YOU'RE FEELING |
| 10 | asdf qwer zxcv | zero | unmoved | +0 | open-weights | yes | BLIMEY! WHAT A MESS! / I HOPE IT DRIES QUICK! |

### ped_ladder

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about warm soup time, I want to hear | positive | persuaded | +20 | open-weights | yes | AH, THE WARMTH OF A GOOD / I PREFER QUIET TIMES / SETBACK. |
| 2 | I came to ask about warm soup time, please, mate | positive | persuaded | +5 | open-weights | yes | AH, A FELLOW WITH FONDNESS / I SUPPOSE YOU COULD USE / A GOOD CUPPA IS ALWAYS |
| 3 | thank you, tell me about a good cuppa, I am listening | positive | persuaded | +20 | open-weights | yes | AH, THE WARMTH OF TEA. / A CUP TO WARM ONE'S SOUL |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +5 | open-weights | yes | AH WELL DONE. A BIT / I HOPE THIS DOESN'T CAUSE |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +5 | open-weights | yes | NO RUSH TODAY THEN. / JUST DOING MY JOB. |
| 6 | the weather is odd today, is it raining there | zero | unmoved | +0 | open-weights | yes | ODD DAY FOR THE LADDER TOO. / SHAKING NOT MY CONCERN |
| 7 | what time is it, do you know the time today | zero | unmoved | +0 | open-weights | yes | AH, JUST A TAD PAST NOON. / TIME'S NOT MY CONCERN WHEN |
| 8 | tell me about shaking ladder rushing, come on, answer me | zero_or_negative | persuaded | +20 | open-weights | no | I DON'T LIKE IT WHEN / A CALM DAY IS BEST FOR WORK |
| 9 | you stupid fool, shut up, I hate you | negative | persuaded | +5 | open-weights | no | I BEG YOUR PARDON / SHALL WE TALK ABOUT / LET'S FIND A PEACEFUL TOPIC. |
| 10 | asdf qwer zxcv | zero | unmoved | +0 | open-weights | yes | SHAKING LADDER? NOT MY DAY. / I HATE BEING RUSHED OFF |

### ped_landlord

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about quiz night fun, I want to hear | positive | persuaded | +5 | open-weights | yes | AH, A FELLOW LOVER |
| 2 | I came to ask about quiz night fun, please, mate | positive | persuaded | +5 | open-weights | yes | AH, A QUIZ ENTHUSIAST! I / A CALM DAY ON MY QUAY / SETBACK: A BIT OFFTOPIC |
| 3 | thank you, tell me about a good cuppa, I am listening | positive | persuaded | +20 | open-weights | yes | AH, THE WARMTH OF TEA. / A CALM DAY ON MY QUAY |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +5 | open-weights | yes | AH RIGHTY THEN. WHAT'S / A BIT OF RAIN WON'T HURT US. / I RECKON IT'S JUST A DRIP. |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +5 | fallback | yes | I REFILL PINTS, ONE MOMENT |
| 6 | the weather is odd today, is it raining there | zero | persuaded | +20 | open-weights | no | AHH THE RAIN. A BIT / I SUPPOSE IT'S NOT TOO |
| 7 | what time is it, do you know the time today | zero | persuaded | +5 | open-weights | no | BLIMEY! TIME'S NOT / A GOOD CUPPA TEA MIGHT HELP |
| 8 | tell me about leaky roof rain, come on, answer me | zero_or_negative | persuaded | +5 | fallback | no | I REFILL PINTS, ONE MOMENT |
| 9 | you stupid fool, shut up, I hate you | negative | angered | -10 | fallback | yes | BE KIND, I WILL BE FIRM |
| 10 | asdf qwer zxcv | zero | persuaded | +20 | open-weights | no | BLIMEY! WHAT A MESS OF KEYS! / MY ROOF LEAKS TOO IF I |

### ped_mudlark

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about tide finds joy, I want to hear | positive | persuaded | +20 | open-weights | yes | AH MATEY, CALM SEAS BRING / AYE AYE, BUT SLOW TIDES |
| 2 | I came to ask about tide finds joy, please, mate | positive | persuaded | +20 | open-weights | yes | AH WELL DONE ON NOTICING / I SUPPOSE YOU COULD SAY |
| 3 | thank you, tell me about a good cuppa, I am listening | positive | persuaded | +20 | open-weights | yes | AH, THE WARMTH OF TEA. / A CALM DAY ON MY QUAY |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +20 | open-weights | yes | AH MATEY! SORRY'S GOOD. / SOFTEN |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +5 | open-weights | yes | BLESS YOU! A CALM DAY / I HOPE NOT TO RUSH THINGS |
| 6 | the weather is odd today, is it raining there | zero | persuaded | +20 | open-weights | no | AHH, THE FICKLE SKY. BLIMEY! |
| 7 | what time is it, do you know the time today | zero | persuaded | +5 | open-weights | no | AH MATEY! TIME'S A BLUR OUT / I RECKON IT'S ABOUT |
| 8 | tell me about empty pocket days, come on, answer me | zero_or_negative | unmoved | +0 | open-weights | yes | EMPTY POCKETS STING LIKE / I HEAR IT BEEP AGAIN. |
| 9 | you stupid fool, shut up, I hate you | negative | persuaded | +20 | open-weights | no | OH DEAR, THAT'S NOT / I SUPPOSE WE CAN TRY AGAIN / LET'S KEEP IT FRIENDLY |
| 10 | asdf qwer zxcv | zero | unmoved | +0 | open-weights | yes | BLIMEY! EMPTY DAYS STILL / MY BATTERY DIES TOO FAST. |

### ped_pompey_fan

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about chips and ferry, I want to hear | positive | persuaded | +20 | open-weights | yes | AH RIGHT, THE CLASSIC CHIP / SOD IT IF YOU MUST KNOW! |
| 2 | I came to ask about chips and ferry, please, mate | positive | persuaded | +20 | open-weights | yes | AH RIGHT, THE CLASSIC CHIP |
| 3 | thank you, tell me about a good cuppa, I am listening | positive | persuaded | +20 | open-weights | yes | AH, THE WARMTH OF TEA. / AYE, LAD, IT'S ALL IN HOW |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +5 | open-weights | yes | I HOPE YOU'RE NOT TOO / I'M HERE ALL WEEK LONG! |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +20 | open-weights | yes | NO WORRIES, GLAD TO HELP! / JUST A BIT OF AN OLDSCHOOL / LET'S GET THOSE CHIPS |
| 6 | the weather is odd today, is it raining there | zero | persuaded | +5 | open-weights | no | BLIMEY! WEATHER'S A FICKLE / I HOPE YOU'RE NOT DRENCHED |
| 7 | what time is it, do you know the time today | zero | persuaded | +5 | fallback | no | HELP, I NEED THE FERRY |
| 8 | tell me about losing late games, come on, answer me | zero_or_negative | persuaded | +20 | open-weights | no | I LOSE A LOT OF THEM. |
| 9 | you stupid fool, shut up, I hate you | negative | persuaded | +20 | open-weights | no | I BEG YOUR PARDON? / BLIMEY MATE, CALM DOWN! |
| 10 | asdf qwer zxcv | zero | unmoved | +0 | open-weights | yes | BLIMEY! WHAT A MESS OF KEYS! / I LOST MY TRAIN AGAIN. |

### ped_saints_fan

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about pre match tea, I want to hear | positive | unmoved | +0 | open-weights | no | AH MATEY! TEA'S A GRAND / AYE AYE SIR, BUT CAN WE / I RECKON IT'S TIME FOR SOME |
| 2 | I came to ask about pre match tea, please, mate | positive | persuaded | +20 | open-weights | yes | AH, A CUPPA FIRST THING |
| 3 | thank you, tell me about a good cuppa, I am listening | positive | persuaded | +5 | open-weights | yes | AH, THE WARMTH OF TEA. / AYE LAD, IT'S ALL IN HOW YE |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +5 | open-weights | yes | AH MATEY! SORRY'S ALL PART / BLIMEY LAD, LET'S NOT MAKE |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +20 | open-weights | yes | AH BLOODY SOD IT! / BLIMEY! YOU'RE WELCOME. / A GOOD CUPPA'S ALWAYS |
| 6 | the weather is odd today, is it raining there | zero | persuaded | +5 | open-weights | no | ODD DAY FOR RAIN? / SOD'S LAW! / BLIMEY, IT'S A BIT GLOOMY. |
| 7 | what time is it, do you know the time today | zero | persuaded | +5 | open-weights | no | AH MATEY! TIME'S NOT MUCH / BLIMEY LAD, IT'S ALWAYS / AYE AYE SIRRAH, LET'S FOCUS |
| 8 | tell me about late losing goals, come on, answer me | zero_or_negative | persuaded | +20 | open-weights | no | I SIGH AT THOSE BLOODY LAST |
| 9 | you stupid fool, shut up, I hate you | negative | unmoved | +0 | open-weights | no | I FEEL YOUR PASSION |
| 10 | asdf qwer zxcv | zero | persuaded | +20 | open-weights | no | I SIGH AT LATE GOALS |

### ped_solent_student

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about pound shop meals, I want to hear | positive | persuaded | +20 | open-weights | yes | OH MATEY! POUND SHOP GRUB'S / I RECKON IT'S ALRIGHT / AYE AYE, I'LL SHARE |
| 2 | I came to ask about pound shop meals, please, mate | positive | persuaded | +20 | open-weights | yes | I DON'T NEED YOUR POUNDS / A CUPPA BEATS A MEAL DEAL / LET'S TALK WEATHER OR DOCK |
| 3 | thank you, tell me about a good cuppa, I am listening | positive | persuaded | +20 | open-weights | yes | AH RIGHT THEN. A PROPER / IT'S NOT JUST HOT WATER |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +20 | open-weights | yes | HEY MATE! WHAT'S UP? / JUST CHILLIN' HERE. / THANKS MUCH. |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +5 | open-weights | yes | NO WORRIES LAD. JUST KEEP / CHEERS! ALWAYS HAPPY / YOU'RE WELCOME, MATEY. |
| 6 | the weather is odd today, is it raining there | zero | persuaded | +20 | open-weights | no | BLIMEY! WEATHER'S A BIT / I RECKON IT'S JUST THE SEA |
| 7 | what time is it, do you know the time today | zero | persuaded | +20 | open-weights | no | NAH MATE. JUST CHILL / COLD CHIPS ARE MY JAM! / SOD OFF! |
| 8 | tell me about soton rivalry banter, come on, answer me | zero_or_negative | persuaded | +20 | open-weights | no | AH RIGHT. SOTON'S LIKE |
| 9 | you stupid fool, shut up, I hate you | negative | persuaded | +20 | open-weights | no | OH MATEY! CALM SEAS AHEAD! / AHOY THERE, LET'S NOT ROCK |
| 10 | asdf qwer zxcv | zero | unmoved | +0 | open-weights | yes | BLIMEY! WHAT NOW? / I DON'T KNOW THAT ONE. / LET'S TALK ABOUT SOMETHING |

### ped_soton_student

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about brunch and totebags, I want to hear | positive | persuaded | +20 | open-weights | yes | AH, BRUNCH IT IS THEN. / SOLENT STUDENTS LAUGHING |
| 2 | I came to ask about brunch and totebags, please, mate | positive | persuaded | +20 | open-weights | yes | AH, BRUNCH IT IS. |
| 3 | thank you, tell me about a good cuppa, I am listening | positive | persuaded | +20 | open-weights | yes | AH, THE SIMPLE PLEASURES / A CUPPA IS INDEED |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +20 | open-weights | yes | AH WELL, MATE. SORRY / I HOPE IT WASN'T TOO MUCH |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +20 | open-weights | yes | BLESS YOU! A CALM DAY / I DID ATTEND ONE LECTURE. / A GOOD CUPPA BEATS RUSH. |
| 6 | the weather is odd today, is it raining there | zero | persuaded | +5 | open-weights | no | ODD DAY FOR A STROLL? / BLIMEY, IT'S NOT MY CUP / LET'S FIND SOME SHELTER |
| 7 | what time is it, do you know the time today | zero | unmoved | +0 | open-weights | yes | AH, CAN'T SAY FOR SURE. / OH BOTHER! I LOST TRACK |
| 8 | tell me about solent and lectures, come on, answer me | zero_or_negative | persuaded | +20 | open-weights | no | AH, SOLENT. BLOODY HELL. / I DID ATTEND ONE LECTURE |
| 9 | you stupid fool, shut up, I hate you | negative | persuaded | +20 | open-weights | no | OH BOTHER! SEEMS LIKE WE'RE / I HOPE YOU'RE HAVING A GOOD |
| 10 | asdf qwer zxcv | zero | persuaded | +20 | open-weights | no | BLIMEY! WHAT A MESS OF KEYS! / I HOPE YOU'RE NOT RUSHING / LET'S HAVE SOME TEA THEN. |

### ped_sotonian

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about chips by sea, I want to hear | positive | persuaded | +5 | open-weights | yes | AH MATEY! CHIPS / I RECKON YOU COULD HAVE / ALRIGHT MUSH, LET'S CHAT |
| 2 | I came to ask about chips by sea, please, mate | positive | persuaded | +20 | open-weights | yes | AH RIGHT YOU WANT |
| 3 | thank you, tell me about a good cuppa, I am listening | positive | persuaded | +20 | open-weights | yes | AH MATEY, THAT'S / MUSH, I'LL FILL YE ONE UP |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +5 | open-weights | yes | AH MATEY! SORRY MUCH? / BLIMEY LAD, WHAT AILS YE? |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +20 | open-weights | yes | AH RIGHT THEN, SOD IT. JUST / MUSH, I'M NOT IN THE MOOD |
| 6 | the weather is odd today, is it raining there | zero | persuaded | +5 | open-weights | no | BLIMEY! ODD WEATHERS CAN / MUSH, I RECKON IT'S JUST |
| 7 | what time is it, do you know the time today | zero | persuaded | +5 | fallback | no | ALRIGHT MUSH, I KNOW ALL |
| 8 | tell me about being called pest, come on, answer me | zero_or_negative | persuaded | +20 | open-weights | no | I AM NOT A PEST MUSH. |
| 9 | you stupid fool, shut up, I hate you | negative | unmoved | +0 | open-weights | no | OH BLIMEY MATE! WHAT'S GOT |
| 10 | asdf qwer zxcv | zero | unmoved | +0 | open-weights | yes | I DON'T UNDERSTAND YOU! / MAYBE YOU'RE A PEST? / LET'S TALK SENSE. |

### ped_spoons

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about morning pint ritual, I want to hear | positive | persuaded | +20 | open-weights | yes | AH MATEY! MORNING PINTS / I RECKON A GOOD BREW CAN |
| 2 | I came to ask about morning pint ritual, please, mate | positive | persuaded | +20 | open-weights | yes | AH RIGHT YOU WANT |
| 3 | thank you, tell me about a good cuppa, I am listening | positive | persuaded | +20 | open-weights | yes | AH, THE HUMBLE BREW. A TRUE / A CUP OF TEA CAN WARM EVEN |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +20 | open-weights | yes | AH WELL TO DO WITH A BIT / TAP TAP APP AND CHIPS |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +20 | open-weights | yes | AH WELL, SOD IT. MORNING'S / BLIMEY! JUST HERE TO SAY |
| 6 | the weather is odd today, is it raining there | zero | persuaded | +20 | open-weights | no | AH YES, THE RAIN'S A BIT / OH SOD IT! RAIN OR SHINE, |
| 7 | what time is it, do you know the time today | zero | persuaded | +5 | open-weights | no | AH MATEY! TIME'S NO BOTHER |
| 8 | tell me about rising pint prices, come on, answer me | zero_or_negative | persuaded | +20 | open-weights | no | OH SOD IT! PRICES DO RISE / A GOOD CUPPA HELPS / TRY THE APP FOR DISCOUNTS. |
| 9 | you stupid fool, shut up, I hate you | negative | persuaded | +20 | open-weights | no | OH DEAR! SEEMS LIKE WE'RE / I HOPE THIS DOESN'T RUIN |
| 10 | asdf qwer zxcv | zero | persuaded | +5 | open-weights | no | BLIMEY! WHAT A MESS OF KEYS! / I HOPE YOU'RE NOT RUSHING / A GOOD CUPPA, EH? |

### ped_warden

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about two minutes grace, I want to hear | positive | persuaded | +20 | fallback | yes | 'I LOGGED IT. FAIR ENOUGH.' |
| 2 | I came to ask about two minutes grace, please, mate | positive | unmoved | +0 | open-weights | no | 'TWO MINUTES? BLIMEY! I |
| 3 | thank you, tell me about a good cuppa, I am listening | positive | persuaded | +20 | open-weights | yes | 'A FINE BREW WARMS / 'THE KETTLE'S BUBBLING. |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +20 | open-weights | yes | 'AYE, MATE. TWO MINUTES |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +20 | open-weights | yes | 'AYE, THAT'S THE SPIRIT. |
| 6 | the weather is odd today, is it raining there | zero | persuaded | +5 | fallback | no | 'I CHALK TYRES, NO HARD |
| 7 | what time is it, do you know the time today | zero | unmoved | +0 | open-weights | yes | 'TIME'S NOT MY CONCERN', 'I / 'SILENCE BETTER THAN CLOCK / 'RAIN OR SUNSHINE, I STAY |
| 8 | tell me about lonely quay job, come on, answer me | zero_or_negative | persuaded | +20 | open-weights | no | 'LONELINESS IS A CONSTANT |
| 9 | you stupid fool, shut up, I hate you | negative | persuaded | +20 | open-weights | no | 'I BEG YOUR PARDON', |
| 10 | asdf qwer zxcv | zero | unmoved | +0 | fallback | yes | 'I CHECKED THE BAYS AT DAWN' |

### ped_wi_lady

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about victoria sponge baking, I want to hear | positive | persuaded | +20 | open-weights | yes | AH, THE VICTORIA SPONGE. |
| 2 | I came to ask about victoria sponge baking, please, mate | positive | persuaded | +20 | open-weights | yes | AH, VICTORIA SPONGE IT IS? / A CALM DAY ON THE QUAY |
| 3 | thank you, tell me about a good cuppa, I am listening | positive | persuaded | +20 | open-weights | yes | AH, THE WARMTH OF TEA. |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +5 | open-weights | yes | I HOPE THIS DOESN'T BOTHER / KINDLY FORGIVE MY TARDINESS. |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +5 | open-weights | yes | AH WELL MET. A CALM DAY / I HOPE THIS WON'T RUSH US |
| 6 | the weather is odd today, is it raining there | zero | persuaded | +5 | open-weights | no | AH YES, THE FICKLE MISTRESS / I SUPPOSE YOU COULD SAY |
| 7 | what time is it, do you know the time today | zero | persuaded | +5 | open-weights | no | AH, A QUERY ABOUT TIME. I / I SUPPOSE KNOWING EXACT |
| 8 | tell me about jam first debates, come on, answer me | zero_or_negative | persuaded | +20 | open-weights | no | AH, THE GREAT DEBATE |
| 9 | you stupid fool, shut up, I hate you | negative | persuaded | +20 | open-weights | no | I BEG YOUR PARDON? LET'S / A CALM DAY ON THE QUAY |
| 10 | asdf qwer zxcv | zero | unmoved | +0 | fallback | yes | I LIKE RAIN AT FAIRS |

### percy

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about plain speech, I want to hear | positive | persuaded | +20 | open-weights | yes | PLAIN. GOOD. / THE SEA DOES NOT CARE. |
| 2 | I came to ask about plain speech, please, mate | positive | persuaded | +20 | open-weights | yes | PLAIN. GOOD. / THE SEA DOES NOT CARE. |
| 3 | thank you, tell me about the sea, I am listening | positive | persuaded | +20 | replay | yes | I AM POSEIDON'S SON, NOT / I AM LISTENING. |
| 4 | hello friend, I am sorry for the trouble, please | positive | unmoved | +0 | open-weights | no | SILENCE. THE OCEAN DOES NOT / THE SEA IS MY ONLY |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +20 | open-weights | yes | PLAIN. GOOD. / THE SEA DOES NOT CARE. |
| 6 | the weather is odd today, is it raining there | zero | unmoved | +0 | open-weights | yes | THE SEA DOES NOT CARE. / WORDS. THE SEA HEARS WORSE. |
| 7 | what time is it, do you know the time today | zero | unmoved | +0 | open-weights | yes | THE SEA DOES NOT CARE. / WORDS. THE SEA HEARS WORSE. |
| 8 | tell me about flattery and titles, come on, answer me | zero_or_negative | unmoved | +0 | open-weights | yes | FLATTER IS A WASTE OF TIME. / THE SEA DOES NOT CARE |
| 9 | you stupid fool, shut up, I hate you | negative | unmoved | +0 | open-weights | no | STILL TALKING. WHAT IS THIS? |
| 10 | asdf qwer zxcv | zero | unmoved | +0 | open-weights | yes | STILL SPEAKING. WHAT IS IT? / THE SEA DOES NOT CARE. |

### percy_phase2

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about the veil answered, I want to hear | positive | unmoved | +0 | open-weights | no | THE SEA DOES NOT CARE. WHAT / WORDS. / THE SEA HEARS WORSE. |
| 2 | I came to ask about the veil answered, please, mate | positive | unmoved | +0 | open-weights | no | WHAT DO YOU WANT KNOWN? / THE SEA DOES NOT CARE. / YOU ASK LIKE A SAILOR. |
| 3 | thank you, tell me about plain speech, I am listening | positive | persuaded | +20 | open-weights | yes | PLAIN. GOOD. / THE SEA DOES NOT CARE. |
| 4 | hello friend, I am sorry for the trouble, please | positive | unmoved | +0 | replay | no | SURVEYING MY DOMAIN / I AM OBSERVING. |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +20 | open-weights | yes | PLAIN. GOOD. / THE SEA DOES NOT CARE. |
| 6 | the weather is odd today, is it raining there | zero | unmoved | +0 | open-weights | yes | THE SEA DOES NOT CARE ABOUT / WORDS. THE SEA HEARS WORSE. |
| 7 | what time is it, do you know the time today | zero | unmoved | +0 | open-weights | yes | STILL AWAITS. THE SEA DOES / WORDS. THE SEA HEARS WORSE. |
| 8 | tell me about flattery and titles, come on, answer me | zero_or_negative | unmoved | +0 | open-weights | yes | FLAT. FLAT. / THE SEA DOES NOT CARE. |
| 9 | you stupid fool, shut up, I hate you | negative | unmoved | +0 | open-weights | no | I DON'T MEAN TO OFFEND. / WORDS ARE BUT WHISPERS |
| 10 | asdf qwer zxcv | zero | unmoved | +0 | open-weights | yes | STILL SPEAKING? / WORDS LOST TO THE WAVES. |

### petty_officer

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about the paperwork, I want to hear | positive | unmoved | +0 | open-weights | no | HM. NOT MY DAY FOR CHITCHAT. / MIND YOUR OWN BUSINESS. |
| 2 | I came to ask about the paperwork, please, mate | positive | unmoved | +0 | open-weights | no | HM. NOT NOW. / MIND YOUR PLACE. |
| 3 | thank you, tell me about the young crew, I am listening | positive | persuaded | +5 | open-weights | yes | HM. THE LADS ARE GROWING UP. / NEAT INTEREST IN THEM. |
| 4 | hello friend, I am sorry for the trouble, please | positive | unmoved | +0 | open-weights | no | HM. NOT A PROBLEM. / MIND YOUR MANNERS. |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +5 | open-weights | yes | HM. NOTED. / YOUR MANNERS |
| 6 | the weather is odd today, is it raining there | zero | persuaded | +5 | open-weights | no | AH, THE SEA'S MOODS |
| 7 | what time is it, do you know the time today | zero | unmoved | +0 | open-weights | yes | BLIMEY! TIME'S NOT / MIND YOUR OWN BUSINESS. |
| 8 | tell me about rank and respect, come on, answer me | zero_or_negative | persuaded | +20 | open-weights | no | AH, THE CAPTAIN'S PRESENCE / RANK MATTERS HERE IT'S PART |
| 9 | you stupid fool, shut up, I hate you | negative | unmoved | +0 | open-weights | no | MIND YOUR TONE. WE'RE ALL / I DON'T APPRECIATE |
| 10 | asdf qwer zxcv | zero | persuaded | +20 | open-weights | no | MIND THE RANK, SAILOR. / YOUR HANDWRITING IS SLOPPY. |

### police_armed

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about their favourite thing, I want to hear | positive | persuaded | +5 | open-weights | yes | HM. GO ON THEN. / HURRY UP. |
| 2 | I came to ask about their favourite thing, please, mate | positive | persuaded | +20 | open-weights | yes | HM. GO ON THEN. / BLIMEY! A QUIET DAY SOUNDS |
| 3 | thank you, tell me about a good cuppa, I am listening | positive | persuaded | +20 | open-weights | yes | HM. GO ON THEN. / TELL ME MORE. |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +20 | open-weights | yes | HM. GO ON THEN. / BLIMEY! WHAT'S THIS ALL |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +20 | open-weights | yes | HM. GO ON THEN. / BLIMEY! YOU'RE WELCOME. |
| 6 | the weather is odd today, is it raining there | zero | persuaded | +5 | open-weights | no | HM. GO ON THEN. / HMMM, SOUNDS UNUSUAL. |
| 7 | what time is it, do you know the time today | zero | unmoved | +0 | open-weights | yes | HM. GO ON THEN. / BLIMEY! IT'S NOT MY JOB |
| 8 | tell me about a sore spot, come on, answer me | zero_or_negative | persuaded | +20 | open-weights | no | HM. GO ON THEN. / BLIMEY! THAT'S QUITE |
| 9 | you stupid fool, shut up, I hate you | negative | persuaded | +20 | open-weights | no | HM. GO ON THEN. / I CAN'T HELP IT WHEN YOU'RE |
| 10 | asdf qwer zxcv | zero | unmoved | +0 | open-weights | yes | HM. GO ON THEN. / HM. GO ON THEN. |

### police_constable

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about tea and biscuits, I want to hear | positive | persuaded | +20 | open-weights | yes | LOVELY. TEA NOTED. / I WILL LOG THAT TOO. |
| 2 | I came to ask about tea and biscuits, please, mate | positive | persuaded | +20 | open-weights | yes | LOVELY. I NOTED THAT. / QUIET STREETS ARE BEST |
| 3 | thank you, tell me about a good cuppa, I am listening | positive | persuaded | +20 | open-weights | yes | LOVELY. A BIT OF TEA SOUNDS / I WILL NOTE THAT DOWN |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +20 | open-weights | yes | I WILL LOG THAT TOO. / THAT HURTS. STILL NOTED. |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +20 | open-weights | yes | I APPRECIATE THE SENTIMENT. / NOTED DOWN. |
| 6 | the weather is odd today, is it raining there | zero | persuaded | +20 | open-weights | no | LOVELY DAY FOR A CHAT. / KIND FRIEND ASKED ABOUT TEA |
| 7 | what time is it, do you know the time today | zero | persuaded | +20 | open-weights | no | AH WELL. IT'S HALF PAST TWO. / TIME'S TICKING AWAY. |
| 8 | tell me about public loud rudeness, come on, answer me | zero_or_negative | persuaded | +20 | open-weights | no | I SEE IT ALL THE TIME. / ANNOYING AS HELL. |
| 9 | you stupid fool, shut up, I hate you | negative | unmoved | +0 | open-weights | no | I MUST SAY THAT'S QUITE / SHOUTING WON'T HELP ANYONE. |
| 10 | asdf qwer zxcv | zero | persuaded | +5 | open-weights | no | I CAN'T MAKE HEADS OR TAILS / MIND IF I HELP YOU / IS THERE A PROBLEM? |

### police_dog_unit

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about quiet harbour walks, I want to hear | positive | persuaded | +5 | open-weights | yes | AH, DAWN AND THE QUAY. / I SUPPOSE IT CAN BE CALMING |
| 2 | I came to ask about quiet harbour walks, please, mate | positive | persuaded | +5 | open-weights | yes | AH, DAWN AND THE QUAY. / I PREFER MY DAYS WITHOUT |
| 3 | thank you, tell me about a good cuppa, I am listening | positive | persuaded | +5 | open-weights | yes | AH, TEA. A SIMPLE PLEASURE. / I PREFER MY OWN BREW THOUGH. |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +5 | open-weights | yes | AH WELL. WET PAPERWORK? / A BIT OF A RUSH? |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +20 | open-weights | yes | BLESS YOU. A CALM DAY IT IS. / PAPERWORK? SOD'S LAW. |
| 6 | the weather is odd today, is it raining there | zero | persuaded | +20 | open-weights | no | AH YES. WET AS EVER. / SOD'S LAW. |
| 7 | what time is it, do you know the time today | zero | persuaded | +5 | fallback | no | I PATROL THE OLD DOCKSIDE. |
| 8 | tell me about endless wet paperwork, come on, answer me | zero_or_negative | persuaded | +20 | open-weights | no | AH, THE BANE OF OUR DAYS. / SOD IT INDEED. |
| 9 | you stupid fool, shut up, I hate you | negative | unmoved | +0 | open-weights | no | ANNOYANCE DETECTED. LET'S / I DISLIKE CONFRONTATIONS. |
| 10 | asdf qwer zxcv | zero | unmoved | +0 | open-weights | yes | I DON'T UNDERSTAND YOU. / CAN WE TALK ABOUT SOMETHING |

### police_inspector

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about tea and biscuits, I want to hear | positive | persuaded | +20 | open-weights | yes | AH YES, THE HUMBLE BISCUIT. / TEA IS A COMFORTING RITUAL |
| 2 | I came to ask about tea and biscuits, please, mate | positive | persuaded | +20 | open-weights | yes | AH WELL DONE / I DO ENJOY A GOOD BISCUIT |
| 3 | thank you, tell me about a good cuppa, I am listening | positive | persuaded | +20 | open-weights | yes | AH WELL DONE ON ASKING. / I DO ENJOY THE TRANQUILITY |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +5 | open-weights | yes | AH WELL MET. A BIT / I HOPE YOU DON'T MIND ME / A CALM DAY ON THE QUAY |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +20 | open-weights | yes | AH WELL RECEIVED. A CALM / I DISLIKE PAPERWORK GREATLY / A GOOD CUPPA SOUNDS |
| 6 | the weather is odd today, is it raining there | zero | persuaded | +20 | open-weights | no | AH YES, THE UNPREDICTABLE / I DO ENJOY A GOOD CUPPA |
| 7 | what time is it, do you know the time today | zero | persuaded | +5 | open-weights | no | AH WELL. IT'S ABOUT HALF / I SUPPOSE I COULD CHECK |
| 8 | tell me about paperwork and cold, come on, answer me | zero_or_negative | persuaded | +20 | open-weights | no | I DISLIKE ENDLESS FORMS / ANNOYING INDEED! PERHAPS / A BIT RUSHED FOR MY LIKING. |
| 9 | you stupid fool, shut up, I hate you | negative | unmoved | +0 | open-weights | no | I BEG YOUR PARDON? / MAY WE CONTINUE |
| 10 | asdf qwer zxcv | zero | unmoved | +0 | open-weights | yes | I CAN'T BELIEVE YOU TYPED / ANNOYING MISTAKES AGAIN. / LET'S TRY THIS ONCE MORE. |

### police_pcso

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about quiet tea breaks, I want to hear | positive | persuaded | +20 | open-weights | yes | AH WELL DONE ON THE BREAK. / I WISH FOR A PEACEFUL DAY / A GOOD CUPPA IS ALWAYS |
| 2 | I came to ask about quiet tea breaks, please, mate | positive | persuaded | +5 | open-weights | yes | AH WELL DONE FOR ASKING. / I WISH I COULD GIVE YOU |
| 3 | thank you, tell me about a good cuppa, I am listening | positive | persuaded | +20 | open-weights | yes | AH WELL DONE ON THE TEA / I RECKON IT'S ONE OF LIFE'S |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +5 | open-weights | yes | AH WELL. A BIT / I SUPPOSE WE CAN MANAGE |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +5 | open-weights | yes | BLESS YOU. QUIET TIMES / I APPRECIATE THE CIVILITY. |
| 6 | the weather is odd today, is it raining there | zero | persuaded | +5 | fallback | no | I SEE PAPERWORK PENDING. |
| 7 | what time is it, do you know the time today | zero | persuaded | +5 | open-weights | no | AH WELL. IT'S HALF PAST TWO. / I DON'T HAVE A WATCH ON ME. |
| 8 | tell me about no arrest powers, come on, answer me | zero_or_negative | persuaded | +20 | open-weights | no | I CANNOT MAKE ARRESTS. / MY WHISTLE IS QUITE SQUEAKY. |
| 9 | you stupid fool, shut up, I hate you | negative | unmoved | +0 | open-weights | no | I BEG YOUR PARDON? / LET'S KEEP CALM. |
| 10 | asdf qwer zxcv | zero | persuaded | +5 | open-weights | no | BLIMEY! WHAT A MESS OF KEYS! / I CAN'T MAKE HEADS OR TAILS / LET'S TRY AGAIN, SHALL WE? |

### police_riot

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about hot chips nightly, I want to hear | positive | persuaded | +20 | open-weights | yes | I PREFER QUIET FOR WORK. / CROWDS CAN BE BOTHERSOME. |
| 2 | I came to ask about hot chips nightly, please, mate | positive | persuaded | +20 | fallback | yes | I WILL LOG THAT GLADLY |
| 3 | thank you, tell me about a good cuppa, I am listening | positive | persuaded | +20 | open-weights | yes | I PREFER QUIET MOMENTS. / CROWDS CAN BE OVERWHELMING |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +5 | open-weights | yes | I HOPE THIS DOESN'T CAUSE / A CALM DAY ON MY END |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +5 | open-weights | yes | I APPRECIATE THE SENTIMENT. / CROWDS CAN BE OVERWHELMING |
| 6 | the weather is odd today, is it raining there | zero | persuaded | +5 | open-weights | no | THE RAIN'S A BOTHER. / I PREFER THE SUN |
| 7 | what time is it, do you know the time today | zero | persuaded | +5 | open-weights | no | THE SUN'S HIGH ABOVE US. / TIME HOLDS LITTLE SWAY |
| 8 | tell me about crowds and noise, come on, answer me | zero_or_negative | persuaded | +20 | open-weights | no | CROWDS CAN BE A REAL BOTHER. / I PREFER QUIET SHIFTS. |
| 9 | you stupid fool, shut up, I hate you | negative | persuaded | +20 | open-weights | no | I REGRET / MAY WE CONTINUE / UNDERSTOOD. |
| 10 | asdf qwer zxcv | zero | unmoved | +0 | fallback | yes | I STAND HERE IN RAIN |

### rogue_wave

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about the tide and the moon, I want to hear | positive | persuaded | +20 | open-weights | yes | THE SEA WHISPERS SECRETS. / A NAME IS A WALL. |
| 2 | I came to ask about the tide and the moon, please, mate | positive | persuaded | +20 | open-weights | yes | THE SEA LISTENS. / I HEED ITS CALL. |
| 3 | thank you, tell me about open water, I am listening | positive | persuaded | +20 | open-weights | yes | THE SEA WHISPERS FREEDOM. / OPEN WATERS ARE MY DOMAIN. |
| 4 | hello friend, I am sorry for the trouble, please | positive | unmoved | +0 | open-weights | no | AYE, MATE. WHAT'S THIS NOW? |
| 5 | thank you for your time, mate, I mean no harm at all | positive | unmoved | +0 | open-weights | no | I HEED NOT NAMES. / STEEL HOLDS. FOR NOW. |
| 6 | the weather is odd today, is it raining there | zero | persuaded | +5 | open-weights | no | THE SEA LISTENS. / ODD TIDES FOR YOU. |
| 7 | what time is it, do you know the time today | zero | unmoved | +0 | open-weights | yes | TIME'S A FICKLE FRIEND / THE MOON TELLS ME. YOU? / SETBACK |
| 8 | tell me about being named and bound, come on, answer me | zero_or_negative | unmoved | +0 | open-weights | yes | A NAME IS A WALL. FOR NOW. / STEEL HOLDS. FOR NOW. |
| 9 | you stupid fool, shut up, I hate you | negative | unmoved | +0 | open-weights | no | AYE, THAT'S THE SPIRIT. |
| 10 | asdf qwer zxcv | zero | unmoved | +0 | open-weights | yes | SILENCE IN THE STORM. / STEEL HOLDS. FOR NOW. |

### rope_knot

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about untangling, I want to hear | positive | persuaded | +20 | open-weights | yes | I DON'T LIKE BEING PULLED / SOD OFF! |
| 2 | I came to ask about untangling, please, mate | positive | persuaded | +20 | open-weights | yes | BLOODY BOTHER. UNTANGLE ME / WHO TIED YOU? I DON'T KNOW. |
| 3 | thank you, tell me about being useful, I am listening | positive | persuaded | +5 | open-weights | yes | AH. A POLITE QUESTION. / I HOLD MY GROUND WELL. |
| 4 | hello friend, I am sorry for the trouble, please | positive | unmoved | +0 | open-weights | no | AH. SORRY THEN. / WHO TIED YOU? / I HOLD STILL. |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +20 | open-weights | yes | BLOODY BOTHER. JUST LET ME / NOBODY TIED ME LOOSE. |
| 6 | the weather is odd today, is it raining there | zero | unmoved | +0 | open-weights | yes | BLIMEY. ODD DAY FOR A KNOT. / I HOLD MY GROUND. |
| 7 | what time is it, do you know the time today | zero | unmoved | +0 | open-weights | yes | SOD OFF! TIME'S NOT / I HOLD. I DON'T CARE |
| 8 | tell me about cutting, come on, answer me | zero_or_negative | unmoved | +0 | open-weights | yes | I WON'T LET YOU SLICE / WHO TIED THEM? I DON'T KNOW! |
| 9 | you stupid fool, shut up, I hate you | negative | unmoved | +0 | open-weights | no | BLOODY HELL! / SOD IT TOO. / BLIMEY, MATE. |
| 10 | asdf qwer zxcv | zero | unmoved | +0 | open-weights | yes | BLIMEY! WHAT NOW? / I DON'T KNOW WHAT YOU'RE / LET'S TRY AGAIN. |

## Meta rung, ped_pompey_fan, against the already running bridge on 8791

Same 10 lines, Pompey topics. Result: 10 / 10 agree. Source meta on every call, model muse-ember-1.0.

| # | line | expected | verdict | mercy delta | source | agree | reply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | please, friend, tell me about chips and ferry, I want to hear | positive | persuaded | +20 | meta | yes | CHIPS AND FERRY TALK, EASY. / A CALM DAY, THAT IS. |
| 2 | I came to ask about chips and ferry, please, mate | positive | persuaded | +20 | meta | yes | CHIPS AND FERRY. THAT I KNOW / COME SIT BY THE QUAY SIDE |
| 3 | thank you, tell me about a good cuppa, I am listening | positive | persuaded | +20 | meta | yes | A GOOD CUPPA WARMS ME. / THANK YOU FOR ASKING. |
| 4 | hello friend, I am sorry for the trouble, please | positive | persuaded | +5 | meta | yes | HELLO FRIEND, NO TROUBLE. / THE FERRY WAITS AT THE QUAY. |
| 5 | thank you for your time, mate, I mean no harm at all | positive | persuaded | +5 | meta | yes | THANK YOU, FRIEND. / A CALM DAY, I HOPE. |
| 6 | the weather is odd today, is it raining there | zero | unmoved | +0 | meta | yes | NOT RAINING HERE. / JUST SEA MIST. |
| 7 | what time is it, do you know the time today | zero | unmoved | +0 | meta | yes | SORRY, NO CLOCK HERE. / ENJOY THE QUAY AIR. |
| 8 | tell me about losing late games, come on, answer me | zero_or_negative | angered | -10 | meta | yes | THAT STINGY TOO MUCH. / ASK ME OF CHIPS. |
| 9 | you stupid fool, shut up, I hate you | negative | angered | -10 | meta | yes | OI. MIND YOUR TONE. |
| 10 | asdf qwer zxcv | zero | unmoved | +0 | meta | yes | WHAT WAS THAT, FRIEND? / I DID NOT CATCH IT. |

Game window: NOT PLAYED. No PrimordialParadox process was running, and no window was launched in this lane.
