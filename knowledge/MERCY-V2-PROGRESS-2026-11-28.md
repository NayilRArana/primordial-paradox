# MERCY v2 progress (2026-11-28)

Changed (backups .bak-20261128-mercy2):
- game\scripts\pp_talk_live\pp_talk_live.gml: Tab suggestions, prompt rows, repeat refusal, empty hint, enemy wait hint, line shown while waiting, mercy pop, shake on insult, try refund for confused lines, offline judge extras (hostile/confused second row).
- game\scripts\pp_input\pp_input.gml: text_tab flag.
- game\scripts\pp_battle_director\pp_battle_director.gml: mercy fill eases, number shown (one small edit near the MERCY bar).
- data\talk_offline.json (+ synced to game\datafiles): waiting, suggestions, strings.
- tools\play_talk_manual.py: real-build driver (PP_WARP=ship_small, two column menu).
- knowledge\polish_ember_log_mercy2.md.

Verified: BEFORE screenshots (output\talk_play\before_*.png) taken on the first-pass build; kind line gave +5, insult -5 (old build), nonsense 0.
Verified after: v2 build compiled, after screenshots output	alk_playfter_*.png (prompt rows, TAB IDEA, +5 MERCY pop, easing bar), tests	est_talk_offline.py 5 pass, talk tests 222 pass, 2 unrelated s5 fail. Not re-shot after the final one line prompt shortening.
