/// pp_shop: the shop menu (data\shop.json, global.pp_data.shop). A plain list with a cursor: UP and DOWN move, confirm
/// buys the row under the cursor, cancel leaves. LEFT and RIGHT switch between the BUY list and the SELL list (R2:
/// shops need a sell option). Gold lives on the route ledger (pp_ledger_gold), and a purchase adds the item's data
/// row to ledger.items, the same array the battle's ITEM menu reads.
///
/// HOW TO TRIGGER IT: pp_overworld_step opens the shop when the player confirms on an actor whose id is PP_SHOP_NPC_ID.
/// That actor is a map data edit, not a code edit: add to the actors list of the map the shop's `location` names
/// (shop.json location "town_quay" matches the map id southampton_town_quay by suffix):
///   { "id": "shopkeeper", "x": <tile>, "y": <tile>, "facing": "down", "kind": "clerk", "dialogue": "<any dialogue id>" }
/// `dialogue` is required by the actor loader but is not shown while the shop opens. Until a map carries that actor
/// the shop is reachable only through pp_shop_open(world), which is what a scene or a debug key can call.

#macro PP_SHOP_NPC_ID "shopkeeper"
/// Rows visible at once; the list scrolls when the shop sells more.
#macro PP_SHOP_ROWS 6

/// The shop row for a map id, or undefined. A shop belongs to a map when its `location` is the map id or its tail
/// (shop.json says "town_quay", the map is "southampton_town_quay").
function pp_shop_for_map(_map_id) {
    if (!variable_global_exists("pp_data") || !is_struct(global.pp_data)) return undefined;
    if (!variable_struct_exists(global.pp_data, "shop") || !is_struct(global.pp_data.shop)) return undefined;
    var _shops = global.pp_data.shop.shops;
    if (!is_array(_shops)) return undefined;
    var _id = string(_map_id);
    for (var i = 0; i < array_length(_shops); i++) {
        var _loc = string(_shops[i].location);
        if (_loc == "") continue;
        var _tail_at = string_length(_id) - string_length(_loc) + 1;
        if (_id == _loc || (_tail_at > 1 && string_copy(_id, _tail_at, string_length(_loc)) == _loc)) return _shops[i];
    }
    return undefined;
}

/// A shop row by its id (the dealer's shop has no map location), or undefined.
function pp_shop_by_id(_id) {
    if (!variable_global_exists("pp_data") || !is_struct(global.pp_data) || !variable_struct_exists(global.pp_data, "shop")) return undefined;
    var _shops = global.pp_data.shop.shops;
    for (var i = 0; i < array_length(_shops); i++) {
        if (string(_shops[i].id) == string(_id)) return _shops[i];
    }
    return undefined;
}

/// True when this overworld actor is the shop's keeper.
function pp_shop_actor_is_keeper(_actor) {
    return is_struct(_actor) && variable_struct_exists(_actor, "name") && string(_actor.name) == PP_SHOP_NPC_ID;
}

/// Open the shop for the world's map (or for _shop when given). Returns the shop state, or undefined when this map has
/// no shop. The state sits on _world.shop, which pp_overworld_step and pp_overworld_draw read.
function pp_shop_open(_world, _shop = undefined) {
    if (is_undefined(_shop)) _shop = pp_shop_for_map(_world.map.id);
    if (is_undefined(_shop)) return undefined;
    _world.shop = {
        shop: _shop,
        cursor: 0,
        top: 0,
        mode: 0,
        message: string(_shop.npc_line)
    };
    show_debug_message("PP: shop open, " + string(_shop.id) + ", gold " + string(pp_ledger_gold(global.pp_ledger)));
    return _world.shop;
}

/// The data row for a shop inventory line, or undefined when the item id is not in data\items.json.
function pp_shop_item_row(_line) {
    if (!variable_struct_exists(global.pp_data.item_by_id, _line.item)) return undefined;
    return global.pp_data.item_by_id[$ _line.item];
}

/// How many copies of an item the ledger's bag holds.
function pp_shop_count(_ledger, _item_id) {
    if (!variable_struct_exists(_ledger, "items")) return 0;
    var _n = 0;
    for (var i = 0; i < array_length(_ledger.items); i++) {
        if (_ledger.items[i].id == _item_id) _n += 1;
    }
    return _n;
}

