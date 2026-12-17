/// pp_audio: the cue bus the game asks for sounds by name.
/// A cue is a name, never a file. The bus knows which cues exist and which sound each one is; a cue whose
/// sound has not been delivered yet stays silent on purpose rather than making a noise out of nothing.
/// Two tables live behind this module and both are data:
///   effects, the short sounds, listed in game\datafiles\sfx\sfx.json by tools\sync_art.py with the data chunk
///     offset and byte length measured from the file, so no number in here is a guess;
///   music cues, keyed by the musician's own ids PP-01 to PP-16 in data\audio.json, each resolved to the OGG its
///     row's delivered_file names and to <asset>.ogg only when the row carries no delivered_file, so a landed take
///     plays with no code edit (spec 12, card G0-2; one resolver, card t_0c7a0a03).
///
/// Audio calls used here, and where each behaviour was checked. Every page named below was read on 2026-10-22 at
/// https://manual.gamemaker.io/monthly/en/GameMaker_Language/GML_Reference/Asset_Management/Audio/ :
///   audio_play_sound(index, priority, loop, gain) returns the instance id, and that id is what the gain, pause,
///     resume and stop calls below address (audio_play_sound.htm);
///   audio_sound_gain(index, volume, time) fades linearly over a time given in MILLISECONDS, and with an instance
///     id it affects only that instance; a time of 0 changes the gain instantly (audio_sound_gain.htm);
///   audio_pause_sound(index) and audio_resume_sound(index) resume "from its paused state", so the play position
///     survives a pause (audio_pause_sound.htm, audio_resume_sound.htm);
///   audio_stop_sound(index) also stops a paused sound (audio_stop_sound.htm);
///   audio_is_playing(index) asks whether an instance is playing, and its own note says it STILL RETURNS TRUE for a
///     sound that was paused, so it answers "is this instance alive", never "is this instance audible"
///     (audio_is_playing.htm);
///   audio_channel_num(num) is a configuration call that STOPS ALL PLAYING SOUNDS, so it is called exactly once,
///     before the first cue (audio_channel_num.htm);
///   audio_create_stream(file) streams an external OGG, and the page says the sound must be destroyed with
///     audio_destroy_stream or the game leaks and eventually crashes (audio_create_stream.htm);
///   audio_create_buffer_sound(buffer, format, rate, offset, length, channels) makes a sound from a fixed buffer, and
///     its own page defines the channel constants audio_mono and audio_stereo passed to it here
///     (Audio_Buffers/audio_create_buffer_sound.htm).
/// Focus is polled with window_has_focus(), which the manual documents as valid on Windows and which returns false
/// while the window has lost focus (Cameras_And_Display/The_Game_Window/window_has_focus.htm). Polling beats an
/// event number this project has never compiled and therefore cannot claim.
///
/// Priorities and budgets are spec 12: music 10 and boss music 12 so it cannot be culled for an ambience, effects 5,
/// UI blips 4, 10 channels in total.
///
/// Provenance: knowledge\PROVENANCE.md, entry "modules written from the specs alone" and the G0-2 entry written on
/// 2026-10-22, written from specs\12-audio.md, specs\05-dialogue.md (blip rule 3), specs\14-title-screen-drive.md and
/// the cue list in the musician's round 1 note (PP-01 to PP-16).

#macro PP_AUDIO_SFX_DIR "sfx/"
// The one folder music streams live in, and it is tools/sync_art.py's mirror_streams destination, not a
// second place: that mirror copies every .ogg under assets/audio/<folder>/ into game/datafiles/streams/
// under its own basename, so the name it writes is the name the bus asks for (card t_0c7a0a03). The
// title theme already read streams/ through pp_audio_theme_streams, which is why the title was the one
// piece of music that played while every cue row logged "has no OGG yet".
#macro PP_AUDIO_MUSIC_DIR "streams/"
#macro PP_AUDIO_FADE_STEPS 30
#macro PP_AUDIO_PRI_MUSIC 10
#macro PP_AUDIO_PRI_BOSS 12
#macro PP_AUDIO_PRI_SFX 5
#macro PP_AUDIO_PRI_UI 4
#macro PP_AUDIO_CHANNELS 10
#macro PP_AUDIO_GAIN_MUSIC 0.7
#macro PP_AUDIO_GAIN_SFX 0.9
#macro PP_AUDIO_GAIN_BLIP 0.5
// Card t_321826d8: the quay's hurricane is an ambience, not an effect, so it has its own level rather than
// reusing the effect level: 0.32 keeps the wind under the storm music (0.7) and under thunder, and the
// storm's own wind number scales it from there.
#macro PP_AUDIO_AMBIENCE_WIND "wind_quay"
#macro PP_AUDIO_GAIN_WIND 0.10
// The ramp the held hurricane is taken down over when the storm stops wanting it (card t_321826d8, the
// reviewer's no-click point). A noise loop at 0.32 cut with audio_stop_sound is a step from full to nothing
// on the one sound with no pitch to hide it, which is the cut spec 12 rule 5 forbids for the music.
#macro PP_AUDIO_WIND_RAMP_MS 180
// Card PP-CUTSCENE-REAL (t_83c3840b): a scene's own held bed, started and stopped by the `ambience` command.
// The wind above is the storm's bed and follows the storm's number; this one belongs to whoever asked for it and
// takes the level it is given, defaulting to the same 0.30 the park and the water are registered at. The ramp is
// a little longer than the wind's, because a bed that comes and goes with a scene is heard at its edges.
#macro PP_AUDIO_GAIN_AMBIENCE 0.30
#macro PP_AUDIO_AMBIENCE_RAMP_MS 240
#macro PP_AUDIO_STEP_MS 16.6667
#macro PP_AUDIO_SFX_SLOTS 8
// Card MUSIC-REAL: the status door's environment name, split like the quiet switch so the macro is not itself a use of the name.
#macro PP_AUDIO_LOG "PP_" + "AUDIO_LOG"

/// The music bus level (G1 2026-12-17): the music step from pp_app scales the level every music start,
/// repair and duck uses, so a settings press is heard on the cue already playing. Step 10 is the old level.
function pp_audio_music_gain() {
    return PP_AUDIO_GAIN_MUSIC * (pp_settings_music_value() / PP_VOLUME_MAX);
}

/// The sfx bus level, same rule: the sfx step scales effects, blips, wind and scene beds.
function pp_audio_sfx_gain() {
    return PP_AUDIO_GAIN_SFX * (pp_settings_sfx_value() / PP_VOLUME_MAX);
}

