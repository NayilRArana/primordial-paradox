/// The room is 768 by 720, three times the game's frame, so a position unit is 3 / 256 of a room pixel.
var _k = 3 / PP_BHE_PX;
draw_set_colour(c_white);
if (verdict == "") {
    draw_text(24, 24, "Checking run " + string(next_run + 1) + " of " + string(array_length(vectors.runs)));
    exit;
}
draw_set_colour((failed == 0 && !is_undefined(vectors)) ? c_lime : c_red);
draw_text(24, 24, verdict);
draw_text(24, 48, first_failure);
draw_set_colour(c_white);
if (is_undefined(arena)) exit;

draw_text(24, 96, arena.pattern.id + "   step " + string(arena.tick) + "   hits " + string(arena.hits)
    + (arena.ended ? (arena.cleared ? "   CLEAR" : "   OVER") : ""));
draw_text(24, 640, "Arrows or WASD move    R restart    TAB next pattern    ESC close");
draw_rectangle(PP_BHE_X1 * _k, PP_BHE_Y1 * _k, PP_BHE_X2 * _k, PP_BHE_Y2 * _k, true);

// Dim square: what is drawn in the game. Bright square: the hit box.
for (var _i = 0; _i < array_length(arena.hazards); _i++) {
    var _hz = arena.hazards[_i];
    draw_set_colour(c_navy);
    draw_rectangle(_hz.x * _k, _hz.y * _k, (_hz.x + _hz.size) * _k - 1, (_hz.y + _hz.size) * _k - 1, false);
    draw_set_colour(c_aqua);
    draw_rectangle((_hz.x + PP_BHE_INSET) * _k, (_hz.y + PP_BHE_INSET) * _k,
        (_hz.x + _hz.size - PP_BHE_INSET) * _k - 1, (_hz.y + _hz.size - PP_BHE_INSET) * _k - 1, false);
}
if (floor(arena.inv / 4) mod 2 == 0) {
    draw_set_colour(c_maroon);
    draw_rectangle(arena.x * _k, arena.y * _k, (arena.x + PP_BHE_MARKER_SIZE) * _k - 1,
        (arena.y + PP_BHE_MARKER_SIZE) * _k - 1, false);
    draw_set_colour(c_red);
    draw_rectangle((arena.x + PP_BHE_INSET) * _k, (arena.y + PP_BHE_INSET) * _k,
        (arena.x + PP_BHE_MARKER_SIZE - PP_BHE_INSET) * _k - 1, (arena.y + PP_BHE_MARKER_SIZE - PP_BHE_INSET) * _k - 1, false);
}
draw_set_colour(c_white);
