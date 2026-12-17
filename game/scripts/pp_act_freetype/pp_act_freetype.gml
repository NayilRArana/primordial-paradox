/// pp_act_freetype: offline free type ACT engine (team G3, 2026-12-17).
/// Battle ACT then "Type..." lets the player type anything. This module understands the line offline (no LLM,
/// no network): normalise, spelling correction by edit distance, TF-IDF word and character n gram logistic
/// weights exported by tools\act_nlu\train.py to encounters\act\_nlu_weights.json, action versus talk detection,
/// entity matching, lexicon sentiment, a per character reply bot with short memory and bounded mercy. The
/// maths mirrors tools\act_nlu\test_parity.py line for line. Entry point fixed by the shared contract:
/// scr_act_freetype_open(enemy_id, actor). G2A calls that from the battle menu; nothing here edits battle code.
/// Result contract: global.pp_act_freetype_result is set the moment a line is submitted, with fields submitted,
/// cancelled, enemy_id, actor, raw_text, corrected_text, intent, confidence, kind, sentiment, entities (array of
/// names), matched_act_id, low_confidence, mercy_delta, mercy_after, echo_line, reply_line, greentext (bool).

#macro PP_ACT_FT_MAX_LEN 60
#macro PP_ACT_FT_SHOW_STEPS 400

/// Cheap deterministic hash (same shape as the encounter fallback rule): fnv style over characters.
function pp_act_ft_hash(_text) {
    var _h = 2166136261;
    var _s = string(_text);
    for (var i = 1; i <= string_length(_s); i++) {
        _h = ((_h * 16777619) + ord(string_char_at(_s, i))) mod 4294967296;
    }
    return _h;
}

/// ---------------------------------------------------------------- weights and act data (cached globals)

function pp_act_ft_model() {
    if (variable_global_exists("pp_act_ft_model_cache") && !is_undefined(global.pp_act_ft_model_cache)) {
        return global.pp_act_ft_model_cache;
    }
    var _doc = pp_data_json("encounters/act/_nlu_weights.json");
    if (is_undefined(_doc)) {
        global.pp_act_ft_model_cache = {
            loaded: false, classes: ["chat"], vocab_index: {}, idf: [], weights: [[0]], bias: [0],
            threshold: 0.45, lexicon: [], lexicon_set: {}, sentiment: {}, mercy_base: {}, action_verbs: [],
            entities: [], party: ["zander", "percy", "hadrian", "konrad"]
        };
        return global.pp_act_ft_model_cache;
    }
    var _vmap = {};
    var _vocab = _doc.vocab;
    for (var i = 0; i < array_length(_vocab); i++) _vmap[$ _vocab[i]] = i;
    var _lexset = {};
    for (var j = 0; j < array_length(_doc.lexicon); j++) _lexset[$ _doc.lexicon[j]] = true;
    global.pp_act_ft_model_cache = {
        loaded: true,
        classes: _doc.classes,
        vocab_index: _vmap,
        idf: _doc.idf,
        weights: _doc.weights,
        bias: _doc.bias,
        threshold: _doc.confidence_threshold,
        lexicon: _doc.lexicon,
        lexicon_set: _lexset,
        sentiment: _doc.sentiment,
        mercy_base: _doc.mercy_base,
        action_verbs: _doc.action_verbs,
        entities: _doc.entities,
        party: ["zander", "percy", "hadrian", "konrad"]
    };
    return global.pp_act_ft_model_cache;
}

/// Load one enemy act file by id from encounters\act\<id>.json, cached. Missing file degrades to a minimal
/// struct with the shared fallback lines so a battle never breaks on a not yet landed G2B file.
function pp_act_ft_act(_enemy_id) {
    var _id = string(_enemy_id);
    if (!variable_global_exists("pp_act_ft_acts")) global.pp_act_ft_acts = {};
    if (variable_struct_exists(global.pp_act_ft_acts, _id)) return global.pp_act_ft_acts[$ _id];
    var _doc = pp_data_json("encounters/act/" + _id + ".json");
    if (is_undefined(_doc)) {
        _doc = {
            enemy_id: _id, name: _id, mercy_max: 100, acts: [],
            personality: { traits: [], humor: "", speech_style: "" },
            nlu: {
                intents: {}, replies: {},
                fallback: ["Say that plainly, I am listening.", "Hm. Go on then.", "Words noted. Plainly, please."]
            }
        };
    }
    global.pp_act_ft_acts[$ _id] = _doc;
    return _doc;
}

function pp_act_ft_party_doc() {
    if (variable_global_exists("pp_act_ft_party_cache")) return global.pp_act_ft_party_cache;
    var _doc = pp_data_json("encounters/act/_party.json");
    global.pp_act_ft_party_cache = is_undefined(_doc) ? {} : _doc;
    return global.pp_act_ft_party_cache;
}

/// ---------------------------------------------------------------- text primitives

/// Lowercase alphanumeric tokens. Mirror of tools\act_nlu\train.py norm_tokens (minus markers, handled by caller).
function pp_act_ft_tokens(_text) {
    var _s = string_lower(string(_text));
    var _out = [];
    var _cur = "";
    for (var i = 1; i <= string_length(_s); i++) {
        var _ch = string_char_at(_s, i);
        var _o = ord(_ch);
        if ((_o >= 97 && _o <= 122) || (_o >= 48 && _o <= 57) || _ch == "'") {
            _cur += _ch;
        } else if (_cur != "") {
            array_push(_out, _cur);
            _cur = "";
        }
    }
    if (_cur != "") array_push(_out, _cur);
    return _out;
}

