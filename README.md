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

Pick a raga on the home screen to see that raga’s full progression. The standalone *Janya Ragas* level has been folded into each raga’s own levels.

Levels:

0. Finger placement and bow basics
1. Sarali-style varisai
2. Janta varisai
3. Mandra and melsthayi extensions
4. Dhatu varisai
5. Alankarams
7. Gamaka and phrasing
8. Speed building

Mayamalavagowla keeps its original 42 exercises. Malahari keeps its original three exercises, now placed in the matching skill levels. Shankarabharanam has the full standard Sarali and Janta sets. Each other covered raga has a graded set at every level above, adapted to that raga rather than copied from Mayamalavagowla.

Covered ragas: Mayamalavagowla, Malahari, Shankarabharanam, Mohanam, Hamsadhwani, Bilahari, Arabhi, Devagandhari, Kedaram (taught for the request name *Kedar*), Begada, Atana, Shuddha Saveri, Kadanakutuhalam, Nalinakanti, Garudadhwani, and Niroshta.

Kannada is omitted: Darbar and the Wikipedia janya list disagree on its arohana and avarohana.

Where traditions differ, the app records the chosen version on the raga card:

- Mohanam is taught with R2 G3 D2; parentage is variously given as Harikambhoji, Kalyani, or Shankarabharanam.
- Shuddha Saveri is filed under Shankarabharanam, noting that the same varja scale can be derived from other melas.
- Begada follows the 29th-mela N3 outline `S G R G M P D P Ṡ / Ṡ N D P M G R S`. Darbar’s Harikambhoji / N2 version is noted and not mixed in.
- Atana follows Wikipedia’s `S R M P N Ṡ / Ṡ N D P M P G R S`. Anya G2 and N2 are omitted because a beginner-safe prayoga set could not be pinned tightly enough.
- Devagandhari uses the bhashanga descent `Ṡ N3 D2 N2 D2 P`.
- Kedaram is the Carnatic raga, not Hindustani Kedar.

Vakra and phrase-driven ragas skip drill types that cannot be done grammatically. Those skips are listed on the raga card. Playback uses each raga’s own swarasthanas, including Bilahari and Devagandhari `N₂`.

Each exercise shows its focus (**Bowing**, **Fingering**, or **Both**), whether it is a speed drill, and its fingering, bowing, and articulation guidance.

## Supplementary Practice

The earlier generated modules remain available as **supplementary practice** for ragas whose grammar can support mechanical generation:

- Stepwise motifs
- Cumulative sthayi extensions
- Bowing and kala drills
- Single-skip motifs

Mechanical supplementary drills are **not** generated for Devagandhari, Kedaram, Begada, Atana, Kadanakutuhalam, or Nalinakanti, because a shifted scale window would break vakra or phrase rules.

## Playalong Features

- **Continuous 4-String Tambura:** Synthesized in real time via the Web Audio API, defaulted to **Shruti E** (`3 Katta`), **Pa** string tuning, and **Volume 50**.
- **Violin Bowing & Slur Visualization:** Renders curved slur arcs and alternating Down-bow (`⊓`) / Up-bow (`∨`) markings above the notation.
- **Cross-Device Responsive UI:** Designed for laptop/desktop, iPad/tablet, and mobile browsers, with a collapsible control bar on small screens.

## Local Generation, Tests & Development

```bash
python3 -m helpers.curriculum_builder
python3 main.py --generate-only
python3 -m unittest discover -s tests -v
node tests/test_notation.mjs
python3 main.py
```

The tests check every curriculum exercise for allowed swaras, directional, vakra, and bhashanga rules (including across avartanam boundaries), tala counts, and endings on madhya Sa. They also confirm that each covered raga has exercises at every required level, and that mechanical supplementary output is omitted for vakra ragas.
