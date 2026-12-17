G6 MANIFEST (2026-12-17)

New game resources (.yy / .yyp entries needed): NONE. No new script, object or datafile was created, so there is nothing to register in PrimordialParadox.yyp.

Files changed (each backed up as <file>.bak-20261217-g6):
- data/flags.json (also copied to game/datafiles/flags.json): added percy_lost, own_trident, equip_trident.
- data/items.json (also game/datafiles/items.json): trident gained equip_flag equip_trident; flintlock Zander attack line now reads "It is his now."
- data/characters/party.json (also game/datafiles/characters/party.json): Percy roster row gained lost_flag percy_lost.
- data/scenes/all.json (also game/datafiles/scenes/all.json): quay_percy_kill and percy_aftermath_kill now set percy_lost, percy_dead, own_trident, own_percys_flintlock.
- data/dialogue/all.json (also game/datafiles/dialogue/all.json): kill text in quay_percy_win_kill, percy_win_kill, percy_epilogue_kill, quay_percy_after_kill now says Zander takes the trident and the flintlock, Percy gone for good; removed "trident lies in two".
- game/scripts/pp_battle_director/pp_battle_director.gml: kill of Percy sets percy_dead, percy_lost, own_trident, own_percys_flintlock, clears percy_recruited, removes the Percy member record; closing banner adds "* HE DOES NOT GET UP."; pp_party_member_joined refuses a lost Percy; pp_party_heal_all skips him.
- game/scripts/pp_save/pp_save.gml: pp_save_party_size does not count a lost Percy.
- game/scripts/pp_bot/pp_bot.gml: set_party filters Percy out when he is lost.
- game/scripts/pp_overworld/pp_overworld.gml: pp_party_actor_recruited treats a lost Percy as gone; the pre-credits kill save also fires on percy_lost.

New test (not a game resource): tests/test_g6_kill_route.py

Integrator note: run tools/sync_data.py before build anyway; the five data files above were also copied into game/datafiles by hand.