function pp_act_ft_trim_markers(_text) {
    var _s = string_trim(string(_text));
    while (string_length(_s) > 0 && (string_char_at(_s, 1) == "\"" || string_char_at(_s, 1) == "'")) {
        _s = string_trim(string_copy(_s, 2, string_length(_s) - 1));
    }
    while (string_length(_s) > 0) {
        var _last = string_char_at(_s, string_length(_s));
        if (_last == "\"" || _last == "'") _s = string_copy(_s, 1, string_length(_s) - 1);
        else break;
    }
    return _s;
}

/// Normalise a typed line: detect greentext and asterisk framing, strip both, tokenise.
/// Returns {raw, body, tokens, greentext, asterisks}.
function pp_act_ft_normalise(_text) {
    var _raw = string(_text);
    var _s = string_trim(_raw);
    var _greentext = string_length(_s) > 0 && string_char_at(_s, 1) == ">";
    var _asterisks = string_length(_s) > 0 && string_char_at(_s, 1) == "*";
    if (_greentext) _s = string_trim(string_copy(_s, 2, string_length(_s) - 1));
    if (_asterisks) {
        _s = string_trim(_s);
        while (string_length(_s) > 0 && string_char_at(_s, 1) == "*") _s = string_copy(_s, 2, string_length(_s) - 1);
        while (string_length(_s) > 0 && string_char_at(_s, string_length(_s)) == "*") _s = string_copy(_s, 1, string_length(_s) - 1);
        _s = string_trim(_s);
    }
    _s = pp_act_ft_trim_markers(_s);
    return { raw: _raw, body: _s, tokens: pp_act_ft_tokens(_s), greentext: _greentext, asterisks: _asterisks };
}

function pp_act_ft_levenshtein(_a, _b) {
    var _la = string_length(_a);
    var _lb = string_length(_b);
    if (_la == 0) return _lb;
    if (_lb == 0) return _la;
    var _prev = [];
    var _cur = [];
    for (var j = 0; j <= _lb; j++) array_push(_prev, j);
    for (var i = 1; i <= _la; i++) {
        array_push(_cur, i);
        var _ca = string_char_at(_a, i);
        for (var j2 = 1; j2 <= _lb; j2++) {
            var _cost = (_ca == string_char_at(_b, j2)) ? 0 : 1;
            var _v = min(_prev[j2] + 1, _cur[j2 - 1] + 1);
            array_push(_cur, min(_v, _prev[j2 - 1] + _cost));
        }
        _prev = _cur;
        _cur = [];
    }
    return _prev[_lb];
}

/// Spelling correction by edit distance against the exported lexicon (enemy and party names, nlu keywords,
/// sentiment words, template vocabulary). Tie break: smaller edit distance, then lexicographically smaller word.
/// Mirror of train.py spell_correct.
function pp_act_ft_spellcorrect(_tokens, _model) {
    var _out = [];
    var _lex = _model.lexicon;
    var _lexset = _model.lexicon_set;
    for (var i = 0; i < array_length(_tokens); i++) {
        var _tok = _tokens[i];
        if (string_length(_tok) < 4 || variable_struct_exists(_lexset, _tok)) {
            array_push(_out, _tok);
            continue;
        }
        var _best = _tok;
        var _bestd = 3;
        for (var j = 0; j < array_length(_lex); j++) {
            var _cand = _lex[j];
            if (abs(string_length(_cand) - string_length(_tok)) > 2) continue;
            var _d = pp_act_ft_levenshtein(_tok, _cand);
            if (_d < _bestd || (_d == _bestd && _cand < _best)) {
                _best = _cand;
                _bestd = _d;
            }
        }
        var _limit = (string_length(_tok) <= 5) ? 1 : 2;
        array_push(_out, (_bestd <= _limit) ? _best : _tok);
    }
    return _out;
}

function pp_act_ft_join(_tokens) {
    var _s = "";
    for (var i = 0; i < array_length(_tokens); i++) {
        if (i > 0) _s += " ";
        _s += _tokens[i];
    }
    return _s;
}

function pp_act_ft_token_in(_tok, _list) {
    for (var i = 0; i < array_length(_list); i++) if (_list[i] == _tok) return true;
    return false;
}

/// ---------------------------------------------------------------- classification

/// Feature counts: word unigrams and bigrams plus character 3-5 grams per token (padded with < >).
/// A leading greentext frame "be <party>" is dropped (story framing, not intent). Mirror of train.py features_for.
/// Returns {names: [...], counts: [...]}.
function pp_act_ft_features(_tokens, _party) {
    var _toks = [];
    var _start = 0;
    if (array_length(_tokens) >= 2 && _tokens[0] == "be" && pp_act_ft_token_in(_tokens[1], _party)) _start = 2;
    for (var i = _start; i < array_length(_tokens); i++) array_push(_toks, _tokens[i]);
    var _names = [];
    var _counts = [];
    for (var i = 0; i < array_length(_toks); i++) pp_act_ft_feat_add(_names, _counts, "w:" + _toks[i]);
    for (var i = 0; i + 1 < array_length(_toks); i++) pp_act_ft_feat_add(_names, _counts, "b:" + _toks[i] + " " + _toks[i + 1]);
    for (var i = 0; i < array_length(_toks); i++) {
        var _padded = "<" + _toks[i] + ">";
        var _lp = string_length(_padded);
        for (var _n = 3; _n <= 5; _n++) {
            for (var _p = 1; _p + _n - 1 <= _lp; _p++) {
                pp_act_ft_feat_add(_names, _counts, "c:" + string_copy(_padded, _p, _n));
            }
        }
    }
    return { names: _names, counts: _counts };
}

