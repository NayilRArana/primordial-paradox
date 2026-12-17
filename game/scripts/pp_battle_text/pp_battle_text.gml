/// pp_battle_text: the battle message board layout (spec 07 rule 6, spec 05 typing rules) over the one reveal machine
/// in pp_text. This module owns the board's shape: which lines show at once, where they sit, and how they wrap. The
/// character timing, the holds, the punctuation pauses, the blip and the done predicate belong to pp_text (law 8, one
/// renderer per thing).
/// The one policy difference from the dialogue box is that the board advances by itself at the end of a line. That is
/// a setting the layout passes to the machine (auto, with a gap of PP_TEXT_PAUSE_STOP), not a second revealer.
/// No portraits and no choices here: those are spec 05 and belong to pp_dialogue.

/// Build a board from an array of lines. One line is one unit of the reveal, so the same text typed into the board and
/// into the box reveals in the same order with the same pauses, because pp_text_items builds both item lists.
/// R2 (R26): the board does NOT auto advance (auto false). It used to pass true, so every line rolled over by itself
/// and the whole board could close before the player read it or confirmed anything. Now each line stays on screen
/// until the crawl finishes and the player presses confirm; the battle step advances it with pp_text_board_skip_line.
function pp_text_board(_lines) {
    var _copy = [];
    var _units = [];
    for (var i = 0; i < array_length(_lines); i++) {
        array_push(_copy, _lines[i]);
        array_push(_units, pp_text_items(_lines[i]));
    }
    return {
        lines: _copy,
        reveal: pp_text_reveal_begin(_units, "", false)
    };
}

/// FX2 2026-11-30: the board's room. The window is 256 x 56 with an 8 px border, the text starts at y 16 and a row is
/// 10 px, so 3 rows fit above the bottom border (16, 26, 36; the fourth would end at 54). A row is 28 glyphs of 8 px
/// (224 px, PP_FRAME_W - 32). tests	est_result_fit.py measures every result string against these two numbers.
function pp_text_board_rows_max() { return 3; }
function pp_text_board_cols() { return pp_font_cols(PP_FRAME_W - 32); }

/// How many rows one line takes on the board (the same wrap pp_text_board_draw uses).
function pp_text_board_line_rows(_line) {
    return array_length(pp_font_wrap(string(_line), pp_text_board_cols()));
}

/// Split lines into pages that each fit pp_text_board_rows_max rows, in order, never splitting a line. A line that
/// alone is taller than a page gets a page of its own. Lines that already fit come back as one page, unchanged.
function pp_text_board_pages(_lines) {
    var _pages = [];
    var _page = [];
    var _rows = 0;
    for (var i = 0; i < array_length(_lines); i++) {
        var _r = pp_text_board_line_rows(_lines[i]);
        if (array_length(_page) > 0 && _rows + _r > pp_text_board_rows_max()) {
            array_push(_pages, _page);
            _page = [];
            _rows = 0;
        }
        array_push(_page, _lines[i]);
        _rows += _r;
    }
    if (array_length(_page) > 0) array_push(_pages, _page);
    if (array_length(_pages) == 0) array_push(_pages, []);
    return _pages;
}

/// One step of typing. Stops at the end of the last line and stays there until the caller reads done.
function pp_text_board_step(_board, _fast) {
    if (is_undefined(_board)) return _board;
    pp_text_reveal_step(_board.reveal, _fast);
    return _board;
}

/// Complete the current line at once, which is what a first confirm does (spec 05 rule 2), then move to the next one.
function pp_text_board_skip_line(_board) {
    if (is_undefined(_board)) return _board;
    pp_text_reveal_complete(_board.reveal);
    pp_text_reveal_next(_board.reveal);
    return _board;
}

function pp_text_board_done(_board) {
    if (is_undefined(_board)) return true;
    return pp_text_reveal_done(_board.reveal);
}

/// Draw the lines that have been revealed so far.
/// Card BATTLE-FONT-WIRE: the words are the sheet's glyphs, and the wrap is a column count rather than a pixel width,
/// because every glyph in the sheet is 8 px wide. A line that wraps to two rows pushes the next line down by the rows
/// it actually took, so two long lines cannot print over each other. 28 columns is the window's 224 px inside
/// (PP_FRAME_W - 32); the checker is still the place that refuses a line the sheet cannot draw.
function pp_text_board_draw(_board, _x, _y) {
    var _cols = pp_font_cols(PP_FRAME_W - 32);
    var _shown = 0;
    var _units = _board.reveal.units;
    var _unit = _board.reveal.unit;
    for (var i = 0; i <= _unit && i < array_length(_units); i++) {
        var _text = pp_text_visible(_units[i], array_length(_units[i]));
        if (i == _unit) _text = pp_text_visible(_units[i], _board.reveal.revealed);
        if (_text != "") {
            _shown += pp_font_draw_wrapped(_text, _x, _y + _shown * 10, _cols, 10, 1);
        }
    }
}

// ---------------------------------------------------------------------------------------------------------------
// The baked talk path (card R30, spec 19 sections 4 to 11, D5, D6 Q1 to Q10)
//
// The shipped game reads its talk words from data/meta_bake.json and from nothing else. This module owns that read:
// the load and its validation (spec 19 section 4 and layer B), the five effect enum and the mercy arithmetic the game
// does itself (section 6), the option list a fight draws (section 2's first two rows), the reply block of four lines
// of 28 at an 8 pixel pitch with the hint under them (section 5, Q2 and Q9), and the two NPC voices (Q5 and Q10).
//
// It makes no request and holds no endpoint: the bake tool is the only thing that ever calls, and this file reads one
// local data file through pp_data_json, the same door every other data file comes through. tools/check_data.py and
// tests/test_talk_baked.py refuse a network function or an address anywhere under game/.
//
// The fallback ladder is spec 19 section 8 and it is built in here, not bolted on: a bake row, then the card's own
// pools in data/talk_cards.json, then the encounter's talk row. An enemy with no baked row keeps its canned card, so
// the fight is winnable with any model or none (section 11).

/// The five effects and the five moods, spelled the way section 4 and data/meta_bake.json spell them.
function pp_talk_effects() { return ["none", "nudge", "soften", "setback", "end"]; }
function pp_talk_moods() { return ["calm", "guarded", "rattled", "warm", "angry"]; }

/// Which effects are legal in which scene (section 6 rule 2: soften, nudge and setback are refused in the npc scene).
function pp_talk_fight_effects() { return ["none", "nudge", "soften", "setback"]; }
function pp_talk_npc_effects() { return ["none", "end"]; }