/// Put the current music and sfx steps on every instance already playing, at once (called by
/// pp_settings_apply). The master step is audio_master_gain's own work and is not repeated here. Before
/// the audio state exists (the boot settings load runs before global.pp) there is nothing to turn down.
/// The wind's level is recomputed from the storm number it follows, and a scene bed keeps its requested
/// level scaled by the sfx step; the title theme keeps its duck.
function pp_audio_apply_volumes() {
    if (!variable_global_exists("pp") || !is_struct(global.pp)) return false;
    if (!variable_struct_exists(global.pp, "audio") || !is_struct(global.pp.audio)) return false;
    var _a = global.pp.audio;
    var _music = pp_audio_music_gain();
    var _sfx = pp_audio_sfx_gain();
    if (_a.music_inst > -1) audio_sound_gain(_a.music_inst, _music, 0);
    if (variable_struct_exists(_a, "theme_inst") && _a.theme_inst > -1) {
        var _theme = _music;
        if (variable_struct_exists(_a, "duck_db")) _theme *= power(10, -_a.duck_db / 20);
        audio_sound_gain(_a.theme_inst, _theme, 0);
    }
    if (_a.wind_inst > -1 && _a.wind_stop_ms <= 0) {
        var _wind = pp_audio_wind_target();
        if (_wind > 0) {
            _a.wind_gain = PP_AUDIO_GAIN_WIND * (_wind / 100) * (pp_settings_sfx_value() / PP_VOLUME_MAX);
            audio_sound_gain(_a.wind_inst, _a.wind_gain, 0);
        }
    }
    if (_a.amb_inst > -1 && _a.amb_stop_ms <= 0) {
        audio_sound_gain(_a.amb_inst, _a.amb_gain * (pp_settings_sfx_value() / PP_VOLUME_MAX), 0);
    }
    for (var i = 0; i < array_length(_a.sfx_insts); i++) {
        if (_a.sfx_insts[i] > -1 && audio_is_playing(_a.sfx_insts[i])) audio_sound_gain(_a.sfx_insts[i], _sfx, 0);
    }
    show_debug_message("PP audio: volumes applied live, music step " + string(pp_settings_music_value())
        + ", sfx step " + string(pp_settings_sfx_value()));
    return true;
}

/// Names the game asks for that no table ships under that name, mapped to the shipped effect that stands in (card MUSIC-REAL,
/// Hermes card t_087d0a5b): the dodge arena's damage hit asked for "hit", which sfx.json never carried, so the player's own
/// damage was silent. The caller keeps its name; the bus answers with the shipped sound.
function pp_audio_cue_alias(_cue) {
    if (_cue == "hit") return "hit_light";
    return _cue;
}

/// The effect names the game asks for by name. Music is asked for by cue id through pp_audio_music instead.
function pp_audio_cues() {
    return [
        "title_theme", "car_engine_loop",
        "menu_move", "menu_select", "menu_cancel",
        "text_blip_a", "text_blip_b", "text_blip_c",
        "footstep", "door_hatch", "encounter_swoosh", "thunder_soft",
        "item_get", "heal", "hit_light", "hit_heavy", "miss", "crit", "level_up",
        "gun_shot", "crit_star",
        "knife_slash",
        "zap", "thunder_crack", "kirin_gather", "kirin_strike", "splash", "entropy", "rumble", "trident_thrust", "tidal_whoosh", "whirlpool_swirl", "finale_crash",
        "alarm", "wave_wash", "save_jingle", "game_over",
        // Card t_321826d8: the quay's hurricane. It is asked for by name, but it is held rather than fired:
        // pp_audio_wind_step starts it looping while the storm is up and follows the storm's own wind number.
        "wind_quay",
        // Card PP-CUTSCENE-REAL (t_83c3840b): the scene beds and the merge. park_ambient and water_quay are
        // held by the scene's `ambience` command; merge_swell is fired once by its `sfx` command.
        "park_ambient", "water_quay", "merge_swell"
    ];
}

/// The effects the build actually ships, read from the manifest the sync tool writes. The manifest is the only
/// source: a cue that is not in it is silent, which is the audio guard the card asks for.
function pp_audio_load_manifest() {
    var _manifest = pp_data_json(PP_AUDIO_SFX_DIR + "sfx.json");
    if (is_undefined(_manifest) || !is_struct(_manifest) || !variable_struct_exists(_manifest, "cues")) {
        show_debug_message("PP audio: no effect manifest at " + PP_AUDIO_SFX_DIR + "sfx.json, every effect stays silent");
        return undefined;
    }
    return pp_data_index(_manifest.cues);
}

/// The bus state. One struct holds the counters the log reads, the manifest, the loaded sounds, the current music
/// instance and its crossfade, and whether focus has paused everything.
/// audio_channel_num is called here and nowhere else, because the manual says it stops every playing sound.
function pp_audio_state() {
    if (!variable_struct_exists(global.pp, "audio") || !is_struct(global.pp.audio)) {
        global.pp.audio = {
            last_cue: "", asked: 0, played: 0, silent: 0,
            entries: pp_audio_load_manifest(),
            sounds: {},
            channels_set: false,
            registry: undefined,
            music_cue: "", music_inst: -1, music_stream: -1,
            fade_inst: -1, fade_stream: -1, fade_end_ms: 0,
            // Card t_321826d8: the quay's hurricane, one looping instance held for as long as the storm is up.
            // wind_stop_ms is the deadline of a stop ramp, or -1 when no ramp is running.
            wind_inst: -1, wind_gain: -1, wind_stop_ms: -1,
            // Card PP-CUTSCENE-REAL (t_83c3840b): the bed a scene asked for, held until the scene stops it.
            amb_cue: "", amb_inst: -1, amb_gain: -1, amb_stop_ms: -1,
            sfx_insts: [],
            focus_paused: false,
            music_started_ms: 0, heal_next_ms: 0, heals: 0,
            status_on: -1, status_next_ms: 0
        };
    }
    var _a = global.pp.audio;
    // A struct written by an older build of this module has no wind_stop_ms; it is introduced with the stop
    // ramp (card t_321826d8), so it is added here rather than assumed, the same way theme_inst is read.
    if (!variable_struct_exists(_a, "wind_stop_ms")) _a.wind_stop_ms = -1;
    // Card PP-CUTSCENE-REAL (t_83c3840b): same rule for the scene bed's four fields.
    if (!variable_struct_exists(_a, "amb_cue")) {
        _a.amb_cue = "";
        _a.amb_inst = -1;
        _a.amb_gain = -1;
        _a.amb_stop_ms = -1;
    }
    if (!_a.channels_set) {
        audio_channel_num(PP_AUDIO_CHANNELS);
        _a.channels_set = true;
    }
    return _a;
}

/// The cue names whose sound is in the build right now.
function pp_audio_available() {
    var _a = pp_audio_state();
    var _out = [];
    if (is_undefined(_a.entries)) return _out;
    var _names = variable_struct_get_names(_a.entries);
    var _i = 0;
    while (_i < array_length(_names)) {
        array_push(_out, _names[_i]);
        _i += 1;
    }
    return _out;
}

/// The music cue registry from data\audio.json, keyed by the musician's own ids (PP-01 to PP-16). Loaded once and
/// kept, because a cue id never changes while the game runs.
function pp_audio_registry() {
    var _a = pp_audio_state();
    if (!is_undefined(_a.registry)) return _a.registry;
    var _data = pp_data_json("audio.json");
    if (is_undefined(_data) || !is_struct(_data) || !variable_struct_exists(_data, "cues")
        || !is_array(_data.cues)) {
        show_debug_message("PP audio: data/audio.json has no cues table, every music cue stays silent");
        _a.registry = {};
        return _a.registry;
    }
    _a.registry = pp_data_index(_data.cues);
    return _a.registry;
}

/// One music cue, or undefined when the id is not registered. The checker refuses an unregistered id at build time,
/// so an undefined here means the data file and the module disagree at runtime.
function pp_audio_cue(_id) {
    var _reg = pp_audio_registry();
    if (!is_struct(_reg) || !variable_struct_exists(_reg, _id)) return undefined;
    return _reg[$ _id];
}