function pp_act_ft_feat_add(_names, _counts, _feat) {
    for (var i = 0; i < array_length(_names); i++) {
        if (_names[i] == _feat) {
            _counts[@ i] += 1;
            return;
        }
    }
    array_push(_names, _feat);
    array_push(_counts, 1);
}

/// Score the exported logistic weights. Returns {intent, confidence, scores}.
/// Mirror of test_parity.py Scoring.classify (tf 1+ln(count), times idf, L2 normalised, dot plus bias, softmax).
function pp_act_ft_score(_corrected_tokens, _model) {
    var _feats = pp_act_ft_features(_corrected_tokens, _model.party);
    var _idx = [];
    var _val = [];
    var _norm2 = 0;
    for (var i = 0; i < array_length(_feats.names); i++) {
        var _f = _feats.names[i];
        if (!variable_struct_exists(_model.vocab_index, _f)) continue;
        var _j = _model.vocab_index[$ _f];
        var _v = (1 + ln(_feats.counts[i])) * _model.idf[_j];
        array_push(_idx, _j);
        array_push(_val, _v);
        _norm2 += _v * _v;
    }
    var _norm = (_norm2 > 0) ? sqrt(_norm2) : 1;
    var _classes = _model.classes;
    var _scores = [];
    var _best = 0;
    var _best_score = -1000000000;
    for (var c = 0; c < array_length(_classes); c++) {
        var _row = _model.weights[c];
        var _s = _model.bias[c];
        for (var k = 0; k < array_length(_idx); k++) _s += _row[_idx[k]] * (_val[k] / _norm);
        array_push(_scores, _s);
        if (_s > _best_score) {
            _best_score = _s;
            _best = c;
        }
    }
    var _mx = _scores[_best];
    var _sum = 0;
    var _exps = [];
    for (var c = 0; c < array_length(_scores); c++) {
        var _e = exp(_scores[c] - _mx);
        array_push(_exps, _e);
        _sum += _e;
    }
    return {
        intent: _classes[_best],
        confidence: (_sum > 0) ? _exps[_best] / _sum : 0,
        scores: _scores
    };
}

/// Action versus talk. Leading asterisks or greentext mean action; then a verb in verb position
/// (first token, or second after a subject such as a party name, he, she, it, or I) means action;
/// I plus an action verb in the first three following tokens means action; act intents that are
/// inherently physical (offer, sing, dance, pat) read as action. Mirror of test_parity.py kind.
function pp_act_ft_kind(_tokens, _norm, _intent, _model, _enemy_name) {
    if (_norm.asterisks || _norm.greentext) return "action";
    if (array_length(_tokens) == 0) return "talk";
    var _verbs = _model.action_verbs;
    var _subjects = ["zander", "percy", "hadrian", "konrad", "he", "she", "it", "the", "i"];
    var _first = _tokens[0];
    var _verb = _first;
    if (array_length(_tokens) > 1 && pp_act_ft_token_in(_first, _subjects)) _verb = _tokens[1];
    if (pp_act_ft_token_in(_verb, _verbs)) return "action";
    if (_first == "i") {
        for (var i = 1; i < min(4, array_length(_tokens)); i++) {
            if (pp_act_ft_token_in(_tokens[i], _verbs)) return "action";
        }
    }
    if (_intent == "offer_food" || _intent == "offer_item" || _intent == "music" || _intent == "dance" || _intent == "pet") return "action";
    return "talk";
}

/// Lexicon sentiment in [-1, 1]: sum of word weights over corrected tokens, halved and clamped.
function pp_act_ft_sentiment(_tokens, _model) {
    var _sum = 0;
    for (var i = 0; i < array_length(_tokens); i++) {
        if (variable_struct_exists(_model.sentiment, _tokens[i])) _sum += _model.sentiment[$ _tokens[i]];
    }
    return clamp(_sum / 2, -1, 1);
}

/// Entity matching against the exported entity lexicon (party names, enemy names, item names).
/// Match is a case-insensitive substring over the corrected text, longest names first.
function pp_act_ft_entities(_corrected_text, _model) {
    var _hits = [];
    var _best = [];
    var _ents = _model.entities;
    for (var i = 0; i < array_length(_ents); i++) {
        var _name = string(_ents[i].name);
        if (_name == "") continue;
        if (string_pos(string_lower(_name), _corrected_text) > 0) {
            array_push(_hits, { name: _name, kind: string(_ents[i].kind), id: string(_ents[i].id) });
        }
    }
    // Longest first so "Woolhouse Rat" wins over "Rat" style short names in slot filling.
    for (var a = 0; a < array_length(_hits); a++) {
        var _mi = a;
        for (var b = a + 1; b < array_length(_hits); b++) {
            if (string_length(_hits[b].name) > string_length(_hits[_mi].name)) _mi = b;
        }
        if (_mi != a) {
            var _tmp = _hits[a];
            _hits[@ a] = _hits[_mi];
            _hits[@ _mi] = _tmp;
        }
    }
    return _hits;
}

/// ---------------------------------------------------------------- per character bot

function pp_act_ft_bots_init() {
    if (!variable_global_exists("pp_act_ft_bots")) global.pp_act_ft_bots = {};
}

/// One bot per enemy per battle: mercy, last 3 player intents, last reply line, seeded rng, markov cache.
function pp_act_ft_bot(_enemy_id, _seed) {
    pp_act_ft_bots_init();
    var _id = string(_enemy_id);
    if (variable_struct_exists(global.pp_act_ft_bots, _id)) return global.pp_act_ft_bots[$ _id];
    var _bot = {
        enemy_id: _id,
        mercy: 0,
        last_intents: [],
        last_reply: "",
        rng: pp_rng_new(_seed),
        markov: undefined,
        markov_built_for: ""
    };
    global.pp_act_ft_bots[$ _id] = _bot;
    return _bot;
}