function pp_talk_effect_legal(_effect, _scene) {
    var _set = (_scene == "npc") ? pp_talk_npc_effects() : pp_talk_fight_effects();
    for (var i = 0; i < array_length(_set); i++) {
        if (_set[i] == _effect) return true;
    }
    return false;
}

function pp_talk_mood_legal(_mood) {
    var _set = pp_talk_moods();
    for (var i = 0; i < array_length(_set); i++) {
        if (_set[i] == _mood) return true;
    }
    return false;
}

/// Spec 19 section 4: on a missing or unknown mood the game derives one from the effect, and section 6 owns the table.
function pp_talk_effect_mood(_effect) {
    switch (_effect) {
        case "soften": return "warm";
        case "nudge":  return "calm";
        case "setback": return "angry";
        case "end":    return "calm";
    }
    return "guarded";
}

/// The effect table of spec 19 section 6, in the game and not in a reply. The model never sends a number, so this is
/// the only place a talk turn's mercy change is computed.
/// soften reads the encounter's own talk.mercy_per_option, because spec 19 check 3 requires the two to be equal and a
/// second copy of 20 would be a second source. nudge, none and setback are spec 16 section 2's rows: +5, 0 and -10.
function pp_talk_effect_delta(_effect, _battle) {
    switch (_effect) {
        case "soften":
            if (is_struct(_battle) && variable_struct_exists(_battle, "encounter")
                && is_struct(_battle.encounter) && variable_struct_exists(_battle.encounter, "talk")
                && is_struct(_battle.encounter.talk)
                && variable_struct_exists(_battle.encounter.talk, "mercy_per_option")) {
                return _battle.encounter.talk.mercy_per_option;
            }
            return 20;
        case "nudge":   return 5;
        case "setback": return -10;
    }
    return 0;
}

/// One character the sheet cannot draw is a reply the game would render as a hole, so it is refused at the load
/// instead (section 4: the alphabet is the font's own). pp_font_glyphs is the one list of what the font has.
function pp_talk_line_drawable(_text) {
    for (var i = 1; i <= string_length(_text); i++) {
        if (pp_font_glyph_index(string_char_at(_text, i)) < 0) return false;
    }
    return true;
}

/// Cut a line to a column count at its last space, so a word is never split (section 4, "cut at the last space").
function pp_talk_cut(_text, _cols) {
    if (string_length(_text) <= _cols) return _text;
    var _cut = string_copy(_text, 1, _cols);
    var _space = 0;
    for (var i = _cols; i >= 1; i -= 1) {
        if (string_char_at(_cut, i) == " ") { _space = i; break; }
    }
    if (_space > 1) return string_copy(_cut, 1, _space - 1);
    return _cut;
}

/// Validate one baked row exactly as the spec 19 section 4 table says, and return the four fields the game uses.
/// Undefined means the whole reply is refused: no state change, and the card pool answers that turn instead.
function pp_talk_reply_clean(_row, _scene) {
    if (!is_struct(_row)) return undefined;
    if (!variable_struct_exists(_row, "text") || !is_array(_row.text)) return undefined;
    if (array_length(_row.text) == 0) return undefined;

    var _lines = [];
    var _repaired = false;
    for (var i = 0; i < array_length(_row.text); i++) {
        if (i >= 4) { _repaired = true; break; }
        var _line = string(_row.text[i]);
        if (_line == "") { _repaired = true; continue; }
        if (!pp_talk_line_drawable(_line)) return undefined;
        if (string_length(_line) > 28) {
            _line = pp_talk_cut(_line, 28);
            _repaired = true;
        }
        array_push(_lines, _line);
    }
    if (array_length(_lines) == 0) return undefined;

    var _effect = "none";
    if (variable_struct_exists(_row, "effect") && is_string(_row.effect)) _effect = _row.effect;
    if (!pp_talk_effect_legal(_effect, _scene)) {
        _effect = "none";
        _repaired = true;
    }

    var _mood = pp_talk_effect_mood(_effect);
    if (variable_struct_exists(_row, "mood") && is_string(_row.mood) && pp_talk_mood_legal(_row.mood)) {
        _mood = _row.mood;
    } else {
        _repaired = true;
    }

    var _hint = "";
    if (variable_struct_exists(_row, "hint") && is_string(_row.hint)) {
        _hint = _row.hint;
        if (!pp_talk_line_drawable(_hint)) _hint = "";
        if (string_length(_hint) > 28) {
            _hint = pp_talk_cut(_hint, 28);
            _repaired = true;
        }
    }
    return { text: _lines, mood: _mood, effect: _effect, hint: _hint, repaired: _repaired };
}

/// Load and validate data/meta_bake.json once, at the first talk, and keep it in global.pp_talk_bake.
/// Fight rows are keyed card plus phase (the two names spec 16 section 10 decided) and stored by option, NPC rows are
/// keyed by npc and stored by turn. The request hash is an audit field: recomputing it needs the whole prompt, and an
/// address is not a thing this game holds (knowledge/REVIEW-META-BAKE-2026-10-23.md Q1 and Q2).
/// A missing file, an unreadable one, or a row off contract leaves an empty map and the ladder falls to the pools.
function pp_talk_bake() {
    // Card t_27aa179e: the table lives under global.pp_talk_bake_table and NOT under the function's own name. A
    // script function is itself a global variable in GMS2.3+, so the old guard `variable_global_exists("pp_talk_bake")
    // && is_struct(global.pp_talk_bake)` was true before the first call ever ran: the function answered with itself,
    // the table was never built, and reading `.fight` off a function killed the game the first time anyone pressed
    // TALK in a release build (`Variable <unknown_object>.fight not set before reading it`). The name is now distinct
    // from every function in the project, which is the only thing that makes this cache a cache.
    if (variable_global_exists("pp_talk_bake_table") && is_struct(global.pp_talk_bake_table)) return global.pp_talk_bake_table;

    var _bake = { loaded: false, rows: 0, refused: 0, model: "", fight: {}, npc: {} };
    var _doc = pp_data_json("meta_bake.json");
    // Card t_bdb645a5: the header's model id is what the box's judge line is joined to. It is read here, at the one
    // place the file is parsed, and never typed in GML: a rebake that names another model changes the line or
    // stops it, instead of leaving the old name over a new answer.
    if (is_struct(_doc) && variable_struct_exists(_doc, "bake") && is_struct(_doc.bake)
        && variable_struct_exists(_doc.bake, "model")) {
        _bake.model = string(_doc.bake.model);
    }
    if (is_struct(_doc) && is_array(_doc.rows)) {
        _bake.loaded = true;
        for (var i = 0; i < array_length(_doc.rows); i++) {
            var _row = _doc.rows[i];
            if (!is_struct(_row) || !variable_struct_exists(_row, "scene")) {
                _bake.refused += 1;
                continue;
            }
            var _reply = pp_talk_reply_clean(_row, string(_row.scene));
            if (is_undefined(_reply)) {
                _bake.refused += 1;
                continue;
            }

            if (_row.scene == "fight") {
                var _card = "";
                if (variable_struct_exists(_row, "card")) _card = string(_row.card);
                if (_card == "") { _bake.refused += 1; continue; }
                var _phase = "";
                if (variable_struct_exists(_row, "phase")) _phase = string(_row.phase);
                var _key = _card + "|" + _phase;
                var _option = 1;
                if (variable_struct_exists(_row, "option")) _option = max(1, floor(_row.option));
                if (!variable_struct_exists(_bake.fight, _key)) _bake.fight[$ _key] = [];
                var _list = _bake.fight[$ _key];
                while (array_length(_list) < _option) array_push(_list, undefined);
                _list[_option - 1] = _reply;
                _bake.fight[$ _key] = _list;
            } else if (_row.scene == "npc") {
                var _npc = "";
                if (variable_struct_exists(_row, "npc")) _npc = string(_row.npc);
                if (_npc == "") { _bake.refused += 1; continue; }
                var _turn = 1;
                if (variable_struct_exists(_row, "turn")) _turn = max(1, floor(_row.turn));
                if (!variable_struct_exists(_bake.npc, _npc)) _bake.npc[$ _npc] = [];
                var _turns = _bake.npc[$ _npc];
                while (array_length(_turns) < _turn) array_push(_turns, undefined);
                _turns[_turn - 1] = _reply;
                _bake.npc[$ _npc] = _turns;
            } else {
                _bake.refused += 1;
                continue;
            }
            _bake.rows += 1;
        }
    }
    global.pp_talk_bake_table = _bake;
    show_debug_message("PP: talk bake, " + string(_bake.rows) + " rows kept of "
        + string(_bake.rows + _bake.refused) + " read, " + string(array_length(variable_struct_get_names(_bake.fight)))
        + " fight keys, " + string(array_length(variable_struct_get_names(_bake.npc))) + " npc keys");
    return _bake;
}

