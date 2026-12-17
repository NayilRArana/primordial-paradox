/// pp_overworld: the walker, the triggers, the markers and the scene that plays over the map (spec 04).
/// The player walks FREE, in pixels, in eight directions, the way this genre's modern games move: a held direction
/// becomes a unit vector, the vector becomes pixels at PP_WALK_SPEED, and collision is a 10x6 box at
/// the feet resolved one axis at a time so a wall is slid along instead of stuck on. Order Nayil gave on 2026-10-26
/// (card PP-FREE-MOVE): "The grid movement is too rigid. This ain't pokemon. Most games nowadays let you hold down and
/// right to go diagonally." A scripted move (a scene rail) is still a TILE path at PP_WALK_STEPS_RAIL, and it snaps the
/// walker to the nearest tile centre before it runs, so every scene, cutscene and demo beat plays as it always did.
/// Triggers are inert for 20 steps after a scene or battle; story blocked tiles open with a flag. Nothing here reads a
/// key or an axis directly, only pp_input.
/// Saving is here in two shapes (spec 11 rule 4): every map entry arms one silent autosave, which pp_overworld_step
/// releases once the fade is done and no scene owns the screen, and a trigger of kind `save` writes at a save point
/// the player confirms, printing the ship's log line that names the point.
/// Provenance: knowledge\PROVENANCE.md, entry "room and object conventions across a whole game", written before the
/// notice of 2026-10-19 and re-confirmed by the clean-room re-review of the same date. One map state carries the
/// walker, the scene and the fade; a battle is a mode swap asked for here and performed by pp_app (specs 01 and 04).

/// A fresh overworld on a map and spawn point.
function pp_overworld_new(_map_id, _spawn_name) {
    // CALM FIX 2026-11-30: every map load (and so every save load) checks the unlock first, so a ledger that already holds the
    // kills latches the calm before the actors and markers are placed.
    pp_calm_evaluate();
    // WANTED (2026-12-02): a save written before percy_resolved existed still carries percy_killed or
    // percy_spared, so the civilians-after-Percy gate is migrated here, once, on the new world.
    if (variable_global_exists("pp_ledger") && is_struct(global.pp_ledger)
        && (pp_ledger_flag(global.pp_ledger, "percy_killed") || pp_ledger_flag(global.pp_ledger, "percy_spared"))) {
        pp_ledger_set_flag(global.pp_ledger, "percy_resolved", true);
    }
    var _map = pp_map_load(_map_id);
    if (is_undefined(_map)) return undefined;
    var _spawn = pp_map_spawn_point(_map, _spawn_name);

    var _world = {
        map: _map,
        hero: pp_overworld_hero(_spawn.x, _spawn.y),
        actors: {},
        scene: undefined,
        dialogue: undefined,
        trigger_lock: PP_TRIGGER_LOCK_STEPS,
        marker_off: {},
        // The tile the feet stood on last step (card PP-FREE-MOVE rule 5). A touch trigger fires when the feet ENTER its
        // tile, so the tile he is standing on has to be remembered to tell an entry from a standstill: without it, a
        // walker standing still on a marker would fire it again the step its respawn counter ran out.
        enter_tx: _spawn.x,
        enter_ty: _spawn.y,
        cam_x: 0,
        cam_y: 0,
        camera_follow: true,
        cam_pan: undefined,
        fade: undefined,
        // The world's own frame clock, counted by pp_overworld_step and handed to pp_map_draw, which reads it for the
        // animated tiles. It is declared here because the first draw of any overworld reads it: a missing key ends the
        // game on the first frame (card FIRST-FIGHT-WIRE, measured in build/first_fight_game.log at pp_overworld_draw 478).
        steps: 0,
        shake_steps: 0,
        shake_strength: 0,
        // The whole screen flash a scene's `flash` command asks for (card t_531bc76c): frames left to draw and the
        // role the frame is flooded with. Declared here for the same reason `steps` is: the first draw of any overworld
        // reads its keys, and a missing one ends the game on that frame.
        flash_steps: 0,
        flash_role: "paper",
        music: "",
        sfx: "",
        battle_request: "",
        // LIFECYCLE 2026-12-01: steps left in which no new fight may start after one was handed to the app (the app needs a few
        // steps to swap modes, and the world kept stepping and re-touched the same officer 7 times).
        battle_hold: 0,
        battle_done: "",
        talk_request: "",
        // R2 (R01): a pending fight ask. While a fight_ask dialogue is open this holds the encounter id the YES
        // answer will start ("" when no ask is open), and fight_ask_marker holds the respawn key of a pedestrian
        // marker that asked, so declining leaves the pedestrian standing.
        fight_ask: "",
        fight_ask_marker: "",
        // PLAYTEST BATCH 2026-12-13 (round 2): an actor with fight_encounter (Mollie Dunn) talks first; when her box closes the
        // same fight ask every other NPC gives opens for this encounter ("" when none is pending).
        talk_ask: "",
        talk_ask_name: "",
        // The open shop menu (pp_shop.gml), undefined while closed. Declared at birth because the step and draw read it.
        shop: undefined,
        // The pause menu (pp_pause_menu.gml); closed until the menu key opens it. Declared at birth because step and draw read it.
        pause: pp_pause_menu_new(),
        // The walk state's step events (card t_bba01b96). A step boundary pushes one event here and plays nothing
        // itself; pp_audio_walk_events drains the queue once per step and plays the cue the event names, so a sound
        // is no longer started from inside the walk. Declared at birth because the drain reads it on the first step
        // of the game, and a key a struct does not carry is a crash on that step.
        walk_events: [],
        spawn_name: _spawn_name,
        map_changes: 0,
        calm_state: pp_world_calm()
    };
    pp_overworld_camera_follow(_world);

    // Spec 11 rule 4: entering a map saves once, silently, after the fade in. The arm carries the map the player
    // actually stands on; pp_save_autosave_step waits for the fade, and for any scene that opens here to finish.
    pp_save_autosave_arm(_map.id);

    // Card MUSIC-EVERYWHERE: the room's own cue starts the moment the room is the active one. This is the one door a first
    // entry, a PP_WARP launch, a load from a save and a mode swap back to the overworld all pass through.
    pp_audio_room(_map);

    // Story actors placed by the map data (card ASSEMBLE). One sailor on the lower deck is the first of them.
    // They are read from the map, never hardcoded here, so a new NPC is a data edit and not a code edit.
    if (is_array(_map.actors)) {
        for (var _i = 0; _i < array_length(_map.actors); _i += 1) {
            var _a = _map.actors[_i];
            var _live = pp_overworld_actor_new(_a);
            if (!is_undefined(_live)) _world.actors[$ string(_a.id)] = _live;
        }
    }
    return _world;
}

/// CALM FIX 2026-11-30: bring a LIVE world in line with the calm state without a map reload. The calm actors (the dealer) are
/// placed and the storm's actors (calm_hide) removed; the calm markers and the storm read pp_world_calm live every frame.
function pp_overworld_actors_refresh(_world) {
    if (is_undefined(_world) || !is_struct(_world.map) || !is_array(_world.map.actors)) return;
    for (var _i = 0; _i < array_length(_world.map.actors); _i += 1) {
        var _a = _world.map.actors[_i];
        var _key = string(_a.id);
        var _live = pp_overworld_actor_new(_a);
        var _has = variable_struct_exists(_world.actors, _key);
        // R8: any actor the placement rule now refuses (gone, calm, condition or recruited) leaves the live map, not
        // only a calm_hide one. That is what takes Morgan off the bridge in the same session he is resolved, so the
        // bridge he stood on is walkable without a map reload, and it is what lets a condition actor appear.
        // 2026-12-12: while a scene runs, nobody who is already standing there is taken away (Morgan thanks the player after
        // morgan_resolved, Percy speaks after percy_recruited); the next sync after the scene ends removes them.
        if (is_undefined(_live) && _has && !pp_scene_running(_world.scene)) variable_struct_remove(_world.actors, _key);
        if (!is_undefined(_live) && !_has) _world.actors[$ _key] = _live;
    }
}

/// CALM FIX 2026-11-30: the live calm check. Runs on entering the overworld, after a fight, and every 15 steps. When the calm
/// begins it refreshes the actors and, once ever (flag calm_announced), shows the deadpan box.
function pp_calm_world_sync(_world) {
    if (is_undefined(_world)) return;
    pp_calm_evaluate();
    var _calm = pp_world_calm();
    // R8: refresh every sync (every 15 steps), not only on a calm change. A condition or gone flag set by a fight
    // mid session (Morgan resolved, so the dealer appears and Morgan leaves the bridge) is a placement change too,
    // and waiting for a map reload left both in the old state.
    pp_overworld_actors_refresh(_world);
    if (_calm != _world.calm_state) {
        _world.calm_state = _calm;
        // TIERS 2026-12-13: the quay's theme follows the calm (PP-03 storm to PP-18 calm); other rooms keep their cue.
        if (_calm) pp_save_request("calm");   // PHASE R: the map has just calmed; write it (once, on a settled screen)
        pp_audio_room(_world.map);
    }
    if (_calm && !pp_ledger_flag(global.pp_ledger, "calm_announced")
        && !pp_scene_running(_world.scene) && is_undefined(_world.dialogue) && is_undefined(_world.shop)) {
        pp_ledger_set_flag(global.pp_ledger, "calm_announced", true);
        _world.dialogue = pp_dialogue_open("calm_begins");
    }
}

function pp_overworld_hero(_tx, _ty) {
    return {
        tx: _tx,
        ty: _ty,
        px: _tx * PP_TILE,
        py: _ty * PP_TILE,
        facing: "down",
        // `moving` is what it always was: a SCRIPTED move owns him until it lands. The free walk does not set it (a
        // scene that waits for a rail would then wait for the player), so it has its own three keys below.
        moving: false,
        // The free walk's own state (card PP-FREE-MOVE): `walking` is the draw's question, `walk_px` is the distance
        // walked that times the two frame cycle, `walk_anim` is the frame it lands on, `step_px` is the distance since
        // the last footstep, and face_x / face_y are the input signs of the step before, which is what the facing rule
        // compares against to decide which component just changed.
        walking: false,
        walk_px: 0,
        walk_anim: 0,
        step_px: 0,
        face_x: 0,
        face_y: 0,
        // The DRAWN direction (card HERO-ZEUS): the sign pair of the last move, kept while he stands, so the eight
        // direction sheet shows a diagonal. `facing` stays the four way string the reach and the scenes read.
        dir_x: 0,
        dir_y: 1,
        from_x: _tx * PP_TILE,
        from_y: _ty * PP_TILE,
        to_x: _tx * PP_TILE,
        to_y: _ty * PP_TILE,
        steps: 0,
        total: 1
    };
}

/// Direction name to a unit vector. An unknown name is a stop, not a guess.
function pp_world_dir_vector(_dir) {
    switch (_dir) {
        case "up":    return { x: 0, y: -1 };
        case "down":  return { x: 0, y: 1 };
        case "left":  return { x: -1, y: 0 };
        case "right": return { x: 1, y: 0 };
    }
    show_debug_message("PP: unknown direction " + string(_dir));
    return { x: 0, y: 0 };
}

/// The four way facing a figure standing at (_fx, _fy) uses to look at the tile (_tx, _ty). The dominant axis wins
/// and a tie goes horizontal, the same rule the audit in tests/test_r15_facing.py checks the shipped data with.
/// Returns "" when the two stand on the same tile, because there is no direction to turn to.
function pp_world_face_toward(_fx, _fy, _tx, _ty) {
    var _dx = _tx - _fx;
    var _dy = _ty - _fy;
    if (_dx == 0 && _dy == 0) return "";
    if (abs(_dx) >= abs(_dy)) return (_dx > 0) ? "right" : "left";
    return (_dy > 0) ? "down" : "up";
}

/// Turn the hero and one other figure to face each other, for a talk that is about to start (card R15). Both facings
/// are set from the tiles they stand on, so a talk never opens sideways whatever the map actor's authored facing was
/// and whatever way the hero walked in. The hero's drawn direction and input signs follow his new facing, so the
/// next free walk reads a turn from the facing he was just given. Returns false and turns nobody when they already
/// share a tile.
function pp_overworld_face_each_other(_hero, _actor) {
    if (!is_struct(_hero) || !is_struct(_actor)) return false;
    var _hero_face = pp_world_face_toward(_hero.tx, _hero.ty, _actor.tx, _actor.ty);
    var _actor_face = pp_world_face_toward(_actor.tx, _actor.ty, _hero.tx, _hero.ty);
    if (_hero_face == "" || _actor_face == "") return false;
    _hero.facing = _hero_face;
    var _hd = pp_world_dir_vector(_hero_face);
    _hero.dir_x = _hd.x;
    _hero.dir_y = _hd.y;
    _hero.face_x = _hd.x;
    _hero.face_y = _hd.y;
    _actor.facing = _actor_face;
    return true;
}

// ---------------------------------------------------------------------------------------------------------------
// The feet, the walls and the walk (card PP-FREE-MOVE). Everything below is in PIXELS: the walker's own position is
// `px` / `py` at the top left of his 16x16 figure, the tile he stands on is read off his feet, and the only thing the
// tiles are asked is whether a tile may be walked on.

/// The tile the feet stand on. The feet are the bottom middle of the figure, so the tile is read from the feet's own
/// centre and a walker straddling a boundary belongs to the tile his feet are most in, which is also the tile a trigger
/// on that boundary fires from.
function pp_world_tile_at(_px, _py) {
    return {
        x: floor((_px + PP_TILE * 0.5) / PP_TILE),
        y: floor((_py + PP_TILE - PP_HERO_FEET_H * 0.5) / PP_TILE)
    };
}

/// Keep `tx` / `ty` (what the triggers, the actors, the save file and every log line read) in step with the pixels.
function pp_world_sync_tile(_hero) {
    var _t = pp_world_tile_at(_hero.px, _hero.py);
    _hero.tx = _t.x;
    _hero.ty = _t.y;
}

/// The collision hitbox: 10x6 at the bottom middle of the figure, in pixels. Inclusive bounds, so it is exactly
/// PP_HERO_FEET_W by PP_HERO_FEET_H pixels and never a pixel more.
function pp_world_feet_box(_px, _py) {
    var _x1 = _px + (PP_TILE - PP_HERO_FEET_W) * 0.5;
    var _y1 = _py + PP_TILE - PP_HERO_FEET_H;
    return { x1: _x1, y1: _y1, x2: _x1 + PP_HERO_FEET_W - 1, y2: _y1 + PP_HERO_FEET_H - 1 };
}

/// True when a trigger is not there right now, by the same gates the draw and the fire use: a pedestrian marker
/// before Percy is resolved (R12: this was the invisible wall in front of the blue house at the top left of the
/// quay, where Morgan used to stand; the pedestrian at 10,9 was hidden but still solid), a calm gated trigger on
/// the wrong side of calm, a condition flag that is not set (or is set, for a leading !), or a once trigger that
/// already fired. A hidden trigger must never block the walker, because nothing visible stands at its tile.
function pp_overworld_trigger_hidden(_world, _tr) {
    if (is_undefined(_tr)) return true;
    if (string(_tr.kind) == "marker" && pp_overworld_marker_hidden(_tr)) return true;
    if (variable_struct_exists(_tr, "once") && _tr.once && pp_overworld_trigger_seen(_world, _tr)) return true;
    if (variable_struct_exists(_tr, "calm")) {
        if (string(_tr.calm) == "only" && !pp_world_calm()) return true;
        if (string(_tr.calm) == "off" && pp_world_calm()) return true;
    }
    if (variable_struct_exists(_tr, "condition") && string(_tr.condition) != "") {
        var _cond = string(_tr.condition);
        var _want = true;
        if (string_char_at(_cond, 1) == "!") {
            _want = false;
            _cond = string_delete(_cond, 1, 1);
        }
        if (pp_ledger_flag(global.pp_ledger, _cond) != _want) return true;
    }
    return false;
}

/// True when the feet box would overlap a blocked tile or an actor if the figure stood at this position. The map is
/// asked per TILE (pp_map_walkable), which is the same collision grid every rail and every data checker already reads.
/// R2 (R11, R12): a tile that fires on confirm (a door, a sign, a shop, a scene) is also solid, so the hero stops in
/// front of it instead of clipping a step into the door art; confirm still reaches it from the tile ahead
/// (pp_overworld_confirm_target). A pedestrian marker is solid too, so the hero stops beside a pedestrian and talks
/// to them instead of standing on them; wild markers stay walkable so that is how they fire on touch. Touch triggers
/// stay walkable, because stepping onto them is how they fire.
function pp_world_blocked(_world, _px, _py) {
    var _b = pp_world_feet_box(_px, _py);
    var _tx1 = floor(_b.x1 / PP_TILE);
    var _tx2 = floor(_b.x2 / PP_TILE);
    var _ty1 = floor(_b.y1 / PP_TILE);
    var _ty2 = floor(_b.y2 / PP_TILE);
    // PHASE P: the body above the feet (12 wide, rows 2 to 7 of the figure) must stay out of solid decor (trees, grates, plaques, props).
    var _bx1 = floor((_px + PP_BODY_X1) / PP_TILE);
    var _bx2 = floor((_px + PP_BODY_X2) / PP_TILE);
    var _by1 = floor((_py + PP_BODY_Y1) / PP_TILE);
    var _by2 = floor((_py + PP_BODY_Y2) / PP_TILE);
    for (var _hy = _by1; _hy <= _by2; _hy += 1) {
        for (var _hx = _bx1; _hx <= _bx2; _hx += 1) {
            if (pp_map_decor(_world.map, _hx, _hy)) return true;
        }
    }
    for (var _ty = _ty1; _ty <= _ty2; _ty += 1) {
        for (var _tx = _tx1; _tx <= _tx2; _tx += 1) {
            if (!pp_map_walkable(_world.map, _tx, _ty)) return true;
            if (!is_undefined(pp_overworld_actor_at(_world, _tx, _ty))) return true;
            var _tr = pp_map_trigger_at(_world.map, _tx, _ty);
            if (!is_undefined(_tr) && !pp_overworld_trigger_hidden(_world, _tr)) {
                if (string(_tr.kind) == "marker") {
                    if (variable_struct_exists(_tr, "marker_kind") && string(_tr.marker_kind) == "pedestrian") {
                        var _mkey = string(_tx) + "_" + string(_ty);
                        if (!variable_struct_exists(_world.marker_off, _mkey)) return true;
                    }
                } else if (!pp_trigger_is_touch(_tr)) {
                    return true;
                }
            }
        }
    }
    return false;
}

/// The sideways offset, up to PP_CORNER_NUDGE pixels, that lets a blocked push go through; 0 when no offset within
/// reach makes the move legal (card PP-FREE-MOVE rule 2). The offset is tried nearest first and on both sides, and the
/// step onto the offset is tested as well as the move itself, so a nudge can never put the feet box somewhere the walk
/// could not have reached. A long wall offers no offset at all, which is why this costs nothing on a straight wall.
function pp_world_nudge(_world, _px, _py, _vx, _vy) {
    var _push_x = (_vx != 0);
    var _k = 1;
    var _s = -1;
    while (_k <= PP_CORNER_NUDGE) {
        _s = -1;
        while (_s <= 1) {
            var _ox = _push_x ? 0 : _s * _k;
            var _oy = _push_x ? _s * _k : 0;
            if (_s != 0
                && !pp_world_blocked(_world, _px + _ox, _py + _oy)
                && !pp_world_blocked(_world, _px + _ox + _vx, _py + _oy + _vy)) {
                return _push_x ? _oy : _ox;
            }
            _s += 2;
        }
        _k += 1;
    }
    return 0;
}

/// The facing rule for a free walk (card PP-FREE-MOVE rule 3): four directions for the sheet, and the component that
/// CHANGED this step wins. So a diagonal held from the start faces its horizontal half and keeps that face while both
/// keys stay down, adding the other axis turns him once, and letting one axis go leaves him facing the one still held.
function pp_world_face_input(_hero, _wx, _wy) {
    var _changed_x = (_wx != _hero.face_x);
    var _changed_y = (_wy != _hero.face_y);
    if (_wx != 0 && (_changed_x || _wy == 0)) {
        _hero.facing = (_wx > 0) ? "right" : "left";
    } else if (_wy != 0 && (_changed_y || _wx == 0)) {
        _hero.facing = (_wy > 0) ? "down" : "up";
    }
    _hero.face_x = _wx;
    _hero.face_y = _wy;
    _hero.dir_x = _wx;
    _hero.dir_y = _wy;
}

