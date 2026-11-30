# Toby Fox: Undertale and Deltarune as compositional technique (scope fox)

Card t_64617080 (STUDY-FOX), security-organization-audit, written 2026-10-21. Companion to
`knowledge/MUSIC-HOOK-GRAMMAR.md` and `knowledge/MUSIC-STYLE-BIBLE.md` section 4. Machine readable
recipes: `data/recipes/fox.json`, family prefix FOX.

Read `PLAN-V2-2026-10-21.md` section 0 first. This file studies technique, never material. There is
no melodic transcription anywhere in it, no note strings lifted from a track, and no pitch sequence
quoted from Fox. Where a public analysis names notes, this file states the property in numbers
(interval, range, share, count) and never the tune. Our own motifs K, Z, P and H are ours from
`knowledge/CHARACTER-BIBLE.md` and are written out only as an interval vector, which is a property,
not a melody, and only so that section 11 can specify the transformations.

Tagging: every factual claim carries a source id in square brackets, rows in section 15. Anything
marked `[inference]` is my own construction, sized to the measurements, and must not be quoted as a
finding.

---

## 0. Method, and what was actually measured

Three kinds of evidence, kept apart on purpose:

| Kind | Source | What it can settle |
| --- | --- | --- |
| Our own corpus statistics | `D:\Musikage-Corpus\style-pp\stats\toby_fox.json`, schema `musikage-style-pp/1`, generated 2026-10-21T19:49:50, 14 pieces, Undertale only [F0] | Tempo, key and mode calls, chord quality mix, interval and duration histograms, voice statistics |
| Published per track measurements | Hooktheory theorytab pages for four tracks, the Undertale and Deltarune wikis, one arranger's analysis [F6 to F13, F15] | Key, tempo, metre, melody range, beats per note, diatonic and chord tone share, complexity scores, documented key changes and tunings |
| Documented composition history | Wikipedia on the soundtrack, the Fox and Shimomura interview, wiki creation sections [F2, F4, F6, F11, F12] | Workflow, tools, influences, who wrote what, how a track was made |

What I did not do: I did not listen to any track, did not download audio, did not open a score, and
did not run a transcriber. The listening notes in section 14 are written for a human listener as
timed exercises; they are not reports of my own hearing. Every timestamp quoted in them comes from a
cited page, and every bar number in them is my arithmetic from that timestamp and the cited tempo.

One measured correction before anything else. Our key detector is unreliable on this repertoire:
mean key correlation is 0.8183 and three of the fourteen pieces sit below 0.7 [F0]. For Hopes and
Dreams it reports E flat minor at 177.2 bpm [F0] while the published analysis tags B flat major at
171 bpm [F7] and the wiki gives 180 bpm in the game file, played back at 95 percent speed [F6]. The
tempo agrees within 4 percent (177.2 against 171). The mode does not agree at all. So in this file,
every mode claim for a major key track comes from a published source, never from our detector, and
our chord quality shares (section 6) are read as colour proportions, not as per piece key facts.

Second correction. Our corpus bar counts are transcription lengths, not track lengths, and some
files contain repeated passes. Bonetrousle is 108 bars at 150 bpm, which is 172.8 s of music, against
a 0:57 track [F2, F0]: three passes. Megalovania is 156 bars at 120 bpm, which is exactly 156 s,
against a 2:36 track [F2, F0]: one pass. So do not read a loop length off our bar counts. Loop
lengths in this file come from published section timings or from a track's own runtime.

---

## 1. Who wrote what, and why the technique is not a chip technique at all

Fox composed all 101 tracks of the Undertale soundtrack in FL Studio 10 [F1, F2]. He is self taught,
learned by playing his favourite game music by ear on a piano, and says he paid attention to which
emotion each chord progression pulls out rather than to theory labels [F4]. He composed most tracks
in very few passes; only the track "Undertale" went through multiple iterations in development [F2].
He tried FamiTracker first, found trackers unintuitive, and instead played and recorded segments
separately then joined them on a track [F2].

This matters more than any chord chart: **the Undertale score is not 2A03 music**. It is sample and
soundfont music [F1, F3], and Fox's own line is that most of it was made from free soundfonts and
synths [F3]. What he borrowed from the NES era is the *grammar*: few voices, simple discernible
melodies, short loops, one memorable idea per scene [F2 partial, F4, F13]. Our arranger has the
opposite constraint, a real 2A03 plus optional VRC6, so the useful question for us is not "how did
he get that soundfont" but "which voice count and which melodic economy produced the recognition".

Deltarune is collaborative where Undertale was solo. Attack of the Killer Queen is credited to Fox,
Lena Raine and Marcy Nabors; Nabors transcribed it from audio of Fox playing piano and singing the
melody, and Fox and Raine then arranged that base [F11]. RPGFan hears Raine's Celeste lineage in it
and describes Sega Genesis like synths [F18]. Hopes and Dreams is documented as inspired by the
chiptune band Anamanaguchi, and every instrument in it is a free sample except the bass and rhythm
guitar, from a version of Shreddage and ReValver that Fox can no longer open [F6]. The project file
for that one track had thirteen versions [F6].

Influences Fox names: EarthBound, Live A Live, Touhou Project, Anamanaguchi, Homestuck, and OFF for
the jazz in Ghost Fight [F2]. More than 90 percent of the soundtrack was written for the game, and
Megalovania predates it, having appeared in Homestuck and in Fox's EarthBound Halloween Hack [F2].
For each section he wrote the music before programming it, because it helped decide how the scene
should go [F2, F4].

---

## 2. The measured facts

### 2.1 Our own corpus, 14 Undertale pieces [F0]

| Measure | Value |
| --- | --- |
| Pieces, bars, notes | 14, 949 bars, 30,300 notes, 3,780 of them melody notes, 0 melody notes dropped |
| Note density, all voices | 31.93 notes per bar |
| Note density, melody only | 3.98 per bar mean, 3.06 per bar median |
| Mode calls | 10 minor, 4 major (71.4 percent minor) |
| Tonics | A flat 3, G minor 3, D minor 2, then one each of A flat minor, C minor, E minor, E flat minor, F minor, C major |
| Tempo | median 124.5 bpm, mean 145.3, minimum 100, maximum 240; 43 percent of pieces fall in 120 to 139 |
| Metre | 4/4 in 14 of 14 |
| Chords | 3,318 chord beats, 3.5 changes per bar, 140 distinct labels |
| Melody intervals | 3,766 intervals; 49.58 percent steps, 50.42 percent leaps |
| Unison intervals | 23.71 percent of all melody intervals |
| Descending octave interval | 4.65 percent (the single most common large leap) |
| Interval patterns | 0 0 occurs 733 times, 0 0 0 occurs 676 times: the top two |
| Melody range | median 17 semitones; leaps wider than 19 semitones are 0.21 percent |
| Duration | 60.05 percent of durations are one sixteenth, 24.58 percent two, 9.92 percent four, 2.28 percent three, 1.67 percent eight |
| Voices | median 4 per piece; median pitch melody 75.5, inner 65, chord 69, bass 36 (MIDI numbers) |
| Median note length | melody 0.407 s, inner 0.492 s, bass 0.44 s, chord 0.50 s |

Three readings of that table, all `[inference]` and all actionable:

1. The surface is sixteenths and the line is repeated notes. With 60 percent of durations a single
   sixteenth and 23.7 percent of intervals a unison, the melodies are rhythmic recitation with
   occasional travel, not flowing tunes. A generator that emits mostly steps and few repeats will
   not sound like this repertoire.
2. Leaps are as common as steps here (50.42 against 49.58), which is the opposite of the classical
   file's repertoire, and the leap that turns up most is the octave. This is arpeggio and register
   jump writing, which is cheap on any chip and extremely recognisable.
3. The bass sits at MIDI 36 on average, two and a half octaves under the melody at 75.5. The gap is
   about 39 semitones, so any arrangement that puts the bass within an octave of the melody has
   already left the style.