/// Forget one enemy bot (new battle). G2A may call this when a battle starts.
function scr_act_freetype_reset(_enemy_id) {
    pp_act_ft_bots_init();
    var _id = string(_enemy_id);
    if (variable_struct_exists(global.pp_act_ft_bots, _id)) variable_struct_remove(global.pp_act_ft_bots, _id);
}

function pp_act_ft_actor_name(_actor) {
    switch (string_lower(string(_actor))) {
        case "percy": return "Percy";
        case "hadrian": return "Hadrian";
        case "konrad": return "Konrad";
        case "zander": return "Zander";
    }
    return "Zander";
}

function pp_act_ft_fill_slots(_line, _player_name, _enemy_name, _item_name) {
    var _s = string(_line);
    _s = string_replace_all(_s, "{player}", _player_name);
    _s = string_replace_all(_s, "{actor}", _player_name);
    _s = string_replace_all(_s, "{enemy}", _enemy_name);
    _s = string_replace_all(_s, "{item}", (_item_name != "") ? _item_name : "it");
    _s = string_replace_all(_s, "{name}", _enemy_name);
    return _s;
}

/// Weighted pick with no immediate repeat. Weights are uniform here (bank lines carry no weights in the
/// contract); the seeded pp_rng stream makes a replay deterministic.
function pp_act_ft_pick(_bot, _pool) {
    if (!is_array(_pool) || array_length(_pool) == 0) return "";
    if (array_length(_pool) == 1) return string(_pool[0]);
    var _guard = 0;
    var _choice = string(_pool[0]);
    while (_guard < 8) {
        _choice = string(_pool[pp_rng_int(_bot.rng, 0, array_length(_pool) - 1)]);
        if (_choice != _bot.last_reply) break;
        _guard += 1;
    }
    return _choice;
}

/// Word bigram model over one character's own bank lines, for variety only.
function pp_act_ft_markov_build(_bot, _act) {
    if (!is_undefined(_bot.markov) && _bot.markov_built_for == _bot.enemy_id) return _bot.markov;
    var _map = {};
    var _lines = [];
    if (is_struct(_act) && variable_struct_exists(_act, "acts") && is_array(_act.acts)) {
        for (var i = 0; i < array_length(_act.acts); i++) {
            var _r = _act.acts[i].enemy_reply;
            for (var j = 0; j < array_length(_r); j++) array_push(_lines, string(_r[j]));
        }
    }
    if (is_struct(_act) && variable_struct_exists(_act, "nlu") && variable_struct_exists(_act.nlu, "replies")) {
        var _names = variable_struct_get_names(_act.nlu.replies);
        for (var i = 0; i < array_length(_names); i++) {
            var _bank = _act.nlu.replies[$ _names[i]];
            for (var j = 0; j < array_length(_bank); j++) array_push(_lines, string(_bank[j]));
        }
    }
    for (var i = 0; i < array_length(_lines); i++) {
        var _words = pp_act_ft_words_keep_punct(_lines[i]);
        for (var w = 0; w + 1 < array_length(_words); w++) {
            var _key = string_lower(_words[w]);
            if (!variable_struct_exists(_map, _key)) _map[$ _key] = [];
            array_push(_map[$ _key], _words[w + 1]);
        }
    }
    _bot.markov = _map;
    _bot.markov_built_for = _bot.enemy_id;
    return _map;
}

function pp_act_ft_words_keep_punct(_text) {
    var _s = string(_text);
    var _out = [];
    var _cur = "";
    for (var i = 1; i <= string_length(_s); i++) {
        var _ch = string_char_at(_s, i);
        if (_ch == " ") {
            if (_cur != "") {
                array_push(_out, _cur);
                _cur = "";
            }
        } else {
            _cur += _ch;
        }
    }
    if (_cur != "") array_push(_out, _cur);
    return _out;
}

/// Generate a short line from the character's own words. Returns "" unless the result is at least 3 words,
/// ends in sentence punctuation taken from the bank, stays under 9 words, and never repeats a word 3 times
/// running. Caller falls back to a bank line on "".
function pp_act_ft_markov_line(_bot, _seed_line) {
    var _map = _bot.markov;
    if (is_undefined(_map)) return "";
    var _words = pp_act_ft_words_keep_punct(_seed_line);
    if (array_length(_words) < 2) return "";
    var _out = [_words[0], _words[1]];
    var _guard = 0;
    while (array_length(_out) < 9 && _guard < 12) {
        _guard += 1;
        var _lastw = _out[array_length(_out) - 1];
        var _tail = string_char_at(_lastw, string_length(_lastw));
        if (_tail == "." || _tail == "!" || _tail == "?") break;
        var _key = string_lower(_lastw);
        if (!variable_struct_exists(_map, _key)) break;
        var _nexts = _map[$ _key];
        if (array_length(_nexts) == 0) break;
        var _next = string(_nexts[pp_rng_int(_bot.rng, 0, array_length(_nexts) - 1)]);
        var _run = 0;
        for (var i = array_length(_out) - 1; i >= 0 && _out[i] == _next; i--) _run += 1;
        if (_run >= 2) break;
        array_push(_out, _next);
    }
    if (array_length(_out) < 3) return "";
    var _end = string_char_at(_out[array_length(_out) - 1], string_length(_out[array_length(_out) - 1]));
    if (_end != "." && _end != "!" && _end != "?") return "";
    var _line = pp_act_ft_join(_out);
    return pp_act_ft_cap_first(_line);
}