/// He is not walking this step: the cycle goes back to its standing frame, and the facing rule forgets which way the
/// input was pushing so the next push counts as a change.
function pp_world_stop_walk(_hero) {
    _hero.walking = false;
    _hero.walk_anim = 0;
    _hero.face_x = 0;
    _hero.face_y = 0;
}

/// Publish one walk step event (card t_bba01b96). A step boundary is a SIGNAL, not a sound: the walk says a step
/// happened, on which tile and under which cue name, and pp_audio_walk_events drains the queue once per step and
/// plays it. The tile is carried so the audio layer can later vary on it (a hatch landing and open field are one cue
/// today) and so a run log can place the sound on a tile without guessing.
function pp_world_step_event(_world, _kind) {
    if (!is_struct(_world)) return false;
    if (!variable_struct_exists(_world, "walk_events")) return false;
    var _e = { kind: _kind, tx: 0, ty: 0 };
    if (is_struct(_world.hero)) {
        _e.tx = _world.hero.tx;
        _e.ty = _world.hero.ty;
    }
    array_push(_world.walk_events, _e);
    return true;
}

/// The feet, in one place (card t_5abdc28d). Both walks the state machine runs, the free walk and a scene's rail,
/// count distance into the SAME `step_px`, and this helper turns that distance into step events: one event per
/// PP_FOOTSTEP_PX travelled, with the remainder kept for the next frame. Shared on purpose, because two copies of a
/// cadence rule is how a walk ends up one and a half footsteps a tile. One counter also means a handoff between the
/// two walks cannot double a step or drop one: the phase crosses the handoff instead of restarting on it.
/// Returns the number of events it published, which is the number a cadence check reads.
function pp_world_emit_steps(_world, _hero, _dist) {
    if (!is_struct(_world) || !is_struct(_hero)) return 0;
    if (!variable_struct_exists(_hero, "step_px")) return 0;
    if (_dist <= 0) return 0;
    _hero.step_px += _dist;
    var _n = 0;
    while (_hero.step_px >= PP_FOOTSTEP_PX) {
        _hero.step_px -= PP_FOOTSTEP_PX;
        if (pp_world_step_event(_world, "footstep")) _n += 1;
    }
    return _n;
}

// ---------------------------------------------------------------------------------------------------------------
// The field's d-pad routing (card t_bba01b96)
//
// While a box opened on the field is up, the box owns the d-pad and the walk is not stepped: only confirm turns a
// page or closes the box, and the walk is the player's again once it is closed. That is FLOW 2026-11-03, the author's
// own playtest ("a held direction no longer leaves the box, so nobody walks off mid line"), and it is what the three
// lock tests at the end of tests/test_walk_input.py pin.
//
// This card was written before that ruling and asks for the opposite: one Right press closes the box and starts the
// walk on the same press, instead of spending the press on the dialogue handler. The path for it exists here, in one
// function and behind one name, because the expensive half of that decision is not the three lines below, it is
// re-deriving which page shapes may leave and which flags a leave has to apply. It is OFF unless the environment
// names it, so no player and no capture gets it by accident:
//
//     PP_FIELD_LEAVE_ON_DIR=1
//
// A page that offers a choice keeps the d-pad in both modes, because up and down are its cursor (D2.4).
// The name is split so the literal in the macro is not itself a use of the name, the way PP_SLICE and PP_MUTE are
// written in pp_app.gml.
#macro PP_FIELD_LEAVE_ON_DIR "PP_" + "FIELD_LEAVE_ON_DIR"

/// Which ruling is in force this step: false is FLOW 2026-11-03 (the box keeps the d-pad), true is this card's
/// (a held direction leaves the box). Read once per step and never cached, so one run can be compared against the
/// other without a rebuild.
function pp_world_field_leave_on_dir() {
    return (environment_get_variable(PP_FIELD_LEAVE_ON_DIR) != "");
}

/// The one place a held direction may close a field box, and it runs BEFORE the box's own branch in
/// pp_overworld_step. It returns true when it left a box, and the caller then falls through to the walk on the same
/// step: the press that leaves the box is the press that moves him. A choice page is never left, and neither is a box
/// the player is not pushing a direction against.
///
/// It takes the frame's dialogue work with it: the box is closed and dropped here, so the branch below is skipped and
/// the confirm edge cannot advance a box that has already gone. That is the pressed-versus-held guard this card asks
/// for, kept in one place instead of two readers racing on one frame.
function pp_world_field_leave_step(_world) {
    if (!pp_world_field_leave_on_dir()) return false;
    if (!is_struct(_world)) return false;
    var _d = _world.dialogue;
    if (pp_dialogue_closed(_d)) return false;
    if (pp_dialogue_on_choice_page(_d)) return false;
    if (pp_walk_x() == 0 && pp_walk_y() == 0) return false;
    pp_dialogue_leave(_d);
    _world.dialogue = undefined;
    return true;
}

/// One step of free movement (card PP-FREE-MOVE). The input pair becomes a UNIT vector, the unit vector becomes pixels
/// at the walk speed (or the run speed while run is held), and the pixels are resolved ONE AXIS AT A TIME: the X move is
/// tried against the position the figure stands at, then the Y move against the X result. That order is the whole
/// reason a wall is slid along instead of stuck on, because a blocked axis simply stays where it was while the other
/// one keeps its share of the step.
function pp_world_free_step(_world) {
    var _hero = _world.hero;
    // A scripted move owns him: a held key must never fight a scene's rail.
    if (_hero.moving) return false;

    var _wx = pp_walk_x();
    var _wy = pp_walk_y();
    if (_wx == 0 && _wy == 0) {
        pp_world_stop_walk(_hero);
        return false;
    }

    pp_world_face_input(_hero, _wx, _wy);

    // One speed in eight directions: the pair is divided by its own length, so a diagonal spends 0.7071 of a step on
    // each axis and covers the ground a straight walk covers in the same time.
    var _speed = pp_action("run") ? PP_RUN_STEP_PX : PP_WALK_STEP_PX;
    var _len = point_distance(0, 0, _wx, _wy);
    var _vx = (_wx / _len) * _speed;
    var _vy = (_wy / _len) * _speed;

    var _moved_x = 0;
    var _moved_y = 0;
    var _hit_x = false;
    var _hit_y = false;

    if (_vx != 0) {
        if (!pp_world_blocked(_world, _hero.px + _vx, _hero.py)) {
            _hero.px += _vx;
            _moved_x = _vx;
        } else {
            _hit_x = true;
        }
    }
    if (_vy != 0) {
        if (!pp_world_blocked(_world, _hero.px, _hero.py + _vy)) {
            _hero.py += _vy;
            _moved_y = _vy;
        } else {
            _hit_y = true;
        }
    }

    // A push that a corner blocks by three pixels or less is walked round instead of into.
    if (_hit_x) {
        var _nudge_y = pp_world_nudge(_world, _hero.px, _hero.py, _vx, 0);
        if (_nudge_y != 0) {
            _hero.py += _nudge_y;
            _hero.px += _vx;
            _moved_x = _vx;
            _moved_y = _nudge_y;
            _hit_x = false;
            _hit_y = false;
        }
    }
    if (_hit_y) {
        var _nudge_x = pp_world_nudge(_world, _hero.px, _hero.py, 0, _vy);
        if (_nudge_x != 0) {
            _hero.px += _nudge_x;
            _hero.py += _vy;
            _moved_x = _nudge_x;
            _moved_y = _vy;
            _hit_y = false;
        }
    }

    var _dist = point_distance(0, 0, _moved_x, _moved_y);
    if (_dist <= 0) {
        // Blocked on both axes, so the feet do not move and the cycle does not run: a walker pushed into a wall is
        // standing still with a direction held, which is not a walk.
        pp_world_stop_walk(_hero);
        return false;
    }

    _hero.walking = true;
    // The two frame cycle is timed to the PIXELS WALKED, not to the steps held (card PP-FREE-MOVE rule 3): a walker
    // pushed into a corner keeps both feet planted, and a runner cycles at the speed he is actually covering.
    _hero.walk_px += _dist;
    _hero.walk_anim = floor(_hero.walk_px / PP_WALK_FRAME_PX) mod 2;
    // Card t_bba01b96: a step boundary is a SIGNAL, not a sound. The walk says a step happened and the audio
    // layer decides what that sounds like (pp_audio_walk_events, called once per step from obj_pp_game). Before
    // this, the walk started the cue itself, so the one module that owns the mix was the one module the walk
    // could not go through. Card t_5abdc28d: the counting lives in pp_world_emit_steps, which the rail move below
    // also calls, so both walks share one counter and one cadence.
    pp_world_emit_steps(_world, _hero, _dist);
    pp_world_sync_tile(_hero);
    return true;
}

/// Start a SCRIPTED move along a tile path (a scene's rail). A blocked tile stops the move where it is, and says so once.
/// Card PP-FREE-MOVE rule 6: the free walk leaves the figure anywhere in a tile, and a tile path has to start from a
/// tile, so he is snapped to the nearest tile centre first and the path is measured from there. The caller's target is
/// a DELTA from where he stood, so the same delta is applied to the tile the snap landed on: a figure nudged one tile by
/// the snap still walks the tiles the scene asked for, instead of one less.
function pp_world_start_move(_world, _tx, _ty, _steps_per_tile) {
    var _hero = _world.hero;
    if (_hero.moving) return false;
    var _delta_x = _tx - _hero.tx;
    var _delta_y = _ty - _hero.ty;
    _hero.px = round(_hero.px / PP_TILE) * PP_TILE;
    _hero.py = round(_hero.py / PP_TILE) * PP_TILE;
    pp_world_sync_tile(_hero);
    _tx = _hero.tx + _delta_x;
    _ty = _hero.ty + _delta_y;
    var _sx = sign(_tx - _hero.tx);
    var _sy = sign(_ty - _hero.ty);
    if (_tx != _hero.tx && _ty != _hero.ty) {
        show_debug_message("PP: no diagonal moves");
        return false;
    }
    // Every tile on the way must be walkable, so a rail cannot end inside a wall.
    var _cx = _hero.tx;
    var _cy = _hero.ty;
    var _guard = 0;
    while ((_cx != _tx || _cy != _ty) && _guard < 128) {
        _cx += _sx;
        _cy += _sy;
        if (!pp_map_walkable(_world.map, _cx, _cy)) {
            show_debug_message("PP: blocked move to " + string(_tx) + "," + string(_ty));
            return false;
        }
        _guard += 1;
    }
    _hero.moving = true;
    // The hero faces the way he walks, for a scene's rail move as much as for a press: pp_scene's own `move` used to
    // leave the facing where the last press put it, so a scene that walked him right left him looking left and the
    // confirm on the tile ahead read the tile behind (card t_009836b9, the deck's fight trigger).
    if (_sx != 0) {
        _hero.facing = (_sx > 0) ? "right" : "left";
        _hero.dir_x = (_sx > 0) ? 1 : -1;
        _hero.dir_y = 0;
    } else if (_sy != 0) {
        _hero.facing = (_sy > 0) ? "down" : "up";
        _hero.dir_x = 0;
        _hero.dir_y = (_sy > 0) ? 1 : -1;
    }
    // Card t_bba01b96 emitted one step event here, at the rail's start, and pp_world_move_step published nothing:
    // a five tile scene crossing therefore played ONE footstep for all five tiles (card t_5abdc28d, the dropped
    // steps). The rail now counts its steps by the pixels it actually walks, in pp_world_move_step, so its cadence
    // is the free walk's cadence and a long crossing is heard for as long as it lasts.
    _hero.from_x = _hero.px;
    _hero.from_y = _hero.py;
    _hero.to_x = _tx * PP_TILE;
    _hero.to_y = _ty * PP_TILE;
    _hero.tx = _tx;
    _hero.ty = _ty;
    _hero.steps = 0;
    var _dist = abs(_tx * PP_TILE - _hero.from_x) + abs(_ty * PP_TILE - _hero.from_y);
    _hero.total = max(1, (_dist / PP_TILE) * _steps_per_tile);
    return true;
}

/// One step of a scripted move; the walker stays whole pixel and finishes the tile. The free walk does NOT come through
/// here (card PP-FREE-MOVE): a rail is a tile path, and pp_scene is its only caller.
function pp_world_move_step(_world) {
    var _hero = _world.hero;
    if (!_hero.moving) return;
    // The pixels he covers this step are what the feet count (card t_5abdc28d): the rail used to fire one event for
    // the whole move, so a scene that walks him five tiles was heard once.
    var _px0 = _hero.px;
    var _py0 = _hero.py;
    _hero.steps += 1;
    _hero.walking = true;
    _hero.walk_anim = floor(_hero.steps / 4) mod 2;
    var _t = _hero.steps / _hero.total;
    if (_t >= 1) {
        _hero.px = _hero.to_x;
        _hero.py = _hero.to_y;
        _hero.moving = false;
        _hero.walking = false;
        _hero.walk_anim = 0;
        _hero.steps = _hero.total;
        pp_world_sync_tile(_hero);
        // The landing step is counted before the hatch, so the tile he arrives on and the step that brought him
        // there are one moment in the queue.
        pp_world_emit_steps(_world, _hero, point_distance(_px0, _py0, _hero.px, _hero.py));
        // Card SFX-WIRE: a hatch is a tile, not a trigger, so the sound fires when the hero lands on one.
        var _kind = pp_map_tile_kind(_world.map, _hero.tx, _hero.ty);
        if (string_pos("hatch", _kind) > 0) pp_audio_play("door_hatch");
        return;
    }
    _hero.px = floor(lerp(_hero.from_x, _hero.to_x, _t));
    _hero.py = floor(lerp(_hero.from_y, _hero.to_y, _t));
    pp_world_emit_steps(_world, _hero, point_distance(_px0, _py0, _hero.px, _hero.py));
}

/// Ask for a whole screen flash (card t_531bc76c): N frames of the frame flooded in one role the room's palette set
/// declares. It spends no steps of the scene, because the world's own clock counts it down in pp_overworld_step; a
/// step count of zero or less asks for nothing rather than for a flash nobody can see.
function pp_world_flash(_world, _steps, _role) {
    if (!is_struct(_world)) return false;
    var _frames = round(_steps);
    if (_frames <= 0) return false;
    _world.flash_steps = min(_frames, PP_FLASH_MAX_STEPS);
    if (is_string(_role) && _role != "") _world.flash_role = _role;
    return true;
}

function pp_world_spawn_actor(_world, _name, _tx, _ty) {
    _world.actors[$ string(_name)] = { name: _name, tx: _tx, ty: _ty, px: _tx * PP_TILE, py: _ty * PP_TILE };
}

function pp_world_destroy_actor(_world, _name) {
    if (variable_struct_exists(_world.actors, string(_name))) {
        variable_struct_remove(_world.actors, string(_name));
    }
}

/// Follow the hero, clamped so the view never shows outside the map. This is the SNAP: it is called when a map loads, a
/// map is swapped and a scene hands control back, and it puts the view exactly where it belongs so nothing is seen
/// sliding into place. The per step follow is pp_overworld_camera_step.
function pp_overworld_camera_follow(_world) {
    var _map = _world.map;
    var _full = pp_map_pixel_size(_map);
    _world.cam_x = clamp(_world.hero.px + PP_TILE * 0.5 - PP_FRAME_W * 0.5, 0, max(0, _full.w - PP_FRAME_W));
    _world.cam_y = clamp(_world.hero.py + PP_TILE * 0.5 - PP_FRAME_H * 0.5, 0, max(0, _full.h - PP_FRAME_H));
}

/// The per step follow (card PP-FREE-MOVE rule 5). The target is the same clamped centre pp_overworld_camera_follow
/// computes, and there are two ways to reach it, because the two cases want opposite things:
///
/// WHILE HE WALKS the camera takes his own pixel, exactly: cam = floor(target), which is the hero's own floor less the
/// constant half tile the target adds, so the figure sits on the same screen pixel for the whole walk and the world
/// slides under him. The float camera this replaced could not do that. A lerp lags the walker by (1 - smooth) / smooth
/// of his speed, and while it lags his pixel and the camera's pixel cross their own rounding boundaries at different
/// moments, which on a diagonal (0.7071 of a step on each axis) makes the figure bob one pixel against a grid that is
/// standing still, about two frames in three. That bob is exactly the jitter the card forbids, and it is only visible
/// on the diagonals the card was written for.
///
/// WHILE HE STANDS the camera eases the rest of the way (PP_CAMERA_SMOOTH of the distance each step) and snaps the last
/// pixel, so a map load, a scene handback or a step out of a doorway slides into place instead of jumping. Nothing is
/// moving under it then, so there is no bob to make.
function pp_overworld_camera_step(_world) {
    var _map = _world.map;
    var _full = pp_map_pixel_size(_map);
    var _target_x = clamp(_world.hero.px + PP_TILE * 0.5 - PP_FRAME_W * 0.5, 0, max(0, _full.w - PP_FRAME_W));
    var _target_y = clamp(_world.hero.py + PP_TILE * 0.5 - PP_FRAME_H * 0.5, 0, max(0, _full.h - PP_FRAME_H));
    if (_world.hero.walking == true) {
        _world.cam_x = floor(_target_x);
        _world.cam_y = floor(_target_y);
        return;
    }
    _world.cam_x = lerp(_world.cam_x, _target_x, PP_CAMERA_SMOOTH);
    _world.cam_y = lerp(_world.cam_y, _target_y, PP_CAMERA_SMOOTH);
    if (abs(_target_x - _world.cam_x) < 1) _world.cam_x = _target_x;
    if (abs(_target_y - _world.cam_y) < 1) _world.cam_y = _target_y;
}

/// Start a scene over the current map.
function pp_overworld_start_scene(_world, _scene_id) {
    _world.scene = pp_scene_new(_scene_id, _world);
    return _world.scene;
}

#macro PP_BATTLE_HOLD_STEPS 15

/// Start an encounter: the app owns the mode swap, the world only asks.
function pp_overworld_start_encounter(_world, _encounter_id) {
    if (_world.battle_request != "" || _world.battle_hold > 0) return false;
    _world.battle_request = _encounter_id;
    // The proof line FIRST-FIGHT-WIRE asks for: one unconditional line naming the encounter, the map and the tile the
    // hero stood on when the trigger fired, so a run that reached the fight and a run that never did can be told apart
    // from the log alone. It is deliberately not behind PP_DEBUG, because the release build is where that proof is wanted.
    show_debug_message("PP: battle start " + string(_encounter_id) + " on " + string(_world.map.id)
        + " " + string(_world.hero.tx) + "," + string(_world.hero.ty));
    // Card t_009836b9: a fight the route names puts the route on that row, whichever door started it.
    pp_route_battle_started(_encounter_id);
    return true;
}

/// R2 (R01): the encounter a talkable actor fights, or "" when talking to them never starts a fight. Morgan and
/// Percy are storm map bosses and never asked (they carry scenes, so pp_flow_actor_scene_due owns them first);
/// the shopkeeper, the dealer and the save stars are not fighters either. Only actors with a mapped encounter ask.
function pp_overworld_actor_encounter(_actor) {
    var _id = string(_actor.name);
    if (_id == "morgan" || _id == "percy") return "";
    if (variable_struct_exists(_actor, "scene") && string(_actor.scene) != "") return "";
    if (_id == "navy_sailor") return "tutorial_sailors";
    return "";
}

/// R2 (R01): open the fight ask for an encounter. The fight_ask dialogue carries YES and NO choices; YES sets the
/// fight_ask_yes flag and the close of that dialogue starts the fight (see the dialogue branch of
/// pp_overworld_step). _marker_key is the pedestrian marker respawn key, "" for an actor ask.
function pp_overworld_fight_ask(_world, _encounter_id, _marker_key, _name) {
    _world.fight_ask = string(_encounter_id);
    _world.fight_ask_marker = string(_marker_key);
    // PHASE I 2026-12-13: an encounter may word its own ask (fight_ask_<encounter id>, Mollie Dunn), the same YES and NO choices.
    var _ask_id = "fight_ask";
    if (!is_undefined(pp_data_find(global.pp_data.dialogue.dialogue, "fight_ask_" + string(_encounter_id)))) _ask_id = "fight_ask_" + string(_encounter_id);
    _world.dialogue = pp_dialogue_open(_ask_id);
    show_debug_message("PP dialogue: fight_ask with " + string(_name) + " encounter " + string(_encounter_id));
    return true;
}

/// Start a persona talk: the app owns the mode swap, the world only asks. The id is a persona card in
/// data/talk_personas.json (card t_0fda85b8), not an encounter, so no battle and no turn economy follows.
function pp_overworld_start_talk(_world, _persona_id) {
    if (_world.talk_request != "") return false;
    _world.talk_request = _persona_id;
    show_debug_message("PP: talk start " + string(_persona_id) + " on " + string(_world.map.id)
        + " " + string(_world.hero.tx) + "," + string(_world.hero.ty));
    return true;
}