/// The bake's fight table, or an empty one. ONE guarded read, because a fight must not die on a member lookup.
///
/// Card t_27aa179e. Reading `_bake.fight` straight off the return of pp_talk_bake killed the game on the first TALK
/// ever pressed in a release build: `PP CRASH: Variable <unknown_object>.fight not set before reading it` at
/// pp_talk_options. Whatever the bake turns out to be (an older shape, a refused load, or a value that is not the
/// struct this file builds), a data read that can end the fight is a bug on its own, so every caller asks here and a
/// table that is not there is an empty table. The ladder then falls to the card pools, which is the behaviour the
/// file's own header already promises for a missing file.
function pp_talk_bake_fight() {
    var _bake = pp_talk_bake();
    if (!is_struct(_bake) || !variable_struct_exists(_bake, "fight") || !is_struct(_bake.fight)) {
        show_debug_message("PP: talk bake has no fight table, the card pools answer this fight");
        return {};
    }
    return _bake.fight;
}

/// The bake's npc table, or an empty one, through the same guarded read.
function pp_talk_bake_npc() {
    var _bake = pp_talk_bake();
    if (!is_struct(_bake) || !variable_struct_exists(_bake, "npc") || !is_struct(_bake.npc)) {
        show_debug_message("PP: talk bake has no npc table, the card pools answer these voices");
        return {};
    }
    return _bake.npc;
}

/// Drop the loaded table, so a scene reload or a test reads the file again.
function pp_talk_bake_forget() {
    global.pp_talk_bake_table = undefined;
}

/// The card and phase of the talk card this fight is using, spelled the way the bake keys its rows.
/// The phase comes off the enemy's own phase row (spec 16 section 10: the row's talk_phase names the card's phase),
/// never off the enemy's id, so no branch in this file tests a name.
function pp_talk_bake_key(_battle) {
    var _card = "";
    if (is_struct(_battle) && variable_struct_exists(_battle, "encounter") && is_struct(_battle.encounter)
        && variable_struct_exists(_battle.encounter, "talk") && is_struct(_battle.encounter.talk)
        && variable_struct_exists(_battle.encounter.talk, "card")) {
        _card = string(_battle.encounter.talk.card);
    }
    if (_card == "") return "";

    var _phase = "";
    var _rows = pp_battle_enemy_phases(_battle.enemy);
    if (_battle.enemy_phase > 0 && _battle.enemy_phase <= array_length(_rows)) {
        var _row = _rows[_battle.enemy_phase - 1];
        if (variable_struct_exists(_row, "talk_phase") && is_string(_row.talk_phase)) _phase = _row.talk_phase;
    }
    return _card + "|" + _phase;
}

// ---------------------------------------------------------------------------------------------------------------
// The card pools, the second rung (spec 19 section 8 rung 2, spec 16 section 9 step 5)

/// data/talk_cards.json, parsed once. This is a read of a local file through the same door as every other data file.
function pp_talk_cards() {
    if (variable_global_exists("pp_talk_cards") && is_struct(global.pp_talk_cards)) return global.pp_talk_cards;
    var _doc = pp_data_json("talk_cards.json");
    var _index = {};
    if (is_struct(_doc) && is_array(_doc.cards)) {
        for (var i = 0; i < array_length(_doc.cards); i++) {
            var _card = _doc.cards[i];
            if (!is_struct(_card) || !variable_struct_exists(_card, "id")) continue;
            var _phase = "";
            if (variable_struct_exists(_card, "phase")) _phase = string(_card.phase);
            _index[$ string(_card.id) + "|" + _phase] = _card;
        }
    }
    global.pp_talk_cards = _index;
    return _index;
}

/// The card this fight talks to, or undefined. Card first, then the enemy id, because a row may name either.
function pp_talk_card_row(_battle) {
    var _index = pp_talk_cards();
    var _key = pp_talk_bake_key(_battle);
    if (_key != "" && variable_struct_exists(_index, _key)) return _index[$ _key];
    if (is_struct(_battle.enemy) && variable_struct_exists(_battle.enemy, "id")) {
        var _fallback = string(_battle.enemy.id) + "|";
        if (variable_struct_exists(_index, _fallback)) return _index[$ _fallback];
    }
    return undefined;
}

/// The mercy band a pool is picked in: low 0 to 19, mid 20 to 59, high 60 to 100 (spec 16 section 9 step 5).
function pp_talk_band(_mercy) {
    if (_mercy >= 60) return "high";
    if (_mercy >= 20) return "mid";
    return "low";
}