/// The file name a cue row resolves to, no folder. The ledger's own delivered_file wins, because that is the
/// take the cue owner signed off (PP-17 names pp_boarding_v2_humanized.ogg, not the v1 render its asset name
/// points at); the asset name stands only when the row carries no delivered_file, which is every row written
/// before a render existed. Only the last path segment is used, because the mirror flattens every render into
/// PP_AUDIO_MUSIC_DIR by basename: a folder in the ledger says where the musician kept the take, never where the
/// build puts it. string_split, string_replace_all and chr are all already used in this project (chr in pp_input and
/// pp_map_tile, string_split in pp_app and pp_battle_director); string_last_pos is not, so the rule does not depend on
/// a function this tree has never compiled, and the separator is written chr(92) rather than a quoted backslash so
/// the line carries no escape sequence at all.
function pp_audio_music_file_name(_entry) {
    var _declared = "";
    if (variable_struct_exists(_entry, "delivered_file") && is_string(_entry.delivered_file)) {
        _declared = _entry.delivered_file;
    }
    if (_declared != "") {
        var _parts = string_split(string_replace_all(_declared, chr(92), "/"), "/");
        _declared = _parts[array_length(_parts) - 1];
    }
    if (_declared != "") return _declared;
    return string(_entry.asset) + ".ogg";
}

/// Where a cue's OGG may sit, tried in order: the ledger's file first, then the asset name, each in the folder a
/// shipped Included File looks like and then the same file inside game\datafiles on a machine that has not built
/// yet. The asset name is the fallback a row needs no field for: a ledger naming a take the mirror never saw still
/// opens the render its asset name points at rather than going silent. The asset candidate is only added when it
/// is a different name, so a row whose ledger already says <asset>.ogg is asked for once, not twice.
function pp_audio_music_paths(_entry) {
    var _names = [pp_audio_music_file_name(_entry)];
    var _asset_name = string(_entry.asset) + ".ogg";
    if (_asset_name != _names[0]) array_push(_names, _asset_name);
    var _paths = [];
    for (var n = 0; n < array_length(_names); n += 1) {
        array_push(_paths, working_directory + PP_AUDIO_MUSIC_DIR + _names[n]);
        array_push(_paths, working_directory + "datafiles/" + PP_AUDIO_MUSIC_DIR + _names[n]);
    }
    return _paths;
}

/// Finish a fade that is still running, so a second cue or a stop inside the 500 ms window cannot overwrite the fade
/// slot and orphan the instance and the stream it holds. audio_create_stream.htm warns that a stream which is never
/// destroyed leaks and eventually crashes the game, so this is a stop and a destroy, not a variable reset.
function pp_audio_fade_flush(_a) {
    if (_a.fade_inst <= -1) return;
    audio_stop_sound(_a.fade_inst);
    if (_a.fade_stream > -1) audio_destroy_stream(_a.fade_stream);
    _a.fade_inst = -1;
    _a.fade_stream = -1;
}

/// Hand an instance and the stream behind it to the fade slot: faded to 0 here, then stopped and destroyed by
/// pp_audio_step once the fade's time is up. A fade already pending is finished first, so only one is ever live.
function pp_audio_fade_handoff(_a, _inst, _stream, _fade_ms) {
    if (_inst <= -1) return;
    pp_audio_fade_flush(_a);
    audio_sound_gain(_inst, 0, _fade_ms);
    _a.fade_inst = _inst;
    _a.fade_stream = _stream;
    _a.fade_end_ms = current_time + _fade_ms;
}

/// The title theme is music too. Before a cue starts, the theme is handed to the fade slot, so the two never play over
/// each other and the theme's stream is destroyed by the step that finishes the fade. theme_inst is then cleared, so
/// the focus poll and the duck cannot address a sound that is already on its way out.
function pp_audio_theme_release(_a, _fade_ms) {
    if (!variable_struct_exists(_a, "theme_inst") || _a.theme_inst <= -1) return false;
    var _stream = -1;
    if (variable_struct_exists(_a, "theme_stream")) _stream = _a.theme_stream;
    pp_audio_fade_handoff(_a, _a.theme_inst, _stream, _fade_ms);
    _a.theme_inst = -1;
    _a.theme_stream = -1;
    show_debug_message("PP audio: title_theme handed to the fade, the cue takes the one music source");
    return true;
}

/// The path a cue's OGG is found at right now, or an empty string when the take is not in the build. It is the same
/// candidate list pp_audio_music opens from, so "is it there" and "play it" cannot disagree.
function pp_audio_cue_file(_entry) {
    var _paths = pp_audio_music_paths(_entry);
    for (var p = 0; p < array_length(_paths); p++) {
        if (file_exists(_paths[p])) return _paths[p];
    }
    return "";
}

/// The cue that actually plays when `_cue` is asked for: the cue itself when its OGG is in the build, otherwise the first
/// cue down its `fallback` chain (data\audio.json) whose OGG is. That is what makes a pending cue (PP-07 to PP-16) a
/// landed cue's music instead of a silent room. A chain that never reaches a file, or names a row that is not there,
/// answers the asked cue, so the old "has no OGG yet" path still tells the log what is missing.
function pp_audio_cue_resolve(_cue) {
    var _id = _cue;
    for (var hop = 0; hop < 8; hop += 1) {
        var _entry = pp_audio_cue(_id);
        if (is_undefined(_entry)) return _cue;
        if (pp_audio_cue_file(_entry) != "") return _id;
        if (!variable_struct_exists(_entry, "fallback") || !is_string(_entry.fallback) || _entry.fallback == "") return _cue;
        _id = _entry.fallback;
    }
    return _cue;
}

/// Start one music cue, crossfading from whatever is playing. One music source at a time, the title theme
/// included: a live theme is handed to the same fade first. The outgoing instance fades to 0 over the fade and
/// is stopped by pp_audio_step when the fade time is up, and the incoming one rises from 0 to the music level
/// over the same time. Two tracks overlap only for those steps (spec 12 rule 4).
/// Returns true when a stream started, false when the cue is registered but its OGG has not arrived.
function pp_audio_music(_cue, _fade_steps) {
    if (!is_struct(global.pp)) return false;
    var _a = pp_audio_state();
    var _entry = pp_audio_cue(_cue);
    if (is_undefined(_entry)) {
        show_debug_message("PP audio: unknown music cue " + string(_cue) + ", nothing played");
        return false;
    }
    // A cue whose OGG has not arrived plays the landed cue its row names as `fallback` (card MUSIC-EVERYWHERE), so the
    // cue that is kept, compared and logged from here on is the one that resolved. A room that asks for PP-07 and a room
    // that asks for PP-05 therefore share one stream, and the second ask does not restart it.
    var _asked = _cue;
    _cue = pp_audio_cue_resolve(_cue);
    if (_cue != _asked) {
        _entry = pp_audio_cue(_cue);
        show_debug_message("PP audio: music cue " + string(_asked) + " has no OGG yet, falling back to " + string(_cue));
    }
    // Asking for the track that is already playing must not restart it, or a room trigger on every step would stutter.
    if (_a.music_cue == _cue && _a.music_inst > -1) return true;

    if (_fade_steps < 1) _fade_steps = PP_AUDIO_FADE_STEPS;
    var _fade_ms = _fade_steps * PP_AUDIO_STEP_MS;
    var _file = "";
    var _name = pp_audio_music_file_name(_entry);
    var _paths = pp_audio_music_paths(_entry);
    for (var p = 0; p < array_length(_paths); p++) {
        if (file_exists(_paths[p])) { _file = _paths[p]; break; }
    }
    if (_file == "") {
        _a.silent += 1;
        _a.music_cue = _cue;
        if (_a.music_inst > -1) pp_audio_music_stop();
        show_debug_message("PP audio: music cue " + string(_cue) + " has no OGG yet, expected "
            + PP_AUDIO_MUSIC_DIR + _name + ", placeholder " + string(_entry.placeholder));
        // The sounds table stays as the stand-in behind the cue: if this cue names one, it is asked for here.
        if (variable_struct_exists(_entry, "placeholder_sound") && is_string(_entry.placeholder_sound)
            && _entry.placeholder_sound != "") {
            pp_audio_play(_entry.placeholder_sound);
        }
        return false;
    }

    pp_audio_theme_release(_a, _fade_ms);
    var _priority = PP_AUDIO_PRI_MUSIC;
    if (variable_struct_exists(_entry, "boss") && _entry.boss) _priority = PP_AUDIO_PRI_BOSS;
    var _loop = true;
    if (variable_struct_exists(_entry, "loop")) _loop = _entry.loop;

    var _stream = audio_create_stream(_file);
    if (_stream < 0) {
        _a.silent += 1;
        show_debug_message("PP audio: music cue " + string(_cue) + " silent, audio_create_stream failed on " + _file);
        return false;
    }
    // Card MUSIC-REAL (2026-11-02): the cue starts AT the music level and only the outgoing track is faded. It used to start at
    // gain 0 and rely on audio_sound_gain(_inst, level, fade) to ramp up, which is the one thing the audible title theme never
    // did (it starts at its level), and the one thing every proof run skipped because every proof ran muted. A ramp that does
    // not land leaves a cue "playing" in the log and silent in the room, so nothing here depends on one landing.
    var _inst = audio_play_sound(_stream, _priority, _loop, pp_audio_music_gain());
    if (_inst > -1 && _a.focus_paused) audio_pause_sound(_inst); // started while unfocused: it waits for focus
    if (_inst < 0) {
        _a.silent += 1;
        audio_destroy_stream(_stream);
        show_debug_message("PP audio: music cue " + string(_cue) + " silent, no audio channel for it");
        return false;
    }

    if (_a.music_inst > -1) pp_audio_fade_handoff(_a, _a.music_inst, _a.music_stream, _fade_ms);
    _a.music_inst = _inst;
    _a.music_stream = _stream;
    _a.music_cue = _cue;
    _a.music_started_ms = current_time;
    _a.fade_end_ms = current_time + _fade_ms;
    _a.played += 1;
    show_debug_message("PP audio: music cue " + string(_cue) + " streaming " + _file + ", instance " + string(_inst)
        + ", priority " + string(_priority) + ", fade " + string(_fade_steps) + " steps");
    return true;
}