/// Called by the battle mode when it hands control back. `_handoff_scene` is the scene id the fight handed over, or ""
/// when it handed nothing over; a caller that passes three arguments passes none.
///
/// Card t_905a18ce (F2): an interrupted fight names a scene, and spec 18 section 4 step 4 says the caller continues
/// with no press, so the scene is started HERE, through the one scene door, in the same call that takes the outcome.
/// That is what makes the caller the owner of the handover instead of the fight: the battle mode clears the battle and
/// hands two values over, and this door is the only place a world's scene is replaced. The scene launched path is the
/// same door, so a scene that ran a fight gets the interruption scene in place of the runner that waited for it, which
/// is what spec 18 section 4 step 6 asks for: the fight is not resumed, and control returns to the map when the
/// interruption scene ends. Kill and spare hand nothing over, so `battle_done` still carries the word a waiting scene
/// advances on (pp_scene's `battle` state).
function pp_overworld_battle_finished(_world, _encounter_id, _outcome, _handoff_scene) {
    if (is_undefined(_world)) return;
    // PHASE R (2026-12-13): every finished fight asks for one progress write (kill, spare, ambulance, flee, handoff). It is written on the
    // first settled overworld step, after the result dialogues, so the flags this call sets are in it. A lost fight goes through the
    // game over flow and does not ask.
    if (string(_outcome) != "lose" && string(_outcome) != "defeat" && string(_outcome) != "down") pp_save_request("battle " + string(_outcome));
    var _enc = pp_data_find(global.pp_data.encounters.encounters, _encounter_id);
    if (!is_undefined(_enc)) {
        var _flags = [];
        if (_outcome == "spare" && variable_struct_exists(_enc, "flags_on_spare")) _flags = _enc.flags_on_spare;
        if (_outcome == "kill" && variable_struct_exists(_enc, "flags_on_kill")) _flags = _enc.flags_on_kill;
        var _i = 0;
        while (_i < array_length(_flags)) {
            pp_ledger_set_flag(global.pp_ledger, _flags[_i], true);
            _i += 1;
        }
    }
    _world.trigger_lock = PP_TRIGGER_LOCK_STEPS;
    _world.battle_hold = 0;
    // WANTED (2026-12-02): the Percy fight ending marks Percy resolved on both routes, so the civilians are
    // present and fightable after Percy on the spare route and the kill route alike, and puts wanted at
    // exactly 0 whether Percy was killed or spared (pp_police_reset_wanted). A defeat or an interruption
    // of the Percy fight does neither.
    if ((_outcome == "kill" || _outcome == "spare") && pp_flow_encounter_enemy(_encounter_id) == "percy") {
        pp_ledger_set_flag(global.pp_ledger, "percy_resolved", true);
        pp_police_reset_wanted(_world);
    }
    pp_police_battle_finished(_world, _encounter_id, _outcome);
    // Card FLOW: the D7 result line, the killed actor gone from the room, the spared one released from the storm.
    pp_flow_battle_result(_world, _encounter_id, _outcome);
    // R16 (2026-12-04): a killed NPC or wild marker is gone for the run, not for a respawn window. Every
    // marker that names this encounter, and every pedestrian marker whose drawn look is this encounter,
    // goes on a permanent clock, and a map actor with this enemy id is destroyed now.
    // PLAYTEST BATCH 2026-12-13 (Phase G): an actor that offered this fight (Mollie Dunn, her own enemy) leaves the map on a kill,
    // and stops offering it after a spare (the spared variant takes her place the next time the map loads). Her own enemy id
    // only: another pedestrian of the same look is a different enemy and is never touched.
    var _fa_names = variable_struct_get_names(_world.actors);
    for (var _fa = 0; _fa < array_length(_fa_names); _fa++) {
        var _fa_actor = _world.actors[$ _fa_names[_fa]];
        if (!variable_struct_exists(_fa_actor, "fight_encounter") || string(_fa_actor.fight_encounter) != string(_encounter_id)) continue;
        if (_outcome == "kill") pp_world_destroy_actor(_world, _fa_names[_fa]);
        else if (_outcome == "spare") _fa_actor.fight_encounter = "";
    }
    if (_outcome == "kill") {
        var _killed_enemy = pp_flow_encounter_enemy(_encounter_id);
        if (_killed_enemy != "") {
            pp_ledger_set_flag(global.pp_ledger, string(_killed_enemy) + "_killed", true);
            pp_world_destroy_actor(_world, _killed_enemy);
        }
        var _ktrs = _world.map.triggers;
        for (var _ki = 0; _ki < array_length(_ktrs); _ki++) {
            if (string(_ktrs[_ki].kind) != "marker") continue;
            var _match = (string(_ktrs[_ki].id) == string(_encounter_id));
            if (!_match && variable_struct_exists(_ktrs[_ki], "marker_kind") && string(_ktrs[_ki].marker_kind) == "pedestrian") {
                _match = (pp_overworld_ped_encounter(_ktrs[_ki]) == string(_encounter_id));
            }
            if (_match) _world.marker_off[$ string(_ktrs[_ki].x) + "_" + string(_ktrs[_ki].y)] = 999999;
        }
        show_debug_message("PP: killed NPC gone " + string(_encounter_id));
    }
    // R2 (R16, R17): what a spare does on the map, by who was spared.
    if (_outcome == "spare") pp_overworld_spare_effect(_world, _encounter_id);
    // Card t_009836b9: the route follows the fight out too, so the step after the demo's first fight is the save step
    // the route authors. The call sits before the handoff branch because an interrupted fight hands a scene over and
    // the route still has to move on from the fight row.
    pp_route_battle_finished(_encounter_id);
    // G7 2026-12-17: death resets wanted; the last monster killed post credits grants the remade
    // Master Bolt and opens its scene dialogue (pp_postcredits.gml).
    pp_postcredits_battle_finished(_world, _encounter_id, _outcome);

    if (!is_string(_handoff_scene) || _handoff_scene == "") {
        _world.battle_done = _outcome;
        return;
    }

    // battle_done stays empty: the outcome travelled as the scene id, and a scene still waiting on a fight must not
    // read this handover as its own result and step past the story that was just started over it.
    _world.battle_done = "";
    pp_overworld_start_scene(_world, _handoff_scene);
    // One unconditional line, like the battle start line: a run that played the middle act and a run that never did
    // can be told apart from the log alone (the same reason FIRST-FIGHT-WIRE gives).
    show_debug_message("PP: fight handed over to scene " + string(_handoff_scene) + " with no press");
}

/// R2 (R16, R17): what a spare does on the map. Percy the map boss mysteriously heals (a flag and a log line; he
/// was never destroyed by a spare). A spared storm enemy (a wild marker, not Morgan) goes away for the run: its
/// marker clock is set past any respawn, because the wild respawn is only 30 steps. A spared NPC with no damage
/// done stays on the map. A spared NPC who took damage disappears, the NHS takes them (a dialogue line), mercy
/// falls by the damage share, and damage at or over half their max also counts as one wanted incident (heat),
/// which is less than a kill breaking the same rules. Morgan is never touched here; his own spare flow owns him.
function pp_overworld_spare_effect(_world, _encounter_id) {
    var _enemy = pp_flow_encounter_enemy(_encounter_id);
    var _damage = 0;
    var _max_hp = 0;
    var _mercy = -1;
    if (is_struct(global.pp) && variable_struct_exists(global.pp, "last_battle") && is_struct(global.pp.last_battle)) {
        if (variable_struct_exists(global.pp.last_battle, "damage_done")) _damage = global.pp.last_battle.damage_done;
        if (variable_struct_exists(global.pp.last_battle, "enemy_max_hp")) _max_hp = global.pp.last_battle.enemy_max_hp;
        if (variable_struct_exists(global.pp.last_battle, "mercy")) _mercy = global.pp.last_battle.mercy;
    }
    if (_enemy == "percy") {
        pp_ledger_set_flag(global.pp_ledger, "percy_healed_mystery", true);
        show_debug_message("PP: Percy mysteriously healed after the spare");
        return;
    }
    if (_enemy == "morgan") return;
    var _enc = pp_data_find(global.pp_data.encounters.encounters, _encounter_id);
    var _ped = is_struct(_enc) && variable_struct_exists(_enc, "pedestrian") && _enc.pedestrian;
    if (!_ped) {
        // A storm enemy spared: gone for the run. Every marker that names this encounter is put on a long clock.
        var _trs = _world.map.triggers;
        for (var i = 0; i < array_length(_trs); i++) {
            if (string(_trs[i].kind) == "marker" && string(_trs[i].id) == string(_encounter_id)) {
                _world.marker_off[$ string(_trs[i].x) + "_" + string(_trs[i].y)] = 999999;
            }
        }
        show_debug_message("PP: storm enemy spared and gone " + string(_encounter_id));
        return;
    }
    if (_damage <= 0) {
        show_debug_message("PP: NPC spared clean, stays on the map " + string(_encounter_id));
        return;
    }
    // Damaged mercy: the NHS takes them. Mercy falls by the share of their max HP the fight took.
    if (_mercy >= 0 && _max_hp > 0) {
        global.pp.last_battle.mercy = clamp(floor(_mercy * (1 - clamp(_damage / _max_hp, 0, 1))), 0, 100);
    }
    if (_max_hp > 0 && _damage * 2 >= _max_hp) {
        pp_ledger_add_civilian_kill(global.pp_ledger);
        show_debug_message("PP: damaged mercy counted as one wanted incident");
    }
    // PHASE O: the ambulance takes them for the run. The flag is saved; the live actors (Mollie Dunn's rows name this
    // encounter in fight_encounter) and every marker of this encounter leave now, and the placement rules keep them off after a load.
    pp_ledger_set_flag(global.pp_ledger, pp_encounter_nhs_flag(_encounter_id), true);
    if (is_array(_world.map.actors)) {
        for (var _ni = 0; _ni < array_length(_world.map.actors); _ni++) {
            var _na = _world.map.actors[_ni];
            if (variable_struct_exists(_na, "fight_encounter") && string(_na.fight_encounter) == string(_encounter_id)) pp_world_destroy_actor(_world, string(_na.id));
        }
    }
    var _ntrs = _world.map.triggers;
    for (var _nj = 0; _nj < array_length(_ntrs); _nj++) {
        if (string(_ntrs[_nj].kind) != "marker") continue;
        var _nmatch = (string(_ntrs[_nj].id) == string(_encounter_id));
        if (!_nmatch && variable_struct_exists(_ntrs[_nj], "marker_kind") && string(_ntrs[_nj].marker_kind) == "pedestrian") {
            _nmatch = (pp_overworld_ped_encounter(_ntrs[_nj]) == string(_encounter_id));
        }
        if (_nmatch) _world.marker_off[$ string(_ntrs[_nj].x) + "_" + string(_ntrs[_nj].y)] = 999999;
    }
    _world.dialogue = pp_dialogue_open("mercy_nhs");
    show_debug_message("PP: NPC taken to hospital by the NHS " + string(_encounter_id) + " damage " + string(_damage));
}

/// A once trigger is remembered in the ledger so a door stays open across a save and load (spec 04 rule 3).
function pp_overworld_trigger_seen(_world, _trigger) {
    return pp_ledger_flag(global.pp_ledger, pp_overworld_trigger_flag(_world, _trigger));
}

function pp_overworld_trigger_flag(_world, _trigger) {
    return "trig_" + string(_world.map.id) + "_" + string(_trigger.x) + "_" + string(_trigger.y);
}

/// The sprite a side fight's marker is drawn as, or "" for any other marker (which keeps the plain block).
function pp_overworld_marker_sprite(_encounter_id) {
    var _name = "";
    switch (_encounter_id) {
        case "quay_gull": _name = "spr_pp_bul_gull"; break;
        case "quay_rats": _name = "spr_pp_bul_rat"; break;
        case "quay_knot": _name = "spr_pp_bul_knot"; break;
        case "quay_wave": _name = "spr_pp_bul_wave"; break;
        case "office_slime": _name = "spr_pp_bul_slime"; break;
    }
    if (_name != "" && !pp_art_has(_name)) return "";
    return _name;
}

/// Draw a side fight's marker: the bullet art of its attack, centred on its tile, so the player sees a gull, a rat or a
/// puddle and not a block (the wave is 16 wide). Frames 0 and 1 only; the second pair of a sheet is for bullets.
function pp_overworld_side_marker_draw(_world, _tr, _name, _ox, _oy) {
    var _sw = pp_art_info(_name).frame_w;
    var _sx = _tr.x * PP_TILE - floor(_world.cam_x) + ((PP_TILE - _sw) div 2) + _ox;
    var _sy = _tr.y * PP_TILE - floor(_world.cam_y) + ((PP_TILE - _sw) div 2) + _oy;
    // R16 (2026-12-04): the quay gull bobs in place. Markers never move their tile (no code moves a
    // marker), so without this the gull stood frozen; the bob is draw only, the trigger tile is unchanged.
    if (string(_tr.id) == "quay_gull") _sy += (((_world.steps div 15) mod 3) - 1) * 2;
    pp_art_draw_plain(_name, pp_art_frame_at(_name, _world.steps) mod 2, _sx, _sy);
}

/// True once Percy is out of the story, killed, spared or resolved. Pedestrians and police do not exist before this.
function pp_world_percy_gone() {
    if (!variable_global_exists("pp_ledger")) return false;
    return pp_ledger_flag(global.pp_ledger, "percy_resolved") || pp_ledger_flag(global.pp_ledger, "percy_killed")
        || pp_ledger_flag(global.pp_ledger, "percy_spared");
}

/// True when the calm gate hides this marker: calm only before calm, calm off after it. Pedestrian (civilian)
/// markers are not calm gated at all (2026-12-02): they are hidden until Percy is resolved on either route,
/// and present and fightable after Percy on the spare route and the kill route alike. Their presence is
/// never tied to all_encounters_killed; ending the storm stays as it is.
function pp_overworld_marker_hidden(_tr) {
    if (variable_struct_exists(_tr, "marker_kind") && string(_tr.marker_kind) == "pedestrian") {
        // R16 (2026-12-04): a killed pedestrian is gone for the run. The kill flag is in the save, so the
        // NPC stays gone after a load. The old respawn clock brought them back.
        var _enc = pp_overworld_ped_encounter(_tr);
        if (_enc != "" && pp_ledger_flag(global.pp_ledger, pp_encounter_kill_flag(_enc))) return true;
        if (_enc != "" && pp_ledger_flag(global.pp_ledger, pp_encounter_nhs_flag(_enc))) return true;
        // 2026-12-12 (Nayil): no pedestrian exists (no draw, no collision, no interaction, no fight) until Percy is
        // resolved, the Solent student included; the old look 9 exception stood him on the quay before Percy.
        return !pp_world_percy_gone();
    }
    if (!variable_struct_exists(_tr, "calm")) return false;
    if (string(_tr.calm) == "only") return !pp_world_calm();
    if (string(_tr.calm) == "off") return pp_world_calm();
    return false;
}

/// R3 (R27): the deterministic pedestrian look. A look pinned in the trigger row wins only when it is inside the
/// per type frame range 8 to 29; an out of range pin falls through to the hash below, so a bad data edit can never
/// draw the dealer frame, frame 0 to 6, or past the last frame of the 30 frame sheet. Otherwise the look is a hash
/// of the trigger id and its tile, in the per type frame range 8 to 29, so the same marker always draws the same
/// frame. Frames 0 to 6 are the generic crowd and 7 is the dealer, and neither is ever handed out here:
/// pp_overworld_draw_actors keeps the dealer on frame 7 and test_r2_round2 pins the quay looks to 8 to 15. No random
/// or step count is read, so a reload cannot dress the same pedestrian differently.
function pp_overworld_ped_look(_tr) {
    if (variable_struct_exists(_tr, "look") && _tr.look >= 8 && _tr.look <= 29) return _tr.look;
    var _id = string(_tr.id);
    var _hash = 0;
    var _i = 1;
    while (_i <= string_length(_id)) {
        _hash = (_hash * 31 + ord(string_char_at(_id, _i))) mod 1000003;
        _i += 1;
    }
    _hash = (_hash + _tr.x * 7 + _tr.y * 13) mod 22;
    return 8 + _hash;
}

/// R3 (R27): the encounter whose battle sprite matches a pedestrian frame. Frames 8 and up of ped_ow_v1
/// are one frame per pedestrian type in the order of art/make_pedestrians.py LOOKS (look_index is 8 plus
/// the roster index), so frame 8 is walk_soton_student and frame 29 is walk_crane_op. The cloth colour of
/// each frame is the type's own colour from that table, which is why this is the closest frame to the
/// battle sprite: it is the frame authored for that battle sprite. "" for any frame outside 8 to 29.
function pp_overworld_ped_encounter_for_look(_look) {
    var _ids = ["walk_soton_student", "walk_solent_student", "walk_chip_shop", "walk_landlord", "walk_foreman",
        "walk_ladder", "walk_saints_fan", "walk_pompey_fan", "walk_cruise_tourist", "walk_greggs", "walk_warden",
        "walk_gull_thief", "walk_spoons", "walk_hen_do", "walk_ferry", "walk_wi_lady", "walk_mudlark",
        "walk_busker", "walk_dog_walker", "walk_sotonian", "walk_cyclist", "walk_crane_op"];
    var _k = _look - 8;
    if (_k < 0 || _k >= array_length(_ids)) return "";
    return _ids[_k];
}

/// R3 (R27): the encounter a pedestrian marker starts. The drawn frame decides, so the battle sprite is
/// the one the player saw on the map. A frame outside the per type range returns "", and the caller falls
/// back to pp_pedestrian_pick, never to a random pick and never to an empty encounter id.
function pp_overworld_ped_encounter(_tr) {
    return pp_overworld_ped_encounter_for_look(pp_overworld_ped_look(_tr));
}

/// Draw a pedestrian marker from the generic pedestrian sheet. Returns true when it handled the marker (drawn, or
/// respawning), false for any other marker or when the sheet is missing (the plain block then draws).
function pp_overworld_ped_draw(_world, _tr, _ox, _oy) {
    if (!variable_struct_exists(_tr, "marker_kind") || string(_tr.marker_kind) != "pedestrian") return false;
    if (!pp_art_has(PP_PED_SHEET)) return false;
    if (variable_struct_exists(_world.marker_off, string(_tr.x) + "_" + string(_tr.y))) return true;
    // R16: a killed pedestrian is not drawn, even after the respawn clock runs out.
    var _enc = pp_overworld_ped_encounter(_tr);
    if (_enc != "" && pp_ledger_flag(global.pp_ledger, pp_encounter_kill_flag(_enc))) return true;
    var _look = pp_overworld_ped_look(_tr);
    pp_art_draw(PP_PED_SHEET, _look, _tr.x * PP_TILE - floor(_world.cam_x) + _ox, _tr.y * PP_TILE - floor(_world.cam_y) + _oy, PP_UNTINTED, 1);
    return true;
}