/// One pool of a card as a flat array, whether the data wrote it as a plain list or as the three buckets.
function pp_talk_pool(_card, _class, _mercy) {
    if (!is_struct(_card) || !variable_struct_exists(_card, "pools")) return [];
    var _pools = _card.pools;
    if (!variable_struct_exists(_pools, _class)) return [];
    var _pool = _pools[$ _class];
    if (is_array(_pool)) return _pool;
    if (is_struct(_pool) && variable_struct_exists(_pool, pp_talk_band(_mercy))) {
        return _pool[$ pp_talk_band(_mercy)];
    }
    if (is_struct(_pool) && variable_struct_exists(_pool, "mid")) return _pool.mid;
    return [];
}

/// A stable hash of one line, for the pool index. It is a hash of our own (31 and a large prime) rather than the
/// 32 bit FNV of the spec, because a GameMaker number is a double and the low bits of a 32 bit multiply past 2^53 are
/// gone: a hash whose low bits drift is not deterministic, and determinism is the whole point of the rung.
/// No RNG anywhere, so a replay of the same talk says the same words (spec 19 check 12.3).
function pp_talk_hash(_text) {
    var _h = 7;
    for (var i = 1; i <= string_length(_text); i++) {
        _h = (_h * 31 + ord(string_char_at(_text, i))) mod 1000000007;
    }
    return _h;
}

/// The normalised line the index hashes: lower case, single spaces, no surrounding punctuation (spec 16 section 8).
function pp_talk_normalise(_text) {
    var _out = string_lower(string_trim(_text));
    while (string_pos("  ", _out) > 0) _out = string_replace_all(_out, "  ", " ");
    while (string_length(_out) > 0) {
        var _first = string_char_at(_out, 1);
        if (string_pos(_first, " .,:;!?'\"*") > 0) _out = string_delete(_out, 1, 1);
        else break;
    }
    return _out;
}

/// Wrap a hand written line into rows of at most _cols at a word break, at most four rows, no word split.
/// This is for the card's own rows and never for a model line: spec 19 check 5 says the pool strings are the ones the
/// game wraps, because a model line already carries the breaks its own writer chose (Q1) and is never re-flowed.
function pp_talk_wrap(_text, _cols) {
    var _out = [];
    var _words = string_split(string_trim(string(_text)), " ");
    var _row = "";
    for (var i = 0; i < array_length(_words); i++) {
        var _word = _words[i];
        if (_word == "") continue;
        var _try = (_row == "") ? _word : _row + " " + _word;
        if (string_length(_try) <= _cols) {
            _row = _try;
            continue;
        }
        if (_row != "") array_push(_out, _row);
        _row = pp_talk_cut(_word, _cols);
    }
    if (_row != "") array_push(_out, _row);
    while (array_length(_out) > pp_talk_lines_max()) array_delete(_out, array_length(_out) - 1, 1);
    return _out;
}

/// Pick one line out of a card's pool: index = (hash(normalised line) + mercy) modulo the pool length.
function pp_talk_pool_line(_battle, _class, _seed_text) {
    var _card = pp_talk_card_row(_battle);
    var _pool = pp_talk_pool(_card, _class, _battle.talk_mercy);
    if (array_length(_pool) == 0) return [];
    var _index = (pp_talk_hash(pp_talk_normalise(_seed_text)) + _battle.talk_mercy) mod array_length(_pool);
    var _line = string(_pool[_index]);
    if (!pp_talk_line_drawable(_line)) return [];
    return pp_talk_wrap(_line, 28);
}

// ---------------------------------------------------------------------------------------------------------------
// The option list (spec 19 section 2, spec 16 section 1 step 1)

/// The dialogue id the option labels come from: the encounter's talk row first, the enemy's own row second.
function pp_talk_options_dialogue(_battle) {
    if (is_struct(_battle) && variable_struct_exists(_battle, "encounter") && is_struct(_battle.encounter)
        && variable_struct_exists(_battle.encounter, "talk") && is_struct(_battle.encounter.talk)
        && variable_struct_exists(_battle.encounter.talk, "options_dialogue")) {
        return string(_battle.encounter.talk.options_dialogue);
    }
    if (is_struct(_battle.enemy) && variable_struct_exists(_battle.enemy, "talk_dialogue")) {
        return string(_battle.enemy.talk_dialogue);
    }
    return "";
}

/// A dialogue line as a panel label: the narration marker and the speech quotes are not part of what the player picks.
function pp_talk_option_label(_line) {
    var _text = string_trim(string(_line));
    if (string_length(_text) >= 2 && string_copy(_text, 1, 2) == "* ") _text = string_delete(_text, 1, 2);
    if (string_length(_text) >= 2) {
        if (string_char_at(_text, 1) == "\"" && string_char_at(_text, string_length(_text)) == "\"") {
            _text = string_delete(_text, 1, 1);
            _text = string_delete(_text, string_length(_text), 1);
        }
    }
    return pp_talk_cut(string_trim(_text), 28);
}

/// Code prepends the marker, never the model and never the data (D6 Q6): a baked fight line is narration and is drawn
/// with the same `* ` run a hand written dialogue line carries, and `* ` plus 28 is exactly spec 05's 30 columns.
function pp_talk_narration(_lines) {
    var _out = [];
    for (var i = 0; i < array_length(_lines); i++) array_push(_out, "* " + string(_lines[i]));
    return _out;
}

