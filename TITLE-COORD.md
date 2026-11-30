# Title screen coordination (manager 2026-10-20). Spec: specs\14-title-screen-drive.md (read it and its addendum: NIGHT drive).
Goal: Nayil wants a 100 percent working title screen: scene visible and animated, logo, theme music hook, menu that works, proven by captured run frames.
Interface contract (everyone obeys it so parallel work fits together):
- Native frame 256x240 (spec 13). Master palette data\palette.json; at most 16 colours in the title room; no gradients (night sky is banded).
- Outputs go to game\sprites_src\title\ as PNG, one file per animation, frames side by side in a horizontal strip, plus a JSON beside each: {"name","frame_w","frame_h","frames","fps"}.
- World layers are SEAMLESS horizontal tiles 512 px wide x the stated height, named title_L1_sky, title_L2_clouds, title_L3_downs, title_L4_fields, title_L5_verge, title_L6_road, title_L7_fg. Scroll speeds: 0, 0.05, 0.15, 0.35, 0.7, 1.0, 1.3 (relative to road).
- Car and cast (TS-C): spr_title_car (body, 3 frame bob), spr_title_wheel (4 frames), spr_title_exhaust (4), spr_title_ronan (idle 8 frames incl watch glance), spr_title_theo (idle 4 plus turn 4), spr_title_bubble (3), spr_title_cloud (storm cloud, 2 frames plus flash 1). Car about 64x32 px.
- UI (TS-A): spr_pp_font8 (A to Z, 0 to 9, . , ! ? : ' - space, one frame per glyph in ASCII order), spr_pp_title_logo (about 224x56, 2 frames: normal and gold shimmer), spr_pp_menu_cursor (2 frames).
- Each worker: run your generator script twice and compare file hashes (deterministic), post ONE line P: comment per milestone (names, sizes, frame counts, hash match), and put a preview PNG at 3x in output\title_<part>_preview.png. Do not wait for anyone; if you need a value from another part, use this contract.
- Compose and check (TS1-ART): after the three art parts exist, one script composes output\title_scene_preview.gif (10 s) and output\title_art_contact.png.
- Game (TS1-CODE): wires sprites, parallax, menu, music cue title_theme (silent until assets\audio\title_theme exists), run capture output\title_run_1.png and title_run_2.png.
- Review (TS-R): code-review checks palette limit, determinism, contract names, the captures.
Escalate with Q: comments, not long messages. The manager replies within minutes.