### 2.2 Published per track measurements

Hooktheory numbers are crowd sourced analyses, consistent as a yardstick across tracks rather than
authoritative on any note, exactly as `MUSIC-HOOK-GRAMMAR.md` treats them [F7 to F10].

| Track | Key (published) | Tempo | Metre | Melody range | Beats per note | Diatonic | Chord tones | Chord complexity | Melodic complexity | Chord-bass melody |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Hopes and Dreams | B flat major [F7] | 171 [F7]; 180 in game file, 95 percent playback [F6] | 4/4 [F7] | 12 semitones in the tagged chorus (F4 to F5), 41 across all analysed sections (F3 to B flat 6) [F7] | 1.12 across 504 beats [F7] | 100 percent [F7] | 47 percent [F7] | 11 [F7] | 48 [F7] | 94 [F7] |
| MEGALOVANIA | D minor [F8] | 120 [F8] | 4/4 [F8] | 52 semitones across sections [F8] | 0.42 across 272 beats [F8] | 85 percent [F8] | 58 percent [F8] | 59, 74 in the verse [F8] | 94 [F8] | 99 [F8] |
| Bonetrousle | C minor [F0] | 150 [F0] | 4/4 [F0] | 30 semitones [F9] | 0.67 across 144 beats [F9] | 85 percent [F9] | 68 percent [F9] | 28 [F9] | 96 [F9] | 84 [F9] |
| Attack of the Killer Queen | A minor, 40 cents sharp [F11] | 144 [F11] | 4/4 [F11] | G sharp 4 to D 6, 15 semitones [F10] | n/a | n/a | n/a | n/a | 90 [F10] | n/a |
| BIG SHOT | B flat minor, then C sharp major, then E flat minor [F12] | 140 [F12] | 4/4 [F12] | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| Fallen Down | written in D major, played 25 cents above C sharp major [F1] | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |

Two document level facts sit alongside those rows. Chord-melody tension, on a scale where 50 is
average, is 90 to 92 for Hopes and Dreams and 69 to 79 for Megalovania [F7, F8]: the tunes are
diatonic but deliberately not on the chord. And chord-bass melody, again with 50 as average, is 84 to
99 [F7, F8, F9]: the melody is unusually tightly coupled to the bass motion.

### 2.3 The comparison that actually changes how we write

Set the Fox rows against the NES analysis set collected in `MUSIC-HOOK-GRAMMAR.md` section 1.3 and
5.2 [S51 to S56 there]:

| Property | NES set (4 themes) | Fox set (4 tracks) | What it means for us |
| --- | --- | --- | --- |
| Beats per note | 0.62 to 0.89 | 0.42 to 1.12 | Fox uses both a much faster surface (Megalovania) and a much slower one (Hopes and Dreams) |
| Diatonic share | 80 to 95 percent | 85 to 100 percent | no change, both are diatonic writers |
| Chord tone share | 68 to 81 percent | 47 to 68 percent | Fox puts more of the melody off the chord |
| Chord complexity | 32 to 94 | 11 to 59 | Fox's harmony is simpler than a boss heavy NES score |
| Melodic complexity | 81 to 94 | 48 to 96 | Fox spans the whole range, the NES set sits high |

The actionable conclusion `[inference]`: **Fox buys identity from melody against harmony, not from
harmonic complexity**. Simple chords, a melody that leans off them, and a rhythm section that states
the genre. A generator that reaches for a richer progression to sound like this is moving the wrong
dial. The right dial is chord tone share, target 47 to 68 percent, which is well below the 75 to 80
percent the NES themes scored.

---

## 3. Signature moves, with numbers

### 3.1 One cell, many dresses

The main Undertale cell ("Once Upon a Time") is documented as appearing in 19 shipped tracks, one
unused track and three trailers, though not always with every part [F1]. An independent analysis
counted it as the main melody in no fewer than 13 tracks [F14]. The Flowey cell is documented in 7
tracks, the Hopes and Dreams variant of the main cell in 6 [F1], and the Toriel cell in 4 [F1]. In
Deltarune, the Don't Forget cell is listed in 11 tracks, and the wiki notes that its last 6 or last 9
notes are often split off and used alone [F13].

Numbers to aim at `[inference]`: one cell per character, 3 to 6 notes, stated in full in the
character's own cue, quoted as a fragment in 3 to 7 other cues, and never stated in full in more than
about a third of the cues where it appears. That proportion is what makes a cell feel like a memory
rather than a jingle.

### 3.2 Fragment extraction, which is the cheapest move he uses most

Two documented cases in one sentence each. The Deltarune cell named The Second Sanctuary is built out
of the third through sixth notes of the part 1 cell of Dark Sanctuary [F13]: a four note window of a
longer idea promoted to a theme of its own. The last 6 or 9 notes of Don't Forget are split off and
quoted across the score [F13].

This is the move that turns one cell into a family. Recipe form: take a 3 to 6 note window starting
at position 2 to 5 of the parent cell, keep the interval shape, change the rhythm by at least a
factor of two, and assign a new meaning. A listener hears family resemblance and cannot name why,
which is exactly the effect reported in the leitmotif literature: contour carries recognition at
short delays while exact intervals survive at long ones [S47].

### 3.3 Re-dressing the same cell by tempo, mode, metre and direction

Documented, not inferred:

| Operation | Documented case | Number |
| --- | --- | --- |
| Slow to a crawl | The Choice is the track Undertale stretched to 15 percent speed [F1] | 0.15 times |
| Reverse | Final Power is Hopes and Dreams reversed [F1] | direction inverted |
| Re-bar the same cell | Part 3 of the main cell appears syncopated to 3/4 in Fallen Down (Reprise), and the Toriel cell appears syncopated to 4/4 in Bring It In, Guys! [F1] | metre recast, notes unchanged |
| Whole-track detune | Fallen Down plays 25 cents above C sharp major; Attack of the Killer Queen sits 40 cents above A minor [F1, F11] | 25 and 40 cents |
| Speed remap | Hopes and Dreams is played at 95 percent [F6]; the game file is 180 bpm, the album 170.667 | factor 0.95 |
| Re-key mid track | BIG SHOT runs B flat minor, then C sharp major at 0:55, then E flat minor at 2:03 [F12] | 3 key areas in 2:22 |

Read as a set, the technique is: **the cell never changes, the frame changes**. Tempo, direction,
metre and tuning are all free moves because they cost the composer no new material and cost the
listener no new learning `[inference, supported by F1 and F6]`.

### 3.4 The fragment that becomes a whole track

Hopes and Dreams is a medley: the wiki documents the main cell at 0:00 to 0:43, a variant at 0:44 to
1:07, the Flowey cell at 1:18 to 1:52, and the Hopes and Dreams variant at 1:07 to 1:29 and 1:52 to
2:14 [F1]. A student analysis of the same track describes the form as 8 bar and 4 bar loops, one per
theme, repeated for a fixed number of sections, and reads the structure as a narrative recap [F17,
treated as a student paper, not as authority]. At 171 bpm a bar is 1.404 s, so those timestamps land
at bar 31, bar 48, bar 56, bar 63, bar 80 and bar 95: six section starts in 121 bars, which is a
medley grid of roughly 8 to 17 bar sections rather than one tune, and 31 and 95 sit one bar short of
32 and 96 [arithmetic on F6, F7].

### 3.5 The chromatic slip

The best documented harmonic event in the Deltarune material, from an arranger's analysis of Attack
of the Killer Queen [F15], with timestamps converted at 144 bpm (bar = 1.667 s):