/// The three options of this turn. Each is a record the step and the draw both read:
///   label   what the panel shows          source  the authored dialogue line it came from
///   effect  the effect enum, or none      delta   the row's mercy number, computed here and never in a reply
///   lines   what the box plays            hint    the line under the box, "" when the row carries none
///   baked   true when this came from data/meta_bake.json, false when the card pool answered
function pp_talk_options(_battle) {
    var _out = [];
    var _lines = pp_battle_dialogue(pp_talk_options_dialogue(_battle));
    if (!is_array(_lines)) return _out;

    var _count = array_length(_lines);
    if (is_struct(_battle.encounter) && variable_struct_exists(_battle.encounter, "talk")
        && is_struct(_battle.encounter.talk) && variable_struct_exists(_battle.encounter.talk, "option_count")) {
        _count = min(_count, _battle.encounter.talk.option_count);
    }

    var _bake_fight = pp_talk_bake_fight();
    var _key = pp_talk_bake_key(_battle);
    var _baked = [];
    if (_key != "" && variable_struct_exists(_bake_fight, _key)) _baked = _bake_fight[$ _key];
    if (is_undefined(_baked)) _baked = [];

    for (var i = 0; i < _count; i++) {
        var _reply = undefined;
        if (i < array_length(_baked)) _reply = _baked[i];

        var _record = {
            label: pp_talk_option_label(_lines[i]),
            source: _lines[i],
            baked: false,
            effect: "none",
            mood: "guarded",
            delta: 0,
            lines: [],
            hint: ""
        };

        if (!is_undefined(_reply)) {
            _record.baked = true;
            _record.effect = _reply.effect;
            _record.mood = _reply.mood;
            _record.delta = pp_talk_effect_delta(_reply.effect, _battle);
            _record.lines = pp_talk_narration(_reply.text);
            _record.hint = _reply.hint;
        } else {
            // Rung 2 and 3 (spec 19 section 8): the card's own pool answers, and the authored context option keeps its
            // spec 16 section 2 row of +20, which is what makes three options reach the threshold with no model at all.
            _record.delta = pp_talk_effect_delta("soften", _battle);
            _record.effect = "none";
            _record.lines = pp_talk_pool_line(_battle, "neutral", _lines[i]);
            if (array_length(_record.lines) == 0) _record.lines = [pp_talk_cut(string(_lines[i]), 28)];
        }
        array_push(_out, _record);
    }

    // The fifth entry (card t_ee178652, spec 16 section 1 step 1): SAY IT YOURSELF. Fixed, never conditional, drawn
    // at the bottom of the list after the panel's one pixel rule. It carries no effect and no delta of its own,
    // because the answer decides both; the panel still draws it when the tries are spent, so the player sees the
    // reason rather than a row that vanished (spec 07 rule 1).
    array_push(_out, {
        label: pp_talk_cut(pp_talk_live_data().prompt, 28),
        source: "",
        baked: false,
        effect: "live",
        mood: "guarded",
        delta: 0,
        lines: [],
        hint: "",
        live: true
    });
    return _out;
}

// ---------------------------------------------------------------------------------------------------------------
// The turn: apply the effect, then play the reply

/// Applies one option's row to the meter and returns the change that actually landed.
/// Spec 19 section 6 rule 1 and 5: exactly one effect a turn, exactly one mercy change, clamped to the row's own
/// number and then to 0..100, so a row can never move the meter by more than it says (layer C, the state lock).
function pp_talk_apply(_battle, _record) {
    var _before = _battle.talk_mercy;
    var _delta = clamp(_record.delta, -pp_act_mercy_max(), pp_act_mercy_max());
    // Playtest fix (2026-11-03): an encounter may carry talk_mercy, the mercy each effect earns, so two or three talks
    // fill the meter. When the talk opens the spare gate the meter reads full, so SPARE never waits on an empty looking bar.
    // Act file records are exempt: their mercy is the file's own number on the 100 meter, and the boost table belongs
    // to the old talk options it still serves. A boost that does land is scaled from the encounter's old maximum by
    // pp_act_scale, the one scaling door (pp_battle_act), before it touches the meter.
    var _is_act_file = variable_struct_exists(_record, "is_act_file") && _record.is_act_file == true;
    var _boost = _is_act_file ? undefined : pp_talk_boost(_battle, _record.effect);
    if (!is_undefined(_boost)) _delta = pp_act_scale(_boost, pp_act_old_max(_battle));
    _battle.talk_mercy = clamp(_before + _delta, 0, pp_act_mercy_max());
    if (!is_undefined(_boost) && is_struct(_battle.enemy) && variable_struct_exists(_battle.enemy, "trust_to_spare")
        && _battle.trust >= _battle.enemy.trust_to_spare) {
        _battle.talk_mercy = 100;
    }
    // TIERS 2026-12-13: a monster has no mercy meter. Talking to it is flavour; the meter neither gains nor loses.
    if (pp_encounter_is_monster(_battle.encounter)) _battle.talk_mercy = _before;
    _battle.talk_effect = _record.effect;
    _battle.talk_mood = _record.mood;
    _battle.talk_delta = _battle.talk_mercy - _before;
    _battle.mercy_popup = _battle.talk_delta;
    _battle.mercy_popup_steps = (_battle.talk_delta > 0) ? 80 : 0;
    // A phase row may be entered on mercy as well as on hp (pp_battle_enemy_phase_reached): the sync runs here, the
    // only other place enemy state moves besides the damage path, so a mercy crossing lands on the same board the
    // damage crossings use. Dead enemies cross nothing, as in pp_battle_hurt_enemy.
    if (_battle.enemy_hp > 0) pp_battle_enemy_phase_sync(_battle);
    return _battle.talk_delta;
}

/// The mercy this effect earns on this encounter, or undefined when the encounter has no talk_mercy table.
function pp_talk_boost(_battle, _effect) {
    if (!is_struct(_battle) || !is_struct(_battle.encounter)) return undefined;
    if (!variable_struct_exists(_battle.encounter, "talk_mercy") || !is_struct(_battle.encounter.talk_mercy)) return undefined;
    var _table = _battle.encounter.talk_mercy;
    var _key = string(_effect);
    if (!variable_struct_exists(_table, _key)) return undefined;
    return _table[$ _key];
}

/// Card THREE-BATTLES (2026-11-01): the stated spare condition, as the line under the TALK box. Data only: the enemy row's
/// spare_hint (with {n} for the talks still needed) until trust reaches trust_to_spare, then spare_ready_hint. An enemy
/// row that names neither gets "" and the baked hint stays. The same trust number is what pp_battle_spare_allowed tests,
/// so the line cannot promise a SPARE the gate would refuse.
function pp_battle_spare_hint(_battle) {
    var _enemy = _battle.enemy;
    if (!is_struct(_enemy) || !variable_struct_exists(_enemy, "trust_to_spare")) return "";
    var _need = max(0, _enemy.trust_to_spare - _battle.trust);
    var _key = (_need > 0) ? "spare_hint" : "spare_ready_hint";
    if (!variable_struct_exists(_enemy, _key)) return "";
    return string_replace(string(_enemy[$ _key]), "{n}", string(_need));
}

/// Open the option panel for this turn. The battle stays in the menu phase: the panel is the menu's own second shape,
/// not a new phase, so nothing else in the turn loop moves.
function pp_talk_begin(_battle) {
    if (!variable_struct_exists(_battle, "talk_mercy")) _battle.talk_mercy = 0;
    // The ACT panel (pp_battle_act): act file options filtered to the acting member where a file exists, the old
    // talk options scaled onto the 100 meter where none does. The panel's shape below is unchanged either way.
    _battle.talk_options = pp_act_options(_battle);
    _battle.talk_cursor = 0;
    _battle.talk_stage = (array_length(_battle.talk_options) > 0) ? "options" : "";
    _battle.talk_hint = "";
    _battle.talk_reply = false;
    // Card t_27aa179e: the panel says it is open, with how many options it drew and the meter it opened on. A press
    // sent at the option list is a press the game can be held to, and a run that never opened the list cannot show
    // this line at all.
    show_debug_message("PP: talk open, " + string(array_length(_battle.talk_options)) + " options, mercy "
        + string(_battle.talk_mercy) + ", trust " + string(_battle.trust));
    return _battle;
}