/// Buy one copy of a shop line. Returns "ok", "poor" (not enough gold), "full" (at the item's max_carry), "bag" (the
/// save holds 99 of a kind at most) or "unknown" (the item is not in the items data). Gold moves only on "ok".
function pp_shop_buy(_ledger, _line) {
    var _row = pp_shop_item_row(_line);
    if (is_undefined(_row)) return "unknown";
    if (pp_ledger_gold(_ledger) < _line.price) return "poor";

    // A fresh run has no bag on the ledger yet and the battle falls back to the party's starting items, so the bag is
    // seeded with those first; otherwise the first purchase would replace the starting Salt Salves.
    if (!variable_struct_exists(_ledger, "items")) {
        _ledger.items = pp_battle_start_items(global.pp_data.party.characters[0], _ledger);
    }
    var _have = pp_shop_count(_ledger, _row.id);
    var _cap = variable_struct_exists(_row, "max_carry") ? _row.max_carry : PP_SAVE_MAX_ITEM_COUNT;
    if (_have >= min(_cap, PP_SAVE_MAX_ITEM_COUNT)) return "full";

    pp_ledger_add_gold(_ledger, -_line.price);
    array_push(_ledger.items, _row);
    return "ok";
}

/// Sell one copy of an item the bag holds. _rate_percent is the shop row's sell_rate_percent (50 in data, so a
/// thing bought for 4 gold sells for 2). Returns "ok", "none" (nothing to sell) or "unknown". Gold moves only on "ok".
function pp_shop_sell(_ledger, _item_id, _rate_percent) {
    if (!variable_struct_exists(_ledger, "items")) return "none";
    var _idx = -1;
    for (var i = 0; i < array_length(_ledger.items); i++) {
        if (_ledger.items[i].id == _item_id) { _idx = i; break; }
    }
    if (_idx < 0) return "none";
    var _row = undefined;
    if (variable_global_exists("pp_data") && is_struct(global.pp_data) && variable_struct_exists(global.pp_data, "item_by_id")
        && variable_struct_exists(global.pp_data.item_by_id, _item_id)) {
        _row = global.pp_data.item_by_id[$ _item_id];
    }
    if (is_undefined(_row)) _row = _ledger.items[_idx];
    var _price = 1;
    if (variable_struct_exists(_row, "sell_price")) _price = max(1, _row.sell_price);
    else if (variable_struct_exists(_row, "price")) _price = max(1, floor(_row.price * _rate_percent / 100));
    else if (variable_struct_exists(_row, "value")) _price = max(1, floor(_row.value * _rate_percent / 100));
    array_delete(_ledger.items, _idx, 1);
    // G7: lucky pickle money doubles what a sale earns (pp_postcredits_money_mult).
    _price = floor(_price * pp_postcredits_money_mult());
    pp_ledger_add_gold(_ledger, _price);
    return "ok";
}

/// The sell list: each distinct item in the bag once, in bag order, as shop lines { item, price } at the shop's rate.
/// Weapons the party is holding through equip flags are still sellable; the buy side never sold them either way.
function pp_shop_sell_list(_ledger, _shop) {
    var _out = [];
    if (!variable_struct_exists(_ledger, "items")) return _out;
    var _rate = variable_struct_exists(_shop, "sell_rate_percent") ? _shop.sell_rate_percent : 50;
    for (var i = 0; i < array_length(_ledger.items); i++) {
        var _id = _ledger.items[i].id;
        var _seen = false;
        for (var j = 0; j < array_length(_out); j++) if (_out[j].item == _id) _seen = true;
        if (_seen) continue;
        var _line = { item: _id, price: 1 };
        if (variable_global_exists("pp_data") && is_struct(global.pp_data) && variable_struct_exists(global.pp_data, "item_by_id")
            && variable_struct_exists(global.pp_data.item_by_id, _id)) {
            var _row = global.pp_data.item_by_id[$ _id];
            if (variable_struct_exists(_row, "sell_price")) _line.price = max(1, _row.sell_price);
            else if (variable_struct_exists(_row, "price")) _line.price = max(1, floor(_row.price * _rate / 100));
        }
        array_push(_out, _line);
    }
    return _out;
}

/// One short effect line for an item row, read from the existing items.json fields (no schema change).
function pp_shop_effect_text(_row) {
    if (is_undefined(_row)) return "";
    if (variable_struct_exists(_row, "heal")) return "HEAL " + string(_row.heal) + " HP";
    if (variable_struct_exists(_row, "will_heal")) return "RESTORE " + string(_row.will_heal) + " WILL";
    if (variable_struct_exists(_row, "cures")) return "CURES " + string_upper(string(_row.cures));
    if (variable_struct_exists(_row, "damage")) return "HITS FOR " + string(_row.damage);
    if (variable_struct_exists(_row, "inflicts")) {
        return (variable_struct_exists(_row, "target") && _row.target == "self" ? "YOU GET " : "FOE GETS ") + string_upper(string(_row.inflicts));
    }
    return "";
}