| Bar (derived) | Event | Why it is usable |
| --- | --- | --- |
| 1 to 2 | Tonic area, then a jump to the relative major | same picture as a cheerful NES opening, so the listener relaxes |
| 4 | Relative major functions as dominant into the subdominant, then down a semitone to the dominant, back to tonic | four chords in four bars, all functional |
| 10 | Harmony pivots from the tonic minor triad to a diminished triad a semitone up, creating a tritone between a held melody note and the new chord tone | one bar does the whole job of "something is wrong" |
| 20 | Major-minor chord: both the natural and the raised sixth degree sounding together | deliberate false relation, semitonal clash as colour |
| 25 | Brief move to the subdominant | the release before the next push |
| 28 | Secondary dominant into the tonic | the standard brightener, so the slip at bar 10 reads as deliberate |
| 40 | A chromatic descent substitutes a loose augmented sixth for the dominant | the most sophisticated single chord in the track |
| 41 to 49 | Harpsichord descent over the same progression, melody doubled by a lower instrument | timbre does the narrative work, harmony stays put |

The arranger also notes the tuning: the track sits about half way between A minor and B flat minor,
about 50 cents out [F15], which matches the wiki's 40 cents sharp [F11] within the accuracy of both
accounts.

### 3.6 Polyrhythm and the offbeat keyboard

The same analysis names the offbeat piano against a steady drum kit as the track's polyrhythm, and
calls it a Fox habit [F15]. A fan writeup additionally claims the chorus moves from 4/4 to 3/4 [F19];
the wiki and Hooktheory both give 4/4 throughout [F11, F10]. Two sources against one, so this file
treats the metre as 4/4 and treats the 3/4 perception as an effect of grouping, which is the same
thing section 8 argues for our own writing.

### 3.7 Melody grammar in one paragraph

85 to 100 percent diatonic, 47 to 68 percent chord tones, 0.42 to 1.12 beats per note, 12 to 52
semitones of range depending on section, and a repeated note in every bar that has more than three
notes [F7, F8, F9, F0]. The range figure is the one people get wrong: Hopes and Dreams has a 12
semitone chorus and a 41 semitone total span, Megalovania a 52 semitone total span [F7, F8]. The
pattern is a narrow singable core with wide arpeggiated excursions in the sections where the harmony
is static `[inference]`.

### 3.8 The boss engine

Megalovania, measured: 120 bpm, D minor, 4/4, 0.42 beats per note (about 9.5 notes per bar), 85
percent diatonic, 58 percent chord tones, chord-bass melody 99, most used chord the flat seven, and
Hooktheory tags it Dance/Electronic as well as video game [F8]. Our corpus independently reads the
same track at 120 bpm, D minor, 480 melody notes over 156 bars [F0]. That agreement across two
independent measurements is the strongest single number in this study, and it means the boss template
is: a driving dance rhythm at 120, a flat seven harmony, a sixteenth surface, and a melody that
cycles a small cell.

### 3.9 Comedy is a length and a timbre, not a harmony

Short tracks in the OST are short on purpose: Unnecessary Tension 0:17, Anticipation 0:22, Long
Elevator 0:20, Dogsong 0:37, while the emotional set pieces run 2:30 to 4:44 [F2]. The joke is
almost always a serious idiom attached to an absurd subject: a polka one-two feel with a driving drum
beat for a skeleton's battle [S13 in the bible], a harpsichord for a robot queen because the
harpsichord signifies royalty [F15], a martial fanfare for a dog [F2 track list]. Comedy cues in our
score should therefore be 15 to 40 seconds, use the straight-faced version of a real idiom, and carry
one instrument that is wrong for the scene.

### 3.10 Restraint is two voices

Documented textures: the Home scene is a single acoustic guitar, the snow field is piano plus a small
string group, and the town adds a third timbre without changing the melody [S13 in the bible]. The
Start Menu track is the main cell stripped to melody alone [F14]. Attack of the Killer Queen opens
with one soloist and only fills out at bar 10 [F15]. The rule `[inference]`: never add a voice to
solve a weak section; remove two instead, and let the cell carry it.

### 3.11 Loops that evolve rather than repeat

The mechanism is not a new section, it is a rotating cast: at any moment the loop contains a
different subset of the cell family. Hopes and Dreams is the clearest case, four different cells
across 3:01 with the same rhythmic engine under all of them [F1, F17]. BIG SHOT does the same with
three key areas and a vocal that returns chopped [F12].

### 3.12 What he does with the human voice

BIG SHOT's vocals are largely unintelligible, with the phrase from an earlier track audible and
repeated, and an extended distorted vocal section from 0:55 [F12]. The WOW sample in it is lifted
from EarthBound [F12]. On the chip the cheap equivalent is a DPCM word or a noise shaped formant
burst, not a sampled choir `[inference]`.

---

## 4. How the hook works

1. **The identifying cell is 3 to 5 notes and it is rhythmic first.** Our corpus says the top two
   interval patterns are repeated notes, and 60 percent of durations are single sixteenths [F0]. The
   cell is a rhythm with a pitch shape, in that order.
2. **The statement is complete inside 2 bars.** Every Fox cue studied here states the cell in the
   first two bars; the decoration follows. Hopes and Dreams states its cell from 0:00 [F1],
   Attack of the Killer Queen states the tonic triad figure in bar 1 and the answer by bar 4 [F15].
3. **The setup before the full texture is 8 to 16 bars, not 32.** Attack of the Killer Queen holds a
   thin texture to bar 10 and then commits [F15]; at 144 bpm that is 16.7 s. A fan writeup of the
   same track describes roughly 13 seconds of "retro boss health bar" before the track explodes
   [F19], which is the same event counted by ear.
4. **The hook is a chord-melody tension trick, not a melody trick.** With chord tone shares of 47 to
   68 percent and chord-melody tension of 69 to 92 [F7, F8], the memorable note is usually the one
   that is not in the chord. Our arranger should place the hook's peak on a suspension or a ninth and
   resolve it late.
5. **Every hook has one non-negotiable timbre.** A music box, a harpsichord, a distorted vocal.
   Instrument choice is part of the hook, which is why section 9 is not housekeeping.
6. **The loop points back at the top, not at the tonic.** The cell's last note is chosen to make bar
   1 sound like a continuation, which is the rule `MUSIC-HOOK-GRAMMAR.md` section 9 item 19 already
   carries, and which the medley structure makes structural here: a section can end anywhere because
   the next section starts a different cell [F17].

---

## 5. Drum and bass habits

### 5.1 Drums state the genre

Genre tags published with the analyses are the evidence: Megalovania is tagged Dance/Electronic
alongside video game [F8], Attack of the Killer Queen is tagged Experimental/Avant-Garde and
Ambient/Downtempo alongside video game [F10]. The kit, not the chord, tells the player what kind of
fight this is.

| Cue type | Kit behaviour | Chip translation |
| --- | --- | --- |
| Boss or battle | Four on the floor or a driving rock backbeat, sixteenth hats, fills every 4 bars | Noise kick and snare, DPCM kick, noise hats on eighths, one bar fill before each section |
| Town or overworld | Soft kit or no kit, brushed or rim sounds, half time | Noise at low volume with short decay, no kick on 1 and 3 |
| Emotional scene | No kit at all, or a single struck sound | One noise hit per phrase at most, or nothing |
| Comedy | An idiom kit played straight (polka, march, waltz) | The idiom's accent pattern, exactly, with one absurd accent |
| Dance or electronic | Four on the floor, side stick or clap on 2 and 4, offbeat hats | Noise clap on 2 and 4, DPCM kick on every beat |

### 5.2 Bass

Our corpus measures the bass at a median pitch of MIDI 36, a median note length of 0.44 s, and only 8
labelled bass voices across 14 pieces [F0]; treat the 8 as a labelling artefact, and the pitch and
length figures as sound. Documented sources say almost nothing about Fox's bass lines, and I will not
invent it. What the measurements do support [inference]:

1. The bass is a mid low instrument two and a half octaves under the melody, not a sub.
2. It moves, because chord-bass melody runs 84 to 99 on a 50 average scale [F7, F8, F9]: the melody
   is written against the bass line, so the bass is a counter-line, not a floor.