/// Fire one trigger. Unknown kinds are reported and skipped rather than silently ignored.
function pp_overworld_fire(_world, _trigger) {
    if (is_undefined(_trigger)) return;
    if (_trigger.once && pp_overworld_trigger_seen(_world, _trigger)) return;
    // Calm quay (2026-11-30): calm only triggers exist after all_encounters_killed; calm off ones (the bridge wind) stop.
    if (variable_struct_exists(_trigger, "calm")) {
        if (string(_trigger.calm) == "only" && !pp_world_calm()) return;
        if (string(_trigger.calm) == "off" && pp_world_calm()) return;
    }
    if (_trigger.condition != "") {
        // Card FLOW: a leading ! says the flag must NOT be set (the bridge wind while Morgan is unresolved).
        var _cond = string(_trigger.condition);
        var _want = true;
        if (string_char_at(_cond, 1) == "!") {
            _want = false;
            _cond = string_delete(_cond, 1, 1);
        }
        if (pp_ledger_flag(global.pp_ledger, _cond) != _want) return;
    }

    switch (_trigger.kind) {
        case "say":
            if (!pp_dialogue_closed(_world.dialogue)) return;
            // PLAYTEST BATCH 2026-12-13: a say trigger may carry calm_id, the text it says once the quay is calm.
            var _say_id = _trigger.id;
            if (variable_struct_exists(_trigger, "calm_id") && pp_world_calm()) _say_id = _trigger.calm_id;
            _world.dialogue = pp_dialogue_open(_say_id);
            break;

        case "battle":
            pp_overworld_start_encounter(_world, _trigger.id);
            break;

        case "persona":
            pp_overworld_start_talk(_world, _trigger.id);
            break;

        case "scene":
            pp_overworld_start_scene(_world, _trigger.id);
            break;

        case "map":
            var _spawn = "start";
            if (variable_struct_exists(_trigger, "spawn")) _spawn = _trigger.spawn;
            // Card SFX-WIRE: a door between maps is a hatch in the story, so it gets the hatch sound.
            pp_audio_play("door_hatch");
            pp_overworld_change_map(_world, _trigger.id, _spawn);
            break;

        case "flag":
            pp_ledger_set_flag(global.pp_ledger, _trigger.id, true);
            break;

        // A save point (spec 11 rule 4). The row's id is a label for the player's sake, not a row in any table
        // (tools/check_data.py says so where it leaves "save" out of the id tables), so it names the point in the
        // logged line and travels no further. pp_save refuses everything but a settled overworld, so a save can
        // never land mid battle, mid scene or mid dialogue, and it says so in one line when it refuses.
        case "save":
            var _label = "save";
            if (is_string(_trigger.id) && _trigger.id != "") _label = _trigger.id;
            if (pp_save_write(_label, false)) {
                // The ship's log line. One line, and it names the point, the map and the tile, so a run that saved
                // and a run that never asked can be told apart from the log alone.
                show_debug_message("PP: ship's log, " + string(_label) + ", saved on " + string(_world.map.id)
                    + " " + string(_world.hero.tx) + "," + string(_world.hero.ty));
            }
            break;

        case "marker":
            if (variable_struct_exists(_trigger, "marker_kind") && string(_trigger.marker_kind) == "pedestrian") {
                // R3 (R27): the drawn frame picks the fight, so the battle sprite matches the pedestrian
                // the player saw. pp_pedestrian_pick (pp_ledger.gml) stays as the fallback for a frame
                // outside the per type range, but pp_overworld_ped_encounter never reaches it for 8 to 29.
                var _enc = pp_overworld_ped_encounter(_trigger);
                if (_enc == "") _enc = pp_pedestrian_pick(_world, _trigger);
                pp_overworld_start_encounter(_world, _enc);
                break;
            }
            pp_overworld_start_encounter(_world, _trigger.id);
            break;

        default:
            show_debug_message("PP: unknown trigger kind " + string(_trigger.kind));
            return;
    }

    if (_trigger.once) pp_ledger_set_flag(global.pp_ledger, pp_overworld_trigger_flag(_world, _trigger), true);
    _world.trigger_lock = PP_TRIGGER_LOCK_STEPS;
}

/// Swap maps behind the app's fade, so the walker never sees the swap.
function pp_overworld_change_map(_world, _map_id, _spawn_name) {
    var _map = pp_map_load(_map_id);
    if (is_undefined(_map)) return false;
    _world.map = _map;
    var _spawn = pp_map_spawn_point(_map, _spawn_name);
    _world.hero = pp_overworld_hero(_spawn.x, _spawn.y);
    _world.spawn_name = _spawn_name;
    _world.actors = {};
    _world.scene = undefined;
    _world.cam_pan = undefined;
    _world.camera_follow = true;
    _world.map_changes += 1;
    pp_overworld_camera_follow(_world);
    pp_app_fade_in();
    // The new map is an entry too (spec 11 rule 4), so it arms its own silent save. Like the first entry, the write
    // waits for the fade this call just started.
    pp_save_autosave_arm(_map.id);
    // Card MUSIC-EVERYWHERE: a door is a room entry too; the same cue in the next room does not restart.
    pp_audio_room(_map);
    return true;
}

/// The rectangle a confirm reaches: the feet box, extended PP_REACH pixels the way the hero faces (card PP-FREE-MOVE
/// rule 4). This is what makes the target the person or the thing in FRONT OF THE FEET rather than the next tile: a
/// walker stopped against a doorway reaches the person standing in it, and a walker still a few pixels short of a sign
/// does not.
function pp_world_reach_box(_hero) {
    var _b = pp_world_feet_box(_hero.px, _hero.py);
    var _d = pp_world_dir_vector(_hero.facing);
    var _r = { x1: _b.x1, y1: _b.y1, x2: _b.x2, y2: _b.y2 };
    if (_d.x > 0) {
        _r.x1 = _b.x2 + 1;
        _r.x2 = _r.x1 + PP_REACH - 1;
    } else if (_d.x < 0) {
        _r.x2 = _b.x1 - 1;
        _r.x1 = _r.x2 - PP_REACH + 1;
    } else if (_d.y > 0) {
        _r.y1 = _b.y2 + 1;
        _r.y2 = _r.y1 + PP_REACH - 1;
    } else if (_d.y < 0) {
        _r.y2 = _b.y1 - 1;
        _r.y1 = _r.y2 - PP_REACH + 1;
    }
    return _r;
}

/// True when two inclusive pixel rectangles overlap.
function pp_world_boxes_overlap(_a, _b) {
    return (_a.x1 <= _b.x2 && _a.x2 >= _b.x1 && _a.y1 <= _b.y2 && _a.y2 >= _b.y1);
}

/// The trigger a confirm fires (card PP-FREE-MOVE rule 4). The reach box is asked from its FAR END toward the feet, so
/// the door the player is aiming at is chosen before the one he is standing on; the tile he stands on is the last
/// chance, because a door underfoot still opens on confirm.
///
/// The far end is one point, and which of its edges is "far" depends on the way he faces: the far edge on the facing
/// axis, and the MIDDLE of the box on the other one. Reading the far corner instead would make a walker facing up ask
/// the tile above and to the right of him, so a sign one tile to the side would open before the one straight ahead
/// (the reach box is 14 px wide against a 10 px feet box, so that corner really does fall in the next column).
function pp_overworld_confirm_target(_world) {
    var _hero = _world.hero;
    var _r = pp_world_reach_box(_hero);
    var _d = pp_world_dir_vector(_hero.facing);
    var _mid_x = floor(((_r.x1 + _r.x2) * 0.5) / PP_TILE);
    var _mid_y = floor(((_r.y1 + _r.y2) * 0.5) / PP_TILE);
    var _far_x = (_d.x == 0) ? _mid_x : floor(((_d.x < 0) ? _r.x1 : _r.x2) / PP_TILE);
    var _far_y = (_d.y == 0) ? _mid_y : floor(((_d.y < 0) ? _r.y1 : _r.y2) / PP_TILE);
    var _far = pp_map_trigger_at(_world.map, _far_x, _far_y);
    if (!is_undefined(_far)) return _far;
    var _next = pp_map_trigger_at(_world.map, _hero.tx + _d.x, _hero.ty + _d.y);
    if (!is_undefined(_next)) return _next;
    return pp_map_trigger_at(_world.map, _hero.tx, _hero.ty);
}

/// The actor standing on one tile, or undefined. Used for blocking a walk into somebody.
function pp_overworld_actor_at(_world, _tx, _ty) {
    var _names = variable_struct_get_names(_world.actors);
    for (var _i = 0; _i < array_length(_names); _i += 1) {
        var _a = _world.actors[$ _names[_i]];
        if (_a.tx == _tx && _a.ty == _ty) return _a;
    }
    return undefined;
}

/// The actor the hero is facing, or undefined: whoever's own feet box the reach box touches, nearest first in the order
/// the map placed them. Talk is confirm in front of the feet, so the same key that reads a sign reads a sailor.
function pp_overworld_actor_ahead(_world) {
    var _r = pp_world_reach_box(_world.hero);
    var _names = variable_struct_get_names(_world.actors);
    for (var _i = 0; _i < array_length(_names); _i += 1) {
        var _a = _world.actors[$ _names[_i]];
        if (pp_world_boxes_overlap(_r, pp_world_feet_box(_a.px, _a.py))) return _a;
    }
    return undefined;
}

/// Step the overworld: clocks, scene, dialogue, walking, triggers.
function pp_overworld_step(_world) {
    pp_overworld_music_tour(_world);
    if (is_undefined(_world)) return;

    // Clocks that run whether or not anything else does. The world clock climbs every step so the animated tiles keep
    // moving through a scene, a dialogue or a walk; pp_map_draw reads it on the same frame it is drawn.
    _world.steps += 1;
    // Final scope 2026-11-03: the hurricane's own clock and lightning, quay only (pp_storm.gml).
    pp_storm_step(_world);
    if (_world.shake_steps > 0) _world.shake_steps -= 1;
    // The flash counts down here, at the top of the step, exactly as the shake does, so the frame that asked for it
    // draws it: N on the step it is set, N-1 on the next, and off when it reaches zero. A `flash` command spends no
    // steps of its own, so this is the only clock it has (card t_531bc76c, spec 06).
    if (_world.flash_steps > 0) _world.flash_steps -= 1;
    if (_world.trigger_lock > 0) _world.trigger_lock -= 1;
    if (_world.battle_hold > 0) _world.battle_hold -= 1;
    if (_world.steps mod 15 == 0) pp_calm_world_sync(_world);

    // The entry autosave (spec 11 rule 4) is asked every step and fires exactly once per entry, on a settled screen.
    // It sits before the scene branch below, because that branch returns; the save itself refuses while a scene runs.
    pp_save_autosave_step(_world);

    // A scene owns the screen while it runs.
    if (pp_scene_running(_world.scene)) {
        pp_scene_step(_world.scene, _world);
        pp_world_move_step(_world);
        pp_overworld_clock_step(_world);

        // A scene command can ask for a fight, and the scene then waits for battle_done. The request has to be drained
        // here, inside the scene branch: the app is the only thing that swaps modes, and the older drain below is
        // unreachable while a scene runs, which would leave the scene waiting for a battle nobody starts.
        if (_world.battle_request != "") {
            var _scene_battle = _world.battle_request;
            _world.battle_request = "";
            _world.battle_hold = PP_BATTLE_HOLD_STEPS;
            pp_app_request(PPMode.battle, { encounter_id: _scene_battle, from_world: true });
            return;
        }

        if (!pp_scene_running(_world.scene)) {
            // Card t_009836b9: the runner is read before it is dropped, because the route hands to its row's `next`
            // only for the scene it started. This is the one place a finished scene is let go, so every way a scene
            // can end (its own `end`, a runout, the command cap) reaches the route through here.
            var _ended_scene = _world.scene;
            _world.scene = undefined;
            _world.trigger_lock = PP_TRIGGER_LOCK_STEPS;
            if (is_struct(_ended_scene)) pp_route_scene_finished(_ended_scene.id);
        }
        return;
    }
    _world.scene = undefined;

    // An open shop owns the screen and the input until cancel closes it (pp_shop.gml).
    if (!is_undefined(_world.shop)) {
        pp_shop_step(_world);
        pp_overworld_clock_step(_world);
        return;
    }

    // An open pause menu owns the screen and the input until cancel or the menu key closes it (pp_pause_menu.gml).
    if (_world.pause.is_open) {
        pp_pause_menu_step(_world.pause);
        pp_overworld_clock_step(_world);
        return;
    }

    // Card t_bba01b96: the routing decision, taken before the box's own branch and in one function. Without the
    // environment switch it returns false on the first line, so this step is exactly the step it was. With
    // PP_FIELD_LEAVE_ON_DIR set, a held direction closes a plain box here and the walk below runs on the same step
    // instead of the press being spent on the branch's return. The ruling it is off by default for is the next
    // comment; the switch is documented at pp_world_field_leave_step.
    pp_world_field_leave_step(_world);

    // A dialogue opened by a `say` trigger or an actor owns the screen until its last page is confirmed (FLOW 2026-11-03,
    // author playtest): a held direction no longer leaves the box, so nobody walks off mid line. Only confirm advances
    // it, the box closes after the last page, and then the walk is the player's again.
    if (!pp_dialogue_closed(_world.dialogue)) {
        if (pp_pressed("confirm")) pp_dialogue_advance(_world.dialogue);
        pp_dialogue_step(_world.dialogue);
        if (pp_dialogue_closed(_world.dialogue)) {
            _world.dialogue = undefined;
            pp_savepoint_after_dialogue(_world);
            // R2 (R01): the fight ask answered. YES starts the asked fight now (and puts a pedestrian marker on its
            // respawn clock); NO clears the pending ask and the NPC stays on the map, harmless.
            if (variable_struct_exists(_world, "fight_ask") && _world.fight_ask != "") {
                var _asked_id = _world.fight_ask;
                var _asked_marker = variable_struct_exists(_world, "fight_ask_marker") ? _world.fight_ask_marker : "";
                _world.fight_ask = "";
                _world.fight_ask_marker = "";
                if (pp_ledger_flag(global.pp_ledger, "fight_ask_yes")) {
                    pp_ledger_set_flag(global.pp_ledger, "fight_ask_yes", false);
                    if (_asked_marker != "") _world.marker_off[$ _asked_marker] = PP_PED_RESPAWN_STEPS;
                    _world.battle_hold = 0;
                    pp_overworld_start_encounter(_world, _asked_id);
                }
            }
        }
        // Talk, then the choice to fight or not, then the battle: when the actor's own box has just closed and the actor offers a
        // fight, the shared fight_ask opens now (an answered ask clears talk_ask first, so it cannot loop).
        if (pp_dialogue_closed(_world.dialogue) && _world.talk_ask != "" && _world.fight_ask == "") {
            var _ta = _world.talk_ask;
            _world.talk_ask = "";
            pp_overworld_fight_ask(_world, _ta, "", _world.talk_ask_name);
        }
        pp_overworld_clock_step(_world);
        return;
    }
    _world.dialogue = undefined;

    // The menu key opens the pause menu on the free walk only: scene, dialogue, shop and a pending battle all returned above or are empty here.
    if (pp_pressed("menu") && _world.battle_request == "") {
        pp_pause_menu_open(_world.pause, global.pp_ledger, global.pp_data.party.characters[0]);
        return;
    }

    // Ask for the battle once per request; the app performs the swap.
    if (_world.battle_request != "") {
        var _id = _world.battle_request;
        _world.battle_request = "";
        _world.battle_hold = PP_BATTLE_HOLD_STEPS;
        pp_app_request(PPMode.battle, { encounter_id: _id, from_world: true });
        return;
    }

    // Ask for the persona talk once per request; the app performs the swap (card t_0fda85b8).
    if (_world.talk_request != "") {
        var _pid = _world.talk_request;
        _world.talk_request = "";
        pp_app_request(PPMode.talk_persona, { persona: _pid });
        return;
    }

    // Copy the objective marker off for its respawn window (spec 04: gone for 30 steps).
    var _names = variable_struct_get_names(_world.marker_off);
    var _n = 0;
    while (_n < array_length(_names)) {
        var _key = _names[_n];
        var _left = _world.marker_off[$ _key] - 1;
        if (_left <= 0) {
            variable_struct_remove(_world.marker_off, _key);
        } else {
            _world.marker_off[$ _key] = _left;
        }
        _n += 1;
    }

    pp_world_move_step(_world);
    if (_world.hero.moving) {
        pp_overworld_clock_step(_world);
        return;
    }

    // The free walk moves him, so the tile he stands on is read AFTER it moved: an entry is a tile the feet were not on
    // the step before (card PP-FREE-MOVE rule 5), which is what makes a marker fire once per entry instead of once per
    // step stood on it. The tile he enters is kept even when the trigger underneath turns out to be inert, so the entry
    // is not repeated when the 20 step grace or a respawn counter runs out.
    pp_world_free_step(_world);
    var _entered = (_world.hero.tx != _world.enter_tx) || (_world.hero.ty != _world.enter_ty);
    _world.enter_tx = _world.hero.tx;
    _world.enter_ty = _world.hero.ty;

    if (_entered) {
        // A hatch is a tile, not a trigger, so its sound is played when the feet arrive on one, the same rule the
        // scripted walk has always used (card SFX-WIRE).
        var _kind_here = pp_map_tile_kind(_world.map, _world.hero.tx, _world.hero.ty);
        if (string_pos("hatch", _kind_here) > 0) pp_audio_play("door_hatch");

        // A marker fires on touch, never on confirm.
        var _here = pp_map_trigger_at(_world.map, _world.hero.tx, _world.hero.ty);
        if (!is_undefined(_here) && _here.kind == "marker") {
            var _mkey = string(_here.x) + "_" + string(_here.y);
            // R2 (R01): a pedestrian is talked to first and asked, never fought on touch. A wild marker (storm
            // enemies, gulls, rats) still fires on touch, and Morgan and Percy never reach this branch.
            if (variable_struct_exists(_here, "marker_kind") && string(_here.marker_kind) == "pedestrian") {
                if (!variable_struct_exists(_world.marker_off, _mkey) && _world.fight_ask == "" && pp_dialogue_closed(_world.dialogue)) {
                    // R3 (R27): the ask names the same encounter the drawn frame maps to, not the row's
                    // generic id, so the YES fight is the pedestrian who was standing there. An out of
                    // range frame returns "", and pp_pedestrian_pick is the fallback, so no ask starts
                    // a fight with an empty encounter id.
                    var _touch_enc = pp_overworld_ped_encounter(_here);
                    if (_touch_enc == "") _touch_enc = pp_pedestrian_pick(_world, _here);
                    pp_overworld_fight_ask(_world, _touch_enc, _mkey, string(_here.id));
                    pp_overworld_clock_step(_world);
                    return;
                }
            } else if (!variable_struct_exists(_world.marker_off, _mkey)) {
                _world.marker_off[$ _mkey] = PP_MARKER_RESPAWN_STEPS;
                pp_overworld_fire(_world, _here);
                pp_overworld_clock_step(_world);
                return;
            }
        }
        // Card FLOW: a trigger row with touch true fires when the feet enter its tile (the wind on the bridge).
        if (!is_undefined(_here) && _here.kind != "marker" && pp_trigger_is_touch(_here) && _world.trigger_lock <= 0) {
            pp_overworld_fire(_world, _here);
            pp_overworld_clock_step(_world);
            return;
        }
    }

    // WANTED / HEAT (pp_police.gml): roaming police patrol, chase and start a police fight on touch.
    // G7: step timed post credits effects (teleport blink on expiry) tick beside them.
    pp_postcredits_step(_world);
    if (pp_police_step(_world)) {
        pp_overworld_clock_step(_world);
        return;
    }

    if (_world.trigger_lock <= 0 && pp_pressed("confirm")) {
        var _talk = pp_overworld_actor_ahead(_world);
        if (!is_undefined(_talk)) {
            // Card R15: the talk opens facing each other, not sideways. The hero is already turned toward the actor
            // by the reach that found them, but the actor keeps its authored facing until now; turning both here,
            // before the shop, the scene, the fight ask and the dialogue all take their turns, means every one of
            // those outcomes opens with the pair looking at each other. While the box is open the dialogue branch
            // above returns before the walk, so nothing turns them again until it closes.
            pp_overworld_face_each_other(_world.hero, _talk);
            // The dealer (calm quay) opens his own shop by id; a map actor row carries shop.
            if (variable_struct_exists(_talk, "shop") && string(_talk.shop) != "") {
                var _dshop = pp_shop_by_id(string(_talk.shop));
                if (!is_undefined(_dshop) && !is_undefined(pp_shop_open(_world, _dshop))) {
                    pp_overworld_clock_step(_world);
                    return;
                }
            }
            // The shopkeeper opens the shop instead of a dialogue box (pp_shop.gml); a map with no shop falls through.
            if (pp_shop_actor_is_keeper(_talk) && !is_undefined(pp_shop_open(_world))) {
                pp_overworld_clock_step(_world);
                return;
            }
            // Card R30 (spec 19 section 2, Q5 and Q10): an actor whose id the bake carries a conversation for talks
            // from data/meta_bake.json, and any other actor keeps its authored dialogue id. One door, in
            // pp_talk_actor_open, so the map data decides who speaks and this branch decides nothing by name.
            // Card FLOW: an actor with a scene starts it; a spared one speaks its own line, never the gate bake.
            if (pp_flow_actor_scene_due(_talk)) {
                pp_flow_actor_scene_start(_talk, _world);
                pp_overworld_clock_step(_world);
                return;
            }
            // R2 (R01): a talkable NPC with a mapped fight is asked first. NO leaves them harmless and talking
            // normally next time; Morgan, Percy, the shopkeeper, the dealer and save stars never reach this ask.
            var _asked = pp_overworld_actor_encounter(_talk);
            if (_asked != "") {
                pp_overworld_fight_ask(_world, _asked, "", string(_talk.name));
                pp_overworld_clock_step(_world);
                return;
            }
            _world.dialogue = pp_flow_actor_talk(_talk, _world);
            if (is_undefined(_world.dialogue)) _world.dialogue = undefined;
            else if (variable_struct_exists(_talk, "fight_encounter") && string(_talk.fight_encounter) != "") {
                _world.talk_ask = string(_talk.fight_encounter);
                _world.talk_ask_name = string(_talk.name);
            }
            // Card t_11f6a125: one unconditional line whenever a confirm opens a conversation, naming the box, the
            // person and the tile they stand on. It is the same kind of proof line as the battle start line above:
            // a recording can be read as "the press reached a talk entity" from the game's own log, instead of from
            // a frame somebody has to look at and guess about. Nothing is printed when no box opened.
            if (!is_undefined(_world.dialogue)) {
                show_debug_message("PP dialogue: " + string(_world.dialogue.id) + " with " + string(_talk.name)
                    + " on " + string(_world.map.id) + " " + string(_talk.tx) + "," + string(_talk.ty));
            }
            pp_overworld_clock_step(_world);
            return;
        }
        var _target = pp_overworld_confirm_target(_world);
        // R2 (R01, R12): a pedestrian marker is solid, so the hero talks to them from the tile beside them. The ask
        // opens here on confirm; YES starts the fight from the dialogue close, NO leaves them standing.
        if (!is_undefined(_target) && string(_target.kind) == "marker"
            && variable_struct_exists(_target, "marker_kind") && string(_target.marker_kind) == "pedestrian") {
            var _pkey = string(_target.x) + "_" + string(_target.y);
            if (!variable_struct_exists(_world.marker_off, _pkey)) {
                // R3 (R27): same rule as the touch ask above, the frame picks the encounter, and
                // pp_pedestrian_pick is the fallback for an out of range frame.
                var _confirm_enc = pp_overworld_ped_encounter(_target);
                if (_confirm_enc == "") _confirm_enc = pp_pedestrian_pick(_world, _target);
                pp_overworld_fight_ask(_world, _confirm_enc, _pkey, string(_target.id));
                pp_overworld_clock_step(_world);
                return;
            }
        }
        if (!is_undefined(_target) && _target.kind != "marker" && !pp_trigger_is_touch(_target)) {
            pp_overworld_fire(_world, _target);
            pp_overworld_clock_step(_world);
            return;
        }
    }

    // The free walk has already run, above, before the triggers were read: it is what moves him, and the tile it left
    // him on is what the entry test and the confirm target are read from (card PP-FREE-MOVE). Nothing is left to do here
    // but the clocks that run under everything.

    pp_overworld_clock_step(_world);
}