/// Stop the music over the full fade, never with a cut (spec 12 rule 5). The instance is handed to the fade slot so
/// pp_audio_step stops and destroys it once the fade has run its time.
function pp_audio_music_stop() {
    if (!is_struct(global.pp)) return false;
    var _a = pp_audio_state();
    _a.music_cue = "";
    var _fade_ms = PP_AUDIO_FADE_STEPS * PP_AUDIO_STEP_MS;
    // The theme is music too, so a stop silences it with the same fade instead of leaving it playing.
    var _stopped_theme = pp_audio_theme_release(_a, _fade_ms);
    if (_a.music_inst <= -1) {
        if (_stopped_theme) show_debug_message("PP audio: title_theme stopping over "
            + string(PP_AUDIO_FADE_STEPS) + " steps");
        return _stopped_theme;
    }
    pp_audio_fade_handoff(_a, _a.music_inst, _a.music_stream, _fade_ms);
    _a.music_inst = -1;
    _a.music_stream = -1;
    show_debug_message("PP audio: music stopping over " + string(PP_AUDIO_FADE_STEPS) + " steps");
    return true;
}

/// One effect. kind is "sfx" (priority 5) or "ui" (priority 4), per spec 12 rule 2. When the channel limit is
/// reached the engine stops a sound of LOWER priority to free a channel: that is what audio_channel_num.htm says,
/// and the page never mentions age, so spec rule 9's "replaces the oldest of that kind" is not an engine
/// guarantee. Rule 9 is recorded as unproven in knowledge\PROVENANCE.md, and the channel budget plus the
/// priorities are what make the newest hit survive in practice. Returns the instance, or -1 when the sound is
/// missing.
function pp_audio_sfx(_kind, _id) {
    if (!is_struct(global.pp)) return -1;
    var _a = pp_audio_state();
    var _priority = PP_AUDIO_PRI_SFX;
    if (string_lower(string(_kind)) == "ui") _priority = PP_AUDIO_PRI_UI;
    if (is_undefined(_a.entries) || !variable_struct_exists(_a.entries, _id)) {
        _a.silent += 1;
        _a.asked += 1;
        show_debug_message("PP audio: sfx " + string(_id) + " silent, not in " + PP_AUDIO_SFX_DIR + "sfx.json");
        return -1;
    }
    var _sound = pp_audio_sound(_a, _id, _a.entries[$ _id]);
    if (_sound < 0) {
        _a.silent += 1;
        _a.asked += 1;
        return -1;
    }
    if (_a.focus_paused) return -1; // nothing new starts while the window is unfocused
    var _inst = audio_play_sound(_sound, _priority, false, pp_audio_sfx_gain());
    _a.asked += 1;
    _a.played += 1;
    _a.last_cue = _id;
    array_push(_a.sfx_insts, _inst);
    // The instance list is the pause rule's working set, so it is capped; a long scene cannot grow it without bound.
    while (array_length(_a.sfx_insts) > PP_AUDIO_SFX_SLOTS) array_delete(_a.sfx_insts, 0, 1);
    // Card SFX-WIRE: this path is the text blip and the scene's own effects, so it writes the same one line per play
    // that pp_audio_play writes. Without it a blip could be asked for and heard with nothing in the log to prove it,
    // which is exactly what the cue check reads.
    show_debug_message("PP audio: " + string(_id) + " played, instance " + string(_inst));
    return _inst;
}

/// A text blip at half the effect level (spec 12 rule 6), pitched by speaker through the rule 3 table (spec 05).
/// pitch_role is a speaker name, or a blip letter already; an unknown name gets the narrator pitch rather than silence.
function pp_audio_blip(_pitch_role) {
    var _cue = pp_audio_blip_cue(_pitch_role);
    var _inst = pp_audio_sfx("ui", _cue);
    // The gain is set on the instance immediately in the same step it was played, so nothing at full level is heard
    // before the drop (audio_sound_gain.htm: a time of 0 changes the gain instantly).
    if (_inst > -1) audio_sound_gain(_inst, pp_audio_sfx_gain() * PP_AUDIO_GAIN_BLIP, 0);
    return _inst;
}

/// Focus rule (spec 12 rule 8). Losing focus pauses the music and stops the effects; regaining it resumes the music
/// where it stopped, because audio_resume_sound continues from the paused position rather than restarting. The
/// title theme is music too, so both instance slots are paused and resumed, not only the cue slot.
function pp_audio_focus(_paused) {
    if (!is_struct(global.pp)) return false;
    var _a = pp_audio_state();
    var _now = (_paused == true);
    if (_now == _a.focus_paused) return false;
    _a.focus_paused = _now;
    if (_now) {
        if (_a.music_inst > -1) audio_pause_sound(_a.music_inst);
        if (variable_struct_exists(_a, "theme_inst") && _a.theme_inst > -1) audio_pause_sound(_a.theme_inst);
        // The quay's wind is a held loop, so it is paused with the music and resumed where it stopped.
        if (_a.wind_inst > -1) audio_pause_sound(_a.wind_inst);
        for (var i = 0; i < array_length(_a.sfx_insts); i++) {
            if (audio_is_playing(_a.sfx_insts[i])) audio_stop_sound(_a.sfx_insts[i]);
        }
        _a.sfx_insts = [];
        // Everything else (ambience loops, a fade's outgoing music, any custom path): the engine pauses it all.
        audio_pause_all();
        show_debug_message("PP audio: focus lost, music paused (cue and theme) and every effect stopped");
        return true;
    }
    audio_resume_all();
    if (_a.music_inst > -1) audio_resume_sound(_a.music_inst);
    if (variable_struct_exists(_a, "theme_inst") && _a.theme_inst > -1) audio_resume_sound(_a.theme_inst);
    if (_a.wind_inst > -1) audio_resume_sound(_a.wind_inst);
    show_debug_message("PP audio: focus back, music resumed where it stopped");
    return true;
}