/// Closest act by keyword overlap: act id and label tokens, player_text tokens, and the nlu keywords
/// filed under the act id. Edit distance 1 token matches count half. Returns the act struct or undefined.
function pp_act_ft_closest_act(_act, _intent, _corrected_tokens) {
    if (!is_struct(_act) || !variable_struct_exists(_act, "acts") || !is_array(_act.acts)) return undefined;
    var _best = undefined;
    var _best_score = 0;
    for (var i = 0; i < array_length(_act.acts); i++) {
        var _a = _act.acts[i];
        var _hay = string(_a.id) + " " + string(_a.label) + " " + string(_a.player_text);
        if (is_struct(_act) && variable_struct_exists(_act, "nlu") && variable_struct_exists(_act.nlu, "intents")
            && variable_struct_exists(_act.nlu.intents, string(_a.id))) {
            var _kws = _act.nlu.intents[$ string(_a.id)];
            for (var k = 0; k < array_length(_kws); k++) _hay += " " + string(_kws[k]);
        }
        var _hay_tokens = pp_act_ft_tokens(_hay);
        var _score = 0;
        if (string_lower(string(_a.id)) == string_lower(_intent)) _score += 4;
        for (var t = 0; t < array_length(_corrected_tokens); t++) {
            var _tok = _corrected_tokens[t];
            if (pp_act_ft_token_in(_tok, _hay_tokens)) {
                _score += 1;
            } else if (string_length(_tok) >= 5) {
                for (var h = 0; h < array_length(_hay_tokens); h++) {
                    if (abs(string_length(_hay_tokens[h]) - string_length(_tok)) <= 1
                        && pp_act_ft_levenshtein(_tok, _hay_tokens[h]) <= 1) {
                        _score += 0.5;
                        break;
                    }
                }
            }
        }
        if (_score > _best_score) {
            _best_score = _score;
            _best = _a;
        }
    }
    return _best;
}

/// A party member reacting in voice, for when G2A wants a reaction line. Uses encounters\act\_party.json
/// when present; otherwise short built-in voice lines. Returns "" most of the time (crate checked by caller).
function pp_act_ft_party_line(_actor_id, _intent, _bot) {
    var _doc = pp_act_ft_party_doc();
    var _id = string_lower(string(_actor_id));
    var _voice = "";
    if (is_struct(_doc) && variable_struct_exists(_doc, _id) && variable_struct_exists(_doc[$ _id], "voice")) {
        _voice = string(_doc[$ _id].voice);
    }
    if (_voice == "") return "";
    // The party file carries voice, not lines, so a reaction only speaks when the file also carries lines.
    if (!variable_struct_exists(_doc[$ _id], "reaction_lines")) return "";
    return pp_act_ft_pick(_bot, _doc[$ _id].reaction_lines);
}

/// ---------------------------------------------------------------- echo formatting

function pp_act_ft_words(_text) {
    var _s = string_trim(string(_text));
    var _out = [];
    var _cur = "";
    for (var i = 1; i <= string_length(_s); i++) {
        var _ch = string_char_at(_s, i);
        if (_ch == " ") {
            if (_cur != "") {
                array_push(_out, _cur);
                _cur = "";
            }
        } else {
            _cur += _ch;
        }
    }
    if (_cur != "") array_push(_out, _cur);
    return _out;
}

function pp_act_ft_lower_first(_text) {
    var _s = string(_text);
    if (string_length(_s) == 0) return _s;
    var _f = string_char_at(_s, 1);
    var _lo = string_lower(_f);
    if (_f == string_upper(_f) && _f != _lo) return _lo + string_copy(_s, 2, string_length(_s) - 1);
    return _s;
}

function pp_act_ft_cap_first(_text) {
    var _s = string(_text);
    if (string_length(_s) == 0) return _s;
    return string_upper(string_copy(_s, 1, 1)) + string_copy(_s, 2, string_length(_s) - 1);
}

/// The echoed player line. Greentext input comes back as greentext (">be Zander ...", the frame kept or
/// supplied). Actions come back wrapped in asterisks with the actor named. Talk comes back chat room style.
function pp_act_ft_echo(_norm, _kind, _actor_name) {
    var _body = string_trim(_norm.body);
    if (_norm.greentext) {
        var _words = pp_act_ft_words(_body);
        var _party = ["zander", "percy", "hadrian", "konrad"];
        if (array_length(_words) >= 2 && string_lower(_words[0]) == "be" && pp_act_ft_token_in(string_lower(_words[1]), _party)) {
            var _who = pp_act_ft_cap_first(string_lower(_words[1]));
            var _rest = "";
            for (var i = 2; i < array_length(_words); i++) _rest += ((i > 2) ? " " : "") + _words[i];
            return ">be " + _who + ((_rest != "") ? " " + pp_act_ft_lower_first(_rest) : "");
        }
        if (array_length(_words) >= 1 && string_lower(_words[0]) == "be") {
            var _rest2 = "";
            for (var i2 = 1; i2 < array_length(_words); i2++) _rest2 += ((i2 > 1) ? " " : "") + _words[i2];
            return ">be " + _actor_name + ((_rest2 != "") ? " " + pp_act_ft_lower_first(_rest2) : "");
        }
        return ">be " + _actor_name + ((_body != "") ? " " + pp_act_ft_lower_first(_body) : "");
    }
    if (_kind == "action") {
        var _b = _body;
        var _words2 = pp_act_ft_words(_b);
        var _named = false;
        if (array_length(_words2) > 0) {
            var _w0 = string_lower(_words2[0]);
            var _party2 = ["zander", "percy", "hadrian", "konrad", "the", "he", "she", "it"];
            if (pp_act_ft_token_in(_w0, _party2) || _w0 == string_lower(_actor_name)) _named = true;
        }
        if (!_named) _b = _actor_name + " " + pp_act_ft_lower_first(_b);
        return "*" + pp_act_ft_cap_first(_b) + "*";
    }
    return _actor_name + ": " + _body;
}