3. It repeats rhythmically: with 60 percent of all durations a single sixteenth, the bass is playing
   a rhythmic pattern, not a held root.

Three bass types to write for this style, all named and all cheap: a driving eighth pulse with an
octave jump at the section change (boss), a walking line with approach notes (town and jazz flavoured
cues), and a pedal re-attacked per beat under a busy melody (emotional cues).

---

## 6. Harmony and the dissonance this style tolerates

### 6.1 Measured chord quality mix [F0]

3,318 chord beats, 140 distinct labels, 3.5 changes per bar. Qualities as shares of chord beats:

| Quality | Count | Share |
| --- | --- | --- |
| major | 767 | 23.1 percent |
| minor | 662 | 20.0 percent |
| minor seventh | 599 | 18.1 percent |
| suspended fourth | 593 | 17.9 percent |
| major seventh | 222 | 6.7 percent |
| dominant seventh | 155 | 4.7 percent |
| diminished | 136 | 4.1 percent |
| suspended second | 93 | 2.8 percent |
| half diminished seventh | 66 | 2.0 percent |
| augmented | 25 | 0.8 percent |

Caveat: the label `?` accounts for about 12 percent of chord n-gram windows, and the top bigrams are
self repeats (i i at 6.25 percent, i7 i7 at 3.4 percent), so a good part of that 3.5 changes per bar
is re-articulation rather than harmonic motion [F0, inference]. Read the shares as colour, not as
progression statistics.

### 6.2 The five colours that define the palette

1. **Suspended dominants.** sus4 plus sus2 is 20.7 percent of chord beats. The dominant in this style
   is a sus chord that resolves late or not at all. This is the single most useful measured finding
   in this study for our generator, because it is a cheap, chip legal, instantly recognisable colour.
2. **Minor sevenths everywhere.** 18.1 percent. The default tonic in a minor cue can be i7 rather
   than i; the observed top chord is i at 10.8 percent with i7 at 4.9 percent directly behind it.
3. **Flat six.** bVI is 3.4 percent of singles, with bVI6 at 2.7 percent: the borrowed major chord a
   minor third above the tonic, used as a two to four bar shadow.
4. **Neapolitan sus.** bIIsus4 is 2.6 percent, a flat second degree suspended chord, which is the
   Phrygian flavoured shadow of the tonic and is everywhere in this repertoire at the four bar scale.
5. **The chromatic slip.** Documented explicitly in Attack of the Killer Queen: a pivot to a
   diminished triad a semitone away at bar 10, deliberate major-minor false relations at bar 20, and
   an augmented sixth at bar 40 [F15].

### 6.3 What is tolerated, and what is not

Tolerated, with the documented case: a tritone created between a held melody note and a new chord
tone, for 1 to 2 bars [F15]; a semitone clash between the natural and raised sixth degree sounding
together as a false relation [F15]; an augmented sixth substituting for the dominant as a single
chord [F15]; a whole track tuned 25 to 50 cents away from equal temperament [F1, F11]; three key areas
in a 2:22 track [F12]; a diminished seventh or half diminished seventh as a passing colour, at 6.1
percent of chord beats combined [F0].

Not tolerated by the evidence: an unresolved dissonance as the resting harmony for a whole section
(the documented slips are 1 to 2 bars and resolve); non-diatonic melody as a habit (85 to 100 percent
diatonic in every measured track [F7, F8, F9]); atonal or free harmony (nothing in the corpus supports
it, and the chord labels are overwhelmingly functional); and harmony so rich that it competes with the
melody, which is the opposite of the measured relationship where chord complexity runs 11 to 59 while
melodic complexity runs 48 to 96 [F7, F8, F9].

---

## 7. Form, loop lengths and tempo ranges

### 7.1 Tempo

Measured, our corpus: median 124.5, mean 145.3, minimum 100, maximum 240, with 43 percent in the 120
to 139 band [F0]. Documented: 120 (Megalovania [F8]), 140 (BIG SHOT [F12]), 144 (Attack of the Killer
Queen [F11]), 150 (Bonetrousle [F0]), 171 (Hopes and Dreams [F7]), 180 in the game file [F6].

Working bands `[inference from the two sets]`:

| Cue | Band |
| --- | --- |
| Emotional and memory cues | 95 to 105 |
| Town, field, shop | 105 to 130 |
| Battle | 118 to 132 |
| Boss | 140 to 180 |
| Panic, chase, joke boss | 200 to 240 |

The median of the whole repertoire sitting at 124.5 is a warning: taking the median as a default for
every cue is the flattest possible reading of the style, because the style is built on a 2:1 tempo
spread.

### 7.2 Form

Documented section lengths and runtimes: Undertale is 101 tracks and 130:28 of audio, mean about 1:17,
shortest 0:06, longest 6:21 [F2]. The medley analysis gives 4 to 8 bar loops inside 8 to 16 bar
sections [F17, student paper]. The main cell's own statement inside Hopes and Dreams runs 0:00 to
0:43, which at 171 bpm is 31 bars [arithmetic on F1, F6].

Template `[inference]` for our cues:

- Loop: 16 bars, built as two 8 bar halves.
- Cell statement: bars 1 to 4.
- First variation: bars 5 to 8, one operation applied.
- Section B: bars 9 to 16, at least one of mode, key, metre, tempo or instrument changed.
- Runtime: 40 to 90 s for a location, 60 to 120 s for a battle, 30 to 60 s for a joke, 120 s plus for
  a set piece.
- One cue per location and one cell per character, with the cell quoted elsewhere as a fragment.

---

## 8. Metre, odd time and the honest answer about meter changes

Measured: 14 of 14 pieces in our corpus are 4/4 [F0]. Documented exceptions: the part 3 cell of the
main theme appears syncopated to 3/4 in Fallen Down (Reprise), and the Toriel cell appears syncopated
to 4/4 in Bring It In, Guys! [F1]. Bonetrousle is described as having a polka one-two rhythm [S13 in
the bible]. Attack of the Killer Queen is 4/4 per the wiki and Hooktheory [F11, F10] with one fan
analysis hearing a 3/4 chorus [F19]. BIG SHOT is 4/4 [F12]. There is no documented case in the
material I read of a barring change inside a single Fox cue in the way a progressive rock track would
change bars.

So the correct statement is: **Fox does not change time signatures so much as re-bar the same cell**.
The 3/4 passage in Fallen Down (Reprise) is the same cell with the accents recast, and the
Bring It In, Guys! passage is the mirror. Writing a 7/8 boss theme because "Fox uses odd metre"
would be unfaithful to the evidence `[inference]`.

Rules for us:

1. Default 4/4. A 3/4 cue needs a reason in the scene (a waltz, a memory, a music box).
2. To create the sensation of a metre change, keep 4/4 and move the cell's start by an eighth: the
   accents contradict the barline and the listener hears the metre shift while the grid stays simple.
3. If a real 3/4 section is needed, state the cell in full once at the beginning of the section so the
   listener can hear that the notes did not change [F1 supplies the model].
4. Never change metre at a section boundary just to sound progressive; nothing in this repertoire does.

---

## 9. Instrument assignment on the 2A03 and the VRC6

Fox's palette is soundfonts and samples [F1, F3], so this section is a translation problem, not a
transcription one. The rule that survives the translation is: **one timbre per role, changed only at
a section boundary, never mid phrase** `[inference from section 3.10 and F15]`.

### 9.1 The 2A03 mapping, with frames

