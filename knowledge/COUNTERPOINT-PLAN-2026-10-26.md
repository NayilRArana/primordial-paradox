# Counterpoint plan: Baroque technique in an NES score (manager, 2026-10-26)

Nayil, 2026-10-26: the top-scoring titles (pp_01_title_v7 and v8) "are a bit dissonant", and the music should manage
"more sophisticated stuff like counterpoint, actual Baroque techniques".

## Why it sounds wrong today
The score has a dissonance injector (knowledge/MUSIC-DISSONANCE.md, data/dissonance_rules.json) built from an earlier
note ("a little odd dissonance here and there"). It adds devices, but nothing enforces how Baroque practice makes a
dissonance sound intentional: it is prepared, sits on a weak beat or as a suspension, and resolves by step. A clash
that is neither prepared nor resolved reads as a wrong note. The ear critic (Gemini) still scored v7 and v8 highest,
so the critic does not hear this; a symbolic check must.

## The NES is a natural Baroque instrument
Three melodic voices (two pulse waves and the triangle) are exactly a two- or three-part invention or a trio sonata
with continuo: soprano on pulse 1, alto or answer on pulse 2, bass on the triangle. Duty cycles (12.5, 25, 50 percent)
separate the lines the way registration does on a harpsichord.

## The engine, in layers
1. Checker (rules as code): species counterpoint (first to fifth species) plus free Baroque style: consonance on strong
   beats, dissonance only as passing or neighbour tones, suspensions (4-3, 7-6, 9-8, 2-3 in the bass) prepared and
   resolved down by step, appoggiaturas sparingly; no parallel or hidden fifths and octaves between outer voices; leading
   tone and chordal sevenths resolve; ranges and spacing; contrary and oblique motion preferred; leap recovery.
   Calibrated on public-domain Bach two-part inventions and chorales so the thresholds are real, not invented.
2. Generator (search under the checker): a countermelody to a given melody; canon and imitation at the octave and the
   fifth with invertible counterpoint; the two-part invention form (exposition, sequential episodes, modulation to the
   dominant or relative, return, cadence); a three-voice fugue exposition (subject, tonal answer, countersubject); a
   walking or continuo bass from a Roman numeral plan (circle-of-fifths sequences, cadential 6-4, Neapolitan, Picardy
   third). Ornaments as NES idioms: trills and mordents as fast alternations, implied chords as arpeggios.
3. Idea generators that the checker corrects: the existing leitmotif and hook grammar; a language model writing
   subjects and episodes in ABC (Meta Muse Spark once billing works, or the local open-weight model), which is also a
   strong Meta-tooling story: "the model proposes, the counterpoint rules repair, the 2A03 plays it".
4. Gate: no new cue lands with a raw clash on a strong beat or parallel perfect intervals between outer voices unless
   it is tagged intentional with a reason; the ear loop score adds a measured clash count so the critic cannot reward it.

## Cards
M0 diagnosis of v7 and v8 (musician); M1a checker (audit); M1b generator (builder); M2 models and corpus statistics
(research-assistant); M3 Baroque title and fight cues (musician); M4 music gate and critic alignment (testing).