/// ---------------------------------------------------------------- the submit path (pure, no UI)

/// Understand one typed line and answer in character. Sets global.pp_act_freetype_result and returns it.
/// enemy_id and actor are the contract strings (actor: zander|percy|hadrian|konrad|any).
function scr_act_freetype_submit(_enemy_id, _actor, _raw_text) {
    var _model = pp_act_ft_model();
    var _act = pp_act_ft_act(_enemy_id);
    var _enemy_name = (is_struct(_act) && variable_struct_exists(_act, "name")) ? string(_act.name) : string(_enemy_id);
    var _actor_name = pp_act_ft_actor_name(_actor);
    var _norm = pp_act_ft_normalise(_raw_text);
    var _corrected_tokens = pp_act_ft_spellcorrect(_norm.tokens, _model);
    var _corrected_text = pp_act_ft_join(_corrected_tokens);
    var _scored = pp_act_ft_score(_corrected_tokens, _model);
    var _intent = _scored.intent;
    var _confidence = _scored.confidence;
    var _kind = pp_act_ft_kind(_corrected_tokens, _norm, _intent, _model, _enemy_name);
    var _sentiment = pp_act_ft_sentiment(_corrected_tokens, _model);
    var _entities = pp_act_ft_entities(_corrected_text, _model);
    var _entity_names = [];
    var _item_name = "";
    for (var i = 0; i < array_length(_entities); i++) {
        array_push(_entity_names, _entities[i].name);
        if (_entities[i].kind == "item" && _item_name == "") _item_name = _entities[i].name;
    }

    var _seed = pp_act_ft_hash(string(_enemy_id)) + floor(_model.threshold * 1000);
    var _bot = pp_act_ft_bot(string(_enemy_id), _seed);
    var _mercy_max = (is_struct(_act) && variable_struct_exists(_act, "mercy_max")) ? clamp(floor(_act.mercy_max), 1, 100) : 100;

    var _is_repeat = pp_act_ft_token_in(_intent, _bot.last_intents);
    var _insult_before = pp_act_ft_token_in("insult", _bot.last_intents);
    var _apology_after_insult = (_intent == "apologise" && _insult_before);

    var _low = (_confidence < _model.threshold);
    var _matched = undefined;
    var _reply_pool = undefined;
    var _mercy_base_val = 2;
    if (variable_struct_exists(_model.mercy_base, _intent)) _mercy_base_val = _model.mercy_base[$ _intent];

    var _nlu_replies = (is_struct(_act) && variable_struct_exists(_act, "nlu") && variable_struct_exists(_act.nlu, "replies")) ? _act.nlu.replies : {};
    var _nlu_intents = (is_struct(_act) && variable_struct_exists(_act, "nlu") && variable_struct_exists(_act.nlu, "intents")) ? _act.nlu.intents : {};
    var _act_by_id = undefined;
    if (is_struct(_act) && variable_struct_exists(_act, "acts") && is_array(_act.acts)) {
        for (var i = 0; i < array_length(_act.acts); i++) {
            if (string(_act.acts[i].id) == _intent) _act_by_id = _act.acts[i];
        }
    }

    if (!_low && !is_undefined(_act_by_id)) {
        _matched = _act_by_id;
        _reply_pool = _act_by_id.enemy_reply;
        _mercy_base_val = floor(_act_by_id.mercy);
    } else if (_is_repeat && variable_struct_exists(_nlu_replies, "repeat_" + _intent)) {
        _reply_pool = _nlu_replies[$ "repeat_" + _intent];
    } else if (_apology_after_insult && variable_struct_exists(_nlu_replies, "apology_after_insult")) {
        _reply_pool = _nlu_replies.apology_after_insult;
    } else if (!_low && variable_struct_exists(_nlu_replies, _intent)) {
        _reply_pool = _nlu_replies[$ _intent];
    } else if (!_low && variable_struct_exists(_nlu_intents, _intent) && variable_struct_exists(_nlu_replies, _intent)) {
        _reply_pool = _nlu_replies[$ _intent];
    } else {
        // Under threshold, or an intent this enemy has no bank for: closest act by keyword overlap.
        var _closest = pp_act_ft_closest_act(_act, _intent, _corrected_tokens);
        if (!is_undefined(_closest)) {
            _matched = _closest;
            _reply_pool = _closest.enemy_reply;
            if (_low) _mercy_base_val = floor(_closest.mercy);
        } else if (variable_struct_exists(_nlu_replies, _intent)) {
            _reply_pool = _nlu_replies[$ _intent];
        }
    }
    if (is_undefined(_reply_pool) || !is_array(_reply_pool) || array_length(_reply_pool) == 0) {
        if (_is_repeat && variable_struct_exists(_nlu_replies, "repeat")) {
            _reply_pool = _nlu_replies.repeat;
        } else if (is_struct(_act) && variable_struct_exists(_act, "nlu") && is_array(_act.nlu.fallback)) {
            _reply_pool = _act.nlu.fallback;
        } else {
            _reply_pool = ["Say that plainly, I am listening."];
        }
    }

    // Mercy: act or intent base plus sentiment, repeat positives halved, apology after insult bonus.
    var _delta = _mercy_base_val + round(_sentiment * 6);
    if (_is_repeat && _delta > 0) _delta = floor(_delta / 2);
    if (_apology_after_insult) _delta += 4;
    _delta = clamp(_delta, -15, 15);
    _bot.mercy = clamp(_bot.mercy + _delta, 0, _mercy_max);

    // Reply pick: seeded, no immediate repeat; markov variety only from the character's own bank lines.
    pp_act_ft_markov_build(_bot, _act);
    var _reply = pp_act_ft_pick(_bot, _reply_pool);
    if (array_length(_reply_pool) >= 3 && pp_rng_chance(_bot.rng, 0.2)) {
        var _mk = pp_act_ft_markov_line(_bot, _reply);
        if (_mk != "") _reply = _mk;
    }
    _reply = pp_act_ft_fill_slots(_reply, _actor_name, _enemy_name, _item_name);
    _bot.last_reply = _reply;

    array_push(_bot.last_intents, _intent);
    while (array_length(_bot.last_intents) > 3) array_delete(_bot.last_intents, 0, 1);

    var _result = {
        submitted: true,
        cancelled: false,
        enemy_id: string(_enemy_id),
        actor: string_lower(string(_actor)),
        actor_name: _actor_name,
        enemy_name: _enemy_name,
        raw_text: string(_raw_text),
        corrected_text: _corrected_text,
        intent: _intent,
        confidence: _confidence,
        kind: _kind,
        sentiment: _sentiment,
        entities: _entity_names,
        matched_act_id: is_undefined(_matched) ? "" : string(_matched.id),
        matched_act_label: is_undefined(_matched) ? "" : string(_matched.label),
        low_confidence: _low,
        is_repeat: _is_repeat,
        mercy_delta: _delta,
        mercy_before: _bot.mercy - _delta,
        mercy_after: _bot.mercy,
        mercy_max: _mercy_max,
        echo_line: pp_act_ft_echo(_norm, _kind, _actor_name),
        reply_line: _reply,
        greentext: _norm.greentext,
        last_intents: _bot.last_intents
    };
    global.pp_act_freetype_result = _result;
    return _result;
}