/// One step of the open shop. Returns true while the shop owns the screen, false once it has closed itself.
/// mode 0 is BUY (the shop inventory), mode 1 is SELL (the bag, from pp_shop_sell_list). LEFT and RIGHT flip modes.
function pp_shop_step(_world) {
    var _s = _world.shop;
    if (is_undefined(_s)) return false;
    if (!variable_struct_exists(_s, "mode")) _s.mode = 0;
    var _inv = (_s.mode == 1) ? pp_shop_sell_list(global.pp_ledger, _s.shop) : _s.shop.inventory;
    var _n = array_length(_inv);

    if (pp_pressed("cancel")) {
        _world.shop = undefined;
        pp_audio_play("menu_cancel");
        show_debug_message("PP: shop closed");
        return false;
    }
    if (pp_pressed("left") || pp_pressed("right")) {
        _s.mode = 1 - _s.mode;
        _s.cursor = 0;
        _s.top = 0;
        pp_audio_play("menu_move");
        return true;
    }
    if (_n <= 0) return true;

    if (_n > 1 && pp_pressed("up")) { _s.cursor = (_s.cursor - 1 + _n) mod _n; pp_audio_play("menu_move"); }
    if (_n > 1 && pp_pressed("down")) { _s.cursor = (_s.cursor + 1) mod _n; pp_audio_play("menu_move"); }
    // Keep the cursor inside the visible window.
    if (_s.cursor < _s.top) _s.top = _s.cursor;
    if (_s.cursor >= _s.top + PP_SHOP_ROWS) _s.top = _s.cursor - PP_SHOP_ROWS + 1;

    if (pp_pressed("confirm")) {
        var _line = _inv[_s.cursor];
        var _row = pp_shop_item_row(_line);
        var _name = is_undefined(_row) ? string(_line.item) : _row.name;
        if (_s.mode == 1) {
            var _rate = variable_struct_exists(_s.shop, "sell_rate_percent") ? _s.shop.sell_rate_percent : 50;
            if (pp_shop_sell(global.pp_ledger, string(_line.item), _rate) == "ok") {
                _s.message = "Sold " + _name + " for " + string(_line.price);
                pp_audio_play("menu_select");
                show_debug_message("PP: shop sold " + string(_line.item) + " for " + string(_line.price));
            } else {
                _s.message = "Nothing to sell";
                pp_audio_play("menu_cancel");
            }
            return true;
        }
        // G7 2026-12-17: a service row pays instead of giving an item. The wanted fine resets
        // wanted to 0 at the current star price (data/postcredits.json wanted.fine_gold_by_star).
        if (_s.mode == 0 && variable_struct_exists(_line, "service") && string(_line.service) == "pay_wanted_fine") {
            var _stars = pp_police_heat();
            var _fine = pp_postcredits_pay_fine(_world);
            if (_fine == "ok") {
                _s.message = "Fine paid. Wanted cleared.";
                pp_audio_play("menu_select");
            } else if (_fine == "poor") {
                _s.message = "Fine is " + string(pp_postcredits_fine_cost(_stars)) + " gold";
                pp_audio_play("menu_cancel");
            } else {
                _s.message = "No fine to pay";
                pp_audio_play("menu_cancel");
            }
            show_debug_message("PP: shop wanted fine " + _fine + " at " + string(_stars) + " stars");
            return true;
        }
        switch (pp_shop_buy(global.pp_ledger, _line)) {
            case "ok":
                _s.message = "Bought " + _name;
                pp_audio_play("menu_select");
                show_debug_message("PP: shop bought " + string(_line.item) + " for " + string(_line.price));
                break;
            case "poor":
                _s.message = "Not enough gold";
                pp_audio_play("menu_cancel");
                break;
            case "full":
                _s.message = "Pockets full";
                pp_audio_play("menu_cancel");
                break;
            default:
                _s.message = "Not in stock";
                pp_audio_play("menu_cancel");
                break;
        }
    }
    return true;
}

