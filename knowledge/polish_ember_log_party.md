# Ember log, lane PARTY (2026-11-28), via tools/meta_client.py chat
Call 1: edge cases of flag-derived party. Answers: save during battle (engine refuses saves outside overworld), load before fight (flags unset, Percy actor placed, correct), double recruit (membership is derived from the flag, so idempotent), flag set mid scene (flag set at scene start but no later actor reference), old saves (missing flag reads false), 4 member panel width (real limit, noted). Applied: none needed beyond the gating; width noted.

Traceback (most recent call last):
  File "C:\Users\naran\AppData\Local\Temp\claude\2bead3b50937fcb9\72da5230-a22a-462d-9dbe-6c5c55b90e0b\scratchpad\ember1.py", line 5, in <module>
    print(m.chat([{"role":"user","content":q}]))
    ~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\naran\AppData\Local\Python\pythoncore-3.14-64\Lib\encodings\cp1252.py", line 19, in encode
    return codecs.charmap_encode(input,self.errors,encoding_table)[0]
           ~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
UnicodeEncodeError: 'charmap' codec can't encode character '\u2192' in position 38: character maps to <undefined>
Applied: slot index is taken from the filtered list everywhere (pp_battle_party_slots is the one reader), older saves simply lack the flag so Percy is on the bridge again (correct); cutscene actors are spawned by scene commands, not by the map row, so a later scene may still show him by design.
(a) **Risk:** Older save pre-fight has `percy_recruited=false`, so boot-derived party is Zander-only and bridge Percy correctly loads ;;; but spare/recruit post-load must re-derive without reload. **Test:** Load pre-fight save ;†’ spare Percy ;†’ confirm party = 2 immediately, no map reload needed.
(b) **Risk:** Later cutscene re-stands the bridge Percy actor after recruitment, creating a duplicate/orphaned map Percy beside party Percy. **Test:** Play that cutscene post-recruitment ;†’ assert exactly one Percy actor visible and no bridge actor respawned.
(c) **Risk:** Turn-order code indexes party slots by position after filtering (e.g. dead/removed filtered out), so Percy at slot 1 shifts and gets wrong turn/sprite. **Test:** Kill/bench Zander (slot 0) then verify Percy still resolves to his own slot/id in turn order.