/// ---------------------------------------------------------------- input UI

/// Begin a typing session (called by the object Create event from scr_act_freetype_open).
function pp_act_ft_ui_begin(_enemy_id, _actor) {
    keyboard_string = "";
    global.pp_act_ft_ui = {
        active: true,
        done: false,
        phase: "typing",
        enemy_id: string(_enemy_id),
        actor: string(_actor),
        text: "",
        show_steps: 0,
        result: undefined
    };
    return global.pp_act_ft_ui;
}

/// The fixed entry point. G2A calls scr_act_freetype_open(enemy_id, actor) when the player picks
/// ACT then "Type...". Creates the input object; the result lands in global.pp_act_freetype_result.
function scr_act_freetype_open(_enemy_id, _actor) {
    global.pp_act_ft_pending = { enemy_id: string(_enemy_id), actor: string(_actor) };
    if (instance_exists(obj_pp_act_freetype)) instance_destroy(obj_pp_act_freetype);
    instance_create_depth(0, 0, -9999, obj_pp_act_freetype);
    return global.pp_act_ft_ui;
}

/// Alias with the house pp_ prefix.
function pp_act_freetype_open(_enemy_id, _actor) {
    return scr_act_freetype_open(_enemy_id, _actor);
}

/// One UI step, called from obj_pp_act_freetype Step. keyboard_string is the typed text (native and HTML5);
/// Enter submits, Escape cancels. After submit the echo and reply hold on screen until confirm or two
/// seconds of steps, so a player can read them; the result struct is already set at submit time.
function pp_act_ft_ui_step() {
    if (!variable_global_exists("pp_act_ft_ui") || is_undefined(global.pp_act_ft_ui)) return undefined;
    var _ui = global.pp_act_ft_ui;
    if (!_ui.active) return _ui;
    if (_ui.phase == "typing") {
        var _typed = string_replace_all(string_replace_all(keyboard_string, chr(13), ""), chr(10), "");
        if (string_length(_typed) > PP_ACT_FT_MAX_LEN) {
            _typed = string_copy(_typed, 1, PP_ACT_FT_MAX_LEN);
            keyboard_string = _typed;
        }
        _ui.text = _typed;
        if (keyboard_check_pressed(vk_escape)) {
            keyboard_string = "";
            _ui.active = false;
            _ui.done = true;
            _ui.phase = "done";
            global.pp_act_freetype_result = {
                submitted: false, cancelled: true, enemy_id: _ui.enemy_id, actor: string_lower(_ui.actor),
                raw_text: "", corrected_text: "", intent: "", confidence: 0, kind: "talk", sentiment: 0,
                entities: [], matched_act_id: "", matched_act_label: "", low_confidence: false,
                is_repeat: false, mercy_delta: 0, mercy_before: 0, mercy_after: 0, mercy_max: 100,
                echo_line: "", reply_line: "", greentext: false, last_intents: []
            };
            return _ui;
        }
        if (keyboard_check_pressed(vk_enter) && string_trim(_typed) != "") {
            var _result = scr_act_freetype_submit(_ui.enemy_id, _ui.actor, _typed);
            _ui.result = _result;
            _ui.phase = "showing";
            _ui.show_steps = 0;
            keyboard_string = "";
        }
    } else if (_ui.phase == "showing") {
        _ui.show_steps += 1;
        var _confirm = keyboard_check_pressed(vk_enter) || keyboard_check_pressed(ord("Z"));
        if ((_confirm && _ui.show_steps > 10) || _ui.show_steps >= PP_ACT_FT_SHOW_STEPS) {
            _ui.active = false;
            _ui.done = true;
            _ui.phase = "done";
        }
    }
    return _ui;
}