/// The fade, the camera pan and the follow, which run under everything else.
function pp_overworld_clock_step(_world) {
    if (!is_undefined(_world.fade)) {
        var _f = _world.fade;
        // Card PP-CUTSCENE-REAL (t_83c3840b): a finished fade keeps its end value and stays on the world, because a
        // fade out that removes itself the frame it reaches black is a screen that never goes black at all. The
        // intro's B2 and B5 are held black screens, and pp_scene_end already turns a fade left at black back around,
        // which only means anything if the black is still there to turn around.
        if (!variable_struct_exists(_f, "done") || !_f.done) {
            _f.steps += 1;
            _f.alpha = clamp(_f.alpha + _f.dir * (1 / max(1, _f.total)), 0, 1);
            if (_f.steps >= _f.total) {
                _f.alpha = (_f.dir < 0) ? 0 : 1;
                _f.done = true;
            }
        }
    }

    if (!is_undefined(_world.cam_pan)) {
        var _p = _world.cam_pan;
        _p.steps += 1;
        var _t = min(1, _p.steps / max(1, _p.total));
        _world.cam_x = floor(lerp(_p.from_x, _p.to_x, _t));
        _world.cam_y = floor(lerp(_p.from_y, _p.to_y, _t));
        if (_p.steps >= _p.total) _world.cam_pan = undefined;
    } else if (_world.camera_follow) {
        pp_overworld_camera_step(_world);
    }
}

/// Draw the map, the actors, the hero, the dialogue and the fade. Shake is whole pixels, 1 or 2, every 2 steps.
function pp_overworld_draw(_world) {
    if (is_undefined(_world)) return;

    var _ox = 0;
    var _oy = 0;
    if (_world.shake_steps > 0) {
        var _phase = floor(_world.shake_steps / PP_SHAKE_PERIOD) mod 2;
        _ox = _phase == 0 ? _world.shake_strength : -_world.shake_strength;
        _oy = _phase == 0 ? -_world.shake_strength : _world.shake_strength;
    }

    // The tile art, in the two planes the hero stands in front of: ground first, then the props that stand on it
    // (card R28). The above plane is drawn after him, below.
    pp_map_draw(_world.map, floor(_world.cam_x) + _ox, floor(_world.cam_y) + _oy, _world.steps);

    // Story actors and the hero, each a sheet frame when the art lane has delivered one and a shaped block
    // until then (card ASSEMBLE: SPRITE-1 was not on disk, so the block fallback is the live path and the
    // frame branch is what a delivered sheet switches on with no code change).
    pp_overworld_draw_actors(_world, _ox, _oy);

    // Encounter markers: a small silhouette, skipped while respawning.
    var _t = 0;
    while (_t < array_length(_world.map.triggers)) {
        var _tr = _world.map.triggers[_t];
        if (_tr.kind == "marker" && pp_overworld_marker_hidden(_tr)) {
            // Calm gated: a calm only marker is not there yet, a calm off one is gone.
        } else if (_tr.kind == "marker" && pp_overworld_ped_draw(_world, _tr, _ox, _oy)) {
            // A pedestrian drawn from ped_ow_v1 (or hidden while it respawns).
        } else if (_tr.kind == "marker") {
            var _key = string(_tr.x) + "_" + string(_tr.y);
            var _side_art = pp_overworld_marker_sprite(_tr.id);
            if (_side_art != "" && (pp_overworld_trigger_seen(_world, _tr) || pp_ledger_flag(global.pp_ledger, pp_encounter_kill_flag(_tr.id)))) {
                // A once-only side fight already fought leaves nothing standing on its tile.
            } else if (_side_art != "") {
                pp_overworld_side_marker_draw(_world, _tr, _side_art, _ox, _oy);
            } else if (!variable_struct_exists(_world.marker_off, _key)) {
                draw_set_colour(pp_role_colour("hazard"));
                // The camera is a float and is floored once here, on the same value the map and the figures are drawn
                // against, so a marker cannot land a fraction of a pixel inside its own tile (card PP-FREE-MOVE rule 5).
                draw_rectangle(_tr.x * PP_TILE - floor(_world.cam_x) + 4 + _ox, _tr.y * PP_TILE - floor(_world.cam_y) + 3 + _oy,
                               _tr.x * PP_TILE - floor(_world.cam_x) + 11 + _ox, _tr.y * PP_TILE - floor(_world.cam_y) + 15 + _oy, false);
            }
        }
        _t += 1;
    }

    // WANTED / HEAT: the police walk under the hero's layer order like any figure.
    pp_police_draw(_world, _ox, _oy);

    // The hero, 12x12 in a 16x16 tile, centred, with the walk cycle.
    pp_overworld_draw_hero(_world, _ox, _oy);

    // The above plane of the tile art, over the hero and the actors: a lamp post, a harbour sign, the things a
    // walker passes behind (card R28). Drawn after him so the overlap is the layer order and not a coincidence.
    pp_map_draw_above(_world.map, floor(_world.cam_x) + _ox, floor(_world.cam_y) + _oy, _world.steps);

    // The hurricane over everything in the world and under the dialogue box (quay only, pp_storm.gml).
    pp_storm_draw(_world);
    // Playtest 2026-12-12: the intro's skip prompt shares the top rows with the HEAT and MERCY meters, so the meters stay
    // hidden while an intro scene runs (they are meaningless before the first fight anyway).
    if (!(pp_scene_running(_world.scene) && variable_struct_exists(_world.scene, "intro") && _world.scene.intro == true)) {
        pp_police_hud_draw(_world);
    }

    // Card FLOW: the box a scene's `say` command opens lives on the runner, and nothing drew it before the quay.
    if (pp_scene_running(_world.scene) && variable_struct_exists(_world.scene, "dialogue")
        && !is_undefined(_world.scene.dialogue) && !pp_dialogue_closed(_world.scene.dialogue)) {
        pp_dialogue_draw(_world.scene.dialogue);
        draw_set_halign(fa_left);
    }

    if (!pp_dialogue_closed(_world.dialogue)) {
        pp_dialogue_draw(_world.dialogue);
        // Card R30 (spec 19 section 5, Q9): the hint is the row under the box's text, in the second ink, inside the
        // window's own 64 pixels. A box the bake did not open carries no hints and draws nothing here.
        var _hint = pp_talk_npc_hint(_world.dialogue);
        if (_hint != "") {
            // Card BATTLE-FONT-WIRE: the sheet's glyphs, wrapped to the box's 224 px inside, on the row under the
            // dialogue rows. Where it sits is what marks it out, not a second ink the sheet does not have (rule 6).
            pp_font_draw_wrapped(_hint, PP_TEXT_X, PP_BOX_Y + PP_BOX_H - 22,
                pp_font_cols(PP_TEXT_RIGHT - PP_TEXT_X), 8, 1);
        }
        draw_set_halign(fa_left);
    }

    // The shop list and its line box, over the world and under any flash or fade.
    pp_shop_draw(_world);
    pp_pause_menu_draw(_world.pause);

    // Card t_009836b9: the skip a player can press on a long scene. One line in the sheet's own ink, only while the
    // hold is still zero, so the words disappear the moment the player starts holding instead of sitting there through
    // the count. A scene that does not ask to be skippable draws nothing.
    if (pp_scene_running(_world.scene) && variable_struct_exists(_world.scene, "skippable")
        && _world.scene.skippable == true && _world.scene.skip_hold == 0) {
        pp_font_draw("hold X to skip", 8, 8, 1);
    }

    // Card INTRO-SKIP: the opening's scenes carry the one press skip, so they say so, from the end of the grace until
    // the scene ends. One quiet row at the top, the same place as the drive's hint.
    if (pp_scene_running(_world.scene) && variable_struct_exists(_world.scene, "intro")
        && _world.scene.intro == true && _world.scene.alive > PP_SCENE_INTRO_SKIP_GRACE) {
        pp_font_draw("START (TAB) OR ESC: SKIP", 8, 8, 1);
    }

    // A flash is the whole frame flooded in one role the room's own palette set declares (card t_531bc76c): a palette
    // change, never a blend, so the screen still spends one declared colour and spec 13's no-gradients rule holds.
    // Drawn over the map, the actors and the box, and under the fade, because a fade is the darker statement of intent.
    if (_world.flash_steps > 0) {
        draw_set_alpha(1);
        draw_set_colour(pp_role_colour(_world.flash_role));
        draw_rectangle(0, 0, PP_FRAME_W, PP_FRAME_H, false);
    }

    if (!is_undefined(_world.fade)) {
        draw_set_alpha(_world.fade.alpha);
        draw_set_colour(pp_role_colour("ink"));
        draw_rectangle(0, 0, PP_FRAME_W, PP_FRAME_H, false);
        draw_set_alpha(1);
    }

    // Card ASSEMBLE self check: with PP_SHIP_CAPTURE set in the environment, the room writes one PNG of its own frame
    // from inside the draw, so the room can be proven without a screen copy of whatever window sits on top of the game.
    // The 90th draw is 1.5 s in, past pp_app's 12 step fade in, so the file shows the room and not a black fade frame.
    // Unset, which is every real launch, this costs one environment read per frame and writes nothing.
    if (environment_get_variable(PP_SHIP_CAPTURE) != "") {
        if (!variable_global_exists("pp_ship_draws")) global.pp_ship_draws = 0;
        global.pp_ship_draws += 1;
        if (global.pp_ship_draws == 90) {
            screen_save("pp_ship_frame.png");
            show_debug_message("PP ship: wrote pp_ship_frame.png from the room itself at draw " + string(global.pp_ship_draws));
        }
        // The second file is five seconds in, after the harness has pressed Right eight times, so the pair proves the
        // walker moved and the camera followed it inside the room's own pixels.
        if (global.pp_ship_draws == 360) {
            screen_save("pp_ship_frame_2.png");
            show_debug_message("PP ship: wrote pp_ship_frame_2.png from the room itself at draw " + string(global.pp_ship_draws));
        }
        // The third file is after the harness has pressed confirm next to the sailor, so the dialogue box in the window
        // frame is in the room's own pixels rather than inferred from the code path.
        if (global.pp_ship_draws == 460) {
            screen_save("pp_ship_frame_3.png");
            show_debug_message("PP ship: wrote pp_ship_frame_3.png from the room itself at draw " + string(global.pp_ship_draws));
        }
    }

    // Card WIRE-V2 capture door: with PP_WARP_SHOTS="x,y;x,y" set, from the 40th draw each listed tile gets 30 draws. At the first
    // the walker is set on the tile and the camera follows; 15 draws later the room writes pp_warp_<n>.png from its own frame.
    // Unset, which is every real launch, this costs one environment read per frame and does nothing.
    var _shots = environment_get_variable(PP_WARP_SHOTS);
    if (_shots != "") {
        if (!variable_global_exists("pp_warp_draws")) global.pp_warp_draws = 0;
        global.pp_warp_draws += 1;
        var _slot = global.pp_warp_draws - 40;
        var _tiles = string_split(_shots, ";");
        if (_slot >= 0 && (_slot div 30) < array_length(_tiles)) {
            var _k = _slot div 30;
            if ((_slot mod 30) == 0) {
                var _xy = string_split(_tiles[_k], ",");
                _world.hero = pp_overworld_hero(real(_xy[0]), real(_xy[1]));
                _world.enter_tx = _world.hero.tx;
                _world.enter_ty = _world.hero.ty;
                pp_overworld_camera_follow(_world);
            }
            if ((_slot mod 30) == 15) {
                screen_save("pp_warp_" + string(_k) + ".png");
                show_debug_message("PP warp: wrote pp_warp_" + string(_k) + ".png on tile " + _tiles[_k]);
            }
        }
    }
}

// ---------------------------------------------------------------------------------------------------------------
// The two overworld figures. Both ask the art index first: a delivered sheet is 4 directions by 3 frames
// (idle, walk a, walk b) in rows of 16x16, so the frame index is direction * 3 + step. With no sheet the
// same silhouette is drawn from blocks at the same size, which is the card's stated fallback and keeps the
// walk cycle, the facing and the dialogue reach working before any art lands.

/// Card WIRE-V2 debug doors, both unset in every real launch. PP_WARP opens the run on a map (pp_mode_overworld), PP_WARP_SHOTS
/// is a list of tiles "x,y;x,y" the capture below stands the walker on, one saved frame each.
#macro PP_WARP "PP_" + "WARP"
#macro PP_WARP_SHOTS "PP_" + "WARP_SHOTS"

/// Card MUSIC-EVERYWHERE debug door, unset in every real launch (the variable is read once). With PP_MUSIC_TOUR set to any
/// text, the walker stays where he is and, every PP_MUSIC_TOUR_STEPS steps, the bus is asked for the cue of the next room
/// row, then of the next encounter row, through the same pp_audio_room and pp_audio_battle the game calls. One headless
/// launch therefore writes a "PP audio: room <id> asked <cue>, playing <cue>" line for every room and a "PP audio: fight"
/// line for every fight. It reads the data rows, not the world, so it loads no map, writes no save and moves nobody; when
/// the list is done the world's own room cue is asked for again, which is the fight-end path.
#macro PP_MUSIC_TOUR "PP_" + "MUSIC_TOUR"
#macro PP_MUSIC_TOUR_STEPS 240
function pp_overworld_music_tour(_world) {
    if (!variable_global_exists("pp_music_tour_on")) {
        global.pp_music_tour_on = (environment_get_variable(PP_MUSIC_TOUR) != "");
        global.pp_music_tour_steps = 0;
    }
    if (!global.pp_music_tour_on) return;
    global.pp_music_tour_steps += 1;
    if ((global.pp_music_tour_steps mod PP_MUSIC_TOUR_STEPS) != 1) return;
    var _rooms = global.pp_data.maps.maps;
    var _fights = global.pp_data.encounters.encounters;
    var _stop = global.pp_music_tour_steps div PP_MUSIC_TOUR_STEPS;
    var _total = array_length(_rooms) + array_length(_fights);
    if (_stop < array_length(_rooms)) {
        show_debug_message("PP music tour: stop " + string(_stop + 1) + " of " + string(_total) + ", room " + string(_rooms[_stop].id));
        pp_audio_room(_rooms[_stop]);
    } else if (_stop < _total) {
        var _enc = _fights[_stop - array_length(_rooms)];
        show_debug_message("PP music tour: stop " + string(_stop + 1) + " of " + string(_total) + ", fight " + string(_enc.id));
        pp_audio_battle(_enc);
    } else if (_stop == _total) {
        show_debug_message("PP music tour: done, back to the room cue of " + string(_world.map.id));
        pp_audio_room(_world.map);
    }
}

// ---------------------------------------------------------------------------------------------------------------
/// Card BATTLE-PROOF debug door, unset in every real launch (the variable is read once, then cached). With PP_FIGHT_TOUR set
/// to "all" or to a list of encounter ids ("percy" or "morgan_gate,percy"), the game plays each of those fights to a real
/// end TWICE after the title: once by SPARE (TALK until the SPARE entry is enabled, then SPARE) and once by KILL (POWER
/// when it is usable, then FIGHT until HP 0). It starts each fight through pp_overworld_start_encounter, the entry a map
/// trigger uses, and it plays by holding the same logical actions a player holds: pp_input_sample asks
/// pp_fight_tour_think once per step and ORs pp_fight_tour_held into each action's down state. Nothing in the battle rules,
/// numbers or data is touched. One result line per run: "PP fight tour: <id> path=<spare|kill> result=<...> turns=<n>".
/// A fight that cannot be finished is reported as result=stuck, never worked around.
#macro PP_FIGHT_TOUR "PP_" + "FIGHT_TOUR"
#macro PP_FIGHT_TOUR_SETTLE 90
#macro PP_FIGHT_TOUR_STALL 2400
#macro PP_FIGHT_TOUR_CAP 20000

function pp_fight_tour_on() {
    if (!variable_global_exists("pp_ft_on")) {
        var _v = environment_get_variable(PP_FIGHT_TOUR);
        global.pp_ft_on = (_v != "");
        if (global.pp_ft_on) {
            var _ids = ["morgan_gate", "tutorial_sailors", "percy"];
            if (_v != "all") _ids = string_split(_v, ",");
            var _jobs = [];
            var _paths = ["spare", "kill"];
            for (var _p = 0; _p < 2; _p += 1) {
                for (var _i = 0; _i < array_length(_ids); _i += 1) {
                    // LIFECYCLE 2026-12-01: "id:kill" or "id:spare" runs that one path only (a repeat of an id queues it again).
                    var _parts = string_split(string_trim(_ids[_i]), ":");
                    // SECOND PASS 2026-12-15: "visit" is a map job (PP_TOUR_VISIT), queued with the kill runs in list order.
                    if (_parts[0] == "visit") {
                        if (_p == 1) array_push(_jobs, { id: "visit", path: "visit" });
                        continue;
                    }
                    if (array_length(_parts) > 1) {
                        if (_parts[1] == _paths[_p]) array_push(_jobs, { id: _parts[0], path: _paths[_p] });
                    } else {
                        array_push(_jobs, { id: string_trim(_ids[_i]), path: _paths[_p] });
                    }
                }
            }
            global.pp_ft = {
                jobs: _jobs, job: 0, hold: {}, tick: 0, idle: 0, begun: false, started: false, battle_seen: false,
                finished: false, run_steps: 0, cool: 0, talks: 0, power_used: false, key: "", key_steps: 0,
                shot_req: "", shots: {}, abort: false, done_said: false,
                rng: 1, nav: 0, nav_key: "", dodge_x: 0, dodge_y: 0, dodge_wait: 0, read_wait: -1, aim: 50, aim_done: false, item_given: false, use_item: false, walk: [], walk_i: 0, walk_left: 0,
                items: [], kill_n: 0, item_want: "", equip: [], equip_tries: 0, cdt_beat: -1, cdt_err: 0, ret_shot: -1,
                visits: pp_tour_visits_parse(environment_get_variable(PP_TOUR_VISIT)), visit_i: 0, visit_st: "walk", visit_wp: 0,
                visit_n: 0, visit_k: 0, visit_steps: 0, visit_still: 0, visit_lx: -1, visit_ly: -1, visit_on_row: false,
                visit_buy: "", visit_note: "", skip_hold: 0
            };
            var _ti_all = environment_get_variable(PP_TOUR_ITEM);
            if (_ti_all != "") global.pp_ft.items = string_split(_ti_all, ",");
            var _te = environment_get_variable(PP_TOUR_EQUIP);
            if (_te != "") global.pp_ft.equip = string_split(_te, ",");
            var _seed = environment_get_variable(PP_TOUR_SEED);
            if (_seed != "") global.pp_ft.rng = (floor(abs(real(_seed))) mod 2147483647) + 1;
            // PP_TOUR_WALK="right:40,down:30": walk legs before the first fight, each held for its steps, with a person's
            // pause between legs, so a take opens on the map with real starts and stops.
            var _legs = environment_get_variable(PP_TOUR_WALK);
            if (_legs != "") {
                var _parts_w = string_split(_legs, ",");
                for (var _k = 0; _k < array_length(_parts_w); _k += 1) {
                    var _lw = string_split(string_trim(_parts_w[_k]), ":");
                    if (array_length(_lw) == 2) array_push(global.pp_ft.walk, { dir: _lw[0], steps: real(_lw[1]) });
                }
            }
        }
    }
    return global.pp_ft_on;
}