/// One step of the bus, called from obj_pp_game. It polls the window for the focus rule and finishes a crossfade
/// whose time has run out: the outgoing instance is already at 0 by then, so stopping it cannot click.
function pp_audio_step() {
    if (!is_struct(global.pp)) return;
    var _a = pp_audio_state();
    pp_audio_focus(!window_has_focus());

    if (_a.fade_inst > -1 && current_time >= _a.fade_end_ms) pp_audio_fade_flush(_a);
    pp_audio_wind_step(_a);
    pp_audio_ambience_step(_a);
    pp_audio_music_heal(_a);
    pp_audio_status_step(_a);
}

/// The walk's step events, drained once per step (card t_bba01b96). The walk state publishes one event per step
/// boundary on the world's own queue and starts no sound itself; this is the only reader, so a footstep goes through
/// the bus's cue table, its gain and its slot budget like every other effect instead of being played from inside the
/// walker. It is called from obj_pp_game's Step AFTER the mode machine, because pp_audio_step runs before pp_app_step
/// and a drain there would spend a frame on every step.
///
/// The queue is emptied whatever the events say, so a kind this bus does not know costs nothing and cannot pile up.
/// The count it returns is the number of cues it started, which is the number a cadence measurement reads.
function pp_audio_walk_events(_world) {
    if (!is_struct(_world)) return 0;
    if (!variable_struct_exists(_world, "walk_events")) return 0;
    var _events = _world.walk_events;
    if (!is_array(_events)) {
        _world.walk_events = [];
        return 0;
    }
    var _played = 0;
    var _i = 0;
    while (_i < array_length(_events)) {
        var _e = _events[_i];
        if (is_struct(_e) && variable_struct_exists(_e, "kind")) {
            if (_e.kind == "footstep") {
                pp_audio_play("footstep");
                _played += 1;
            }
        }
        _i += 1;
    }
    _world.walk_events = [];
    return _played;
}

/// Card t_321826d8: how loud the hurricane wants to be this step, 0 to 100. The storm module owns both halves
/// of that number (pp_storm_active says the player is on the Town Quay, pp_storm_wind is the wind the Morgan
/// fight leaves behind: 100 before the talk, falling with the mercy, 0 once the gate is open), so the audio bus
/// asks it instead of keeping a second copy that could drift. Anything but the quay, or no world at all, is 0.
function pp_audio_wind_target() {
    if (!is_struct(global.pp) || !variable_struct_exists(global.pp, "world")) return 0;
    var _world = global.pp.world;
    if (!is_struct(_world)) return 0;
    if (!pp_storm_active(_world)) return 0;
    return clamp(pp_storm_wind(), 0, 100);
}

/// Take the wind down to nothing over PP_AUDIO_WIND_RAMP_MS and say so once. The instance is NOT stopped here:
/// the gain starts its ramp and pp_audio_wind_finish stops the instance at 0 when the ramp's time is up, which
/// is the same shape pp_audio_fade_handoff uses for music and the reason a noise loop at 0.32 cannot click.
/// A second call inside the ramp does nothing, so a storm that stays at 0 does not restart the ramp each step.
function pp_audio_wind_stop(_a, _why) {
    if (_a.wind_inst <= -1) return false;
    if (_a.wind_stop_ms > 0) return false;
    audio_sound_gain(_a.wind_inst, 0, PP_AUDIO_WIND_RAMP_MS);
    _a.wind_gain = 0;
    _a.wind_stop_ms = current_time + PP_AUDIO_WIND_RAMP_MS;
    show_debug_message("PP audio: wind_quay loop ramping out over " + string(PP_AUDIO_WIND_RAMP_MS)
        + " ms (" + _why + ")");
    return true;
}

/// Stop the held wind now that its ramp has reached 0, and clear it so a stopped instance is never addressed.
function pp_audio_wind_finish(_a) {
    _a.wind_stop_ms = -1;
    if (_a.wind_inst <= -1) return false;
    audio_stop_sound(_a.wind_inst);
    _a.wind_inst = -1;
    _a.wind_gain = -1;
    show_debug_message("PP audio: wind_quay loop stopped (the ramp reached 0)");
    return true;
}

/// Card PP-CUTSCENE-REAL (t_83c3840b): hold one bed for a scene. `ambience` is the scene command's only door to
/// audio, and this is its only start. A bed is a looping instance at a level, held until the scene stops it, with
/// the same one line on start and on stop the wind writes, so a headless run's log proves the park and the water
/// were heard rather than only that the scene asked. Asking for the bed that is already held does nothing, so a
/// scene that sets ambience twice does not restart it, and a bed whose file is not in sfx.json is silent with a
/// line, not a hang: a missing loop may never stop a scene.
function pp_audio_ambience(_cue, _gain) {
    var _a = pp_audio_state();
    var _raw = string(_cue);
    if (_raw == "") return false;
    // The same alias table pp_audio_play uses, so a bed named by an older name still finds its file.
    var _want = pp_audio_cue_alias(_raw);
    if (!array_contains(pp_audio_cues(), _want)) {
        show_debug_message("PP audio: ambience " + _raw + " is not a cue this build knows, ignored");
        return false;
    }
    if (_a.amb_cue == _want && _a.amb_inst > -1 && _a.amb_stop_ms <= 0) return true;
    // A different bed, or one whose stop ramp has started: the old instance is ramped out first and the new one
    // starts on top of that ramp, which is a crossfade rather than a cut.
    if (_a.amb_inst > -1) pp_audio_ambience_stop();
    if (is_undefined(_a.entries) || !variable_struct_exists(_a.entries, _want)) {
        show_debug_message("PP audio: ambience " + _want + " silent, not in " + PP_AUDIO_SFX_DIR + "sfx.json");
        return false;
    }
    var _sound = pp_audio_sound(_a, _want, _a.entries[$ _want]);
    if (_sound < 0) return false;
    var _level = PP_AUDIO_GAIN_AMBIENCE;
    if (!is_undefined(_gain)) _level = clamp(_gain, 0, 1);
    // Loop ON, the same way the wind is held: the OGG carries its own loop points (spec 12 rule 3), so the bed
    // repeats on its own seam instead of restarting on a click.
    var _inst = audio_play_sound(_sound, PP_AUDIO_PRI_SFX, true, _level * (pp_settings_sfx_value() / PP_VOLUME_MAX));
    if (_inst > -1 && _a.focus_paused) audio_pause_sound(_inst);
    if (_inst < 0) {
        show_debug_message("PP audio: ambience " + _want + " silent, no audio channel for it");
        return false;
    }
    _a.amb_cue = _want;
    _a.amb_inst = _inst;
    _a.amb_gain = _level;
    _a.amb_stop_ms = -1;
    _a.played += 1;
    show_debug_message("PP audio: ambience " + _want + " loop started, instance " + string(_inst)
        + ", gain " + string(_level));
    return true;
}