/// Draw the open shop over the world: the list window on top, the keeper's line or the last result in the dialogue box.
function pp_shop_draw(_world) {
    var _s = _world.shop;
    if (is_undefined(_s)) return;
    if (!variable_struct_exists(_s, "mode")) _s.mode = 0;
    var _inv = (_s.mode == 1) ? pp_shop_sell_list(global.pp_ledger, _s.shop) : _s.shop.inventory;

    if (!pp_window_draw(PP_BOX_X, 8, 30, 19, 1)) {
        draw_set_colour(pp_role_colour("paper"));
        draw_rectangle(PP_BOX_X, 8, PP_BOX_X + PP_BOX_W - 1, 159, false);
        draw_set_colour(pp_role_colour("ink"));
        draw_rectangle(PP_BOX_X, 8, PP_BOX_X + PP_BOX_W - 1, 159, true);
    }
    pp_font_draw(pp_text_fit(string_upper(string(_s.shop.name)), 17), 16, 16, 1);
    if (_s.mode == 1) pp_font_draw("SELL", 16, 26, 1); else pp_font_draw("BUY", 16, 26, 1);
    var _gold_text = "GOLD " + string(pp_ledger_gold(global.pp_ledger));
    pp_font_draw(_gold_text, 224 - string_length(_gold_text) * 8, 16, 1);

    var _gold = pp_ledger_gold(global.pp_ledger);
    var _last = min(array_length(_inv), _s.top + PP_SHOP_ROWS);
    for (var i = _s.top; i < _last; i++) {
        var _y = 40 + (i - _s.top) * 12;
        var _row = pp_shop_item_row(_inv[i]);
        var _name = is_undefined(_row) ? string(_inv[i].item) : _row.name;
        var _price = string(_inv[i].price);
        // G7: the fine row shows the current wanted fine, not its placeholder price.
        if (variable_struct_exists(_inv[i], "service") && string(_inv[i].service) == "pay_wanted_fine") {
            _price = string(pp_postcredits_fine_cost(pp_police_heat()));
        }
        var _px = 224 - string_length(_price) * 8;
        if (i == _s.cursor) {
            if (pp_art_has("spr_pp_menu_cursor")) {
                pp_art_draw("spr_pp_menu_cursor", 0, 14, _y, PP_UNTINTED, 1);
            } else {
                draw_set_colour(pp_role_colour("text"));
                draw_triangle(16, _y, 16, _y + 8, 22, _y + 4, false);
            }
        }
        // A row the player cannot pay for is ruled through (one ink, no dim colour).
        if (_gold >= _inv[i].price) {
            pp_font_draw(pp_text_fit(_name, 19), 28, _y, 1);
            pp_font_draw(_price, _px, _y, 1);
        } else {
            pp_font_draw_struck(pp_text_fit(_name, 19), 28, _y, 1);
            pp_font_draw_struck(_price, _px, _y, 1);
        }
    }
    // The cursor row's one-line description and effect, under the list.
    if (_s.cursor >= 0 && _s.cursor < array_length(_inv)) {
        var _crow = pp_shop_item_row(_inv[_s.cursor]);
        if (!is_undefined(_crow)) {
            var _desc = variable_struct_exists(_crow, "description") ? string(_crow.description) : "";
            pp_font_draw_wrapped(_desc, 16, 40 + PP_SHOP_ROWS * 12 + 4, 26, 8, 1);
            pp_font_draw(pp_text_fit(pp_shop_effect_text(_crow), 26), 16, 40 + PP_SHOP_ROWS * 12 + 32, 1);
        }
    }
    if (_s.top > 0) pp_font_draw("^", 232, 40, 1);
    if (_last < array_length(_inv)) pp_font_draw("v", 232, 40 + (PP_SHOP_ROWS - 1) * 12, 1);

    // The line box under the list: the keeper's greeting, then the result of the last press.
    if (!pp_window_draw(PP_BOX_X, PP_BOX_Y, 30, 8, 1)) {
        draw_set_colour(pp_role_colour("paper"));
        draw_rectangle(PP_BOX_X, PP_BOX_Y, PP_BOX_X + PP_BOX_W - 1, PP_BOX_Y + PP_BOX_H - 1, false);
        draw_set_colour(pp_role_colour("ink"));
        draw_rectangle(PP_BOX_X, PP_BOX_Y, PP_BOX_X + PP_BOX_W - 1, PP_BOX_Y + PP_BOX_H - 1, true);
    }
    pp_font_draw_wrapped(_s.message, PP_TEXT_X, PP_TEXT_Y, pp_font_cols(PP_TEXT_RIGHT - PP_TEXT_X), 10, 1);
    if (_s.mode == 1) pp_font_draw("Z SELL LEFT/RIGHT BUY X EXIT", PP_TEXT_X, PP_BOX_Y + PP_BOX_H - 22, 1); else pp_font_draw("Z BUY LEFT/RIGHT SELL X EXIT", PP_TEXT_X, PP_BOX_Y + PP_BOX_H - 22, 1);
    draw_set_halign(fa_left);
}
