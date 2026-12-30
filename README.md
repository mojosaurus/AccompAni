# Project AccompAni

Every Carnatic violin student knows the space between finishing one set of lessons and waiting for a guru to introduce the next. After completing my *Sarali varisais*, I found myself in that exact phase—needing to solidify my bowing, fingering, and rhythmic stability at my current skill level before stepping up to the next stage.

The breakthrough came when my nephew-in-law, *Anirudh* or *Ani*, as we call him—sang a few *alankarams* for me to shadow on the violin. Playing alongside his voice turned solitary drills into an intuitive musical dialogue, helping me lock into the *tala* and refine my phrasing in real time.

**AccompAni** grew directly out of those play-along sessions with Ani. Built as an exhaustive, grammatically compliant library of practice tracks tailored to each skill level, this project gives learners a structured way to strengthen bowing control, finger placement, and rhythmic confidence—bridging the gap between lessons so you are always ready for what your guru teaches next.

**Project AccompAni** is a grammatically strict Carnatic violin practice companion and interactive playalong designed for students progressing systematically through *Abhyasa Ganam* (technical foundational exercises).

## Violin Tuning

Carnatic violin tuning is **`.S – .P – S – P`**:

- 4th / lowest string: Mandra Sa (`.S`)
- 3rd string: Mandra Pa (`.P`)
- 2nd string: Madhya Sa (`S`)
- 1st / highest string: Madhya Pa (`P`)

There is no open Tara Sa string. `Ṡ` is the 3rd finger on the Madhya Pa string. Melsthayi notes above `Ṡ` (`Ṙ Ġ Ṁ Ṗ`) are played further up that same string with a position shift. In the mandra sthayi, `.D` and `.N` sit on the Mandra Pa string, while `.S` and any lower-string fingers sit on the Mandra Sa string.

## Graded Curriculum

The app ships a 126-exercise graded curriculum. Choose a raga on the home screen to see that raga’s full progression; levels with no exercises for the chosen raga stay hidden.

Mayamalavagowla and the janya ragas keep their existing graded sets. Shankarabharanam uses a dedicated 71-exercise curriculum in `data/curricula/shankarabharanam.json`, covering:

0. Finger placement and intonation
1. Sarali Varisai
2. Janta Varisai
3. Mandra and melsthayi extensions
4. Dhatu Varisai
5. Alankaram
7. Gamaka and phrasing
8. Speed building

Each exercise shows its focus (**Bowing**, **Fingering**, or **Both**), whether it is a speed drill, whether it is traditional or newly composed, its source when given, and its fingering, bowing, and articulation guidance. The catalog can be filtered by level, raga, focus, and speed drill. The speed-building method is included in the app.

The six ragas are Mayamalavagowla, Shankarabharanam, Mohanam, Hamsadhwani, Malahari, and Bilahari. Playback uses each raga’s own swarasthanas, including Bilahari’s bhashanga `N₂`, plus mandra and tara octaves, karvai sustains, Adi and the other talas in the Shankarabharanam set (Jhampa, Dhruva, Ata, Sankirna Eka, Misra Chapu), mixed speeds within an exercise, variable-length yati lines, slurs, and 2nd/3rd/4th-speed groups.

Additional ragas can be added later by dropping another catalog-schema file into `data/curricula/`.

## Supplementary Practice

The earlier generated modules remain available as **supplementary practice** for Mayamalavagowla, Mohanam, Hamsadhwani, Malahari, and Bilahari:

- Stepwise motifs (formerly labeled Alankara Varisai; true Sapta Tala Alankarams are Level 5)
- Cumulative sthayi extensions
- Bowing and kala drills, with compact 2nd-speed groups such as `SR GM PD NṠ`
- Single-skip motifs

Shankarabharanam no longer ships those generated supplementary drills; the dedicated curriculum supersedes them. Regeneration skips supplementary books for any raga that has a file in `data/curricula/`. Ascending lines follow arohanam; descending lines follow avarohanam. Generated phrases are checked so they do not introduce foreign swaras, illegal ascent notes, or broken tala counts.

## Playalong Features

- **Auto-advance:** Each exercise page has an **Auto-advance to next exercise** checkbox. Unchecked, the current exercise loops. Checked, finishing an exercise waits one second, then starts the next one and keeps playing. After the last exercise in the list, playback stops. In Random order, auto-advance plays each exercise once, then stops. The checkbox stays reachable on phones and keeps its setting while you move between exercises.
- **Level master list:** After you choose a raga, every level of that raga has a combined page with the notation of that raga’s exercises in order, each under its title. Open it from the raga’s level tile or from that level’s exercise list. Supplementary Practice has its own master list. Play runs through the exercises in sequence, highlighting and scrolling to the current notes, then loops back to the first exercise until stopped. You can start from any exercise. Each exercise keeps its own raga pitches, tala, and speed, including variable-length yati lines. Pace, swara audio, and tambura controls work on this page, with the same one-second pause between exercises. Auto-advance follows the same raga-scoped exercise list.
- **Continuous 4-String Tambura:** Synthesized in real time via the Web Audio API, defaulted to **Shruti E** (`3 Katta`), **Pa** string tuning, and **Volume 50**.
- **Violin Bowing & Slur Visualization:** Renders curved slur arcs and alternating Down-bow (`⊓`) / Up-bow (`∨`) markings above the notation.
- **Cross-Device Responsive UI:** Designed for laptop/desktop, iPad/tablet, and mobile browsers, with a collapsible control bar on small screens.

## Local Generation, Tests & Development

```bash
uv run main.py --generate-only
python3 -m unittest discover -s tests -v
node tests/test_notation.mjs
uv run main.py
```

The tests check every curriculum exercise for allowed swaras, directional and bhashanga rules (including across avartanam boundaries), tala counts, and variable-length yati lines. Other ragas still end on madhya Sa; Shankarabharanam keeps the approved endings, including the Level 0 Pa placement drill. They also confirm that regenerating output does not restore Shankarabharanam supplementary drills, and that compact 2nd-speed groups occupy one akshara per pair.

GitHub Pages serves the app from a project subpath such as `/AccompAni/`. Asset URLs are resolved relative to that folder, including when the trailing slash is missing.