| Fox timbre | Chip route | Duty | Attack | Decay | Notes |
| --- | --- | --- | --- | --- | --- |
| Lead synth or brass | Pulse 1 | 0.5 | 1 frame | hardware envelope, 1 to 2 frame cut at the end | the default boss lead |
| Fife, flute, thin lead | Pulse 1 | 0.125 | 1 frame | sustained | the comedy and the memory cue lead |
| Piano, electric piano | Pulse 2 | 0.25 | 1 frame | 16 step volume decay, about 0.25 s | the broken chord machine |
| Music box | Pulse 2 or 1 | 0.125 | 1 frame | fastest decay, retrigger per note | two voices maximum |
| Strings or pad | Pulse 2 | 0.25 | 3 to 4 frames volume swell | slow | always under the lead, never above it |
| Soundfont bass | Triangle | none | immediate | re-attack every note, 2 frame gap | no duty, so the rhythm is the only articulation |
| Rock kit | Noise plus DPCM | none | 1 frame | per hit | see the kit table in section 5.1 |
| Vocal or shout | DPCM | none | 1 frame | one shot sample | one per cue, at a section boundary |
| Harpsichord | Pulse 1 | 0.5 | 1 frame | fast pluck, no sustain | the royalty cue [F15] |
| Choir "ah" | Pulse 2, three arpeggio frames per note | 0.25 | 2 frames | sustained | reads as a choir only at slow tempo |

### 9.2 The VRC6 extension, which is where this style gets its width

| Fox element | VRC6 route | Why |
| --- | --- | --- |
| Saw bass in place of a soundfont bass | Sawtooth, octave down from the triangle line, or replacing it | The saw has a harmonic stack the triangle cannot produce; the VRC6 saw bass role is set out in `knowledge/music-styles/konami.md` section 3.7 |
| Wide pad under a memory cue | Saw with slow attack, third and fifth | The 2A03 cannot sound thick without arpeggiating, and a memory cue must not arpeggiate |
| Second melodic voice for the cell's fragment | Pulse 3, a fifth or an octave from the lead | The fragment quote in section 3.2 needs its own voice to read as a quote |
| Extra octave shimmer on the hook peak | Pulse 3 at the octave, few cents sharp | The peak note is the identity note, and this doubles it without a doubling artefact |

The rule that keeps it honest: **the lead stays on the 2A03**. VRC6 supplies width, bass weight and the
quote voice, never the hook.

### 9.3 Voice budget for our cues

4 voices maximum on 2A03, 7 with VRC6, consistent with the corpus median of 4 voices per piece [F0]:

1. Pulse 1: lead or hook.
2. Pulse 2: piano, pad, or the answering voice.
3. Triangle: bass, defined as a melodic counter line rather than a floor.
4. Noise: kit, with DPCM swapped in for the kick when the cue is a battle.
5. VRC6 pulse 3: fragment quotes and the octave shimmer.
6. VRC6 saw 1: bass weight or pad.
7. VRC6 saw 2: only for a set piece, and only below the lead.

---

## 10. Human touches, and what makes a machine performance sound like Fox

Fox's human element comes from the source material: real piano playing, real guitar, sung melodies,
and sampled instruments with round robin behaviour. On the chip the equivalent list, each with a
number:

1. **Do not quantise the lead.** The chip resolution is one frame, 16.7 ms [S62, S63]; a 1 to 2 frame
   deviation on the answering voice reads as played. Never on the bass.
2. **Detune the whole track, not the note.** 25 to 50 cents is documented [F1, F11]. On our side, 20
   to 40 cents applied to the pitch period of every channel except the noise is the equivalent, and it
   is a cue level decision, not a note level one.
3. **Delayed vibrato.** Start a small period wobble 2 to 4 frames after the attack, low period byte
   only [S62, S63].
4. **Breathe at the phrase end.** One eighth rest at the end of every 4 bar phrase on the lead voice.
   With our corpus at 3.06 melody notes per bar [F0], that rest is a measurable 8 percent of the
   melodic surface.
5. **A grace note on the repeat.** A 1 frame upper neighbour before a repeated note, on the second
   statement only.
6. **Late resolutions.** The hook's peak lands on a suspension and resolves at the next bar. This is
   the chord tone share finding (47 to 68 percent [F7, F8, F9]) turned into a gesture.
7. **Swing the sixteenths by 1 frame.** With 60 percent of durations a sixteenth [F0], the sixteenth
   grid is the whole surface, and 1 frame of swing per pair is audible and cheap.
8. **Never normalise the dynamics.** The music box and the full band are supposed to be 12 dB apart.
9. **Place a few notes slightly off the grid, on purpose.** Home is in swing time, and a few of its
   notes are placed slightly off-tempo so the track sounds played live rather than programmed [F22].
   On our side that is the same 1 to 2 frame deviation as item 1, applied to three or four notes per
   section instead of everywhere, which is what keeps it from reading as sloppy.

---

## 11. Applying leitmotif transformation to K, Z, P and H

The four cells are ours, from `knowledge/CHARACTER-BIBLE.md`, and they are listed here only as
interval vectors and rhythm shapes, which is how a generator needs them.

| Cell | Notes | Interval vector (semitones) | Range | Rhythm | Function |
| --- | --- | --- | --- | --- | --- |
| K | 4 notes | minus 4, plus 2, plus 2 | 4 | dotted quarter plus three eighths (3 beats) | family call, A minor |
| Z | 3 notes | plus 5, plus 4 | 9 | three quarter notes (3 beats) | sunny, C major |
| P | 6 notes | plus 3, plus 4, plus 5, minus 2, minus 3 | 12 | three eighths rising, three eighths falling (3 beats) | tide, E minor |
| H | 4 notes | minus 1, minus 4, minus 1 with silence between the two pairs | 6 | two cells of two notes, silence between | cold, D minor |

### 11.1 The recognition budget

Before the operations, the guard. A listener recognises a cell from its contour first and its exact
intervals later [S47], so an operation may change at most two of these four invariants at once
`[inference]`:

1. The first interval's sign and rough size (a fall of a third, a rise of a fifth).
2. The rhythm ratio between the first and last attack (long then short, or even then uneven).
3. The register band of the statement (within 12 semitones of the original median pitch).
4. The direction of the first three notes (the contour).

That is the practical version of "never rewrite the shape so it cannot be recognised".

### 11.2 Inversion (recipe FOX-33)

| Cell | Inverted vector | Worked example, arithmetic only | When |
| --- | --- | --- | --- |
| K | plus 4, minus 2, minus 2 | from the same start: a leap up of a major third, then two whole steps down; the checkmark becomes an arch | Konrad's cue in the "wrong" route, where his authority turns against the family |
| Z | minus 5, minus 4 | a falling fourth then a falling major third: the sun arpeggio becomes a sigh | Zander in defeat, or the same cue slowed |
| P | minus 3, minus 4, minus 5, plus 2, plus 3 | the wave turns into a plunge and a recovery: same crest position, opposite direction | Percy in a storm scene |
| H | plus 1, plus 4, plus 1 | the half step rises: the bident points up, which is the god form reveal | Hadrian's boss theme |

Rule: invert the intervals, keep the rhythm and the register. Inverting both the intervals and the
rhythm produces a new cell, not a variant `[inference]`.

### 11.3 Augmentation and diminution (recipe FOX-34)

At 124.5 bpm, one beat is 0.482 s and a 3 beat cell is 1.446 s [arithmetic from F0]:

| Factor | Beats per cell | Seconds at 124.5 | Use |
| --- | --- | --- | --- |
| 0.5 (diminution) | 1.5 | 0.72 | the cell as a rhythmic tag inside a battle loop |
| 1.0 | 3 | 1.45 | default statement |
| 2.0 (augmentation) | 6 | 2.89 | memory cue, and it fills 1.5 bars of 4/4 |
| 4.0 | 12 | 5.79 | the cell as a harmonic ground under a 3 bar section |

Augmentation is also the safest way to make a cell work at 60 bpm: keep the same sounding length by
doubling twice and halving the tempo `[inference]`.

### 11.4 Mode swap (recipe FOX-35)