/// True when the tour holds this action down this step. One boolean read per action per step while the door is closed.
function pp_fight_tour_held(_id) {
    if (!pp_fight_tour_on()) return false;
    return variable_struct_exists(global.pp_ft.hold, _id);
}

/// Called at the end of the draw: writes the frame the think step asked for. Does nothing with the door closed.
function pp_fight_tour_shot() {
    if (!pp_fight_tour_on()) return;
    var _t = global.pp_ft;
    if (_t.shot_req == "") return;
    var _name = _t.shot_req;
    _t.shot_req = "";
    screen_save(_name);
    show_debug_message("PP fight tour: shot " + _name);
}

function pp_fight_tour_shot_once(_t, _job, _step) {
    var _k = _job.id + "_" + _job.path + "_" + _step;
    if (variable_struct_exists(_t.shots, _k)) return;
    _t.shots[$ _k] = true;
    _t.shot_req = "pp_fight_" + _k + ".png";
}

// ---------------------------------------------------------------------------------------------------------------
// TRAILER 2026-12-15 (Nayil): the tour plays like a person. Every pacing number lives in this block and every random draw
// comes from the tour's OWN generator, seeded by PP_TOUR_SEED (default 1), so a run is repeatable and the game's own
// random rolls (damage, patterns) are never consumed by the bot. At 60 steps a second:
//   reaction before a decision   15 to 42 steps (250 to 700 ms)
//   pause between cursor steps   9 to 16 steps  (150 to 270 ms), one step per press, never two at once
//   reading a text box           50 to 95 steps after it opens, then one press (no mashing)
//   dodge                        a new heading every 7 to 12 steps, held in between, a bonus for keeping the heading
// A menu entry may take at most PP_TOUR_NAV_CAP cursor moves; more is a navigation loop and the run stops as stuck
// instead of flickering between two options on screen.
#macro PP_TOUR_SEED "PP_" + "TOUR_SEED"
#macro PP_TOUR_WALK "PP_" + "TOUR_WALK"
#macro PP_TOUR_ITEM "PP_" + "TOUR_ITEM"
#macro PP_TOUR_NAV_CAP 6
// SECOND PASS 2026-12-15 (Nayil): a "visit" job walks tile waypoints on the map and may shop; PP_TOUR_VISIT holds one visit per
// visit job, separated by ";": "items/x,y/x,y/.../face", items "a+b" bought in order ("-" walks only), face the direction
// to hold at the end before Z (the counter). PP_TOUR_EQUIP="master_bolt,percys_flintlock": in a KILL fight the last OWNED
// weapon of that list is put in hand from the battle EQUIP list (a free action) before the first command.
#macro PP_TOUR_VISIT "PP_" + "TOUR_VISIT"
#macro PP_TOUR_EQUIP "PP_" + "TOUR_EQUIP"
#macro PP_TOUR_VISIT_STUCK 240

/// Parse PP_TOUR_VISIT into visit rows { items[], pts[] of {x, y}, face }.
function pp_tour_visits_parse(_v) {
    var _out = [];
    if (_v == "") return _out;
    var _rows = string_split(_v, ";");
    for (var i = 0; i < array_length(_rows); i++) {
        var _parts = string_split(string_trim(_rows[i]), "/");
        if (array_length(_parts) < 2) continue;
        var _row = { items: [], pts: [], face: "" };
        if (_parts[0] != "-") _row.items = string_split(_parts[0], "+");
        for (var k = 1; k < array_length(_parts); k++) {
            var _xy = string_split(_parts[k], ",");
            if (array_length(_xy) == 2) array_push(_row.pts, { x: real(_xy[0]), y: real(_xy[1]) });
            else _row.face = string_trim(_parts[k]);
        }
        array_push(_out, _row);
    }
    return _out;
}

/// One step of a visit job on the map: walk the waypoints at a walking pace with a person's pause at each, face the
/// counter, Z, then browse the list one row at a time, buy each item, read the line, leave with X. True once done.
function pp_fight_tour_visit(_t, _w, _job) {
    var _v = (_t.visit_i < array_length(_t.visits)) ? _t.visits[_t.visit_i] : undefined;
    var _h = _w.hero;
    if (is_undefined(_v)) { _t.visit_note = "no visit row"; return true; }
    if (_t.cool > 0) return false;
    _t.visit_steps += 1;
    if (_t.visit_steps > 3600) { _t.visit_note = "timeout " + _t.visit_st; return true; }
    switch (_t.visit_st) {
        case "walk":
            if (_t.visit_wp >= array_length(_v.pts)) {
                _t.visit_st = (_v.face != "") ? "face" : "done";
                _t.visit_n = pp_tour_steps(_t, 6, 9);
                _t.cool = pp_tour_react(_t);
                return false;
            }
            var _p = _v.pts[_t.visit_wp];
            var _dx = _p.x * PP_TILE - _h.px;
            var _dy = _p.y * PP_TILE - _h.py;
            if (abs(_dx) <= 2 && abs(_dy) <= 2) {
                _t.visit_wp += 1;
                _t.visit_still = 0;
                _t.cool = pp_tour_steps(_t, 10, 30);
                return false;
            }
            if (_dx < -2) _t.hold[$ "left"] = true;
            if (_dx > 2) _t.hold[$ "right"] = true;
            if (_dy < -2) _t.hold[$ "up"] = true;
            if (_dy > 2) _t.hold[$ "down"] = true;
            if (_h.px == _t.visit_lx && _h.py == _t.visit_ly) _t.visit_still += 1; else _t.visit_still = 0;
            _t.visit_lx = _h.px;
            _t.visit_ly = _h.py;
            if (_t.visit_still > PP_TOUR_VISIT_STUCK) { _t.visit_note = "stuck at " + string(_h.tx) + "," + string(_h.ty); return true; }
            return false;
        case "face":
            _t.hold[$ _v.face] = true;
            _t.visit_n -= 1;
            if (_t.visit_n <= 0) {
                _t.visit_st = (array_length(_v.items) > 0) ? "talk" : "done";
                _t.cool = pp_tour_react(_t);
            }
            return false;
        case "talk":
            if (!is_undefined(_w.shop)) {
                _t.visit_st = "browse";
                _t.visit_k = 0;
                _t.cool = pp_tour_steps(_t, 50, 90);
                return false;
            }
            if (!pp_dialogue_closed(_w.dialogue)) { _t.visit_note = "a line, not a shop"; _t.visit_st = "done"; return false; }
            _t.visit_n += 1;
            if (_t.visit_n > 3) { _t.visit_note = "no shop opened at " + string(_h.tx) + "," + string(_h.ty); return true; }
            pp_fight_tour_press(_t, "confirm", pp_tour_steps(_t, 40, 60));
            return false;
        case "browse":
            if (is_undefined(_w.shop)) { _t.visit_note = "shop closed early"; return true; }
            if (_t.visit_k >= array_length(_v.items)) {
                pp_fight_tour_press(_t, "cancel", pp_tour_steps(_t, 40, 70));
                _t.visit_st = "done";
                return false;
            }
            var _inv = _w.shop.shop.inventory;
            var _want = -1;
            for (var j = 0; j < array_length(_inv); j++) if (string(_inv[j].item) == string(_v.items[_t.visit_k])) _want = j;
            if (_want < 0) { _t.visit_note += " " + _v.items[_t.visit_k] + "=not_sold"; _t.visit_k += 1; return false; }
            if (_w.shop.cursor != _want) {
                pp_fight_tour_press(_t, (_w.shop.cursor < _want) ? "down" : "up", pp_tour_steps(_t, 14, 30));
                return false;
            }
            // On the row: read the price and the blurb, then Z once, then read the shop's answer.
            if (!_t.visit_on_row) { _t.visit_on_row = true; _t.cool = pp_tour_steps(_t, 40, 70); return false; }
            _t.visit_on_row = false;
            pp_fight_tour_press(_t, "confirm", pp_tour_steps(_t, 70, 110));
            _t.visit_buy = _v.items[_t.visit_k];
            _t.visit_st = "bought";
            return false;
        case "bought":
            var _msg = is_undefined(_w.shop) ? "" : string(_w.shop.message);
            _t.visit_note += " " + _t.visit_buy + "=" + ((string_pos("Bought", _msg) == 1) ? "bought" : string_lower(string_replace_all(_msg, " ", "_")));
            _t.visit_k += 1;
            _t.visit_st = "browse";
            return false;
        case "done":
            return true;
    }
    return true;
}

/// The weapon PP_TOUR_EQUIP wants in hand this fight: the last listed id the active member owns, or "".
function pp_fight_tour_equip_want(_t, _b) {
    if (array_length(_t.equip) <= 0) return "";
    var _list = pp_battle_equip_list(_b);
    var _want = "";
    for (var i = 0; i < array_length(_t.equip); i++) {
        for (var j = 0; j < array_length(_list); j++) if (string(_list[j].id) == _t.equip[i]) _want = _t.equip[i];
    }
    return _want;
}

/// The tour's own generator (a 31 bit LCG), uniform in [0, 1).
function pp_tour_rand(_t) {
    _t.rng = (_t.rng * 1103515245 + 12345) mod 2147483648;
    return _t.rng / 2147483648;
}

/// A whole number of steps in [_lo, _hi], drawn from the tour's generator.
function pp_tour_steps(_t, _lo, _hi) {
    return _lo + floor(pp_tour_rand(_t) * (_hi - _lo + 1));
}

/// The pause a person takes before acting on something new: 250 to 700 ms.
function pp_tour_react(_t) {
    return pp_tour_steps(_t, 15, 42);
}

/// One tap of one action: held for this step only, then the pause before the next decision.
function pp_fight_tour_press(_t, _name, _cool) {
    _t.hold[$ _name] = true;
    _t.cool = _cool;
}

/// Move a single column cursor of _n rows one step toward _target. True when it is already there.
function pp_fight_tour_goto(_t, _cur, _target, _n) {
    if (_cur == _target) return true;
    var _fwd = ((_target - _cur) mod _n + _n) mod _n;
    _t.nav += 1;
    pp_fight_tour_press(_t, (_fwd <= _n - _fwd) ? "down" : "up", pp_tour_steps(_t, 9, 16));
    return false;
}

/// The command menu is two columns (pp_command_move walks a column, pp_command_move_h crosses a row), so the cursor
/// first crosses to the target's column, then walks that column. One step per call. True when it is already there.
/// The old single column walk assumed five rows in one list and swung between two entries forever (2026-12-15).
function pp_fight_tour_goto_grid(_t, _cur, _target) {
    if (_cur == _target) return true;
    _t.nav += 1;
    var _pause = pp_tour_steps(_t, 9, 16);
    if ((_cur mod 2) != (_target mod 2)) {
        pp_fight_tour_press(_t, ((_target mod 2) > (_cur mod 2)) ? "right" : "left", _pause);
        return false;
    }
    var _n = array_length(pp_command_table());
    var _col = _cur mod 2;
    var _rows = ((_n - 1 - _col) div 2) + 1;
    var _fwd = (((_target div 2) - (_cur div 2)) mod _rows + _rows) mod _rows;
    pp_fight_tour_press(_t, (_fwd <= _rows - _fwd) ? "down" : "up", _pause);
    return false;
}

function pp_fight_tour_result(_t, _job, _result, _turns) {
    show_debug_message("PP fight tour: " + _job.id + " path=" + _job.path + " result=" + _result + " turns=" + string(_turns));
}

/// The marker's move for this step: nine candidate holds, eight steps of straight line hazard travel each, the one with the
/// widest clearance to every hazard wins, a pull to the centre breaks ties. It reads the arena and holds direction actions.
function pp_fight_tour_dodge(_t, _b) {
    var _a = _b.arena;
    if (!is_struct(_a) || _a.warn_steps > 0) return;
    // Human pacing: keep the heading picked last time until the next decision is due, so the heart glides instead of
    // twitching every frame. A heading that is about to be hit (clearance under 2 px in the next 8 steps) is replaced
    // at once, which is the flinch a person makes when a bullet is close.
    if (_t.dodge_wait > 0) {
        _t.dodge_wait -= 1;
        if (_t.dodge_wait > 0 && !pp_fight_tour_dodge_danger(_a, _t.dodge_x, _t.dodge_y)) {
            pp_fight_tour_dodge_hold(_t);
            return;
        }
    }
    var _g = _a.geometry;
    var _mh = PP_MARKER_SIZE * 0.5 - PP_HITBOX_INSET;
    var _best = -100000;
    var _bx = 0;
    var _by = 0;
    for (var _vy = -1; _vy <= 1; _vy += 1) {
        for (var _vx = -1; _vx <= 1; _vx += 1) {
            var _l = point_distance(0, 0, _vx, _vy);
            var _sx = _vx;
            var _sy = _vy;
            if (_l > 1) { _sx = _vx / _l; _sy = _vy / _l; }
            var _score = 60;
            var _px = _a.marker.x;
            var _py = _a.marker.y;
            for (var _s = 1; _s <= 8; _s += 1) {
                _px = clamp(_px + _sx * PP_MARKER_SPEED, _g.x1, _g.x2 - PP_MARKER_SIZE);
                _py = clamp(_py + _sy * PP_MARKER_SPEED, _g.y1, _g.y2 - PP_MARKER_SIZE);
                for (var _h = 0; _h < array_length(_a.hazards); _h += 1) {
                    var _hz = _a.hazards[_h];
                    if (!_hz.alive) continue;
                    var _hx = _hz.x + lengthdir_x(_hz.speed * _s, _hz.dir) + _hz.size * 0.5;
                    var _hy = _hz.y + lengthdir_y(_hz.speed * _s, _hz.dir) + _hz.size * 0.5;
                    var _hh = _hz.size * 0.5 - PP_HITBOX_INSET;
                    var _sep = max(abs(_hx - (_px + PP_MARKER_SIZE * 0.5)), abs(_hy - (_py + PP_MARKER_SIZE * 0.5))) - (_hh + _mh);
                    if (_sep < _score) _score = _sep;
                }
            }
            _score -= point_distance(_px, _py, PP_ARENA_CX - PP_MARKER_SIZE * 0.5, PP_ARENA_CY - PP_MARKER_SIZE * 0.5) * 0.02;
            if (_l > 0) _score -= 0.5;
            if (_vx == _t.dodge_x && _vy == _t.dodge_y) _score += 3;   // a person keeps going the way they were going
            if (_score > _best) { _best = _score; _bx = _vx; _by = _vy; }
        }
    }
    _t.dodge_x = _bx;
    _t.dodge_y = _by;
    _t.dodge_wait = pp_tour_steps(_t, 7, 12);
    pp_fight_tour_dodge_hold(_t);
}

/// Hold the current dodge heading for this step.
function pp_fight_tour_dodge_hold(_t) {
    if (_t.dodge_x < 0) _t.hold[$ "left"] = true;
    if (_t.dodge_x > 0) _t.hold[$ "right"] = true;
    if (_t.dodge_y < 0) _t.hold[$ "up"] = true;
    if (_t.dodge_y > 0) _t.hold[$ "down"] = true;
}

/// True when holding (_vx, _vy) for the next eight steps brings the marker within 2 px of a live hazard.
function pp_fight_tour_dodge_danger(_a, _vx, _vy) {
    var _g = _a.geometry;
    var _mh = PP_MARKER_SIZE * 0.5 - PP_HITBOX_INSET;
    var _l = point_distance(0, 0, _vx, _vy);
    var _sx = _vx;
    var _sy = _vy;
    if (_l > 1) { _sx = _vx / _l; _sy = _vy / _l; }
    var _px = _a.marker.x;
    var _py = _a.marker.y;
    for (var _s = 1; _s <= 8; _s += 1) {
        _px = clamp(_px + _sx * PP_MARKER_SPEED, _g.x1, _g.x2 - PP_MARKER_SIZE);
        _py = clamp(_py + _sy * PP_MARKER_SPEED, _g.y1, _g.y2 - PP_MARKER_SIZE);
        for (var _h = 0; _h < array_length(_a.hazards); _h += 1) {
            var _hz = _a.hazards[_h];
            if (!_hz.alive) continue;
            var _hx = _hz.x + lengthdir_x(_hz.speed * _s, _hz.dir) + _hz.size * 0.5;
            var _hy = _hz.y + lengthdir_y(_hz.speed * _s, _hz.dir) + _hz.size * 0.5;
            var _hh = _hz.size * 0.5 - PP_HITBOX_INSET;
            if (max(abs(_hx - (_px + PP_MARKER_SIZE * 0.5)), abs(_hy - (_py + PP_MARKER_SIZE * 0.5))) - (_hh + _mh) < 2) return true;
        }
    }
    return false;
}

