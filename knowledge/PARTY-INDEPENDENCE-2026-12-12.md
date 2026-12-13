# Party independence, 2026-12-12

Trigger: Nayil's playtest note, "Zander and Percy's turns seem linked, they should have their own HP, their own will, own equipped weapon, etc."

## How party members work now (HEAD d4bd31b)

| Thing | State today | Linked? |
| --- | --- | --- |
| Turn order | `battle.active` walks the layout's party slots in file order (zander, percy, ...), skipping members not yet joined (`pp_party_member_joined`, recruit flag in the ledger). Each member picks a command, the enemy answers after the last one. | Already separate turns. Order is fixed by slot, not speed. |
| HP | One `battle.actor.hp`, seeded from `ledger.hp`, one `max_hp` from `party.characters[0]`. The enemy hit lowers it, Percy and Zander swing at the same pool. | LINKED |
| WILL | One `actor.will` and `will_max` (3). POWER spends it, `will_heal` items restore it. Refilled at the start of every fight. | LINKED |
| Weapon | `pp_equip_current(member)` reads ledger flags `equip_<row>`. The knife and flintlock list both members as wielders but have ONE flag, and `pp_equip_set` clears flags by the row's primary wielder. Equipping the flintlock on Zander also equips it on Percy. The pause menu calls `pp_equip_set(row)` without the member. | LINKED |
| Powers | `pp_battle_member_power` already picks by `wielder` (static_jab Zander, tide_step Percy). | Separate |
| Status effects | `battle.actor_effects`, one list for the whole party. | LINKED |
| Items | One bag (`ledger.items`) used by whoever is active. | Shared by design (JRPG bag) |
| Command menu / target | Active member opens the menu; the enemy is the only target; the enemy hit always lands on "the actor". | Menu separate, target n/a |
| Defeat | `actor.hp <= 0` ends the fight. | LINKED |
| Save | `hp`, `max_hp` once; Percy's presence comes from the flag `percy_recruited`. No per member numbers. | LINKED |
| UI | Party panel draws every portrait but ONE HP and ONE WILL bar. Gold arrow marks the active member. | LINKED |

## What WILL means in this game

Spec 07 and `data/characters/party.json`: WILL is the PLAYER side resource (`will_max` 3, shown `WILL 3/3`). POWER costs it, some items refill it, it refills each fight. It is NOT the enemy meter: spec 21 renamed the enemy's TALK meter on screen to MERCY precisely because "the player's own WILL is already printed on the same screen". So "their own will" means each member has their own WILL pool. Reading used: per member WILL pool, per member POWER cost. Not "each acts by their own choice" (that already holds).

The docs never say HP or WILL is shared by design: spec 07 was written for a sole hero ("the demo's party values"), and the Percy card (R3 comment in the director) records "there is no per member hp in the engine" as a gap. Nayil's note settles it, so no open question.

## Target design (what I built)

- `battle.party[]`: one struct per joined member `{id, name, hp, max_hp, will, will_max, power_multiplier, weapon, effects, powers, items}`. `battle.actor` is a reference to the member whose command is being chosen (or who is being hit), so the existing readers keep working and every write lands on exactly one member.
- Base stats are data: `data/characters/party.json` characters rows gain `member` (sheet id) and Percy gets a row (max_hp, will_max, weapon, starting power). Zander's row is unchanged.
- Weapon per member: saved as `weapon` id in the member's record; `pp_equip_current(member)` reads it first and falls back to the old flags, so old saves keep Zander's equipped gun. `pp_equip_set(row, member)` writes only that member. One flintlock exists (own flag), so equipping it on one member un-equips it from the other (an item cannot be in two hands).
- Armour or accessory: the data has no such rows (items kinds are heal, cure, will_heal, inflict, attack, weapon), so none is invented. The member record has room for it later.
- Level and stats: no EXP by design (spec 07: powers are the only curve), so per member stats are max_hp, will_max, power_multiplier from data.
- Turn order: slot order (alternating Zander, Percy), downed members skipped. Alternating is the existing rule and the implementation detail I kept.
- Enemy answer: the enemy picks one living member at random (battle rng, so replays match) and the dodge phase is that member's; the strip and panel show who. Status effects tick for every living member each round.
- Down rule: a member at 0 HP is DOWN for the rest of the fight (no turn, no target, portrait on its down frame). The fight is lost only when every member is down. After the fight a downed member returns at 1 HP; save stars heal everyone.
- Heal items and WILL items act on the member whose turn it is. The bag stays shared.

## Save format

`PP_SAVE_FORMAT` stays 1. New OPTIONAL key `party`: array of `{id, hp, max_hp, will, will_max, weapon}`. Top level `hp` and `max_hp` stay and mirror Zander so old builds and the summary read them. Absent `party` (old save): Zander's record is built from `hp`/`max_hp` and the equip flags, any other joined member starts at full from data (`pp_party_migrate_old`). Validate range checks every row, unknown ids and unknown weapons are rejected, and `pp_save_repair` clamps or drops bad rows. A Zander only save and a Zander plus Percy save both round trip.

## UI

Party panel: each portrait gets its own HP and WILL mini bars under the name; the stat text and bars on the right read the member whose turn it is, with the name. The gold arrow still marks whose turn. Downed members draw the down frame. Pause menu equip screen writes the chosen weapon to the member shown (left and right switch members). No new colours: bars reuse the existing `hp`, `low`, `will` swatches.