/// Tint one line of the 8x8 font sheet. The only tinted text in the game: greentext in NES $2A green
/// (#58d854, datafiles\nes_palette.json index 42). The ">" and "<" glyphs are absent from the sheet,
/// so they are drawn as two short lines in the same colour.
function pp_act_ft_draw_tinted(_text, _x, _y, _alpha, _colour) {
    var _info = pp_art_info("spr_pp_font8");
    if (is_undefined(_info)) return 0;
    var _cx = _x;
    var _s = string(_text);
    for (var i = 0; i < string_length(_s); i++) {
        var _ch = string_char_at(_s, i + 1);
        if (_cx + 8 > PP_FRAME_W) break;
        if (_ch == ">" || _ch == "<") {
            var _dir = (_ch == ">") ? 1 : -1;
            draw_set_colour(_colour);
            draw_line_width(_cx + 2 - _dir * 5, _y + 1, _cx + 6, _y + 4, 1);
            draw_line_width(_cx + 6, _y + 4, _cx + 2 - _dir * 5, _y + 7, 1);
            _cx += 8;
            continue;
        }
        var _g = pp_font_glyph_index(_ch);
        if (_g >= 0) draw_sprite_part_ext(_info.sprite, 0, _g * 8, 0, 8, 8, _cx, _y, 1, 1, _colour, _alpha);
        _cx += 8;
    }
    return _cx - _x;
}

/// Keep only characters the font sheet can draw (others become spaces), so typed input never shows holes.
function pp_act_ft_safe_text(_text) {
    var _s = string(_text);
    var _out = "";
    for (var i = 1; i <= string_length(_s); i++) {
        var _ch = string_char_at(_s, i);
        if (_ch == ">" || _ch == "<" || pp_font_glyph_index(_ch) >= 0) _out += _ch;
        else _out += " ";
    }
    return _out;
}

/// Draw the input box over the battle text box area (256 wide frame, box at y 0 to 48 in the director).
/// Monospace feel comes free: every glyph sits in an 8 px cell. Cursor blinks as a solid block.
function pp_act_ft_ui_draw() {
    if (!variable_global_exists("pp_act_ft_ui") || is_undefined(global.pp_act_ft_ui)) return;
    var _ui = global.pp_act_ft_ui;
    if (!_ui.active && _ui.phase != "showing") return;
    var _green = make_colour_rgb(88, 216, 84); // NES $2A #58d854
    draw_set_colour(make_colour_rgb(0, 0, 0));
    draw_rectangle(4, 4, 251, 44, false);
    draw_set_colour(make_colour_rgb(248, 248, 248)); // NES $20
    draw_rectangle(4, 4, 251, 44, true);
    var _cols = 28;
    if (_ui.phase == "typing") {
        pp_font_draw("TYPE SOMETHING", 12, 8, 1);
        pp_font_draw("ENTER OK  ESC BACK", 108, 8, 1);
        var _shown = pp_act_ft_safe_text(_ui.text);
        pp_font_draw(_shown, 12, 24, 1);
        if (floor(current_time / 500) mod 2 == 0) {
            draw_set_colour(make_colour_rgb(248, 248, 248));
            draw_rectangle(12 + string_length(_shown) * 8, 24, 12 + string_length(_shown) * 8 + 7, 31, false);
        }
        pp_font_draw("MAX 60 CHARS", 12, 36, 1);
    } else if (_ui.phase == "showing" && !is_undefined(_ui.result)) {
        var _r = _ui.result;
        var _echo_safe = pp_act_ft_safe_text(_r.echo_line);
        var _echo_rows = pp_font_wrap(_echo_safe, _cols);
        var _y = 7;
        for (var i = 0; i < min(2, array_length(_echo_rows)); i++) {
            if (_r.greentext && i == 0) {
                pp_act_ft_draw_tinted(_echo_rows[i], 12, _y, 1, _green);
            } else {
                pp_font_draw(pp_text_fit(_echo_rows[i], _cols), 12, _y, 1);
            }
            _y += 9;
        }
        var _reply_rows = pp_font_wrap(pp_act_ft_safe_text(_r.reply_line), _cols);
        for (var j = 0; j < min(3, array_length(_reply_rows)); j++) {
            pp_font_draw(pp_text_fit(_reply_rows[j], _cols), 12, _y, 1);
            _y += 9;
        }
        if (_ui.show_steps > 10) pp_font_draw("Z OK", 228, 36, 1);
    }
}

/// Built in smoke check for the integrator: run a few lines through submit and report. Returns a string.
function pp_act_ft_selftest() {
    var _cases = [
        ["gull", "zander", "Hello there"],
        ["gull", "percy", "*Percy offers the gull a chip*"],
        ["gull", "zander", ">be Zander waving hello"],
        ["navy_sailor", "hadrian", "you are a stupid idiot"],
        ["navy_sailor", "hadrian", "sorry about that, forgive me"],
        ["deck_rat", "zander", "hllo, what is your name"]
    ];
    var _out = "";
    for (var i = 0; i < array_length(_cases); i++) {
        var _r = scr_act_freetype_submit(_cases[i][0], _cases[i][1], _cases[i][2]);
        _out += _cases[i][2] + " => intent=" + _r.intent + " kind=" + _r.kind
            + " conf=" + string_format(_r.confidence, 0, 2) + " mercy=" + string(_r.mercy_delta)
            + "/" + string(_r.mercy_after) + " echo=" + _r.echo_line + " reply=" + _r.reply_line + "\n";
    }
    return _out;
}