/// One decision per step, called from pp_input_sample before the action loop reads the holds.
function pp_fight_tour_think() {
    if (!pp_fight_tour_on()) return;
    var _t = global.pp_ft;
    _t.hold = {};
    if (!variable_global_exists("pp") || !is_struct(global.pp) || !variable_struct_exists(global.pp, "app")) return;
    if (_t.abort) return;
    if (_t.job >= array_length(_t.jobs)) {
        if (!_t.done_said) {
            _t.done_said = true;
            show_debug_message("PP fight tour: done, jobs " + string(array_length(_t.jobs)));
        }
        return;
    }
    _t.tick += 1;
    if (_t.cool > 0) _t.cool -= 1;
    var _job = _t.jobs[_t.job];
    var _app = global.pp.app;
    var _mode = _app.mode;

    // TRAILER 2026-12-15: before the first map the tour taps confirm itself at a person's pace (title, NEW GAME, any
    // opening board), so a harness never has to focus the window or send a key from outside.
    if (!_t.begun && _mode != PPMode.overworld && _mode != PPMode.battle) {
        // A run that continues a slot (PP_LOAD_SLOT, read by the title at its step 90) must not pick NEW GAME first.
        if (_t.tick < 150 && environment_get_variable("PP_LOAD_" + "SLOT") != "") return;
        if (_t.cool <= 0) pp_fight_tour_press(_t, "confirm", pp_tour_steps(_t, 45, 80));
        return;
    }
    // SECOND PASS 2026-12-15: an ending rolls the credits mid tour (Percy). A person watches a few seconds, then holds X to
    // skip (the credits' own skip, PP_CREDITS_SKIP_HOLD); the title then continues the slot through PP_LOAD_SLOT.
    if (_t.begun && _mode == PPMode.credits) {
        _t.skip_hold += 1;
        if (_t.skip_hold > 200) _t.hold[$ "cancel"] = true;
        return;
    }
    _t.skip_hold = 0;

    if (_t.started) {
        _t.run_steps += 1;
        if (_t.run_steps > PP_FIGHT_TOUR_CAP) {
            if (!_t.finished) pp_fight_tour_result(_t, _job, "stuck", -1);
            show_debug_message("PP fight tour: " + _job.id + " " + _job.path + " state=aborted cap " + string(PP_FIGHT_TOUR_CAP));
            _t.abort = true;
            return;
        }
    }

    if (_mode == PPMode.overworld) {
        if (!variable_struct_exists(global.pp, "world") || !is_struct(global.pp.world)) return;
        var _w = global.pp.world;
        if (!_t.begun) {
            _t.begun = true;
            show_debug_message("PP fight tour: begin, map " + string(_w.map.id) + ", jobs " + string(array_length(_t.jobs)));
        }
        // A box on the map (a line after a fight, a sign) owns the screen and holds any battle request back: read it,
        // then one press per page (2026-12-15: the quay take waited behind an open box until never_entered_battle).
        var _shop_open = variable_struct_exists(_w, "shop") && !is_undefined(_w.shop);
        if (!_shop_open && !pp_dialogue_closed(_w.dialogue)) {
            _t.idle = 0;
            if (_t.cool <= 0) pp_fight_tour_press(_t, "confirm", pp_tour_steps(_t, 50, 90));
            return;
        }
        if (_t.started && _t.finished) {
            // The fight is over and the world has the screen again: the next run.
            _t.job += 1;
            _t.started = false;
            _t.battle_seen = false;
            _t.finished = false;
            _t.idle = 0;
            _t.run_steps = 0;
            _t.key = "";
            _t.key_steps = 0;
            show_debug_message("PP fight tour: " + _job.id + " " + _job.path + " state=back_in_world");
            return;
        }
        if (_t.started) {
            if (_t.run_steps > 900 && !_t.battle_seen) {
                pp_fight_tour_result(_t, _job, "stuck", -1);
                show_debug_message("PP fight tour: " + _job.id + " " + _job.path + " state=never_entered_battle");
                _t.abort = true;
            }
            return;
        }
        if (_app.fade_dir != 0 || !is_undefined(_app.pending)) { _t.idle = 0; return; }
        if (pp_scene_running(_w.scene)) return;
        // The opening walk (PP_TOUR_WALK), one leg at a time with a pause between legs; "pause" legs just stand.
        if (_t.walk_i < array_length(_t.walk)) {
            if (_t.cool > 0) return;
            var _leg = _t.walk[_t.walk_i];
            if (_t.walk_left <= 0) _t.walk_left = max(1, _leg.steps + pp_tour_steps(_t, -4, 4));
            if (_leg.dir != "pause") _t.hold[$ _leg.dir] = true;
            _t.walk_left -= 1;
            if (_t.walk_left <= 0) {
                _t.walk_i += 1;
                _t.cool = pp_tour_steps(_t, 12, 35);
            }
            _t.idle = 0;
            return;
        }
        _t.idle += 1;
        if (_t.idle < PP_FIGHT_TOUR_SETTLE) return;
        if (_job.path == "visit") {
            if (!pp_fight_tour_visit(_t, _w, _job)) return;
            var _vres = (string_pos("=bought", _t.visit_note) > 0 || (_t.visit_st == "done" && string_pos("not", _t.visit_note) == 0
                && string_pos("stuck", _t.visit_note) == 0)) ? "done" : "stuck";
            show_debug_message("PP fight tour: visit " + string(_t.visit_i + 1) + " path=visit result=" + _vres + " at "
                + string(_w.hero.tx) + "," + string(_w.hero.ty) + " gold " + string(pp_ledger_gold(global.pp_ledger)) + " note=" + _t.visit_note);
            _t.visit_i += 1;
            _t.visit_st = "walk";
            _t.visit_wp = 0;
            _t.visit_n = 0;
            _t.visit_k = 0;
            _t.visit_steps = 0;
            _t.visit_still = 0;
            _t.visit_note = "";
            _t.visit_on_row = false;
            _t.job += 1;
            _t.idle = 0;
            return;
        }
        _t.started = true;
        _t.run_steps = 0;
        _t.talks = 0;
        _t.power_used = false;
        show_debug_message("PP fight tour: " + _job.id + " " + _job.path + " state=start");
        pp_overworld_start_encounter(_w, _job.id);
        return;
    }

    if (_mode != PPMode.battle || !_t.started) return;
    var _b = global.pp.battle;
    if (!is_struct(_b)) return;
    if (!_t.battle_seen) {
        _t.battle_seen = true;
        show_debug_message("PP fight tour: " + _job.id + " " + _job.path + " state=battle_entered");
        // TRAILER 2026-12-15: PP_TOUR_ITEM=<item id> puts one of that item first in the bag in the first KILL fight and
        // the tour uses it on turn one, so a status effect (its line and its marker) is shown. Debug door only.
        // SECOND PASS 2026-12-15: a list, one entry per KILL fight in order ("-" for none). An item the bag already holds
        // (bought at a counter) is used from the bag; only a missing one is put in, and the log says which.
        _t.use_item = false;
        _t.item_want = "";
        _t.equip_tries = 0;
        if (_job.path == "kill") {
            var _ti = (_t.kill_n < array_length(_t.items)) ? string_trim(_t.items[_t.kill_n]) : "";
            _t.kill_n += 1;
            if (_ti != "" && _ti != "-" && variable_global_exists("pp_data")
                && variable_struct_exists(global.pp_data, "items") && is_struct(global.pp_data.items)) {
                var _have = false;
                for (var _q = 0; _q < array_length(_b.actor.items); _q++) if (string(_b.actor.items[_q].id) == _ti) _have = true;
                var _row = pp_data_find(global.pp_data.items.items, _ti);
                if (!_have && !is_undefined(_row)) array_insert(_b.actor.items, 0, _row);
                if (_have || !is_undefined(_row)) {
                    _t.item_given = true;
                    _t.use_item = true;
                    _t.item_want = _ti;
                    show_debug_message("PP fight tour: item " + _ti + (_have ? " from the bag" : " put in the bag") + " for " + _job.id);
                }
            }
        }
    }

    // One state line per change of what the fight is waiting on, and the stall watchdog on the same key.
    var _names = ["intro", "menu", "resolve", "message", "telegraph", "dodge", "result", "ended"];
    var _key = _names[_b.phase];
    if (_b.phase == PPBattlePhase.menu && _b.talk_stage != "") _key = "talk_options";
    if (_key != _t.key) {
        _t.key = _key;
        _t.key_steps = 0;
        show_debug_message("PP fight tour: " + _job.id + " " + _job.path + " state=" + _key + " turn=" + string(_b.turn)
            + " enemy_hp=" + string(_b.enemy_hp) + " party_hp=" + string(_b.actor.hp) + " trust=" + string(_b.trust));
        // What a person does on arriving at a new screen: read it, aim, or wait before moving.
        if (_key == "message") _t.read_wait = pp_tour_steps(_t, 20, 50);
        if (_key == "resolve") { _t.aim = 50 + pp_tour_steps(_t, -2, 2); _t.aim_done = false; }
        if (_key == "dodge") { _t.dodge_x = 0; _t.dodge_y = 0; _t.dodge_wait = pp_tour_steps(_t, 8, 15); }
    }
    _t.key_steps += 1;
    if (_t.key_steps > PP_FIGHT_TOUR_STALL) {
        if (!_t.finished) pp_fight_tour_result(_t, _job, "stuck", _b.turn);
        show_debug_message("PP fight tour: " + _job.id + " " + _job.path + " state=stalled in " + _key + " turn=" + string(_b.turn)
            + " enemy_hp=" + string(_b.enemy_hp) + " party_hp=" + string(_b.actor.hp) + " trust=" + string(_b.trust));
        _t.abort = true;
        return;
    }
    if (_app.fade_dir != 0 || !is_undefined(_app.pending)) return;

    // The end: the result is logged once, from the fight's own outcome word.
    if (!_t.finished && (_b.defeated || _b.phase == PPBattlePhase.ended)) {
        var _word = pp_battle_outcome(_b);
        var _res = _word;
        if (_word == "spare") _res = "spared";
        if (_word == "kill") _res = "won";
        if (_word == "defeat") _res = "lost";
        pp_fight_tour_result(_t, _job, _res, _b.turn);
        _t.finished = true;
    }

    switch (_b.phase) {
        case PPBattlePhase.menu:
            if (_b.phase_steps < 10) break;
            if (_b.turn == 0) pp_fight_tour_shot_once(_t, _job, "menu");
            // A new screen of choices (a turn, the talk panel, a sub panel): a person's reaction first, and a fresh budget
            // of cursor moves. Over the budget is a navigation loop: stop as stuck rather than flicker between entries.
            var _nk = string(_b.turn) + "/" + string(_b.talk_stage) + "/" + string(_b.sub_stage);
            if (_nk != _t.nav_key) {
                _t.nav_key = _nk;
                _t.nav = 0;
                _t.cool = max(_t.cool, pp_tour_react(_t));
                break;
            }
            if (_t.nav > PP_TOUR_NAV_CAP) {
                if (!_t.finished) pp_fight_tour_result(_t, _job, "stuck", _b.turn);
                show_debug_message("PP fight tour: " + _job.id + " " + _job.path + " state=nav_loop turn=" + string(_b.turn)
                    + " cursor=" + string(_b.cursor));
                _t.abort = true;
                return;
            }
            if (_t.cool > 0) break;
            if (_b.talk_stage == "options") {
                var _n = array_length(_b.talk_options);
                var _want = _t.talks mod 3;
                if (_want >= _n || (variable_struct_exists(_b.talk_options[_want], "live") && _b.talk_options[_want].live == true)) _want = 0;
                if (pp_fight_tour_goto(_t, _b.talk_cursor, _want, _n)) {
                    pp_fight_tour_press(_t, "confirm", pp_tour_react(_t));
                    _t.talks += 1;
                }
                break;
            }
            // POWER and ITEM open a one row panel first: Z uses it (the tour never backs out).
            // EQUIP and ITEM are lists: walk the cursor one row at a time to the wanted entry first (SECOND PASS 2026-12-15).
            if (_b.sub_stage == "equip") {
                var _el = pp_battle_equip_list(_b);
                var _ew = 0;
                var _ewant = pp_fight_tour_equip_want(_t, _b);
                for (var _e = 0; _e < array_length(_el); _e++) if (string(_el[_e].id) == _ewant) _ew = _e;
                if (array_length(_el) > 0 && !pp_fight_tour_goto(_t, _b.equip_cursor, _ew, array_length(_el))) break;
                _t.equip_tries += 1;
                pp_fight_tour_press(_t, "confirm", pp_tour_react(_t));
                break;
            }
            if (_b.sub_stage == "item" && _t.item_want != "") {
                var _bag = _b.actor.items;
                var _iw = -1;
                for (var _e2 = 0; _e2 < array_length(_bag); _e2++) if (_iw < 0 && string(_bag[_e2].id) == _t.item_want) _iw = _e2;
                if (_iw >= 0 && !pp_fight_tour_goto(_t, _b.item_cursor, _iw, array_length(_bag))) break;
                pp_fight_tour_press(_t, "confirm", pp_tour_react(_t));
                break;
            }
            if (_b.sub_stage != "") {
                pp_fight_tour_press(_t, "confirm", pp_tour_react(_t));
                break;
            }
            var _target = PPCommand.fight;
            var _wrow = pp_battle_weapon_row(_b);
            var _wnow = is_undefined(_wrow) ? "" : string(_wrow.id);
            var _wwant = (_job.path == "kill") ? pp_fight_tour_equip_want(_t, _b) : "";
            if (_job.path == "spare") {
                if (pp_command_state(_b, PPCommand.spare).enabled) _target = PPCommand.spare;
                else if (pp_command_state(_b, PPCommand.talk).enabled) _target = PPCommand.talk;
            } else if (_wwant != "" && _wwant != _wnow && _t.equip_tries < 2 && pp_command_state(_b, PPCommand.equip).enabled) {
                _target = PPCommand.equip;
            } else if (_t.use_item && pp_command_state(_b, PPCommand.item).enabled) {
                _target = PPCommand.item;
            } else if (!_t.power_used && pp_command_state(_b, PPCommand.power).enabled) {
                _target = PPCommand.power;
            }
            if (pp_fight_tour_goto_grid(_t, _b.cursor, _target)) {
                if (_target == PPCommand.power) _t.power_used = true;
                if (_target == PPCommand.item) _t.use_item = false;
                pp_fight_tour_press(_t, "confirm", pp_tour_react(_t));
            }
            break;

        case PPBattlePhase.resolve:
            // SECOND PASS 2026-12-15: the Master Bolt's CONDUCT (four pulses to a node) and the flintlock's rings. One press per
            // pulse or ring, timed the way a person times a beat: a step or so either side of the mark.
            if (variable_struct_exists(_b, "cdt") && is_struct(_b.cdt)) {
                var _c = _b.cdt;
                if (_c.st == "run") {
                    if (_t.cdt_beat != _c.beat) { _t.cdt_beat = _c.beat; _t.cdt_err = pp_tour_steps(_t, -1, 1); }
                    if (_c.steps == pp_cdt_lead(_c.beat) + _t.cdt_err) _t.hold[$ "confirm"] = true;
                }
                break;
            }
            if (variable_struct_exists(_b, "ret") && is_struct(_b.ret)) {
                var _r = _b.ret;
                if (_r.hold <= 0 && _t.ret_shot != _r.shot && _r.pos - pp_battle_reticle_speed(_r.shot) <= PP_RET_CENTER_R + 0.6) {
                    _t.ret_shot = _r.shot;
                    _t.hold[$ "confirm"] = true;
                }
                if (_r.hold > 0) _t.ret_shot = -1;
                break;
            }
            // One press, aimed a few units off the centre the way a person's timing is (PP_CRIT_POWER 94 is within 3 units of 50).
            if (!_t.aim_done && abs(_b.bar_pos - _t.aim) <= 1.2) {
                _t.hold[$ "confirm"] = true;
                _t.aim_done = true;
            }
            break;

        case PPBattlePhase.message:
            if (_b.turn == 0 && _b.phase_steps <= 40) {
                if (_b.phase_steps == 30) pp_fight_tour_shot_once(_t, _job, "intro");
                break;
            }
            if (_b.turn > 0 && _b.phase_steps <= 40 && ((_job.path == "spare" && _b.talk_reply && _t.talks == 1)
                || (_job.path == "kill" && _t.talks == 0 && _b.turn == 1))) {
                if (_b.phase_steps == 30) pp_fight_tour_shot_once(_t, _job, (_job.path == "spare") ? "talk" : "hit");
                break;
            }
            // Read the box, then one press; the next page gets its own reading time. No mashing.
            if (_t.read_wait > 0) { _t.read_wait -= 1; break; }
            _t.hold[$ "confirm"] = true;
            _t.read_wait = pp_tour_steps(_t, 40, 80);
            break;

        case PPBattlePhase.dodge:
            pp_fight_tour_dodge(_t, _b);
            break;

        case PPBattlePhase.result:
            if (_b.defeated) {
                if (_b.phase_steps == 80) pp_fight_tour_shot_once(_t, _job, "ending");
                if (_b.phase_steps > 90 && (_t.tick mod 30) == 0) _t.hold[$ "confirm"] = true;
            }
            break;

        case PPBattlePhase.ended:
            if (_t.key_steps == 10) pp_fight_tour_shot_once(_t, _job, "ending");
            if (_t.key_steps > 40 && (_t.tick mod 30) == 0) _t.hold[$ "confirm"] = true;
            break;
    }
}

#macro PP_HERO_SHEET "zander_ow_v2"
#macro PP_SAILOR_SHEET "sailor_ow_v2"
// Card HERO-ZEUS: the style B Zeus, 16x24, eight directions, two frames each (frame = direction * 2 + step; step 0
// stands). Direction order is the sheet's own: down, down_left, left, up_left, up, up_right, right, down_right.
// Final scope 2026-11-03: the figure is 16x16, exactly the sailor's height, so it is drawn on the tile with no offset
// (it was 16x24 and drawn 8 higher, which made him taller than every other person on the map).
#macro PP_HERO_SHEET8 "zeus_ow_walk8"
#macro PP_HERO8_DY 0

/// Index (0..7) of a direction in the eight direction sheet, from the SIGNS of the movement vector. (0, 0) is down.
function pp_world_dir8_index(_dx, _dy) {
    if (_dx == 0 && _dy == 0) return 0;
    if (_dx == 0) return (_dy > 0) ? 0 : 4;
    if (_dy == 0) return (_dx < 0) ? 2 : 6;
    if (_dx < 0) return (_dy > 0) ? 1 : 3;
    return (_dy < 0) ? 5 : 7;
}

/// The drawn direction of the hero: his last movement vector, kept while he stands. A scene that turns him (its own
/// `face` command sets only `facing`) wins when it disagrees with the vector, so he never draws against the way the
/// reach points.
function pp_world_hero_dir8(_hero) {
    var _dx = 0;
    var _dy = 0;
    var _agrees = false;
    if (variable_struct_exists(_hero, "dir_x")) {
        _dx = _hero.dir_x;
        _dy = _hero.dir_y;
        if (_hero.facing == "right") _agrees = (_dx > 0);
        else if (_hero.facing == "left") _agrees = (_dx < 0);
        else if (_hero.facing == "down") _agrees = (_dy > 0);
        else if (_hero.facing == "up") _agrees = (_dy < 0);
    }
    if (!_agrees) {
        var _v = pp_world_dir_vector(_hero.facing);
        _dx = _v.x;
        _dy = _v.y;
    }
    return pp_world_dir8_index(_dx, _dy);
}

/// The frame of the eight direction sheet: direction times two, plus the step. The step is the same two frame cycle
/// the four direction sheet uses, timed by the DISTANCE walked (`_walk_anim`), and 0 (standing) when not walking.
function pp_world_hero_frame8(_hero) {
    var _step = (_hero.walking == true) ? (_hero.walk_anim mod 2) : 0;
    return pp_world_hero_dir8(_hero) * 2 + _step;
}

/// Row of a direction inside an overworld sheet. The sheet the character lane draws is 128x16, eight frames in
/// one row: down 0, down 1, up 0, up 1, right 0, right 1, left 0, left 1. So the direction order is down, up,
/// right, left, two frames each: frame 0 stands (idle) and frame 1 steps.
function pp_world_dir_row(_dir) {
    switch (_dir) {
        case "down":  return 0;
        case "up":    return 1;
        case "right": return 2;
        case "left":  return 3;
    }
    return 0;
}

/// The frame of one figure in its sheet: direction times frames per direction, plus the walk frame. Frames per
/// direction is read off the sheet (eight frames over four directions is two), so a twelve frame sheet with three
/// frames per direction would animate without a code change. Idle is frame 0 of the direction; a walk cycles.
/// `_walk_frame` is the frame the caller has already chosen from the DISTANCE walked (card PP-FREE-MOVE rule 3), not a
/// step count, so a figure standing still cannot animate and a runner animates at the speed he covers.
function pp_world_sheet_frame(_name, _dir, _walking, _walk_frame) {
    var _per = 2;
    var _info = pp_art_info(_name);
    if (!is_undefined(_info) && _info.frames > 0 && (_info.frames mod 4) == 0) _per = _info.frames div 4;
    var _step = 0;
    if (_walking && _per > 1) _step = _walk_frame mod _per;
    return pp_world_dir_row(_dir) * _per + _step;
}

/// The walk frame of a figure: 0 standing, 1 and 2 while a walk is under way. Two frames, alternated by the distance
/// walked, so the cycle is timed to the movement rather than to the number of steps the key has been held.
function pp_world_walk_frame(_walking, _walk_frame) {
    if (!_walking) return 0;
    return 1 + (_walk_frame mod 2);
}

function pp_overworld_draw_hero(_world, _ox, _oy) {
    var _hero = _world.hero;
    // Floor the figure and the camera separately, on the same camera the map is drawn against (card PP-FREE-MOVE rule
    // 5). The walk moves him by fractions of a pixel on a diagonal and the camera eases by fractions every step, and a
    // 16x16 sprite drawn at a fraction of a pixel does not move: it shimmers, because its own edges land between the
    // pixels while the tiles behind it stay on them. Whole pixels on both sides keep him exact, and the pixel he is
    // on changes exactly when he has walked onto it.
    var _sx = floor(_hero.px) - floor(_world.cam_x) + _ox;
    var _sy = floor(_hero.py) - floor(_world.cam_y) + _oy;
    var _walking = (_hero.walking == true);
    var _step = pp_world_walk_frame(_walking, _hero.walk_anim);
    // The style B eight direction Zeus, 8 pixels higher so his feet stay on the tile's bottom row (card HERO-ZEUS).
    if (pp_art_has(PP_HERO_SHEET8)) {
        if (pp_art_draw(PP_HERO_SHEET8, pp_world_hero_frame8(_hero), _sx, _sy + PP_HERO8_DY, PP_UNTINTED, 1)) return;
    }
    var _frame = pp_world_sheet_frame(PP_HERO_SHEET, _hero.facing, _walking, _hero.walk_anim);
    if (pp_art_draw(PP_HERO_SHEET, _frame, _sx, _sy, PP_UNTINTED, 1)) return;

    // Blocks: blond head, light blue bomber, dark trousers. 12 wide, 14 tall inside the 16 pixel tile.
    var _bob = (_step == 0) ? 0 : 1;
    draw_set_colour(pp_role_colour("warn"));
    draw_rectangle(_sx + 5, _sy + 1 + _bob, _sx + 10, _sy + 5 + _bob, false);
    draw_set_colour(pp_role_colour("marker"));
    draw_rectangle(_sx + 4, _sy + 6 + _bob, _sx + 11, _sy + 11 + _bob, false);
    draw_set_colour(pp_role_colour("ink"));
    draw_rectangle(_sx + 4, _sy + 12, _sx + 5, _sy + 14, false);
    draw_rectangle(_sx + 10, _sy + 12, _sx + 11, _sy + 14, false);
    if (_hero.facing == "left" || _hero.facing == "right") {
        draw_set_colour(pp_role_colour("ink"));
        draw_rectangle(_sx + (_hero.facing == "left" ? 5 : 9), _sy + 3 + _bob,
                       _sx + (_hero.facing == "left" ? 5 : 9), _sy + 3 + _bob, false);
    } else if (_hero.facing == "down") {
        draw_set_colour(pp_role_colour("ink"));
        draw_rectangle(_sx + 6, _sy + 3 + _bob, _sx + 6, _sy + 3 + _bob, false);
        draw_rectangle(_sx + 9, _sy + 3 + _bob, _sx + 9, _sy + 3 + _bob, false);
    }
}