/// Ramp the held bed to nothing over PP_AUDIO_AMBIENCE_RAMP_MS and say so once; pp_audio_ambience_step stops the
/// instance when the ramp's time is up. The cue is kept until then, so a scene that asks for it again inside the
/// ramp cancels the stop instead of starting a second instance. A second call does nothing.
function pp_audio_ambience_stop() {
    var _a = pp_audio_state();
    if (_a.amb_inst <= -1) return false;
    if (_a.amb_stop_ms > 0) return false;
    audio_sound_gain(_a.amb_inst, 0, PP_AUDIO_AMBIENCE_RAMP_MS);
    _a.amb_gain = 0;
    _a.amb_stop_ms = current_time + PP_AUDIO_AMBIENCE_RAMP_MS;
    show_debug_message("PP audio: ambience " + _a.amb_cue + " ramping out over "
        + string(PP_AUDIO_AMBIENCE_RAMP_MS) + " ms");
    return true;
}

/// Stop the held bed now that its ramp has reached 0, and clear it so a stopped instance is never addressed.
function pp_audio_ambience_finish(_a) {
    _a.amb_stop_ms = -1;
    var _cue = _a.amb_cue;
    _a.amb_cue = "";
    if (_a.amb_inst <= -1) return false;
    audio_stop_sound(_a.amb_inst);
    _a.amb_inst = -1;
    _a.amb_gain = -1;
    show_debug_message("PP audio: ambience " + _cue + " loop stopped (the ramp reached 0)");
    return true;
}

/// The scene bed, one step at a time: the ramp's deadline, and nothing else. While the window is away the focus
/// rule owns every instance, so this does not touch the bed there.
function pp_audio_ambience_step(_a) {
    if (_a.amb_inst <= -1) return false;
    if (_a.amb_stop_ms > 0 && current_time >= _a.amb_stop_ms) return pp_audio_ambience_finish(_a);
    return false;
}

/// The wind bed, one step at a time. A looping instance is started when the quay's storm wants wind and ramped
/// out when it does not, and its gain follows pp_storm_wind, so the weather the player hears is the same number
/// the WIND meter draws (pp_storm_hud_draw) and the same one the Morgan talk pulls down. A focus pause is not the
/// same as leaving the room: the instance is paused there and resumed, so the storm does not restart.
/// One line is written on start, on the stop ramp, on the stop and whenever the gain changes by a tenth, so a
/// headless run's log proves the wind played rather than only that the room has a storm in it.
function pp_audio_wind_step(_a) {
    // While the window is away the focus rule owns the instance: it is paused there and resumed, never stopped,
    // so coming back to the game does not restart the storm from its first gust.
    if (_a.focus_paused) return false;
    // A stop ramp whose time has run out is finished first: its gain is already 0, so the stop cannot click.
    if (_a.wind_stop_ms > 0 && current_time >= _a.wind_stop_ms) {
        pp_audio_wind_finish(_a);
        return false;
    }
    var _wind = pp_audio_wind_target();
    if (_wind <= 0) {
        pp_audio_wind_stop(_a, "no storm wind here");
        return false;
    }
    var _gain = PP_AUDIO_GAIN_WIND * (_wind / 100) * (pp_settings_sfx_value() / PP_VOLUME_MAX);
    if (_a.wind_inst <= -1) {
        if (is_undefined(_a.entries) || !variable_struct_exists(_a.entries, PP_AUDIO_AMBIENCE_WIND)) {
            show_debug_message("PP audio: wind_quay silent, not in " + PP_AUDIO_SFX_DIR + "sfx.json");
            return false;
        }
        var _sound = pp_audio_sound(_a, PP_AUDIO_AMBIENCE_WIND, _a.entries[$ PP_AUDIO_AMBIENCE_WIND]);
        if (_sound < 0) return false;
        // Loop ON: this is the one effect the game holds, and its OGG carries its own LOOPSTART and LOOPLENGTH
        // (spec 12 rule 3), so the file repeats itself without a seam rather than restarting on a click.
        var _inst = audio_play_sound(_sound, PP_AUDIO_PRI_SFX, true, _gain);
        if (_inst < 0) {
            show_debug_message("PP audio: wind_quay silent, no audio channel for it");
            return false;
        }
        _a.wind_inst = _inst;
        _a.wind_gain = _gain;
        _a.played += 1;
        show_debug_message("PP audio: wind_quay loop started, instance " + string(_inst) + ", storm wind "
            + string(_wind) + ", gain " + string(_gain));
        return true;
    }
    // The storm wants wind again inside a stop ramp: cancel the deadline and ramp the instance that is still
    // held back up, rather than letting a later step stop a sound the storm has asked for again.
    if (_a.wind_stop_ms > 0) {
        _a.wind_stop_ms = -1;
        audio_sound_gain(_a.wind_inst, _gain, PP_AUDIO_WIND_RAMP_MS);
        _a.wind_gain = _gain;
        show_debug_message("PP audio: wind_quay back up to gain " + string(_gain)
            + " at storm wind " + string(_wind));
        return true;
    }
    // Ten steps of gain are enough: a ramp on every step would be a fade over the storm's whole life.
    if (abs(_gain - _a.wind_gain) >= 0.03) {
        audio_sound_gain(_a.wind_inst, _gain, 0);
        _a.wind_gain = _gain;
        show_debug_message("PP audio: wind_quay gain " + string(_gain) + " at storm wind " + string(_wind));
    }
    return true;
}

/// Card MUSIC-REAL: a live music instance that sits near silence, with the window focused and no pause asked for, is put
/// back at the music level at once and the repair is logged. The bus starts every cue at that level now, so this only fires
/// when the engine moved the gain somewhere it was never told to; it exists so the room cannot go quiet while the log says
/// "playing". Checked at most four times a second, and not while a focus pause holds the instance.
function pp_audio_music_heal(_a) {
    if (_a.music_inst <= -1 || _a.focus_paused) return false;
    if (current_time < _a.heal_next_ms) return false;
    _a.heal_next_ms = current_time + 250;
    if (current_time - _a.music_started_ms < 100) return false;
    if (!audio_is_playing(_a.music_inst)) return false;
    if (audio_sound_get_gain(_a.music_inst) >= pp_audio_music_gain() * 0.5) return false;
    audio_sound_gain(_a.music_inst, pp_audio_music_gain(), 0);
    _a.heals += 1;
    show_debug_message("PP audio: music " + string(_a.music_cue) + " gain repaired to " + string(PP_AUDIO_GAIN_MUSIC)
        + " (it had drifted below half)");
    return true;
}

