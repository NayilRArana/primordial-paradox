# Soundtrack revamp brief, 2026-12-11 (Nayil's order; owner of the work: the musician lane, checked by the Claude manager)

## What Nayil wants (his words, condensed)
1. Own themes for Zander, Konrad and Percy (character themes, not battle themes).
2. Hadrian's theme is "stupidly simple": give it real effort (more sections, counterpoint, development).
3. Title theme: he likes it. Do NOT recompose it. Make it loop cleanly (audit the seam, fix it).
4. A NEW regular battle theme: nice, blood pumping, catchy.
5. Percy's battle theme is fine: do not touch it (assets/audio/percy_theme*, pp_06_percy_possessed).
6. A slightly more intense mini boss theme for Captain Morgan (more intense than the new regular battle theme).

## Fixed rules (from the repo; read before composing)
- knowledge\CHARACTER-BIBLE.md, section Leitmotifs: K (Konrad, E5 C5 D5 E5, A minor), Z (Zander, G4 C5 E5, C major), P (Percy, E4 G4 B4 then E5 D5 B4, E minor), H (Hadrian, D5 C#5 rest A4 G#4, D minor). Each theme states its owner's motif and may quote the others briefly. Allowed operations: inversion, augmentation, minor or major swap, key change. Never change a motif's shape.
- knowledge\MUSIC-STYLE-BIBLE.md (recipes), knowledge\MUSIC-HOOK-GRAMMAR.md (hook score), knowledge\MUSIC-DISSONANCE.md.
- Chip voices: 2A03 (pulse 1, pulse 2, triangle, noise, dpcm) plus VRC6 (pulse a, pulse b, saw). No note outside a voice's register.
- Templates to copy the pipeline from: assets\audio\hadrian_theme_v2\ (score yaml, arrange, render, hook, melody guard, loop json) and assets\audio\pp_fight\ (build script and check script).
- Clean room: no transcribed melody from any other game. tools\melody_guard.py must PASS (no shared run of 8 intervals with the cue catalogue or Shared\projects\musikage).
- Loop rule: every looping cue ships a loop json with seam sample difference 0 and a whole number of bars; render, then play the last 2 s into the first 2 s and check there is no click or level jump (peak and RMS across the seam within 1 dB).
- No em dashes or en dashes in any file.

## Deliverable per cue (folder assets\audio\<cue>\ )
score yaml (or build script), .mid, .wav, .mp3, .ogg, loop json, hook report (target hook score 85 or more), melody guard report, NOTES.md with the numbers, and a 60 second plain-language description Nayil can read ("what you will hear").

## Cue specs
| Cue folder | Spec |
| --- | --- |
| pp_zander_theme | Z, C major, sunny and simple but not childish; 96 to 112 bpm, 4/4; 32 bars; warm arpeggio pulses, bouncing triangle bass, a singable 4 bar melody built on Z; one B section that goes to A minor and quotes K for 2 bars |
| pp_konrad_theme | K, A minor, the family call; 70 to 84 bpm, 3/4 or 6/8; heavy, tragic, slow tolling feel (Kronos, time); low saw and triangle, dpcm kick like a clock; build to a full statement at bar 17 then a thinning ending; quote Z once, in A minor |
| pp_percy_character_theme | P, the tide, E minor, 3/4 at 100 bpm (his BOSS waltz is G minor and stays as is; this is the person, not the fight); rolling arpeggio waves, a melody that rises like a swell and falls; moments of warmth (E major swap for 4 bars) so he reads as a lost man, not only a tyrant |
| pp_hadrian_theme_v3 | H, D minor, replaces v2's thin 32 bars: 96 to 128 bars, 88 to 96 bpm; real structure: exposition, a 3 voice fugue (answer a fifth up, countersubject), episode with inversion of H, stretto, a Neapolitan Eb passage, a cold major swap coda; baroque ornament, cold and exact; keep the rests after each prong; must end loopable |
| title (existing pp_01_title) | audit only: measure the seam of the shipped loop (data\audio.json PP-01 delivered_file and the file in game\datafiles\streams), fix the loop points or add a short matched tail if there is a click, level jump or rhythmic hiccup; composition and sound stay IDENTICAL (report sha256 of source and fixed file) |
| pp_battle_v3 | NEW regular battle theme replacing pp_fight FIGHT; 172 to 184 bpm, 4/4, 16 or 32 bars; D minor is NOT required (try E minor or F# minor so it is not the old cue); a 4 bar hook anyone can hum after one listen, call and response between pulses, driving 16th note bass, snare on 2 and 4 with fills every 4 bars; a 2 bar breakdown; quote K once; two states like pp_fight (FIGHT and calm TALK on the same tempo) so the TALK menu keeps working |
| pp_morgan_miniboss | Captain Morgan: more intense than pp_battle_v3: 188 to 200 bpm, chromatic and tritone tension, sea shanty rhythm twisted (6/8 swing against 4/4 hits is allowed), brass-like VRC6 saw lead, a siren-like pulse sweep; 16 or 32 bars; quote P once (he serves the tide) |

## Node assignments (use the right node for the right work)
| Node | Job in this revamp |
| --- | --- |
| Meta muse-ember-1.1 (tools\meta_client.py; plain numbered lists, 3 to 5 examples per ask; set PP_AI_CACHE outside the repo) | Draft melodies, countersubjects, bass lines and section plans as numbered note lists in the style of the examples in assets\audio\*\score_*.yaml; critique a built cue's structure from the score text; free credit pool, so use it for volume (8 hook candidates per cue, keep the best 2) |
| Musician lane (Hermes, deepseek flash) | Turns the chosen note lists into the score yaml or build script, runs arrange.py, render_chip.py, hook_score.py, melody_guard.py, writes NOTES.md; one cue per card |
| Pine Sandbox (arananet\pine\pine_offload.py) | Offload the checks that need no Windows path: hook_score, melody_guard, score checks, check_pp_fight style tests, run across all new cues in parallel shards |
| Gemini (tools\ear_critic.py, short prompts) | The EAR: listens to each final mp3 and scores hook, drums, tension, human feel, variety, structure; the lane cannot run it (its environment has no Gemini access), so the Claude manager runs it after the cards land and posts the table |
| Local music tools on this PC (Dn-FamiTracker through dnm_tool.py, see Shared\projects\musikage) | Optional authenticity pass: import the cue as a FamiTracker module for the hero cues (battle, Morgan) and compare the chip sound. These renders open a GUI window, so they run ONLY through guard\idle_gate.py when Nayil is away, never otherwise |
| Kaggle | No role in this revamp: chip rendering is CPU-light and no GPU music model has been verified (Magenta RT3 is an unverified bookmark claim). Do not spend Kaggle minutes here |
| Claude manager | Reviews every cue against its check, runs the Gemini ear pass, merges the winners into data\audio.json and game streams, rebuilds native and web, delivers files to Nayil |
| Nayil | Final ear. Picks between the best two takes of the battle and Morgan cues |

## Order
Wave 1 (parallel, independent): the seven cue cards. Wave 2 (after wave 1): Gemini ear pass, FamiTracker authenticity pass for battle and Morgan, picks by Nayil. Wave 3: integration card (audio.json rows, stream copies with loop points, GML hooks for the new cue ids), native and web rebuild, delivery.