/// The sheet an actor is drawn from. Percy has his own figure (the trident); everyone else on a map is a sailor. Every
/// sheet named here is 16 px tall, the hero's height (final scope 2026-11-03 item 3, pinned by tests/test_quay_collision.py),
/// except Percy, who is 16x24 by the R5 exception (face and beard cannot survive 16 px) and is drawn with PP_PERCY_DY.
#macro PP_PERCY_SHEET "percy_ow_r3"
// R5: Percy is 16x24 by exception, bottom anchored, so he is drawn 8 px higher
// than the 16 tall frame top to keep his feet on the same row as everyone else.
#macro PP_PERCY_DY -8
// Card PP-CUTSCENE-REAL (t_83c3840b): the intro's other walker. konrad_ow_v2 is an 8 frame 16x16 sheet at 6 fps,
// the same layout as the hero's, so the actor that walks into Zander at the quay is drawn by the same frame
// arithmetic and not by a stand-in block. Urien (ouranos_ow24) is a single 16x24 frame with no walk cycle, so the
// intro never puts him on the floor: he calls out from the reception door with his own plate.
#macro PP_KONRAD_SHEET "konrad_ow_v2"
#macro PP_URIEL_SHEET "uriel_ow_v2"
#macro PP_SAVE_STAR_SHEET "save_star_ow"
function pp_world_actor_sheet(_actor) {
    if (variable_struct_exists(_actor, "kind") && string(_actor.kind) == "save_point" && pp_art_has(PP_SAVE_STAR_SHEET)) return PP_SAVE_STAR_SHEET;
    if (_actor.name == "percy" && pp_art_has(PP_PERCY_SHEET)) return PP_PERCY_SHEET;
    if (_actor.name == "konrad" && pp_art_has(PP_KONRAD_SHEET)) return PP_KONRAD_SHEET;
    // 2026-11-29 (ART-OSM-CARPARK): Urien, the old man with the walking stick, stands at the reception door in the car park
    // scene; uriel_ow_v2 is an 8 frame 16x16 sheet like the others (art/make_uriel_ow.py), drawn facing down while he is still.
    if ((_actor.name == "urien" || _actor.name == "uriel") && pp_art_has(PP_URIEL_SHEET)) return PP_URIEL_SHEET;
    // PLAYTEST BATCH 2026-12-13 (Phase D): kind "student" draws a pedestrian look (Mollie Dunn, frame 9, the Solent student).
    if (variable_struct_exists(_actor, "kind") && (string(_actor.kind) == "dealer" || string(_actor.kind) == "student" || string(_actor.kind) == "pedestrian_npc") && pp_art_has(PP_PED_SHEET)) return PP_PED_SHEET;
    return PP_SAILOR_SHEET;
}

function pp_overworld_draw_actors(_world, _ox, _oy) {
    var _names = variable_struct_get_names(_world.actors);
    var _i = 0;
    while (_i < array_length(_names)) {
        var _a = _world.actors[$ _names[_i]];
        // Whole pixels, exactly as the hero and the map (card PP-FREE-MOVE rule 5).
        var _sx = floor(_a.px) - floor(_world.cam_x) + _ox;
        var _sy = floor(_a.py) - floor(_world.cam_y) + _oy;
        var _sheet = pp_world_actor_sheet(_a);
        var _frame = pp_world_sheet_frame(_sheet, _a.facing, false, 0);
        // The save star is not a walker: it pulses through its own four frames.
        if (_sheet == PP_SAVE_STAR_SHEET) _frame = pp_art_frame_at(_sheet, _world.steps);
        if (_sheet == PP_PED_SHEET) _frame = 7;
        if (_sheet == PP_PED_SHEET && string(_a.kind) == "student") _frame = 30;
        // G7: a post credits NPC wears its ped_ow_v1 look frame from the map row (8 to 29).
        if (_sheet == PP_PED_SHEET && string(_a.kind) == "pedestrian_npc" && variable_struct_exists(_a, "look")) _frame = _a.look;
        var _dy = (_sheet == PP_PERCY_SHEET) ? PP_PERCY_DY : 0;
        if (pp_art_draw(_sheet, _frame, _sx, _sy + _dy, PP_UNTINTED, 1)) {
            pp_possession_draw(_a, _sx, _sy, _world.steps);
        } else {
            // Blocks: navy jacket with a white collar, cap, so a sailor does not read as the hero.
            draw_set_colour(pp_role_colour("dim"));
            draw_rectangle(_sx + 3, _sy + 2, _sx + 12, _sy + 6, false);
            draw_set_colour(pp_role_colour("paper"));
            draw_rectangle(_sx + 4, _sy + 7, _sx + 11, _sy + 8, false);
            draw_set_colour(pp_role_colour("dim"));
            draw_rectangle(_sx + 4, _sy + 9, _sx + 11, _sy + 15, false);
        }
        _i += 1;
    }
}

// ---------------------------------------------------------------------------------------------------------------
// Card FLOW (2026-11-03): the Town Quay story. Two people (Captain Morgan, Percy) start a scene when talked to, stay
// gone once killed, and the outcome of their fights is one derived state per person.

/// Does this trigger row fire on entry (touch true) instead of on confirm?
function pp_trigger_is_touch(_trigger) {
    return is_struct(_trigger) && variable_struct_exists(_trigger, "touch") && _trigger.touch == true;
}

/// The outcome of one person's fight as the persisted flags say it: "", "spared" or "killed". This is the morgan_state
/// and percy_state of contract C2; it is derived from the booleans the save already carries, never stored twice.
function pp_flow_state(_id) {
    if (pp_ledger_flag(global.pp_ledger, string(_id) + "_killed")) return "killed";
    if (pp_ledger_flag(global.pp_ledger, string(_id) + "_spared")) return "spared";
    return "";
}

/// True when the roster names this map actor as a party member whose recruit flag is set.
function pp_party_actor_recruited(_actor_id) {
    if (!is_struct(global.pp_data) || !variable_struct_exists(global.pp_data, "party")) return false;
    var _party = global.pp_data.party;
    if (!is_struct(_party) || !variable_struct_exists(_party, "roster") || !is_array(_party.roster)) return false;
    for (var i = 0; i < array_length(_party.roster); i++) {
        var _row = _party.roster[i];
        if (!variable_struct_exists(_row, "actor") || string(_row.actor) != _actor_id) continue;
        if (variable_struct_exists(_row, "lost_flag") && pp_ledger_flag(global.pp_ledger, string(_row.lost_flag))) return true;
        if (!variable_struct_exists(_row, "recruit_flag")) return false;
        return pp_ledger_flag(global.pp_ledger, string(_row.recruit_flag));
    }
    return false;
}

/// A live actor from a map row, or undefined when the row's gone_flag is set (a killed person is not placed, which is
/// what keeps them gone after a save and a load: the flag is in the save).
function pp_overworld_actor_new(_a) {
    // 2026-12-12 (Nayil laptop playtest): a roster member the party has recruited (Percy, percy_recruited, set by the
    // quay_percy_spare scene) is no longer a person on the map: he walks with the party, so his overworld actor is not placed.
    // The flag is in the save, so Continue keeps him gone. A spared person who is not recruited (Percy before the spare scene)
    // stays; only the live refresh waits for a running scene to end (pp_overworld_actors_refresh), so the scene is not cut.
    if (pp_party_actor_recruited(string(_a.id))) return undefined;
    // G7 2026-12-17: post credits NPCs (data/postcredits.json) exist only after the credits, and
    // pc_percy_after never when Percy is lost on the kill route (percy_dead or percy_lost, G6).
    if (pp_postcredits_actor_hidden(_a)) return undefined;
    if (variable_struct_exists(_a, "gone_flag") && string(_a.gone_flag) != ""
        && pp_ledger_flag(global.pp_ledger, string(_a.gone_flag))) return undefined;
    // PHASE O: an actor that offers a fight (fight_encounter) is gone once the ambulance took that person; the spared variant
    // names the same flag as its gone_flag in the map row. Saved flag, so a Continue keeps her gone.
    if (variable_struct_exists(_a, "fight_encounter") && string(_a.fight_encounter) != ""
        && pp_ledger_flag(global.pp_ledger, pp_encounter_nhs_flag(string(_a.fight_encounter)))) return undefined;
    // R8: an actor may name a condition flag (the dealer, after Morgan). A leading ! inverts it, the same rule a
    // trigger condition uses in pp_overworld_fire, so one field carries both ways.
    if (variable_struct_exists(_a, "condition") && string(_a.condition) != "") {
        var _cond = string(_a.condition);
        var _want = true;
        if (string_char_at(_cond, 1) == "!") {
            _want = false;
            _cond = string_delete(_cond, 1, 1);
        }
        if (pp_ledger_flag(global.pp_ledger, _cond) != _want) return undefined;
    }
    // Calm quay (2026-11-30): the navy of the storm is not placed once calm; the dealer is placed by his condition
    // flag (R8: morgan_resolved) and only while data\project.json substances_enabled is true.
    // PLAYTEST BATCH 2026-12-13 (round 2): an actor that offers a fight is gone once the enemy it fights is killed.
    if (variable_struct_exists(_a, "fight_encounter") && string(_a.fight_encounter) != "") {
        var _fe = pp_flow_encounter_enemy(string(_a.fight_encounter));
        if (_fe != "" && (pp_ledger_flag(global.pp_ledger, _fe + "_killed") || pp_ledger_flag(global.pp_ledger, _fe + "_spared"))) return undefined;
    }
    if (variable_struct_exists(_a, "calm_hide") && _a.calm_hide && pp_world_calm()) return undefined;
    if (variable_struct_exists(_a, "calm_only") && _a.calm_only && !pp_world_calm()) return undefined;
    if (string(_a.kind) == "dealer" && !pp_substances_enabled()) return undefined;
    return {
        shop: (variable_struct_exists(_a, "shop") ? string(_a.shop) : ""),
        name: _a.id,
        kind: _a.kind,
        dialogue: _a.dialogue,
        scene: (variable_struct_exists(_a, "scene") ? string(_a.scene) : ""),
        done_flag: (variable_struct_exists(_a, "done_flag") ? string(_a.done_flag) : ""),
        gone_flag: (variable_struct_exists(_a, "gone_flag") ? string(_a.gone_flag) : ""),
        fight_encounter: (variable_struct_exists(_a, "fight_encounter") ? string(_a.fight_encounter) : ""),
        look: (variable_struct_exists(_a, "look") ? _a.look : 0),
        facing: _a.facing,
        tx: _a.x,
        ty: _a.y,
        px: _a.x * PP_TILE,
        py: _a.y * PP_TILE,
        walk: 0,
        moving: false,
        from_x: _a.x * PP_TILE,
        from_y: _a.y * PP_TILE,
        to_x: _a.x * PP_TILE,
        to_y: _a.y * PP_TILE,
        steps: 0,
        total: 1
    };
}

/// True when talking to this actor starts its scene: it has one and its done_flag is not set.
function pp_flow_actor_scene_due(_actor) {
    if (!is_struct(_actor) || !variable_struct_exists(_actor, "scene") || string(_actor.scene) == "") return false;
    if (string(_actor.done_flag) != "" && pp_ledger_flag(global.pp_ledger, string(_actor.done_flag))) return false;
    return true;
}

function pp_flow_actor_scene_start(_actor, _world) {
    show_debug_message("PP dialogue: scene " + string(_actor.scene) + " with " + string(_actor.name) + " on "
        + string(_world.map.id) + " " + string(_actor.tx) + "," + string(_actor.ty));
    pp_overworld_start_scene(_world, _actor.scene);
    return true;
}

/// The box an actor opens when it has no scene due. An actor that carries a scene speaks its authored dialogue row, so
/// the baked gate conversation that shares the id "morgan" never answers; every other actor keeps the old door.
function pp_flow_actor_talk(_actor, _world) {
    if (is_struct(_actor) && variable_struct_exists(_actor, "kind") && string(_actor.kind) == "save_point") {
        return pp_dialogue_open(_actor.dialogue);
    }
    if (is_struct(_actor) && variable_struct_exists(_actor, "scene") && string(_actor.scene) != "") {
        return pp_dialogue_open(_actor.dialogue);
    }
    return pp_talk_actor_open(_actor, _world);
}

/// The enemy id a finished encounter fought ("morgan", "percy"), or "".
function pp_flow_encounter_enemy(_encounter_id) {
    var _enc = pp_data_find(global.pp_data.encounters.encounters, _encounter_id);
    if (is_undefined(_enc) || !is_array(_enc.enemies) || array_length(_enc.enemies) == 0) return "";
    return string(_enc.enemies[0]);
}

/// The D7 start line. Called when a fight opens, whichever door opened it.
function pp_flow_encounter_start(_encounter_id) {
    var _enemy = pp_flow_encounter_enemy(_encounter_id);
    if (_enemy == "morgan" || _enemy == "percy") show_debug_message("PP: encounter start " + _enemy);
    return _enemy;
}

/// The fight is over and the world has the outcome. Contract C1: BATTLE sets global.pp.last_battle; when it did not (or
/// named another enemy) the outcome the fight reported is used. Prints the D7 result line for a kill or a spare, takes a
/// killed person off the room now, and lets the storm go of a spared one.
function pp_flow_battle_result(_world, _encounter_id, _outcome) {
    var _enemy = pp_flow_encounter_enemy(_encounter_id);
    if (_enemy != "morgan" && _enemy != "percy") return false;
    var _result = string(_outcome);
    if (is_struct(global.pp) && variable_struct_exists(global.pp, "last_battle") && is_struct(global.pp.last_battle)
        && string(global.pp.last_battle.enemy) == _enemy) {
        _result = string(global.pp.last_battle.outcome);
    }
    // Card t_4d11b46d: keep the mercy pp_battle_publish_outcome carried. This line used to rebuild the struct from
    // the two words it names, which would drop the wind meter's number the moment the player walked out of the fight.
    var _mercy = -1;
    if (is_struct(global.pp) && variable_struct_exists(global.pp, "last_battle") && is_struct(global.pp.last_battle)
        && string(global.pp.last_battle.enemy) == _enemy && variable_struct_exists(global.pp.last_battle, "mercy")) {
        _mercy = global.pp.last_battle.mercy;
    }
    global.pp.last_battle = { enemy: _enemy, outcome: _result };
    if (_mercy >= 0) global.pp.last_battle.mercy = _mercy;
    if (_result != "kill" && _result != "spare") return false;
    show_debug_message("PP: encounter result " + _enemy + " " + _result);
    if (_result == "kill") {
        pp_ledger_set_flag(global.pp_ledger, _enemy + "_killed", true);
        pp_world_destroy_actor(_world, _enemy);
    } else {
        pp_ledger_set_flag(global.pp_ledger, _enemy + "_spared", true);
        var _tint = asset_get_index("pp_possession_tint");
        if (_tint >= 0 && script_exists(_tint)) script_execute(_tint, _enemy, false);
    }
    // Playtest 2026-12-12: the Percy fight is the game's last story beat, so the autosave is written here, the point where
    // the ending scenes begin (kill or spare). CONTINUE reads this slot, so it is enabled from now on. The write goes
    // through pp_save_write (snapshot, pp_save_repair, validate) and a failure only logs; it never stops the ending.
    if (_enemy == "percy") {
        // The mode is still battle in this call, so the write is queued; pp_save_autosave_step writes it on the first
        // overworld step (a scene may already be running, which the queued write allows).
        pp_save_ending_queue("percy " + _result + " autosave");
    }
    return true;
}

/// A save star (map actor kind save_point). YES in its box sets save_point_yes; when the box has closed this heals the
/// hero, plays the cue and writes the current slot. Any failure is logged and never stops play.
function pp_savepoint_after_dialogue(_world) {
    if (!variable_global_exists("pp_ledger")) return false;
    // NO sets save_point_no only because a choice must set a flag; it is dropped here so it never reaches a save.
    pp_ledger_set_flag(global.pp_ledger, "save_point_no", false);
    if (!pp_ledger_flag(global.pp_ledger, "save_point_yes")) return false;
    pp_ledger_set_flag(global.pp_ledger, "save_point_yes", false);
    try {
        var _party = global.pp_data.party.characters[0];
        global.pp_ledger.hp = _party.max_hp;
        pp_party_heal_all(global.pp_ledger);
        if (variable_struct_exists(_party, "will_max")) global.pp_ledger.will = _party.will_max;
        if (variable_struct_exists(global.pp_ledger, "effects")) global.pp_ledger.effects = [];
        pp_audio_play("save_jingle");
        var _wrote = pp_save_write("save star", false);
        show_debug_message("PP: save star, " + (_wrote ? "saved" : "refused") + " slot " + string(global.pp.save.slot)
            + " on " + string(_world.map.id) + " " + string(_world.hero.tx) + "," + string(_world.hero.ty));
    } catch (_err) {
        show_debug_message("PP: save star failed: " + string(_err.message));
    }
    return true;
}

/// Start the credits for a variant ("spare" or "kill"). pp_credits_start is CREDITS' door; when the build has no such
/// script the player is sent to the title instead of being left on a map with nothing to do.
function pp_flow_credits_start(_variant) {
    // PARTY lane 2026-11-28: the credits return to the title, and no map entry follows, so the flags the ending set
    // (percy_recruited) would never reach the slot. Write them now, before the credits take the screen.
    // The save must never stop the credits: a failure is logged to pp_recruit_save_error.txt and the roll goes on.
    // 2026-11-30: the kill route saves too (Percy dead, the flintlock owned, the kill and corruption flags), so Continue
    // after the kill credits lands on the quay after Percy with the party and equipment intact.
    // PHASE P (2026-12-13): latch the calm before the slot is written. The ending scene sets percy_resolved a moment before the credits, and the
    // calm check only ran every 15 steps, so the save could be taken one tick before world_calm, all_encounters_killed or the Master Bolt latched.
    if (variable_global_exists("pp_ledger")) pp_calm_evaluate();
    // G7 2026-12-17: latch postcredits before the save below, so Continue after the credits
    // places the post credits NPCs and opens the Master Bolt mission at once.
    pp_postcredits_begin();
    var _spare_save = (string(_variant) == "spare" && variable_global_exists("pp_ledger") && pp_ledger_flag(global.pp_ledger, "percy_recruited"));
    var _kill_save = (string(_variant) == "kill" && variable_global_exists("pp_ledger") && (pp_ledger_flag(global.pp_ledger, "own_percys_flintlock") || pp_ledger_flag(global.pp_ledger, "percy_lost")));
    if (_spare_save || _kill_save) {
        try {
            var _wrote = pp_save_write(_kill_save ? "percy killed" : "percy recruited", true, true);
            show_debug_message("PP: " + (_kill_save ? "kill" : "recruit") + " save " + (_wrote ? "written" : "refused"));
        } catch (_err) {
            show_debug_message("PP: recruit save failed: " + string(_err.message));
            var _f = file_text_open_append(pp_save_area_path("pp_recruit_save_error.txt"));
            if (_f >= 0) {
                file_text_write_string(_f, string(_err.message) + " | " + string(_err.longMessage));
                file_text_writeln(_f);
                file_text_close(_f);
            }
        }
    }
    // pp_credits_start prints the D7 line "PP: credits start <variant>" itself, once.
    var _fn = asset_get_index("pp_credits_start");
    if (_fn >= 0 && script_exists(_fn)) {
        script_execute(_fn, string(_variant));
        return true;
    }
    show_debug_message("PP: credits start " + string(_variant) + " (script missing, back to the title)");
    pp_app_enter_room(PPMode.title, {}, rm_pp_title);
    return false;
}