/// The one line a captured take is counted by (card t_770c838e). A turn reaches the screen when its reply board is
/// handed over: the authored pick calls this, the live box calls it, and the persona box calls it. Counting the pick
/// lines alone missed the live turn, whose answer arrives by a different door, so a capture that showed four turns
/// could read as three. One counter per state, one line per turn, and no second place that decides what a turn is.
function pp_talk_turn_shown(_state, _via, _npc) {
    if (!is_struct(_state)) return 0;
    if (!variable_struct_exists(_state, "talk_shown")) _state.talk_shown = 0;
    _state.talk_shown += 1;
    show_debug_message("PP: talk shown, turn " + string(_state.talk_shown) + ", via " + string(_via)
        + ", npc " + string(_npc));
    return _state.talk_shown;
}

/// The enemy id a fight state is talking to, or "" when the state carries none. Used for the shown line's npc field.
function pp_talk_enemy_id(_battle) {
    if (is_struct(_battle) && is_struct(_battle.enemy) && variable_struct_exists(_battle.enemy, "id")) {
        return string(_battle.enemy.id);
    }
    return "";
}

/// The display name of the model that answered this fight's bake rows, or "" when the record names none.
/// Card t_bdb645a5. Two data files are joined here and neither name is typed: data/meta_bake.json's bake.model is the
/// id the rows were recorded with, and data/credits.json's roll.models is the one table in this project that already
/// prints a model to a player (the S6 roll, drawn since FINAL-SCOPE 2026-11-03). A display name copied into GML would
/// survive a rename the credits did not, which is exactly the drift the panel is being asked to disbelieve.
function pp_talk_judge_label() {
    var _bake = pp_talk_bake();
    if (!is_struct(_bake) || !variable_struct_exists(_bake, "model")) return "";
    var _id = string(_bake.model);
    if (_id == "") return "";
    var _roll = pp_credits_roll_data();
    if (!is_struct(_roll) || !variable_struct_exists(_roll, "models") || !is_array(_roll.models)) return "";
    for (var i = 0; i < array_length(_roll.models); i++) {
        var _row = _roll.models[i];
        if (!is_struct(_row) || !variable_struct_exists(_row, "model_id")) continue;
        if (string(_row.model_id) != _id) continue;
        if (!variable_struct_exists(_row, "display")) return "";
        return string(_row.display);
    }
    return "";
}

/// The verdict word the box prints (judge panel 2026-11-17 fix 2): the effect the judgement picked, said plainly,
/// and the meter it moved beside it. The word is the effect the fight already keeps in battle.talk_effect (soften,
/// nudge, none, setback: spec 19 section 4's enum), so this line cannot name a verdict the turn did not take, and it
/// is drawn on whichever door answered: a baked row's effect and the live bridge's effect are the same five words.
/// The meter's name is data/talk_live.json's will.label and the three movement words are the same data rows
/// pp_talk_judge_line reads, so nothing here types a label either. A word that does not fit the box's 28 columns, or
/// that the font sheet cannot draw, returns "" and the box says nothing rather than a cut word.
function pp_talk_effect_word(_effect) {
    switch (_effect) {
        case "soften":  return "SOFTEN";
        case "nudge":   return "NUDGE";
        case "setback": return "SETBACK";
    }
    return "NONE";
}

function pp_talk_verdict_line(_effect, _delta) {
    var _word = pp_talk_effect_word(_effect);
    var _d = pp_talk_live_data();
    var _move = _d.judge_held;
    var _n = 0;
    if (_delta > 0) { _move = _d.judge_up; _n = _delta; }
    else if (_delta < 0) { _move = _d.judge_down; _n = -_delta; }
    var _line = _word + ". " + string(_d.will_label) + " " + string(_move) + " " + string(floor(_n));
    if (string_length(_line) > _d.cols) return "";
    if (!pp_talk_line_drawable(_line)) return "";
    return _line;
}

/// The one line a judged turn adds under its reply (card t_bdb645a5): who weighed the words, and what the meter did.
/// It is a row of the same reply board, so it types where the reply types and lives in the window the reply lives in,
/// which is what "inside the NES text box" means for this screen. It carries no narration marker: the `* ` run is the
/// reply's own shape and this line is the record's, and at 28 columns the marker is what would push "MERCY DOWN 10"
/// over the box's width. Nothing here decides a number: the delta is the one pp_talk_apply already landed, the meter's
/// name is data/talk_live.json's will.label, and the verdict word the record carries is already on the reply. "" means
/// the line does not fit or the sheet cannot draw it, and a box with no room says nothing rather than a cut model name.
function pp_talk_judge_line(_delta) {
    var _label = pp_talk_judge_label();
    if (_label == "") return "";
    var _d = pp_talk_live_data();
    var _word = _d.judge_held;
    var _n = 0;
    if (_delta > 0) { _word = _d.judge_up; _n = _delta; }
    else if (_delta < 0) { _word = _d.judge_down; _n = -_delta; }
    var _line = _label + " " + string(_d.will_label) + " " + string(_word) + " " + string(floor(_n));
    if (string_length(_line) > _d.cols) return "";
    if (!pp_talk_line_drawable(_line)) return "";
    return _line;
}