/// Card MUSIC-REAL debug door, unset in every real launch: with PP_AUDIO_LOG set to any text, one line a second says what the
/// player would hear (the mode, the room, the cue, its instance, whether the engine reports it playing, its gain, the master
/// gain and whether it is paused), so a log proves the ear's side and not only that a cue was asked for. The variable is read
/// once; an unset run costs one environment read and nothing per frame.
function pp_audio_status_step(_a) {
    if (_a.status_on < 0) _a.status_on = (environment_get_variable(PP_AUDIO_LOG) != "") ? 1 : 0;
    if (_a.status_on != 1 || current_time < _a.status_next_ms) return false;
    _a.status_next_ms = current_time + 1000;
    var _inst = _a.music_inst;
    var _cue = string(_a.music_cue);
    if (_inst <= -1 && variable_struct_exists(_a, "theme_inst") && _a.theme_inst > -1) {
        _inst = _a.theme_inst;
        _cue = "title_theme";
    }
    if (_cue == "") _cue = "none";
    var _playing = (_inst > -1 && audio_is_playing(_inst)) ? "1" : "0";
    var _paused = (_inst > -1 && audio_is_paused(_inst)) ? "1" : (_a.focus_paused ? "1" : "0");
    var _gain = (_inst > -1) ? string(audio_sound_get_gain(_inst)) : "none";
    var _mode = "none";
    var _room = room_get_name(room);
    if (is_struct(global.pp) && is_struct(global.pp.app)) {
        switch (global.pp.app.mode) {
            case PPMode.boot: _mode = "boot"; break;
            case PPMode.title: _mode = "title"; break;
            case PPMode.overworld: _mode = "overworld"; break;
            case PPMode.cutscene: _mode = "cutscene"; break;
            case PPMode.battle: _mode = "battle"; break;
            case PPMode.menu: _mode = "menu"; break;
            case PPMode.talk_persona: _mode = "talk_persona"; break;
            default: _mode = string(global.pp.app.mode); break;
        }
        if ((global.pp.app.mode == PPMode.overworld || global.pp.app.mode == PPMode.battle)
            && variable_struct_exists(global.pp, "world") && is_struct(global.pp.world)
            && is_struct(global.pp.world.map) && variable_struct_exists(global.pp.world.map, "id")) {
            _room = string(global.pp.world.map.id);
        }
    }
    show_debug_message("PP audio status: mode=" + _mode + " room=" + _room + " cue=" + _cue + " instance=" + string(_inst)
        + " playing=" + _playing + " gain=" + _gain + " master=" + string(audio_get_master_gain(0)) + " paused=" + _paused);
    return true;
}

/// The fight cue a fight falls back to when its encounter row names none: PP-04, the navy sailors take the ear gate scored.
#macro PP_AUDIO_FIGHT_CUE "PP-04"

#macro PP_AUDIO_STORM_ROOM_CUE "PP-03"
#macro PP_AUDIO_CALM_QUAY_CUE "PP-18"

/// Room music (card MUSIC-EVERYWHERE, spec 12 acceptance 1). Every map names its cue in its own `music` field and
/// pp_map_load copies it onto the map; this is the one door that turns that field into sound. It is called by every path
/// that makes a room the active one: a new overworld (first entry, a warp, a load from a save), a door
/// (pp_overworld_change_map), a scene that places the walker on another map, and the way back from a fight. The same
/// cue in the next room is a no-op inside pp_audio_music, so walking between two PP-03 rooms never restarts the stream.
/// A room with no cue leaves the music in hand playing. One line per entry names the room, the cue it asked for and the
/// cue that is playing, so a headless run can be read back room by room.
function pp_audio_room(_map) {
    if (!is_struct(global.pp) || !is_struct(_map)) return false;
    var _id = "";
    if (variable_struct_exists(_map, "id")) _id = string(_map.id);
    var _cue = "";
    if (variable_struct_exists(_map, "music") && is_string(_map.music)) _cue = _map.music;
    // TIERS 2026-12-13: once every monster is gone the Town Quay plays PP-18, Harbor, Calm (the finished harbor theme the
    // storm theme replaced on 2026-11-03), and the storm's wind and thunder are off (pp_storm_active).
    if (_cue == PP_AUDIO_STORM_ROOM_CUE && pp_world_calm()) _cue = PP_AUDIO_CALM_QUAY_CUE;
    if (_cue == "") {
        show_debug_message("PP audio: room " + _id + " names no music cue, the music in hand keeps playing");
        return false;
    }
    var _a = pp_audio_state();
    var _played = _a.played;
    var _ok = pp_audio_music(_cue, PP_AUDIO_FADE_STEPS);
    var _note = (_a.played > _played) ? "started" : "kept";
    show_debug_message("PP audio: room " + _id + " asked " + _cue + ", playing " + pp_audio_music_cue() + " (" + _note
        + "), stream " + (_ok ? "yes" : "no"));
    return _ok;
}

/// Fight music (card MUSIC-EVERYWHERE, spec 12 rule 7). The encounter row names its cue in `music` (data\encounters\all.json:
/// PP-04 for the deck fights, PP-06 for Percy, whose row is the boss priority). A row without one, or no row at all, plays
/// PP_AUDIO_FIGHT_CUE, so no fight is silent. Called when the battle mode opens. The way back is pp_audio_room: the
/// overworld asks for its room cue again when the fight hands control back.
function pp_audio_battle(_enc) {
    if (!is_struct(global.pp)) return false;
    var _id = "";
    var _cue = PP_AUDIO_FIGHT_CUE;
    if (is_struct(_enc)) {
        if (variable_struct_exists(_enc, "id")) _id = string(_enc.id);
        if (variable_struct_exists(_enc, "music") && is_string(_enc.music) && _enc.music != "") _cue = _enc.music;
    }
    var _a = pp_audio_state();
    var _played = _a.played;
    var _ok = pp_audio_music(_cue, PP_AUDIO_FADE_STEPS);
    var _note = (_a.played > _played) ? "started" : "kept";
    show_debug_message("PP audio: fight " + _id + " asked " + _cue + ", playing " + pp_audio_music_cue() + " (" + _note
        + "), stream " + (_ok ? "yes" : "no"));
    return _ok;
}

/// The music cue playing now, or an empty string. The log and the tests read this instead of the instance id.
function pp_audio_music_cue() {
    if (!is_struct(global.pp) || !is_struct(global.pp.audio)) return "";
    return global.pp.audio.music_cue;
}

/// The theme streams to try, best first. v3_126 is the 2026-10-21 waltz at 126 bpm, the tempo the title's own
/// animation is timed to (card TEMPO-1); v3 is the same piece at its first tempo, and v2 and v1 stay as fallbacks
/// so a build that predates a render still has music.
function pp_audio_theme_streams() {
    return ["streams/title_theme_v3_126.ogg", "streams/title_theme_v3.ogg",
            "streams/title_theme_v2.ogg", "streams/title_theme.ogg"];
}

/// One effect, loaded once. Returns the sound, or -1 when the file is missing or unreadable, and says why.
/// The buffer is kept in the state because a buffer sound reads from that memory for as long as it exists.
function pp_audio_sound(_a, _cue, _entry) {
    if (variable_struct_exists(_a.sounds, _cue)) return _a.sounds[$ _cue];
    var _file = working_directory + PP_AUDIO_SFX_DIR + string(_entry.file);
    if (!file_exists(_file)) {
        show_debug_message("PP audio: " + string(_cue) + " silent, no file at " + _file);
        _a.sounds[$ _cue] = -1;
        return -1;
    }
    var _raw = buffer_load(_file);
    if (_raw < 0) {
        show_debug_message("PP audio: " + string(_cue) + " silent, buffer_load failed on " + _file);
        _a.sounds[$ _cue] = -1;
        return -1;
    }
    // buffer_load gives a growing buffer and audio_create_buffer_sound refuses anything but a fixed one, which is
    // what the runtime said the first time this ran: "unsupported buffer type (buffer_grow)". So the data chunk is
    // copied out of the file image into a fixed buffer the size of the chunk, and the file image is let go.
    var _bytes = int64(_entry.data_bytes);
    var _offset = int64(_entry.offset);
    if (_bytes <= 0 || _offset < 0 || _offset + _bytes > buffer_get_size(_raw)) {
        show_debug_message("PP audio: " + string(_cue) + " silent, the measured length does not fit " + _file);
        buffer_delete(_raw);
        _a.sounds[$ _cue] = -1;
        return -1;
    }
    var _buffer = buffer_create(_bytes, buffer_fixed, 1);
    buffer_copy(_raw, _offset, _bytes, _buffer, 0);
    buffer_delete(_raw);
    var _format = buffer_s16;
    if (variable_struct_exists(_entry, "sample_format") && _entry.sample_format == "buffer_u8") _format = buffer_u8;
    var _channels = audio_mono;
    if (_entry.channels == 2) _channels = audio_stereo;
    var _sound = audio_create_buffer_sound(_buffer, _format, _entry.rate, 0, _bytes, _channels);
    if (_sound < 0) {
        show_debug_message("PP audio: " + string(_cue) + " silent, audio_create_buffer_sound failed on " + _file);
        buffer_delete(_buffer);
        _a.sounds[$ _cue] = -1;
        return -1;
    }
    if (!variable_struct_exists(_a, "buffers")) _a.buffers = {};
    _a.buffers[$ _cue] = _buffer;
    _a.sounds[$ _cue] = _sound;
    show_debug_message("PP audio: " + string(_cue) + " loaded " + string(_entry.file) + " ("
        + string(_entry.seconds) + " s, " + string(_entry.rate) + " Hz, buffer " + string(_buffer) + ")");
    return _sound;
}