The trap, stated plainly: changing the mode changes the intervals, and the intervals are the cell.
For K (A minor, vector minus 4, plus 2, plus 2), moving to A major turns the minus 4 into minus 3
and destroys the identity marker, but moving to A Dorian keeps the minus 4 intact because the note a
major third below the start stays natural. Therefore:

| Cell | Swap that keeps the vector | Swap that changes the vector | Verdict |
| --- | --- | --- | --- |
| K | A minor to A Dorian, or A minor to A Phrygian (flat second added by the harmony) | A minor to A major | do the harmony, not the melody |
| Z | C major to C Lydian | C major to C minor (plus 5 becomes plus 5, plus 4 becomes plus 3) | harmonic swap only |
| P | E minor to E Aeolian or E Dorian | E minor to E major (plus 3 becomes plus 4) | use for the "triumph" only, where the change is the point |
| H | D minor to D Phrygian (the flat second is already the cell's flavour) | D minor to D major (the half step disappears) | keep the half step, change the chords |

The general recipe: **apply the mode swap to the accompaniment and leave the cell alone**, and reserve
a real vector change for the one moment in the story where the character's meaning changes
`[inference, consistent with F1's syncopation-only recasts]`.

### 11.5 Tempo change (recipe FOX-36)

Multipliers, with what each buys:

| Multiplier | K at 124.5 becomes | Reads as |
| --- | --- | --- |
| 0.5 | 62 bpm | grief; the leap becomes a sob, and the cell needs augmentation to stay audible |
| 0.8 | 100 bpm | memory; the default for a flashback |
| 1.0 | 124.5 | the family call |
| 1.5 | 187 | panic; the eighths become sixteenth-feeling and the dotted quarter disappears |
| 2.0 | 249 | machine; use only with a drum loop and no reverb |

Documented precedent for the extreme end: a whole track stretched to 15 percent speed [F1], and a
30 percent tempo cut doubling as a "different song" fix in the Deltarune material, where BIG SHOT's
scrapped predecessor became the released track with the same ideas at a new tempo [F12].

### 11.6 Rhythmic displacement (recipe FOX-37)

| Operation | Instruction | Effect on K |
| --- | --- | --- |
| Shift by an eighth | start the cell on the "and" of 1 | the minus 4 leap lands on beat 2 instead of 1, and the cell sounds answered rather than stated |
| Shift by a sixteenth | start on the "e" of 1 | reads as an error until it repeats, then reads as style |
| Re-bar to 3/4 | keep the notes, give the dotted quarter a whole bar | the cell states once per bar and the loop is 8 bars instead of 6 |
| Rotate | start from the third attack | a new cell whose relationship to K is audible but unnameable: the fragment extraction of section 3.2 |
| Silence subtraction | remove one of the four attacks | the cell becomes a call with a gap, which is exactly the H pattern applied to K |

Displacement is the highest value operation for us because it costs no new material and it is the one
move the evidence documents twice in the metre direction [F1].

### 11.7 Instrumentation swap (recipe FOX-38)

Documented model: the same melody as solo guitar, then piano plus strings, then a music box [S13], and
the same cell as an orchestra, a polka, and a harpsichord piece [F15].

| Route | K | Z | P | H |
| --- | --- | --- | --- | --- |
| Pulse 0.5 lead | the family call in full | the sun statement | the tide crest | the bident |
| Pulse 0.125, fast decay | music box memory | a toy version for a child scene | a nursery version | a warning, thin and cold |
| Triangle one octave down | threat | n/a, the arpeggio loses its rise | the deep sea | the underworld |
| VRC6 saw | never the lead | never the lead | the pad under the crest | the drone under the silence |
| VRC6 pulse 3 quotation | the fragment quote | the fragment quote | the third above | the octave above |

Rules: an instrumentation swap must change at least two of duty, decay, octave and voice count, or the
listener hears a mistake rather than a transformation `[inference]`. Never swap the instrument and the
mode in the same statement; do one per section.

### 11.8 The combination table for our score

| Pair | What they share | Safe combination | Unsafe |
| --- | --- | --- | --- |
| K and Z | K starts with a fall of a third, Z with a rise of a fourth, so they are near mirrors | state K then Z as a question and answer, one bar each | never superimpose them: the fall and rise fight for the same beats |
| K and P | both are 3 beats long | K as the call and P as the tide under it at half speed | P augmented over K at tempo makes both unrecognisable |
| Z and P | both ascend first | a shared rising third, then diverge | do not put both in a boss cue |
| P and H | both descend in their second half | P's fall answered by H's half step, one bar apart | do not let H's silence fall inside P's crest |
| All four | one cell family | the overture states all four in 8 bars, one bar each, in the order K, Z, P, H, and never again in full together | never restate all four after the overture; quote fragments instead [F13 model] |

---

## 12. What to avoid

1. Repeating a cell exactly three times in a row. The measured preference is 2.7 to 1 for varied over
   literal repetition [S49]; the third statement must carry an operation.
2. Writing a 40 bar tune. The repertoire is 3 to 5 note cells, 2 to 4 bar phrases, and 8 to 16 bar
   sections [F0, F17].
3. Quantising the lead perfectly, then adding vibrato from the first frame. Both read as machine
   output [S62, S63].
4. Detuning individual notes. Fox's tuning is a whole-track property [F1, F11].
5. Reaching for harmonic complexity. The measured harmony here is simpler than the NES comparison set
   and the complexity lives in the melody [F7, F8, F9].
6. Writing a melody that sits on chord tones. 47 to 68 percent is the target, not 80 [F7, F8, F9].
7. Treating the median tempo of the corpus (124.5) as the default. The style runs a 2:1 tempo spread.
8. Writing odd metre for its own sake. The documented metre events are re-barrings of one cell [F1].
9. Using a sampled choir where a DPCM shout is enough, or an arpeggiated pad where a saw is enough
   (section 9.2).
10. Reproducing the topology of the published leitmotif network (which cell quotes which, in which
    order, at which timestamps). Our four cells are ours; what we take from this study is the
    operation, never the map [PLAN-V2 section 0 rule].
11. Quoting all four of our cells in every cue. A cell that is always present is no longer a signal.
12. Letting a comedy cue run two minutes. Documented comedy tracks are 0:17 to 0:57 [F2].

---

## 13. The 38 recipes

Machine readable rows in `data/recipes/fox.json`, family prefix FOX. Index:

| ID | Name | Where it goes |
| --- | --- | --- |
| FOX-01 | One cell, many dresses transformation ladder | whole score |
| FOX-02 | Fragment extraction from a parent cell | any cue that quotes a character |
| FOX-03 | Re-bar the cell instead of changing metre | memory and waltz cues |
| FOX-04 | Whole-track detune, 25 to 40 cents | any cue that needs to sound "off" |
| FOX-05 | Fifteen percent speed memory cue | flashback, secret |
| FOX-06 | Retrograde a finished cue | false victory, bad ending |
| FOX-07 | Medley coda over a 4 bar grid | finale, credits |
| FOX-08 | Suspended dominant as the default | every cue |
| FOX-09 | Flat six shadow bar | sad, boss approach |
| FOX-10 | Neapolitan sus4 two bar shadow | dread, dungeon |
| FOX-11 | Chromatic slip pivot with a held melody note | boss turn |
| FOX-12 | Augmented sixth substitution | boss climax |
| FOX-13 | Diatonic melody over a chromatic bass | battle |
| FOX-14 | Repeated note pedal hook | battle, boss |
| FOX-15 | Narrow chorus, wide verse | title, boss |
| FOX-16 | Two bar hook with an 8 to 16 bar drop | boss |
| FOX-17 | Ostinato boss engine plus one interval cell | boss |
| FOX-18 | Tempo ladder per cue type | whole score |
| FOX-19 | Serious idiom comedy cue, 15 to 40 seconds | joke encounters |
| FOX-20 | Two voice restraint cue | memory, death |
| FOX-21 | Fragment quote on the second pulse | any cue that quotes |
| FOX-22 | Arrangement changes before the melody | whole score |
| FOX-23 | Polka one-two with a driving kit | comedy boss |
| FOX-24 | Drum genre switch | per location |
| FOX-25 | Triangle as a soundfont bass replacement | every cue |
| FOX-26 | Harpsichord pluck for royalty | castle, queen |
| FOX-27 | One DPCM vocal event per cue | character cues |
| FOX-28 | Loop seam by fragment, not by cadence | every loop |
| FOX-29 | Three key areas in a boss track | boss |
| FOX-30 | Recognition budget guard | every transformed statement |
| FOX-31 | Unison recitation surface | battle, field |
| FOX-32 | Late resolution on the hook peak | every hook |
| FOX-33 | Inversion with rhythm and register held | any cue where a character's meaning turns |
| FOX-34 | Augmentation and diminution ladder | memory cue, harmonic ground |
| FOX-35 | Mode swap on the accompaniment only | recolouring a cue without losing the cell |
| FOX-36 | Tempo multiplier ladder | every reused cell at a new speed |
| FOX-37 | Rhythmic displacement set | the cheapest variation |
| FOX-38 | Instrumentation swap with the two invariant rule | reuse in a new scene |

---

## 14. Listening notes: ten tracks, what to listen for

Ear training only. No melody is written out. Each note names a section and a bar position and one
thing to count. Bar numbers are my arithmetic from the cited timestamp and tempo, and are given so a
listener can navigate, not as a claim about the score.

1. **Once Upon a Time, bars 1 to 8** [F1, F14]. This is the parent cell. Count how many notes are in
   the statement before the first change of direction, and whether the rhythm or the intervals carry
   the identity. Then play Start Menu: the same cell with the accompaniment removed [F14]. Ask which
   of the two you would recognise from three notes, and note that the answer is the stripped one.
2. **Hopes and Dreams, bars 1 to 32** [F1, F6, F7]. At 171 bpm one bar is 1.404 s, so 0:44 is bar 31
   and 1:07 is bar 48. Listen to bars 1 to 31 and count how many times the main cell is fully stated
   (the answer at 0:44 is a new part, not a repeat). Then listen to bars 48 to 63 for the Flowey cell
   entering at bar 56 (1:18) and the Hopes and Dreams variant at bar 48 (1:07) and bar 80 (1:52).
   What to count: how many distinct cells you can name in the first 56 bars. Four is the answer the
   wiki's timing gives [F1].
3. **MEGALOVANIA, first two passes** [F8]. At 120 bpm a bar is 2.0 s, so 1:00 is bar 30 and 2:00 is
   bar 60. The analysis gives 0.42 beats per note across 272 beats, so the loop is about 68 bars of
   melody equivalents: listen to bars 1 to 30 and decide how many notes you hear on the surface per
   bar, then check it against 9 to 10. Then count the flat seven chords.
4. **Bonetrousle, bars 1 to 19** [F9, F0]. At 150 bpm a bar is 1.6 s, so 0:30 is bar 19. The published
   analysis gives 0.67 beats per note and 85 percent diatonic with 68 percent chord tones. Listen for
   the polka one-two accent and decide which voice states it, and whether the lead is on or off the
   chord on each strong beat.
5. **Attack of the Killer Queen, bars 1 to 10** [F11, F15]. At 144 bpm a bar is 1.667 s, so bar 10 is
   0:16, where the arranger puts the pivot to the diminished triad. Listen to bars 1 to 10 and count
   the chords before the slip. Then listen to bars 19 to 21 (0:33 is bar 20) for the false relation
   and decide whether you hear the semitone as a mistake or as a colour.
6. **Attack of the Killer Queen, bars 25 to 49** [F15]. Bar 25 is 0:42, bar 28 is 0:46, bar 40 is 1:06,
   bar 41 is 1:09 and bar 49 is 1:22. Listen for the harpsichord entering at bar 41 and ask whether the
   harmony changed there or only the timbre. The arranger's reading is that the harmony stayed put and
   the descent in the melody did the work.
7. **BIG SHOT, bars 1 to 49** [F12]. At 140 bpm a bar is 1.714 s, so bar 32 is 0:55 and bar 48 is 1:23.
   At bar 32 the key moves from B flat minor to C sharp major. Listen to bars 25 to 32, then to the same
   length after, and decide what else changed: kit, lead timbre, or only the key. Then find bar 72
   (2:03), where the third key area starts, and bar 80 (2:17).
8. **The Choice, bars 1 to 2** [F1, F20, F24]. The source track is 120 bpm in the game file and
   101.906 on the OST, 4/4 [F24]; The Choice is part of it stretched to 15 percent speed [F1, F20],
   which is 18 bpm and a bar of 13.33 s. A 20 s window is therefore about 1.5 bars: play bars 1 to 2
   (0:00 to 0:27) and count the attacks. Then play the same 27 s of the source track and count again.
   The lesson is that a cell can survive a 6.7 times tempo reduction, which is the strongest evidence
   for the "frame changes, cell stays" rule in section 3.3.
9. **Final Power, bars 1 to 4, against the last 14 bars of Hopes and Dreams** [F1, F21]. Final Power
   is 140 bpm, 4/4, A flat major, 17 s in the game file, and it plays at 92 percent speed in game
   [F21], so a bar is 1.714 s and the whole track is 9.9 bars (about 9 at the in-game speed, where a
   bar is 1.86 s). Listen to bars 1 to 4 (0:00 to 0:07), then the last 14 bars of Hopes and Dreams at
   171 bpm (19.7 s), and decide whether you can hear the reversal without being told. If you cannot,
   the practical lesson is that listeners do not track direction as reliably as composers think, which
   is why retrograde is a safe operation for us.
10. **Home, bars 1 to 8, then Home (Music Box), bars 1 to 8** [F1, F22, F23, S13]. Home is 114 bpm in
   sections A and B and 124 in section C, 4/4, A major, 2:03 long, in swing time, and a few of its
   notes sit slightly off-tempo on purpose so it sounds played rather than programmed [F22]. Eight
   bars at 114 is 16.8 s, so play 0:00 to 0:17 twice, once per track, and count the voices. Home
   (Music Box) is one instrument for the whole track, the SGM music box sample [F23]. Then listen to
   Snowy and Snowdin Town back to back and count how many new timbres appear before the melody
   changes. The documented answer is that the melody stays and the arrangement changes [S13].

---

## 15. Sources

All links read on 2026-10-21 unless stated. S-ids are existing rows in `MUSIC-STYLE-BIBLE.md` and
`MUSIC-HOOK-GRAMMAR.md`, cited so the three files cannot drift.

| ID | Source | Link | What it supports |
| --- | --- | --- | --- |
| F0 | Our own corpus statistics, `D:\Musikage-Corpus\style-pp\stats\toby_fox.json`, schema `musikage-style-pp/1`, generated 2026-10-21T19:49:50, 14 pieces, Undertale only | local file | Every number in section 2.1, the chord quality shares in 6.1, the tempo and metre counts, the voice statistics, the key detector caveat |
| F1 | Undertale Wiki, Leitmotifs | https://undertale.wiki/w/Leitmotifs | The reuse lists and their track counts, Final Power as a reversal, The Choice at 15 percent speed, the 3/4 and 4/4 re-barrings, Fallen Down's 25 cent tuning, the free soundfonts statement and its 2015 source tweet |
| F2 | Wikipedia, Undertale Soundtrack | https://en.wikipedia.org/wiki/Undertale_Soundtrack | 101 tracks and 130:28 runtime, FL Studio, self taught, little iteration except the track Undertale, FamiTracker abandoned, over 90 percent written for the game, Megalovania's earlier history, influences, music before programming, the track lengths used in section 12 |
| F3 | Fox, post of 2015-09-19 (archived): most of the music made with free soundfonts and synths | https://web.archive.org/web/20151129193949/https://twitter.com/FwugRadiation/status/645229690668613632 | The palette claim, first hand |
| F4 | Square Enix Blog, "LIVE A LIVE: a conversation between Yoko Shimomura and Toby Fox, part 2", 2023-05-19 | https://square-enix-games.com/en_US/news/live-live-yoko-shimomura-toby-fox-pt-2 | Learning by ear from Final Fantasy, Super Mario RPG and Live A Live, attention to the emotion of chord progressions, writing music before the scene |
| F6 | Undertale Wiki (Fandom), Hopes and Dreams | https://undertale.fandom.com/wiki/Hopes_and_Dreams | 180 bpm in the game file, 170.667 on the OST, slowed to 95 percent, Anamanaguchi inspiration, all instruments free samples except bass and rhythm guitar, thirteen project versions, the Doctor motif at 1:20 |
| F7 | Hooktheory theorytab, Hopes and Dreams | https://www.hooktheory.com/theorytab/view/toby-fox/hopes-and-dreams | B flat major, 171 bpm, 4/4, melody ranges, 1.12 beats per note across 504 beats, 100 percent diatonic, 47 percent chord tones, chord complexity 11, melodic complexity 48, tension 90 to 92, chord-bass melody 94 |
| F8 | Hooktheory theorytab, MEGALOVANIA | https://www.hooktheory.com/theorytab/view/toby-fox/megalovania | D minor, 120 bpm, 4/4, 52 semitone span, 0.42 beats per note across 272 beats, 85 percent diatonic, 58 percent chord tones, chord complexity 59 and 74, melodic complexity 94, chord-bass melody 99, flat seven as the most used chord, Dance/Electronic tag |
| F9 | Hooktheory theorytab, Bonetrousle | https://www.hooktheory.com/theorytab/view/toby-fox/bonetrousle | 30 semitone range, 0.67 beats per note across 144 beats, 85 percent diatonic, 68 percent chord tones, chord complexity 28, melodic complexity 96, chord-bass melody 84 |
| F10 | Hooktheory theorytab, Attack of the Killer Queen | https://www.hooktheory.com/theorytab/view/toby-fox/attack-of-the-killer-queen | A minor, 144 bpm, 4/4, melody G sharp 4 to D 6, melodic complexity 90, chord-melody tension 71, novelty 48 |
| F11 | Deltarune Wiki, Attack of the Killer Queen | https://deltarune.wiki/w/Attack_of_the_Killer_Queen | 144 bpm, A minor plus 40 cents, 4/4, 2:00, credits to Fox, Lena Raine and Marcy Nabors, Nabors transcribing from Fox playing piano and singing |
| F12 | Deltarune Wiki, BIG SHOT | https://deltarune.wiki/w/BIG_SHOT | 140 bpm, 4/4, the three key areas with timestamps, unintelligible vocals, the EarthBound WOW sample, the scrapped predecessor track |
| F13 | Deltarune Wiki, Leitmotifs | https://deltarune.wiki/w/Leitmotifs | Don't Forget in eleven tracks and its last 6 or 9 notes split off, The Second Sanctuary built from notes 3 to 6 of Dark Sanctuary part 1 |
| F14 | Jason Yu, "An examination of leitmotifs and their use to shape narrative in UNDERTALE", part 1, 2015 | http://jasonyu.me/undertale-part-1/ | The main cell as the main melody in no fewer than 13 tracks, Start Menu as the cell stripped to melody alone |
| F15 | J. Shaw, orchestral arrangement notes for Attack of the Killer Queen, undated page read 2026-10-21 | https://www.jshaw.co.uk/single-post/attack-of-the-killer-queen | Half sharp tuning, the progression timestamps, the diminished pivot, the false relations, the secondary dominant, the augmented sixth, the harpsichord as royalty, the polyrhythm reading |
| F17 | Queen's University student paper on leitmotif in Undertale, undated paper read 2026-10-21, used as a student analysis, not as authority | https://queensu.scholaris.ca/server/api/core/bitstreams/374bdf25-51bc-41f9-aeb3-92aa40b12b5c/content | The medley form of Hopes and Dreams as 8 and 4 bar loops per theme, the narrative recap reading |
| F18 | RPGFan, Deltarune soundtrack review, Chapters 1 to 4 | https://www.rpgfan.com/music-review/deltarune-soundtrack-chapters-1-4/ | Lena Raine's presence on Attack of the Killer Queen, Sega Genesis like synths, "new melodic movements every ten seconds" |
| F19 | Not Normal Music, track-by-track Deltarune writeup, 2024-01-06 | https://notnormalmusic.wordpress.com/2024/01/06/we-will-rock-you/ | The fan reading of a 13 second retro intro before the track opens up, and the Berdly motif proportions; used only as a fan perception, and named as contradicted by F10 and F11 on metre |
| F20 | Undertale Wiki, The Choice, read 2026-10-22 | https://undertale.wiki/w/The_Choice | The track is the later part of the track Undertale, pitched and heavily stretched, and plays at 90 percent speed in the genocide route |
| F21 | Undertale Wiki, Final Power, read 2026-10-22 | https://undertale.wiki/w/Final_Power | 140 bpm, A flat major, 4/4, 0:17 in the game file, 92 percent playback in game, and the track as a reversed, lower pitched, slowed version of the first melody change in Hopes and Dreams |
| F22 | Undertale Wiki, Home (soundtrack), read 2026-10-22 | https://undertale.wiki/w/Home_(soundtrack) | 114 bpm in sections A and B, 124 in section C, A major, 4/4, 2:03, swing time, and a few notes placed slightly off-tempo on purpose to sound live |
| F23 | Undertale Wiki, Home (Music Box), read 2026-10-22 | https://undertale.wiki/w/Home_(Music_Box) | The whole track is one instrument, the SGM music box sample; plays at 80 percent speed on the VHS tape scene |
| F24 | Undertale Wiki, Undertale (soundtrack), read 2026-10-22 | https://undertale.wiki/w/Undertale_(soundtrack) | 120 bpm in the game file, 101.906 on the OST, 4/4, E flat major then E major at 5:20, 6:00 in the game file, and the track played at 0.85 speed in game |
| S13 | `MUSIC-STYLE-BIBLE.md` source S13 (Toby Fox soundtrack analysis) | see the bible section 6 | Papyrus's polka one-two rhythm, the snow field two instrument texture, the music box version of Home, the main cell as the game's leitmotif |
| S45, S47, S49, S62, S63 | `MUSIC-HOOK-GRAMMAR.md` sources | see that file section 10 | Recognition times, contour versus interval memory, the 2.7 to 1 varied repetition preference, the chip's frame, duty and volume resolution |

---

## 16. Limits of this document

1. I did not listen to any audio, and the listening notes are instructions for a human, not reports.
2. Our corpus has 14 Undertale pieces and zero Deltarune pieces [F0]. Every Deltarune claim here is
   from a wiki, an arranger's analysis or a review, and the Deltarune numbers are therefore thinner
   than the Undertale ones. The corpus target in the stats file itself says 30 pieces were wanted and
   14 exist [F0, `meets_30_piece_target: false`].
3. Our key detector disagrees with published keys on major key tracks (section 0), so mode counts in
   section 2.1 should be read as a detector result, not as musical fact.
4. Hooktheory figures are crowd sourced and describe whole analysed melody sections, not hooks.
5. The medley form in section 3.4 rests partly on a student paper [F17], flagged as such, and the form
   conclusion is also supported by the wiki's own timings [F1].
6. Fan analyses disagree on the metre of Attack of the Killer Queen; I followed the wiki and Hooktheory
   and recorded the disagreement.
7. No melody in this file is transcribed, and the recipes are abstract operations. Any generated cue
   must still pass `tools/melody_guard.py` before use, per `PLAN-V2-2026-10-21.md` section 6 item 5.