/// One step of the panel. A pick applies its row and hands the reply to the board, with the same after message every
/// other action uses, so the enemy's turn follows the words exactly as it follows a FIGHT.
function pp_talk_step(_battle) {
    if (_battle.talk_stage != "options") return;

    var _count = array_length(_battle.talk_options);
    if (_count == 0) {
        _battle.talk_stage = "";
        return;
    }

    var _dir = pp_menu_axis("up", "down");
    if (_dir == 0) _dir = pp_menu_axis("left", "right");
    if (_dir != 0) {
        _battle.talk_cursor = ((_battle.talk_cursor + _dir) mod _count + _count) mod _count;
        pp_audio_play("menu_move");
    }
    // X backs out of the options to the command menu: the TALK press is taken back whole (turn and trust).
    if (pp_pressed("cancel")) {
        _battle.talk_stage = "";
        _battle.talk_options = [];
        _battle.trust = max(0, _battle.trust - _battle.encounter.trust_per_talk);
        _battle.turn = max(0, _battle.turn - 1);
        pp_audio_play("menu_cancel");
        return;
    }
    if (!pp_pressed("confirm")) return;

    var _record = _battle.talk_options[_battle.talk_cursor];

    // The ACT panel's last entry: "Type..." hands the turn to the free type entry point (team G3) and moves no
    // mercy here, the same shape the old live entry took. The entry exists only in a build carrying that script
    // (pp_act_freetype_entry), and the call rechecks, so a missing script strands the panel open with its note
    // rather than a dead press.
    if (variable_struct_exists(_record, "freetype") && _record.freetype == true) {
        pp_audio_play("menu_select");
        show_debug_message("PP: act pick, option " + string(_battle.talk_cursor) + ", effect freetype, mercy "
            + string(_battle.talk_mercy) + ", trust " + string(_battle.trust));
        var _opened_ft = pp_act_freetype_open_call(pp_talk_enemy_id(_battle), pp_act_actor_id(_battle));
        if (!_opened_ft) {
            _battle.talk_hint = "no typing here";
            return;
        }
        _battle.talk_stage = "";
        _battle.talk_reply = false;
        return;
    }

    // Card t_ee178652: the fifth entry opens the live box instead of applying a row. It spends no turn and no mercy
    // here: the answer arrives asynchronously and pp_talk_live_answer is the only thing that moves the meter, so a
    // pick that only opens a box cannot move it at all.
    if (variable_struct_exists(_record, "live") && _record.live == true) {
        pp_audio_play("menu_select");
        show_debug_message("PP: talk pick, option " + string(_battle.talk_cursor) + ", effect live, mercy "
            + string(_battle.talk_mercy) + ", trust " + string(_battle.trust));
        var _opened = pp_talk_live_open(_battle);
        if (!_opened) {
            // The tries are spent: the panel stays open and the note says why, so the player picks an authored line.
            _battle.talk_hint = _battle.live_note;
            return;
        }
        _battle.talk_stage = "";
        _battle.talk_reply = false;
        return;
    }

    pp_talk_apply(_battle, _record);
    // Card t_27aa179e: the pick names the option, the effect and the meter it moved to. This is the line a capture
    // reads to prove the mercy the three talks earned, instead of inferring it from the spare happening at all.
    show_debug_message("PP: talk pick, option " + string(_battle.talk_cursor) + ", effect " + string(_record.effect)
        + ", mercy " + string(_battle.talk_mercy) + ", trust " + string(_battle.trust));
    pp_talk_turn_shown(_battle, "pick", pp_talk_enemy_id(_battle));
    _battle.talk_stage = "";
    _battle.talk_hint = _record.hint;
    // Card THREE-BATTLES: the stated spare condition is the hint line under every reply, from the enemy row.
    var _spare_hint = pp_battle_spare_hint(_battle);
    if (_spare_hint != "") _battle.talk_hint = _spare_hint;
    _battle.talk_reply = true;
    _battle.talk_last_effect = _record.effect;
    pp_audio_play("menu_select");
    // Card BATTLE-FULL: the enemy row may say what this option does to its next turn (pp_battle_act_apply).
    // Act file records carry act_index -1: their index in this panel is the file's filtered order, not the old
    // talk order act_responses keys on, so the row lookup runs only for converted records and unmarked ones.
    var _act_line = "";
    if (!variable_struct_exists(_record, "act_index") || _record.act_index >= 0) _act_line = pp_battle_act_apply(_battle, _battle.talk_cursor);
    if (_act_line != "") array_push(_record.lines, _act_line);
    // Card t_bdb645a5: a turn whose words came out of data/meta_bake.json says who weighed them and what the meter
    // did, on the row under the reply. A card pool reply adds nothing, because no model answered it and a label over
    // the pool would be a claim about a call this fight never made.
    if (_record.baked) {
        // Judge panel 2026-11-17 fix 2: the effect the row records, said in the box, then the line that names who
        // weighed the words. The verdict word goes first, so a 4 line board that has to drop one drops the label
        // and never the verdict.
        var _verdict_line = pp_talk_verdict_line(_record.effect, _battle.talk_delta);
        if (_verdict_line != "") array_push(_record.lines, _verdict_line);
        var _judge = pp_talk_judge_line(_battle.talk_delta);
        if (_judge != "") array_push(_record.lines, _judge);
    }
    pp_battle_say(_battle, _record.lines, "enemy_turn");
}

// ---------------------------------------------------------------------------------------------------------------
// The reply block: four lines of 28 at an 8 pixel pitch, and the hint under them (spec 19 section 5, Q2 and Q9)
//
// These five numbers are geometry inside the battle's own window, which is 48 pixels tall (pp_battle_text_box_y2).
// 8 + 4 * 8 = 40 for the fourth line, and the hint on the next 8 pixel row lands exactly on 48, the window's last
// pixel row: nothing grows and no layout, capture region or arena origin moves.

function pp_talk_line_pitch() { return 8; }
function pp_talk_lines_max() { return 4; }
function pp_talk_text_x() { return 16; }
function pp_talk_text_y() { return 8; }
function pp_talk_hint_y() { return 40; }
#macro PP_TALK_PROMPT "WHAT DO YOU SAY?"
#macro PP_ACT_PROMPT "WHAT DO YOU DO?"

/// Draw a talk board: the model's own line breaks, one line per row at the 8 pixel pitch, all four inside the window.
/// No wrap and no hyphenation, because a line over 28 was cut at the load and a fifth line was dropped there.
/// Card BATTLE-FONT-WIRE: the line is the sheet's glyphs at the sheet's own 8 px pitch, which is the number this
/// function already promised; there is no colour argument because the sheet has one ink.
function pp_talk_board_draw(_board, _x, _y) {
    if (is_undefined(_board)) return 0;
    var _shown = 0;
    var _units = _board.reveal.units;
    var _unit = _board.reveal.unit;
    for (var i = 0; i <= _unit && i < array_length(_units); i++) {
        var _text = pp_text_visible(_units[i], array_length(_units[i]));
        if (i == _unit) _text = pp_text_visible(_units[i], _board.reveal.revealed);
        if (_text != "" && _shown < pp_talk_lines_max()) {
            pp_font_draw(_text, _x, _y + _shown * pp_talk_line_pitch(), 1);
            _shown += 1;
        }
    }
    return _shown;
}

/// The hint, on the row under the last reply line and inside the same window (Q9).
/// Card BATTLE-FONT-WIRE: it used to be drawn in the second role colour, and the sheet cannot be tinted (rule 6), so
/// what marks it out now is where it is: its own row under the block, at pp_talk_hint_y. The words are the sheet's.
function pp_talk_hint_draw(_hint) {
    if (!is_string(_hint) || _hint == "") return false;
    pp_font_draw(_hint, pp_talk_text_x(), pp_talk_hint_y(), 1);
    return true;
}