/// The title theme: an external OGG stream shipped as an included file, looped, and played at the music level. The
/// newest render is asked for first and older ones stay as fallbacks, so a new render lands with no code change.
function pp_audio_play_theme(_a) {
    // The key is absent until the first ask and left at -1 by pp_audio_theme_release once a cue takes the music
    // source, so the test is the same one duck and unduck make: absent or released. Testing existence alone would
    // make the theme unstartable for the rest of the run after the first cue.
    if (!variable_struct_exists(_a, "theme_inst") || _a.theme_inst <= -1) {
        // Room and fight music play in the game now, so the way back to the title (a game over's RETURN TO TITLE, the demo
        // route's last step) hands the cue to the fade before the theme starts, or the two would play over each other.
        if (_a.music_inst > -1) pp_audio_music_stop();
        var _candidates = pp_audio_theme_streams();
        for (var t = 0; t < array_length(_candidates); t += 1) {
            var _rel = _candidates[t];
            var _file = working_directory + _rel;
            if (!file_exists(_file)) continue;
            var _stream = audio_create_stream(_file);
            if (_stream < 0) continue;
            _a.theme_stream = _stream;
            _a.theme_file = _rel;
            // The theme is music, so it starts at the music level, not the engine default of 1.0, and a duck
            // already asked for multiplies that level instead of being lost.
            var _gain = pp_audio_music_gain();
            if (variable_struct_exists(_a, "duck_db")) _gain *= power(10, _a.duck_db / 20);
            _a.theme_inst = audio_play_sound(_stream, PP_AUDIO_PRI_MUSIC, true, _gain);
            if (_a.theme_inst > -1 && _a.focus_paused) audio_pause_sound(_a.theme_inst);
            show_debug_message("PP audio: title_theme streaming " + _rel + ", instance "
                + string(_a.theme_inst) + ", gain " + string(_gain));
            _a.played += 1;
            return true;
        }
        show_debug_message("PP audio: no title theme stream in " + working_directory + "streams");
    }
    return false;
}

/// Ask for an effect by name at PP_AUDIO_GAIN_SFX, the one level the mix keeps for effects; without it the engine's own
/// default of 1.0 is the level, above what spec 12 declares (card t_5abdc28d). Returns true when a sound was played,
/// false when its sound has not arrived; every play writes one log line, so a scripted run can be read cue by cue.
function pp_audio_play(_cue) {
    if (!is_struct(global.pp)) return false;
    var _a = pp_audio_state();
    _a.last_cue = _cue;
    _a.asked += 1;
    _cue = pp_audio_cue_alias(_cue);

    var _known = pp_audio_cues();
    var _is_cue = false;
    for (var i = 0; i < array_length(_known); i += 1) {
        if (_known[i] == _cue) { _is_cue = true; break; }
    }
    if (!_is_cue) {
        show_debug_message("PP audio: unknown cue " + string(_cue));
        return false;
    }

    if (_cue == "title_theme") return pp_audio_play_theme(_a);

    if (is_undefined(_a.entries) || !variable_struct_exists(_a.entries, _cue)) {
        _a.silent += 1;
        show_debug_message("PP audio: " + string(_cue) + " silent, not in " + PP_AUDIO_SFX_DIR + "sfx.json");
        return false;
    }
    var _entry = _a.entries[$ _cue];
    var _sound = pp_audio_sound(_a, _cue, _entry);
    if (_sound < 0) {
        _a.silent += 1;
        return false;
    }
    if (_a.focus_paused) return false; // nothing new starts while the window is unfocused
    var _inst = audio_play_sound(_sound, PP_AUDIO_PRI_SFX, false, pp_audio_sfx_gain());
    _a.played += 1;
    show_debug_message("PP audio: " + string(_cue) + " played, instance " + string(_inst));
    return true;
}

/// The blip cue for a speaker: three pitches, one class of speaker each, so a line reads in a voice before the
/// portrait does (spec 05 dialogue rule 3). An unknown speaker gets the narrator pitch rather than silence.
function pp_audio_blip_cue(_speaker) {
    switch (string_lower(string(_speaker))) {
        case "sailor":     return "text_blip_b";
        case "percy":      return "text_blip_c";
        case "prometheus": return "text_blip_b";
        case "narrator":   return "text_blip_a";
    }
    return "text_blip_a";
}

/// The cue that was asked for last, or an empty string.
function pp_audio_last_cue() {
    if (!is_struct(global.pp) || !is_struct(global.pp.audio)) return "";
    return global.pp.audio.last_cue;
}

/// How many cues were asked for, played and left silent. The capture harness reads the log for the same story.
function pp_audio_counts() {
    var _a = pp_audio_state();
    return { asked: _a.asked, played: _a.played, silent: _a.silent };
}

/// Duck the theme by a number of decibels, for the intro's text crawl (card INTRO-1): the music keeps playing and
/// only drops under the words. `_db` is a duck depth, a positive number of decibels DOWN, so a 6 dB duck multiplies
/// the gain by 10^(-6/20) and never by 10^(+6/20), which would raise the theme. The level is recorded on the bus
/// even when no stream file is in the build, so the log and the tests can see that the duck was asked for. Returns
/// true when a live instance was turned down.
function pp_audio_duck_db(_db) {
    if (!is_struct(global.pp)) return false;
    var _a = pp_audio_state();
    _a.duck_db = _db;
    if (!variable_struct_exists(_a, "theme_inst") || _a.theme_inst <= -1) {
        show_debug_message("PP audio: title_theme ducked " + string(_db) + " dB in the state, no stream instance to turn down");
        return false;
    }
    // The duck multiplies the level the theme already sits at, so full is PP_AUDIO_GAIN_MUSIC and a duck is a
    // fraction of that (the exponent is negative: a duck depth lowers), never a replacement that would quietly
    // raise the theme back toward 1.0.
    var _gain = pp_audio_music_gain() * power(10, -_db / 20);
    audio_sound_gain(_a.theme_inst, _gain, 0);
    show_debug_message("PP audio: title_theme ducked " + string(_db) + " dB, gain " + string(_gain));
    return true;
}

/// Put the theme back to full, when the crawl ends or is skipped.
function pp_audio_unduck() {
    if (!is_struct(global.pp)) return false;
    var _a = pp_audio_state();
    var _was = 0;
    if (variable_struct_exists(_a, "duck_db")) _was = _a.duck_db;
    _a.duck_db = 0;
    if (!variable_struct_exists(_a, "theme_inst") || _a.theme_inst <= -1) return false;
    audio_sound_gain(_a.theme_inst, pp_audio_music_gain(), 0);
    if (_was != 0) show_debug_message("PP audio: title_theme back to full after " + string(_was) + " dB");
    return true;
}