/// The prompt window and the three option labels, drawn in the command band while a talk is open.
function pp_talk_draw_options(_battle) {
    // The prompt sits in the message window, so the player sees that a talk is open before the list.
    draw_set_colour(pp_role_colour("paper"));
    draw_rectangle(pp_battle_text_box_x1(), pp_battle_text_box_y1(),
                   pp_battle_text_box_x2() - 1, pp_battle_text_box_y2() - 1, false);
    draw_set_colour(pp_role_colour("dim"));
    draw_rectangle(pp_battle_text_box_x1(), pp_battle_text_box_y1(),
                   pp_battle_text_box_x2() - 1, pp_battle_text_box_y2() - 1, true);
    // Card BATTLE-FONT-WIRE: the prompt and the three labels are the sheet's glyphs. The labels are 26 characters at
    // the longest (a dialogue line's 28 less the `* ` marker), which is x 24 to x 232 inside the band at x 248.
    pp_font_draw("* " + PP_ACT_PROMPT, pp_talk_text_x(), pp_talk_text_y() + pp_talk_line_pitch(), 1);
    // Card THREE-BATTLES: the spare condition is readable the moment the panel opens, before the first pick.
    pp_talk_hint_draw(pp_battle_spare_hint(_battle));

    // The options, in the band, at the 16 pixel pitch the command menu already uses.
    pp_battle_draw_band_frame();

    // Card t_ee178652: four rows now, the enemy's own lines plus SAY IT YOURSELF (spec 16 section 1 step 1), so the
    // pitch is 13 and the first row sits at PP_MENU_TOP + 8: 176, 189, 202, 215, the last glyph bottom at 223, inside
    // the band's own border at 232. At the old 16 pitch the fourth row landed on 234 and printed over the border.
    // The ACT panel (2026-12-17) can carry more entries than four (an enemy's acts filtered to the member acting,
    // plus "Type..."), so the band draws a four row window on the list and the window follows the cursor: the
    // first drawn row holds the cursor second whenever the list allows it, and the last row of the list is the
    // only row the one pixel rule ever sits above.
    var _count = array_length(_battle.talk_options);
    var _first_row = 0;
    if (_count > 4) _first_row = clamp(_battle.talk_cursor - 1, 0, _count - 4);
    var _last_row = min(_count, _first_row + 4);
    for (var i = _first_row; i < _last_row; i++) {
        var _y = PP_MENU_TOP + 8 + (i - _first_row) * 13;
        // The one pixel rule spec 16 asks for, on the row above the fixed entry.
        if (i == _count - 1 && _count > 1) {
            draw_set_colour(pp_role_colour("dim"));
            draw_rectangle(24, _y - 3, PP_FRAME_W - 24, _y - 3, false);
        }
        pp_font_draw(pp_text_fit(_battle.talk_options[i].label, 27), 24, _y, 1);
        if (i == _battle.talk_cursor) {
            draw_set_colour(pp_role_colour("text"));
            draw_triangle(14, _y, 14, _y + 8, 20, _y + 4, false);
        }
    }
}

// ---------------------------------------------------------------------------------------------------------------
// The two NPC voices (Q5 and Q10): Morgan at the gate, Nye at the dock office, both read from the bake and both
// opened as a dialogue box, because the box is spec 05's and this module does not own a second one.

/// True when the bake carries any turn for this npc id.
function pp_talk_npc_baked(_npc_id) {
    var _bake_npc = pp_talk_bake_npc();
    return variable_struct_exists(_bake_npc, string(_npc_id));
}

/// The baked turns of one npc, in order, with no gaps. Undefined entries are dropped so a missing turn 2 does not
/// shift turn 3 into its place.
function pp_talk_npc_rows(_npc_id) {
    var _out = [];
    var _bake_npc = pp_talk_bake_npc();
    var _id = string(_npc_id);
    if (!variable_struct_exists(_bake_npc, _id)) return _out;
    var _turns = _bake_npc[$ _id];
    for (var i = 0; i < array_length(_turns); i++) {
        if (is_undefined(_turns[i])) continue;
        array_push(_out, _turns[i]);
    }
    return _out;
}

/// Open the baked conversation for one npc as a box in the shape pp_dialogue draws, so pp_overworld_step's existing
/// dialogue branch drives it with no second stepper and no second box. One page per baked turn, one hint per page.
/// Returns undefined when this npc has no baked row, which is how the actor's own authored dialogue keeps the floor.
function pp_talk_npc_open(_npc_id, _name) {
    var _rows = pp_talk_npc_rows(_npc_id);
    if (array_length(_rows) == 0) return undefined;

    var _pages = [];
    var _units = [];
    var _hints = [];
    var _speaker = string_lower(string(_name));
    for (var i = 0; i < array_length(_rows); i++) {
        var _lines = pp_talk_narration(_rows[i].text);
        var _rowset = [];
        for (var j = 0; j < array_length(_lines); j++) {
            var _wrapped = pp_dialogue_rows(_lines[j]);
            for (var w = 0; w < array_length(_wrapped); w++) array_push(_rowset, _wrapped[w]);
        }
        array_push(_pages, { speaker: _speaker, rows: _rowset });
        array_push(_units, pp_dialogue_page_unit(_rowset));
        array_push(_hints, _rows[i].hint);
    }

    return {
        id: "meta_bake:npc/" + string(_npc_id),
        speaker: _speaker,
        pages: _pages,
        sets: [],
        choices: [],
        cursor: 0,
        reveal: pp_text_reveal_begin(_units, _speaker, false),
        closed: false,
        hints: _hints,
        baked: true
    };
}

/// The hint of the page a baked box is on, or "" for a box that carries none.
function pp_talk_npc_hint(_d) {
    if (is_undefined(_d) || !is_struct(_d)) return "";
    if (!variable_struct_exists(_d, "hints") || !is_array(_d.hints)) return "";
    var _page = _d.reveal.unit;
    if (_page < 0 || _page >= array_length(_d.hints)) return "";
    return _d.hints[_page];
}

/// The open talk target for one actor: the bake when it has a row for this npc, the actor's own dialogue otherwise.
/// The caller passes the actor and the map id, so the same npc can read differently in two rooms once the bake grows
/// a place key; today the bake carries one voice per npc and the place is an audit field on the row.
function pp_talk_actor_open(_actor, _world) {
    var _id = "";
    if (is_struct(_actor) && variable_struct_exists(_actor, "name")) _id = string(_actor.name);
    if (_id != "") {
        var _baked = pp_talk_npc_open(_id, _id);
        if (!is_undefined(_baked)) return _baked;
    }
    if (is_struct(_actor) && variable_struct_exists(_actor, "dialogue") && string(_actor.dialogue) != "") {
        return pp_dialogue_open(_actor.dialogue);
    }
    return undefined;
}
