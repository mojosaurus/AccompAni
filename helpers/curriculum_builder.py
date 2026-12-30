"""Build the expanded AccompAni curriculum from verified raga grammars."""
from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence

from .grammar import check_exercise

ROOT = Path(__file__).resolve().parent.parent
CURRICULUM_PATH = ROOT / "data" / "curriculum.json"

LEVEL_NAMES = {
    0: "Level 0: Finger Placement & Bow Basics",
    1: "Level 1: Sarali-style Varisai",
    2: "Level 2: Janta Varisai",
    3: "Level 3: Sthayi Extensions (Mandra & Melsthayi)",
    4: "Level 4: Dhatu Varisai (Skips & Zigzags)",
    5: "Level 5: Alankarams",
    7: "Level 7: Early Gamaka & Raga Phrasing",
    8: "Level 8: Speed Building (Tri-Kala & Agility)",
}

SB_RATIOS = {"S": 1.0, "R": 9 / 8, "G": 5 / 4, "M": 4 / 3, "P": 3 / 2, "D": 5 / 3, "N": 15 / 8}
MM_RATIOS = {"S": 1.0, "R": 16 / 15, "G": 5 / 4, "M": 4 / 3, "P": 3 / 2, "D": 8 / 5, "N": 15 / 8}

REQUIRED_LEVELS = (0, 1, 2, 3, 4, 5, 7, 8)
COVERED_NEW = [
    "shankarabharanam",
    "mohanam",
    "hamsadhwani",
    "bilahari",
    "arabhi",
    "devagandhari",
    "kedaram",
    "begada",
    "atana",
    "shuddhasaveri",
    "kadanakutuhalam",
    "nalinakanti",
    "garudadhwani",
    "niroshta",
]


def adi(tokens: Sequence[str]) -> str:
    if len(tokens) != 8:
        raise ValueError(f"Adi line needs 8 tokens, got {len(tokens)}: {tokens}")
    a, b, c, d, e, f, g, h = tokens
    return f"{a}  {b}  {c}  {d}  | {e}  {f}  | {g}  {h}  ||"


def eka(tokens: Sequence[str]) -> str:
    if len(tokens) != 4:
        raise ValueError(tokens)
    return "  ".join(tokens) + "  ||"


def rupaka(tokens: Sequence[str]) -> str:
    if len(tokens) != 6:
        raise ValueError(tokens)
    return f"{tokens[0]}  {tokens[1]}  | {tokens[2]}  {tokens[3]}  {tokens[4]}  {tokens[5]}  ||"


def guide(strings: str, bow: str, region: str, articulation: str) -> dict:
    return {
        "stringsAndFingers": strings,
        "bowDirection": bow,
        "bowRegion": region,
        "articulation": articulation,
    }


def exercise(
    *,
    ex_id: str,
    raga_id: str,
    level: int,
    title: str,
    focus: str,
    notation: List[str],
    guidance: dict,
    kala: str = "1st-3rd",
    tala: str = "Adi Tala (4+2+2)",
    beats: int = 8,
    is_speed: bool = False,
    tradition: Optional[str] = None,
) -> dict:
    item = {
        "id": ex_id,
        "order": 0,
        "level": LEVEL_NAMES[level],
        "levelNum": level,
        "ragaId": raga_id,
        "tala": tala,
        "beatsPerCycle": beats,
        "kala": kala,
        "title": title,
        "focus": focus,
        "isSpeed": is_speed,
        "violinGuidance": guidance,
        "notation": notation,
    }
    if tradition:
        item["traditionNote"] = tradition
    return item


def raga_defs() -> List[dict]:
    return [
        {
            "id": "mayamalavagowla",
            "name": "Mayamalavagowla",
            "classification": "15th Melakarta (Symmetric Sampurna)",
            "arohanam": "S R1 G3 M1 P D1 N3 Ṡ",
            "avarohanam": "Ṡ N3 D1 P M1 G3 R1 S",
            "allowedSwaras": ["S", "R", "G", "M", "P", "D", "N"],
            "forbidInAscent": [],
            "swaraRatios": MM_RATIOS,
            "allowMechanicalSupplementary": True,
            "violinFingeringSummary": "Sa string: S(0), R1(1st, very close to nut), G3(2nd, wide stretch from R1), M1(3rd, touching G3). Pa string: P(0), D1(1st, very close to nut), N3(2nd, wide stretch from D1), Ṡ(3rd, touching N3). Identical finger frame on the Madhya Sa and Madhya Pa strings. There is no open Ṡ string.",
            "sources": [
                "https://www.shivkumar.org/music/basics/sarali-varisai.htm",
                "https://carnatic-circle.com/carnatic-lessonsnotes/varisais/sarali-varisai/",
            ],
        },
        {
            "id": "shankarabharanam",
            "name": "Shankarabharanam",
            "classification": "29th Melakarta (Symmetric Sampurna)",
            "arohanam": "S R2 G3 M1 P D2 N3 Ṡ",
            "avarohanam": "Ṡ N3 D2 P M1 G3 R2 S",
            "allowedSwaras": ["S", "R", "G", "M", "P", "D", "N"],
            "forbidInAscent": [],
            "swaraRatios": SB_RATIOS,
            "allowMechanicalSupplementary": True,
            "violinFingeringSummary": "Sa string: S(0), R2(1st, whole step from nut), G3(2nd, whole step from R2), M1(3rd, half-step touching G3). Pa string: P(0), D2(1st), N3(2nd), Ṡ(3rd, touching N3). Identical major-tetrachord frame on both strings. There is no open Ṡ string.",
            "sources": [
                "https://en.wikipedia.org/wiki/Dheerasankarabharanam",
                "https://en.wikipedia.org/wiki/Sankarabharanam_(raga)",
            ],
        },
        {
            "id": "mohanam",
            "name": "Mohanam",
            "classification": "Audava janya — commonly taught beside Shankarabharanam; parentage listed as Harikambhoji (28), Kalyani, or Shankarabharanam",
            "arohanam": "S R2 G3 P D2 Ṡ",
            "avarohanam": "Ṡ D2 P G3 R2 S",
            "allowedSwaras": ["S", "R", "G", "P", "D"],
            "forbidInAscent": [],
            "swaraRatios": {k: SB_RATIOS[k] for k in ("S", "R", "G", "P", "D")},
            "allowMechanicalSupplementary": True,
            "traditionNote": "Wikipedia records Mohanam as usually a janya of Harikambhoji (28), with alternate Kalyani and Shankarabharanam classifications. The swarasthanas used here are R2 G3 D2, which match the Shankarabharanam family used in this curriculum.",
            "violinFingeringSummary": "Varja: M, N. Sa string: S(0), R2(1st), G3(2nd) — cross directly from G3(2nd) to open P(0) without touching M. Pa string: P(0), D2(1st) — then Ṡ as the 3rd finger on the Madhya Pa string.",
            "sources": [
                "https://en.wikipedia.org/wiki/Mohanam",
                "https://artiumacademy.com/music-theory/carnatic-classical/ragas/mohanam",
            ],
        },
        {
            "id": "hamsadhwani",
            "name": "Hamsadhwani",
            "classification": "29th Melakarta Janya — Symmetric Audava",
            "arohanam": "S R2 G3 P N3 Ṡ",
            "avarohanam": "Ṡ N3 P G3 R2 S",
            "allowedSwaras": ["S", "R", "G", "P", "N"],
            "forbidInAscent": [],
            "swaraRatios": {k: SB_RATIOS[k] for k in ("S", "R", "G", "P", "N")},
            "allowMechanicalSupplementary": True,
            "violinFingeringSummary": "Varja: M, D. Sa string: S(0), R2(1st), G3(2nd) -> cross to open P(0). Pa string: P(0) -> drop 2nd finger directly onto N3 (major 3rd leap from open P, no D!), then Ṡ as the 3rd finger on the Madhya Pa string.",
            "sources": [
                "https://en.wikipedia.org/wiki/Hamsadhvani",
                "https://sujamusic.wordpress.com/hamsadhwani/",
            ],
        },
        {
            "id": "malahari",
            "name": "Malahari",
            "classification": "15th Melakarta Janya — Asymmetric Audava-Shadava",
            "arohanam": "S R1 M1 P D1 Ṡ",
            "avarohanam": "Ṡ D1 P M1 G3 R1 S",
            "allowedSwaras": ["S", "R", "G", "M", "P", "D"],
            "forbidInAscent": ["G"],
            "swaraRatios": {k: MM_RATIOS[k] for k in ("S", "R", "G", "M", "P", "D")},
            "allowMechanicalSupplementary": True,
            "violinFingeringSummary": "Varja: N (always), G3 (in ascent). Sa string ascent: S(0), R1(1st), leap to M1(3rd, skipping G3) -> open P(0). Pa string: P(0), D1(1st) -> Ṡ(3rd on the Madhya Pa string). Descent adds G3(2nd, touching M1), reached from above (M1->G3) and left downward (G3->R1->S); never leave G3 upward, including across an avartanam line. End phrases on S (or a stable M, P, D), never on G3.",
            "sources": [
                "https://artiumacademy.com/music-theory/carnatic-classical/ragas/malahari",
            ],
            "nyasaSwaras": ["S", "R", "M", "P", "D"],
        },
        {
            "id": "bilahari",
            "name": "Bilahari",
            "classification": "29th Melakarta Janya — Asymmetric Audava-Sampurna (Bhashanga)",
            "arohanam": "S R2 G3 P D2 Ṡ",
            "avarohanam": "Ṡ N3 D2 P M1 G3 R2 S",
            "allowedSwaras": ["S", "R", "G", "M", "P", "D", "N", "N2"],
            "forbidInAscent": ["M", "N"],
            "bhashangaSwaras": ["N2"],
            "swaraRatios": {**SB_RATIOS, "N2": 9 / 5},
            "allowMechanicalSupplementary": True,
            "violinFingeringSummary": "Ascent matches Mohanam: S(0), R2(1st), G3(2nd), P(0), D2(1st), Ṡ(3rd on the Madhya Pa string). Descent adds N3(2nd on Pa) and M1(3rd on Sa, touching G3). M1 and N3 must not be used in ascent, including across an avartanam line. Bhashanga N₂ (low 2nd finger on Pa, half-step above D2) appears only in the attested turning phrases P D N₂ D P and P D N₂ P D P, and always falls from N₂. Nyasa (resting) swaras: R, P, D (and S); M and G are not nyasa swaras.",
            "sources": [
                "https://en.wikipedia.org/wiki/Bilahari",
                "https://darbar.org/raga/bilahari/",
                "Shodhganga thesis chapter 3.1.2.4 Bilahari (http://shodhganga.inflibnet.ac.in/bitstream/10603/90051/10/10_chapter%203.pdf)",
            ],
            "anyaSwaraPrayogas": ["P D N2 D P", "P D N2 P D P"],
            "nyasaSwaras": ["S", "R", "P", "D"],
        },
        {
            "id": "arabhi",
            "name": "Arabhi",
            "classification": "29th Melakarta Janya — Audava-Sampurna (Upanga)",
            "arohanam": "S R2 M1 P D2 Ṡ",
            "avarohanam": "Ṡ N3 D2 P M1 G3 R2 S",
            "allowedSwaras": ["S", "R", "G", "M", "P", "D", "N"],
            "forbidInAscent": ["G", "N"],
            "swaraRatios": SB_RATIOS,
            "allowMechanicalSupplementary": True,
            "traditionNote": "Arabhi shares the scale outline of Devagandhari. This curriculum keeps Arabhi upanga (N3 only), with alpa G and N, plain R, and no P M D S phrase, which sources reserve for Devagandhari.",
            "violinFingeringSummary": "Ascent: S(0) R2(1) leap to M1(3, skip G3) P(0) D2(1) leap to Ṡ(3 on Pa, skip N3). Descent restores N3 and G3: Ṡ N3 D2 P M1 G3 R2 S. Keep G3 and N3 short; do not linger. R2 stays plain.",
            "sources": [
                "https://en.wikipedia.org/wiki/Arabhi",
                "https://darbar.org/raga/arabhi/",
                "https://www.thehindu.com/features/friday-review/music/valour-and-worship/article4609821.ece",
            ],
            "nyasaSwaras": ["S", "R", "M", "P", "D"],
        },
        {
            "id": "devagandhari",
            "name": "Devagandhari",
            "classification": "29th Melakarta Janya — Audava-Vakra-Sampurna (Bhashanga)",
            "arohanam": "S R2 M1 P D2 Ṡ",
            "avarohanam": "Ṡ N3 D2 N2 D2 P M1 G3 R2 S",
            "allowedSwaras": ["S", "R", "G", "M", "P", "D", "N", "N2"],
            "forbidInAscent": ["N"],
            "vakraPrayogas": {
                "G": ["S R G R", "R G R S", "P M G R", "M G R S", "R G R", "M G R", "G R S", "G ,", "G G"],
                "N2": ["S N D N2 D P", "N D N2 D P", "D N2 D P", "P D N2 D P"],
            },
            "bhashangaSwaras": ["N2"],
            "swaraRatios": {**SB_RATIOS, "N2": 9 / 5},
            "allowMechanicalSupplementary": False,
            "traditionNote": "Wikipedia, Darbar, and The Hindu agree on the bhashanga descent Ṡ N3 D2 N2 D2 P. N₂ is used only in attested turns such as S N3 D N2 D P. A simpler Ṡ N D P M G R S outline appears in some lists; this curriculum follows the vakra bhashanga version.",
            "violinFingeringSummary": "Ascent like Arabhi: S R2 M1 P D2 Ṡ, skipping G3 and N3. Descent: Ṡ N3(high 2nd) D2, then low 2nd N₂ touching D2, back to D2 and P, then M1 G3 R2 S. G3 is elongated. R2 takes a light kampita. Never rise from N₂.",
            "sources": [
                "https://en.wikipedia.org/wiki/Devagandhari",
                "https://darbar.org/raga/devagandhari/",
                "https://www.thehindu.com/features/friday-review/music/valour-and-worship/article4609821.ece",
            ],
            "anyaSwaraPrayogas": ["S N D N2 D P", "N D N2 D P", "D N2 D P", "P D N2 D P"],
            "skippedDrillTypes": [
                {
                    "levelNum": 2,
                    "drill": "straight doubled-scale janta",
                    "reason": "A mechanical SS RR MM PP janta would climb through the raga, but G3, N3 and N₂ belong to the gamaka-laden descent. Janta here is limited to ascent swaras plus descending prayoga pairs.",
                }
            ],
        },
        {
            "id": "kedaram",
            "name": "Kedaram",
            "classification": "29th Melakarta Janya — Vakra Audava-Shadava",
            "arohanam": "S M1 G3 M1 P N3 Ṡ",
            "avarohanam": "Ṡ N3 P M1 G3 R2 S",
            "allowedSwaras": ["S", "R", "G", "M", "P", "N"],
            "forbidInAscent": ["R"],
            "illegalMoves": [["S", "R"], ["R", "M"], ["R", "P"], ["P", "D"], ["D", "P"]],
            "vakraPrayogas": {
                "G": ["M G M", "S M G M", "M G R", "P M G", "G G", "M G G"],
                "R": ["G R S", "M G R S", "G R R", "R R", "R S"],
            },
            "swaraRatios": {k: SB_RATIOS[k] for k in ("S", "R", "G", "M", "P", "N")},
            "allowMechanicalSupplementary": False,
            "traditionNote": "The user-facing name Kedar is taught here as Carnatic Kedaram. Hindustani Kedar is a different raga. Sources agree: D is varja, R appears in descent, and ascent is the vakra S M G M P N Ṡ.",
            "violinFingeringSummary": "No D on either Pa string. Ascent: S(0) leap to M1(3), back to G3(2), M1(3), P(0), leap to N3(2, skip D), Ṡ(3). Descent: Ṡ N3 P M1 G3 R2(1) S. Never play S–R on the way up.",
            "sources": [
                "https://en.wikipedia.org/wiki/Kedaram",
                "http://carnatica.net/ragalist/kragas.htm",
                "https://www.thehindu.com/features/friday-review/music/mood-enhancers/article4512233.ece",
            ],
            "skippedDrillTypes": [
                {
                    "levelNum": 1,
                    "drill": "straight seven-note Sarali",
                    "reason": "Kedaram has no D, and R is descent-only. Sarali-style lines follow S M G M P N Ṡ and Ṡ N P M G R S.",
                },
                {
                    "levelNum": 5,
                    "drill": "straight stepping alankaram",
                    "reason": "A Mayamalavagowla-style S R G M window would put R in ascent. Alankarams use Kedaram vakra windows.",
                },
            ],
        },
        {
            "id": "begada",
            "name": "Begada",
            "classification": "29th Melakarta Janya — Vakra Shadava-Sampurna",
            "arohanam": "S G3 R2 G3 M1 P D2 P Ṡ",
            "avarohanam": "Ṡ N3 D2 P M1 G3 R2 S",
            "allowedSwaras": ["S", "R", "G", "M", "P", "D", "N"],
            "forbidInAscent": [],
            "illegalMoves": [["S", "R"], ["R", "M"], ["D", "N"], ["N", "Ṡ"], ["P", "N"]],
            "vakraPrayogas": {
                "R": ["G R G", "S G R G", "G R S", "M G R", "R R", "G R R"],
                "D": ["P D P", "N D P", "D P M", "Ṡ N D", "D D", "P D D", "D P"],
            },
            "swaraRatios": SB_RATIOS,
            "allowMechanicalSupplementary": False,
            "traditionNote": "This curriculum follows the widely taught 29th-mela outline S G R G M P D P Ṡ / Ṡ N3 D P M G R S (Wikipedia janya list; Shankarabharanam raga page). Darbar classifies Begada under Harikambhoji with N2 in descent; older Dikshitar practice also used N2 in turns such as P D N D P. Those anya-N2 versions are noted and not mixed into these beginner drills.",
            "violinFingeringSummary": "Ascent: S(0) leap to G3(2, skip R), back to R2(1), G3, M1(3), P(0), D2(1), back to P(0), then Ṡ(3) — do not climb D2 to N3. Descent restores N3: Ṡ N3 D2 P M1 G3 R2 S.",
            "sources": [
                "https://en.wikipedia.org/wiki/List_of_Janya_ragas",
                "https://en.wikipedia.org/wiki/Dheerasankarabharanam",
                "https://carnaticmusicexams.in/2019/03/21/begada/",
                "https://darbar.org/raga/begada/",
            ],
            "skippedDrillTypes": [
                {
                    "levelNum": 1,
                    "drill": "straight Sarali",
                    "reason": "Begada ascent is vakra (S G R G M P D P Ṡ). Straight S R G M would leave the raga.",
                },
                {
                    "levelNum": 2,
                    "drill": "straight doubled-scale janta",
                    "reason": "Janta is rebuilt from G R G, P D P, and the sampurna descent.",
                },
            ],
        },
        {
            "id": "atana",
            "name": "Atana",
            "classification": "29th Melakarta Janya — Audava-Sampurna Vakra",
            "arohanam": "S R2 M1 P N3 Ṡ",
            "avarohanam": "Ṡ N3 D2 P M1 P G3 R2 S",
            "allowedSwaras": ["S", "R", "G", "M", "P", "D", "N"],
            "forbidInAscent": ["G", "D"],
            "illegalMoves": [["M", "G"], ["P", "D"], ["G", "M"], ["D", "N"]],
            "vakraPrayogas": {
                "G": ["P G R", "M P G R", "P G R S", "G G", "P G G", "G R", "G R S"],
                "D": ["N D P", "Ṡ N D", "D D", "N D D", "D P"],
            },
            "swaraRatios": SB_RATIOS,
            "allowMechanicalSupplementary": False,
            "traditionNote": "Wikipedia's infobox gives S R M P N Ṡ / Ṡ N D P M P G R S with N3 and D2. The same article and some lakshana texts also mention anya G2 and N2. Those anya swaras are omitted here because a single beginner-safe prayoga set could not be pinned as tightly as Bilahari's N₂ turns. Raga Surabhi's more vakra descent is noted and not used.",
            "violinFingeringSummary": "Ascent: S(0) R2(1) leap to M1(3, skip G) P(0) leap to N3(2, skip D) Ṡ(3). Descent: Ṡ N3 D2(1) P M1, back to P, then G3(2) R2 S. Do not play M1–G3 directly; return through P.",
            "sources": [
                "https://en.wikipedia.org/wiki/Atana",
                "https://www.ragasurabhi.com/carnatic-music/raga/raga--atana.html",
            ],
            "skippedDrillTypes": [
                {
                    "levelNum": 1,
                    "drill": "straight Sarali",
                    "reason": "Atana ascent skips G and D, and the descent is vakra through M P G.",
                }
            ],
        },
        {
            "id": "shuddhasaveri",
            "name": "Shuddha Saveri",
            "classification": "29th Melakarta Janya — Symmetric Audava",
            "arohanam": "S R2 M1 P D2 Ṡ",
            "avarohanam": "Ṡ D2 P M1 R2 S",
            "allowedSwaras": ["S", "R", "M", "P", "D"],
            "forbidInAscent": [],
            "swaraRatios": {k: SB_RATIOS[k] for k in ("S", "R", "M", "P", "D")},
            "allowMechanicalSupplementary": True,
            "traditionNote": "Wikipedia and Darbar list Shuddha Saveri as a janya of Shankarabharanam (29). Because G and N are varja, the same scale can also be derived from Harikambhoji, Kharaharapriya, or Gourimanohari. This curriculum files it under the 29th mela and uses R2 M1 D2.",
            "violinFingeringSummary": "Varja: G, N. Sa string: S(0), R2(1), leap to M1(3, skip G). Pa string: P(0), D2(1), leap to Ṡ(3, skip N). Never drop the 2nd finger for G3 or N3.",
            "sources": [
                "https://en.wikipedia.org/wiki/Shuddha_Saveri",
                "https://darbar.org/raga/shuddha-saveri/",
            ],
        },
        {
            "id": "kadanakutuhalam",
            "name": "Kadanakutuhalam",
            "classification": "29th Melakarta Janya — Vakra Sampurna ascent, sampurna descent",
            "arohanam": "S R2 M1 D2 N3 G3 P Ṡ",
            "avarohanam": "Ṡ N3 D2 P M1 G3 R2 S",
            "allowedSwaras": ["S", "R", "G", "M", "P", "D", "N"],
            "illegalMoves": [["R", "G"], ["G", "M"], ["M", "P"], ["P", "D"], ["G", "Ṡ"], ["N", "P"], ["R", "G"]],
            "vakraPrayogas": {
                "G": ["N G P", "D N G P", "M G R", "P G R", "G G", "N G G", "G P", "P G", "G R", "M G G"],
                "D": ["M D N", "R M D", "N D P", "Ṡ N D", "D D", "M D D", "D N", "D P", "N D D"],
            },
            "swaraRatios": SB_RATIOS,
            "allowMechanicalSupplementary": False,
            "traditionNote": "Wikipedia (as Kathanakuthuhalam) and Raga Surabhi agree on S R M D N G P Ṡ / Ṡ N D P M G R S. Straight Shankarabharanam ascent is ungrammatical.",
            "violinFingeringSummary": "Ascent: S R2 M1, leap to D2(1 on Pa), N3(2), drop back to G3(2 on Sa), P(0), Ṡ(3). Descent is the straight Ṡ N D P M G R S. The surprise is the ascent turn N–G–P.",
            "sources": [
                "https://en.wikipedia.org/wiki/Kathanakuthuhalam",
                "https://www.ragasurabhi.com/carnatic-music/raga/raga--kadanakuthoohalam.html",
            ],
            "skippedDrillTypes": [
                {
                    "levelNum": 1,
                    "drill": "straight Sarali",
                    "reason": "The arohanam itself is vakra: S R M D N G P Ṡ.",
                }
            ],
        },
        {
            "id": "nalinakanti",
            "name": "Nalinakanti",
            "classification": "29th Melakarta Janya — Vakra Shadava",
            "arohanam": "S G3 R2 M1 P N3 Ṡ",
            "avarohanam": "Ṡ N3 P M1 G3 R2 S",
            "allowedSwaras": ["S", "R", "G", "M", "P", "N"],
            "illegalMoves": [["S", "R"], ["P", "D"], ["D", "P"], ["R", "G"]],
            "vakraPrayogas": {"R": ["G R M", "S G R M", "G R S", "M G R", "R R", "G R R", "R M", "R G", "M R", "R S"]},
            "swaraRatios": {k: SB_RATIOS[k] for k in ("S", "R", "G", "M", "P", "N")},
            "allowMechanicalSupplementary": False,
            "violinFingeringSummary": "No D. Ascent: S(0) leap to G3(2), back to R2(1), M1(3), P(0), N3(2), Ṡ(3). Descent: Ṡ N3 P M1 G3 R2 S.",
            "sources": [
                "https://darbar.org/raga/nalinakanti/",
                "https://en.wikipedia.org/wiki/List_of_Janya_ragas",
                "http://www.carnatica.net/ragalist/nragas.htm",
            ],
            "skippedDrillTypes": [
                {
                    "levelNum": 1,
                    "drill": "straight Sarali",
                    "reason": "Nalinakanti ascent is S G R M P N Ṡ, and D is varja.",
                }
            ],
        },
        {
            "id": "garudadhwani",
            "name": "Garudadhwani",
            "classification": "29th Melakarta Janya — Sampurna-Audava",
            "arohanam": "S R2 G3 M1 P D2 N3 Ṡ",
            "avarohanam": "Ṡ D2 P G3 R2 S",
            "allowedSwaras": ["S", "R", "G", "M", "P", "D", "N"],
            "forbidInDescent": ["M", "N"],
            "swaraRatios": SB_RATIOS,
            "allowMechanicalSupplementary": True,
            "violinFingeringSummary": "Ascent is full Shankarabharanam fingering. Descent is Mohanam: Ṡ D2 P G3 R2 S — skip N3 and M1 on the way down, including across an avartanam line.",
            "sources": [
                "https://en.wikipedia.org/wiki/Garudadhvani",
                "https://en.wikipedia.org/wiki/List_of_Janya_ragas",
            ],
        },
        {
            "id": "niroshta",
            "name": "Niroshta",
            "classification": "29th Melakarta Janya — Symmetric Audava (varja M and P)",
            "arohanam": "S R2 G3 D2 N3 Ṡ",
            "avarohanam": "Ṡ N3 D2 G3 R2 S",
            "allowedSwaras": ["S", "R", "G", "D", "N"],
            "forbidInAscent": [],
            "swaraRatios": {k: SB_RATIOS[k] for k in ("S", "R", "G", "D", "N")},
            "allowMechanicalSupplementary": True,
            "traditionNote": "Wikipedia notes Niroshta can also be derived from Kalyani by dropping M and P. The swarasthanas here are the Shankarabharanam set R2 G3 D2 N3.",
            "violinFingeringSummary": "Varja: M and P. Sa string: S(0) R2(1) G3(2). Then leap to D2(1) on the Madhya Pa string — the open P string is not a raga swara, though the bow still travels across it. N3(2) and Ṡ(3) stay on the Pa string. There is no open Ṡ string.",
            "sources": [
                "https://en.wikipedia.org/wiki/Niroshta",
                "http://www.carnatica.net/ragalist/nragas.htm",
            ],
            "skippedDrillTypes": [
                {
                    "levelNum": 4,
                    "drill": "P-pivot dhatu",
                    "reason": "P is varja, so P–M–P–G pivots are replaced by G–D–N leaps.",
                }
            ],
        },
    ]


L6_REMAP = {
    "L6-01": 1,
    "L6-02": 2,
    "L6-03": 7,
    "L6-04": 1,
    "L6-05": 2,
    "L6-06": 7,
    "L6-07": 1,
    "L6-08": 2,
    "L6-09": 7,
    "L6-10": 1,
    "L6-11": 2,
    "L6-12": 7,
}


def remap_existing(exercises: List[dict]) -> List[dict]:
    out = []
    for ex in exercises:
        item = deepcopy(ex)
        if item["id"] in L6_REMAP:
            item["levelNum"] = L6_REMAP[item["id"]]
            item["level"] = LEVEL_NAMES[item["levelNum"]]
        out.append(item)
    return out


def shankarabharanam_from_mayamalavagowla(existing: List[dict]) -> List[dict]:
    """Full Sarali and Janta sets, plus matching dhatu/alankaram, with R2/D2 fingering."""
    copies = []
    mapping = {
        1: "SB-L1",
        2: "SB-L2",
        4: "SB-L4",
        5: "SB-L5",
    }
    finger = (
        "Shankarabharanam frame: Sa string S(0) R2(1) G3(2) M1(3); "
        "Pa string P(0) D2(1) N3(2) Ṡ(3 on the Madhya Pa string). "
        "R2 and D2 sit a whole step from the nut, unlike Mayamalavagowla R1/D1."
    )
    for ex in existing:
        if ex["ragaId"] != "mayamalavagowla" or ex["levelNum"] not in mapping:
            continue
        if ex["levelNum"] == 4 and ex["id"] not in {"L4-01", "L4-02"}:
            continue
        if ex["levelNum"] == 5 and ex["id"] not in {"L5-01", "L5-02", "L5-03"}:
            continue
        item = deepcopy(ex)
        prefix = mapping[ex["levelNum"]]
        num = ex["id"].split("-")[1]
        item["id"] = f"{prefix}-{num}"
        item["ragaId"] = "shankarabharanam"
        item["title"] = ex["title"].replace("R1", "R2").replace("D1", "D2").replace("Mayamalavagowla", "Shankarabharanam")
        if "Shankarabharanam" not in item["title"]:
            item["title"] = f"Shankarabharanam {item['title']}"
        g = deepcopy(ex.get("violinGuidance") or {})
        g["stringsAndFingers"] = finger + " " + g.get("stringsAndFingers", "").replace("R1", "R2").replace("D1", "D2")
        item["violinGuidance"] = g
        item["level"] = LEVEL_NAMES[item["levelNum"]]
        copies.append(item)
    return copies


def extra_shankarabharanam() -> List[dict]:
    f = "Sa string S(0) R2(1) G3(2) M1(3); Pa string P(0) D2(1) N3(2) Ṡ(3 on the Madhya Pa string)."
    return [
        exercise(
            ex_id="SB-L0-01",
            raga_id="shankarabharanam",
            level=0,
            title="Shankarabharanam First-Position Finger Placement",
            focus="Fingering",
            kala="1st",
            notation=[
                adi(["S", ",", "R", ",", "G", ",", "M", ","]),
                adi(["P", ",", "D", ",", "N", ",", "Ṡ", ","]),
                adi(["Ṡ", ",", "N", ",", "D", ",", "P", ","]),
                adi(["M", ",", "G", ",", "R", ",", "S", ","]),
            ],
            guidance=guide(
                f + " Check R2 a whole step above S and D2 a whole step above P.",
                "One slow full bow per 2-beat note, alternating ⊓ / ∨.",
                "Full bow.",
                "Plain swaras; keep lower fingers down while ascending.",
            ),
        ),
        exercise(
            ex_id="SB-L3-01",
            raga_id="shankarabharanam",
            level=3,
            title="Shankarabharanam Mandra Descent to .P",
            focus="Both",
            notation=[
                adi(["S", "R", "G", "M", "P", "D", "N", "Ṡ"]),
                adi(["Ṡ", "N", "D", "P", "M", "G", "R", "S"]),
                    adi(["S", ".N", ".D", ".P", ".D", ".N", "S", ","]),
                adi(["M", "G", "R", "S", "S", ",", "S", ","]),
            ],
            guidance=guide(
                "Mandra .N3 and .D2 sit on the Mandra Pa string; .P is open. " + f,
                "Separate ⊓ / ∨; slower bow on mandra notes.",
                "Middle half; raise the elbow for the Mandra Pa string.",
                "Keep R2/D2 intonation identical in mandra and madhya.",
            ),
        ),
        exercise(
            ex_id="SB-L3-02",
            raga_id="shankarabharanam",
            level=3,
            title="Shankarabharanam Melsthayi to Tara Ga",
            focus="Fingering",
            notation=[
                adi(["S", "R", "G", "M", "P", "D", "N", "Ṡ"]),
                adi(["D", "N", "Ṡ", "Ṙ", "Ġ", "Ṙ", "Ṡ", "N"]),
                adi(["Ṡ", "Ṙ", "Ġ", "Ṙ", "Ṡ", "N", "D", "P"]),
                adi(["M", "G", "R", "S", "S", ",", "S", ","]),
            ],
            guidance=guide(
                "After Ṡ(3), shift up the Madhya Pa string: Ṙ2(1), Ġ3(2). There is no open Ṡ string.",
                "Separate bows; lighten the bow as you climb.",
                "Upper half.",
                "Match Ṙ2/Ġ3 to the madhya R2/G3 colour.",
            ),
        ),
        exercise(
            ex_id="SB-L7-01",
            raga_id="shankarabharanam",
            level=7,
            title="Shankarabharanam Kampita on G3 and N3",
            focus="Both",
            kala="1st",
            notation=[
                adi(["S", "R", ",", "G", ",", "M", "P", ","]),
                adi(["P", "D", ",", "N", ",", "Ṡ", "Ṡ", ","]),
                adi(["Ṡ", "N", ",", "D", ",", "P", "M", ","]),
                adi(["M", "G", ",", "R", ",", "S", "S", ","]),
            ],
            guidance=guide(
                f + " Rock G3 toward M1 and N3 toward Ṡ; keep R2 and D2 steadier than in Mayamalavagowla, with only a light shade.",
                "Long 2-beat bows.",
                "Full bow.",
                "Kampita is a slow lengthwise rock, not a slide to the next swara.",
            ),
        ),
        exercise(
            ex_id="SB-L8-01",
            raga_id="shankarabharanam",
            level=8,
            title="Shankarabharanam Tri-Kala Scale Ladder",
            focus="Both",
            kala="1st-3rd",
            is_speed=True,
            notation=[
                adi(["S", "R", "G", "M", "P", "D", "N", "Ṡ"]),
                adi(["Ṡ", "N", "D", "P", "M", "G", "R", "S"]),
                adi(["SR", "GM", "PD", "NṠ", "ṠN", "DP", "MG", "RS"]),
                adi(["SRGM", "PDNṠ", "ṠNDP", "MGRS", "SRGM", "PDNṠ", "MGRS", "S,"]),
            ],
            guidance=guide(
                f,
                "1st speed separate bows; 2nd speed pairs; 3rd speed 4-note slurs.",
                "Shrink the bow as speed doubles.",
                "Keep R2 and D2 from sharpening as the left hand hurries.",
            ),
        ),
    ]


def pentatonic_set(
    raga_id: str,
    prefix: str,
    name: str,
    ascent: Sequence[str],
    descent: Sequence[str],
    finger: str,
    *,
    skip_notes: str,
) -> List[dict]:
    a = list(ascent) + ["Ṡ"]
    d = ["Ṡ"] + list(descent)
    # pad 5-note scales into 8-beat lines with karvai
    up = a + [",", ","]
    down = d + [",", ","]
    if len(a) == 6:
        up = a + [",", ","]
        down = d + [",", ","]
    items = [
        exercise(
            ex_id=f"{prefix}-L0-01",
            raga_id=raga_id,
            level=0,
            title=f"{name} Finger Placement ({skip_notes})",
            focus="Fingering",
            kala="1st",
            notation=[adi(up), adi(down)],
            guidance=guide(finger, "Slow 2-beat notes, alternating ⊓ / ∨.", "Full bow.", "Place only the raga swaras; " + skip_notes),
        ),
        exercise(
            ex_id=f"{prefix}-L1-01",
            raga_id=raga_id,
            level=1,
            title=f"{name} Sarali-style Ascent and Descent",
            focus="Both",
            notation=[adi(up), adi(down), adi((a + a)[:8]), adi((d + ["S", ","])[:8] if d[-1] != "S" else (d + [",", ","])[:8])],
            guidance=guide(finger, "Separate ⊓ / ∨.", "Middle half.", skip_notes),
        ),
        exercise(
            ex_id=f"{prefix}-L1-02",
            raga_id=raga_id,
            level=1,
            title=f"{name} Neighbour Turns on the Raga Scale",
            focus="Fingering",
            notation=[
                adi([a[0], a[1], a[0], a[1], a[0], a[1], a[2], a[3] if len(a) > 3 else a[2]]),
                adi(up),
                adi([d[0], d[1], d[0], d[1], d[0], d[1], d[2], d[3] if len(d) > 3 else d[2]]),
                adi(down),
            ],
            guidance=guide(finger, "Crisp alternating bows.", "Middle half.", "Lift cleanly; do not slide into a varja swara."),
        ),
        exercise(
            ex_id=f"{prefix}-L1-03",
            raga_id=raga_id,
            level=1,
            title=f"{name} Three-Note Groups on the Audava Frame",
            focus="Fingering",
            notation=[
                adi([a[0], a[1], a[2], a[0], a[1], a[2], a[0], a[1]]),
                adi(up),
                adi([d[0], d[1], d[2], d[0], d[1], d[2], d[0], d[1]]),
                adi(down),
            ],
            guidance=guide(finger, "Even 3+3+2 grouping across Adi.", "Middle half.", skip_notes),
        ),
        exercise(
            ex_id=f"{prefix}-L1-04",
            raga_id=raga_id,
            level=1,
            title=f"{name} Karvai Anchors",
            focus="Bowing",
            notation=[
                adi([a[0], a[1], a[2], a[3], a[4] if len(a) > 4 else a[-1], ",", a[0], a[1]]),
                adi(up),
                adi([d[0], d[1], d[2], d[3], d[4] if len(d) > 4 else "S", ",", d[0], d[1]]),
                adi(down),
            ],
            guidance=guide(finger, "Hold each karvai in one bow.", "Full bow on karvai.", "Keep the held swara steady."),
        ),
    ]
    # janta on raga notes only
    pairs_up = []
    seq = a[:]
    janta_lines = []
    window = 4
    for i in range(0, max(1, len(seq) - window + 1)):
        chunk = seq[i : i + window]
        tokens = []
        for n in chunk:
            tokens.extend([n, n])
        janta_lines.append(adi(tokens))
    for i in range(0, max(1, len(d) - window + 1)):
        chunk = d[i : i + window]
        tokens = []
        for n in chunk:
            tokens.extend([n, n])
        janta_lines.append(adi(tokens))
    items.append(
        exercise(
            ex_id=f"{prefix}-L2-01",
            raga_id=raga_id,
            level=2,
            title=f"{name} Janta on the Raga Scale",
            focus="Both",
            notation=janta_lines[:6] + [adi([d[-2], d[-2], d[-1], d[-1], "S", "S", "S", ","] if d[-1] == "S" else ["R", "R", "S", "S", "S", ",", "S", ","])],
            guidance=guide(finger + " Sphuritam uses the raga's own lower neighbour.", "Paired slurs or separate strokes.", "Middle half.", skip_notes),
        )
    )
    items.append(
        exercise(
            ex_id=f"{prefix}-L2-02",
            raga_id=raga_id,
            level=2,
            title=f"{name} Janta with Karvai",
            focus="Bowing",
            notation=[
                adi([a[0], a[0], ",", a[1], a[1], ",", a[2], a[2]]),
                adi(up),
                adi([d[0], d[0], ",", d[1], d[1], ",", d[2], d[2]]),
                adi(down),
            ],
            guidance=guide(finger, "Hold the karvai without dropping a varja finger.", "Middle half.", skip_notes),
        )
    )
    items.append(
        exercise(
            ex_id=f"{prefix}-L2-03",
            raga_id=raga_id,
            level=2,
            title=f"{name} Triple Janta",
            focus="Both",
            notation=[
                adi([a[0], a[0], a[0], a[1], a[1], a[1], a[2], a[2]]),
                adi(up),
                adi([d[0], d[0], d[0], d[1], d[1], d[1], d[2], d[2]]),
                adi(down),
            ],
            guidance=guide(finger, "Three even pulses per swara.", "Middle half.", "Keep the third repetition in tune."),
        )
    )
    items.extend(
        [
            exercise(
                ex_id=f"{prefix}-L3-01",
                raga_id=raga_id,
                level=3,
                title=f"{name} Mandra Phrase",
                focus="Both",
                notation=[
                    adi(up),
                    adi(down),
                    adi(["S", ".D" if "D" in list(ascent) + list(descent) else ".N", "S", a[1], a[2], a[3], a[4] if len(a) > 4 else "Ṡ", ","]),
                    adi(["Ṡ", d[1], d[2], d[3], d[4] if len(d) > 4 else "S", "R" if "R" in descent else "S", "S", ","]),
                ],
                guidance=guide(finger + " Mandra notes follow the same varja rules.", "Separate bows.", "Raise the elbow for mandra strings.", skip_notes),
            ),
            exercise(
                ex_id=f"{prefix}-L3-02",
                raga_id=raga_id,
                level=3,
                title=f"{name} Melsthayi Touch",
                focus="Fingering",
                notation=[
                    adi(up),
                    adi(["Ṡ", "Ṙ" if "R" in ascent else "Ṡ", "Ṡ", d[1], d[2], d[3], d[4] if len(d) > 4 else "S", "S"]),
                    adi(down[:-2] + ["S", ","] if down[-1] == "," else down),
                    adi(["S", a[1], a[2], a[3], a[4] if len(a) > 4 else a[-1], d[2], a[1], "S"]),
                ],
                guidance=guide(finger + " Ṙ, if used, is a shift up the Madhya Pa string.", "Separate bows.", "Upper half.", skip_notes),
            ),
            exercise(
                ex_id=f"{prefix}-L4-01",
                raga_id=raga_id,
                level=4,
                title=f"{name} Dhatu Skips",
                focus="Fingering",
                notation=[
                    adi([a[0], a[2], a[1], a[3], a[2], a[4] if len(a) > 4 else a[3], a[3], a[4] if len(a) > 4 else "Ṡ"]),
                    adi(up),
                    adi([d[0], d[2], d[1], d[3], d[2], d[4] if len(d) > 4 else "S", d[3], d[4] if len(d) > 4 else "S"]),
                    adi(down),
                ],
                guidance=guide(finger, "Separate bows on each leap.", "Middle half.", "Land each skip on the raga swara, never a varja neighbour."),
            ),
            exercise(
                ex_id=f"{prefix}-L4-02",
                raga_id=raga_id,
                level=4,
                title=f"{name} Zigzag Return",
                focus="Both",
                notation=[
                    adi([a[0], a[2], a[1], a[0], a[1], a[2], a[3], a[4] if len(a) > 4 else "Ṡ"]),
                    adi(up),
                    adi([d[0], d[2], d[1], d[0], d[1], d[2], d[3], d[4] if len(d) > 4 else "S"]),
                    adi(down),
                ],
                guidance=guide(finger, "2-note slurs on the turns.", "Middle half.", skip_notes),
            ),
            exercise(
                ex_id=f"{prefix}-L5-01",
                raga_id=raga_id,
                level=5,
                title=f"{name} Eka-style Alankaram on the Raga Scale",
                focus="Both",
                tala="Chaturasra Eka Tala (4)",
                beats=4,
                notation=[
                    eka((a + a)[i : i + 4]) for i in range(0, 3)
                ]
                + [eka((d + d)[i : i + 4]) for i in range(0, 3)]
                + [eka(["R" if "R" in descent else "S", "S", "S", "S"][:4])],
                guidance=guide(finger, "4-note groups, separate or slurred.", "Middle half.", skip_notes),
            ),
            exercise(
                ex_id=f"{prefix}-L5-02",
                raga_id=raga_id,
                level=5,
                title=f"{name} Rupaka Alankaram",
                focus="Both",
                tala="Chaturasra Rupaka Tala (2+4)",
                beats=6,
                notation=[
                    rupaka([a[0], a[1], a[0], a[1], a[2], a[3]]),
                    rupaka([a[1], a[2], a[1], a[2], a[3], a[4] if len(a) > 4 else "Ṡ"]),
                    rupaka([d[0], d[1], d[0], d[1], d[2], d[3]]),
                    rupaka([d[2], d[3], d[2], d[3], d[4] if len(d) > 4 else "S", "S"]),
                ],
                guidance=guide(finger, "2+4 phrasing.", "Middle half.", skip_notes),
            ),
            exercise(
                ex_id=f"{prefix}-L7-01",
                raga_id=raga_id,
                level=7,
                title=f"{name} Characteristic Phrase",
                focus="Both",
                notation=[
                    adi(up),
                    adi(down),
                    adi([a[2], a[3], a[4] if len(a) > 4 else "Ṡ", "Ṡ", d[1], d[2], d[3], d[4] if len(d) > 4 else "S"]),
                    adi([a[1], a[2], a[3], d[2], d[3], a[1], "S", ","]),
                ],
                guidance=guide(finger, "Slur the signature leap in one bow.", "Middle-to-upper half.", "Light jaru only between raga neighbours."),
            ),
            exercise(
                ex_id=f"{prefix}-L7-02",
                raga_id=raga_id,
                level=7,
                title=f"{name} Sustained Nyasa Swaras",
                focus="Bowing",
                kala="1st",
                notation=[
                    adi([a[1], ",", a[2], ",", a[3], ",", a[4] if len(a) > 4 else "Ṡ", ","]),
                    adi(up),
                    adi([d[1], ",", d[2], ",", d[3], ",", "S", ","]),
                    adi(down),
                ],
                guidance=guide(finger, "Long bows on resting swaras.", "Full bow.", "Keep varja fingers off the string."),
            ),
            exercise(
                ex_id=f"{prefix}-L8-01",
                raga_id=raga_id,
                level=8,
                title=f"{name} Speed Ladder",
                focus="Both",
                is_speed=True,
                notation=[
                    adi(up),
                    adi(down),
                    adi(["".join(a[i : i + 2]) if i + 1 < len(a) else a[-1] for i in range(0, 8, 1)][:8] and [
                        a[0] + a[1],
                        a[2] + a[3],
                        (a[4] + a[5]) if len(a) > 5 else (a[4] if len(a) > 4 else a[3]),
                        d[0] + d[1],
                        d[2] + d[3],
                        d[4] + d[5] if len(d) > 5 else "RS",
                        a[0] + a[1],
                        "S,",
                    ]),
                    adi(["S,", "S,", "S,", "S,", "S,", "S,", "S", ","]),
                ],
                guidance=guide(finger, "Build from 1st to 3rd speed.", "Shrink the bow.", skip_notes),
            ),
            exercise(
                ex_id=f"{prefix}-L8-02",
                raga_id=raga_id,
                level=8,
                title=f"{name} Fast Audava Turns",
                focus="Fingering",
                is_speed=True,
                notation=[
                    adi([a[0] + a[1] + a[0] + a[1], a[1] + a[2] + a[1] + a[2], a[2] + a[3] + a[2] + a[3], a[0] + a[1] + a[2] + a[3], a[2] + a[3] + a[4] + (a[5] if len(a) > 5 else "Ṡ"), d[0] + d[1] + d[2] + d[3], d[2] + d[3] + d[4] + (d[5] if len(d) > 5 else "S"), "S,"]),
                    adi(up),
                    adi(down),
                    adi(["S", a[1], a[2], a[3], d[2], d[3], "S", ","]),
                ],
                guidance=guide(finger, "4-note slurs, then separate compact bows.", "Middle third.", skip_notes),
            ),
        ]
    )
    return items


def phrase_set(raga_id: str, prefix: str, name: str, finger: str, lines_by_level: Dict[int, List[dict]]) -> List[dict]:
    items = []
    for level, specs in lines_by_level.items():
        for idx, spec in enumerate(specs, start=1):
            items.append(
                exercise(
                    ex_id=f"{prefix}-L{level}-{idx:02d}",
                    raga_id=raga_id,
                    level=level,
                    title=spec["title"],
                    focus=spec.get("focus", "Both"),
                    notation=spec["notation"],
                    guidance=guide(finger, spec.get("bow", "Separate ⊓ / ∨ unless a slur is marked."), spec.get("region", "Middle half."), spec.get("art", "Stay inside the raga prayogas.")),
                    kala=spec.get("kala", "1st-3rd"),
                    tala=spec.get("tala", "Adi Tala (4+2+2)"),
                    beats=spec.get("beats", 8),
                    is_speed=spec.get("is_speed", False),
                    tradition=spec.get("tradition"),
                )
            )
    return items


def vakra_curricula() -> List[dict]:
    items: List[dict] = []

    items += phrase_set(
        "arabhi",
        "AR",
        "Arabhi",
        "Ascent S(0) R2(1) M1(3) P(0) D2(1) Ṡ(3). Descent adds N3(2) and G3(2). Skip G and N on the way up, including across ||.",
        {
            0: [{"title": "Arabhi Finger Placement (G and N descent-only)", "focus": "Fingering", "kala": "1st", "notation": [adi(["S", "R", "M", "P", "D", ",", "Ṡ", ","]), adi(["Ṡ", "N", "D", "P", "M", "G", "R", "S"])]}],
            1: [
                {"title": "Arabhi Sarali-style Scale", "notation": [adi(["S", "R", "M", "P", "D", ",", "Ṡ", ","]), adi(["Ṡ", "N", "D", "P", "M", "G", "R", "S"]), adi(["S", "R", "M", "P", "M", "G", "R", "S"]), adi(["R", "M", "P", "D", "P", "M", "G", "R"]), adi(["S", ",", "S", ",", "S", ",", "S", ","])]},
                {"title": "Arabhi R–M–P Turns", "focus": "Fingering", "notation": [adi(["S", "R", "S", "R", "M", "P", "M", "P"]), adi(["S", "R", "M", "P", "D", ",", "Ṡ", ","]), adi(["Ṡ", "N", "D", "P", "M", "G", "R", "S"]), adi(["P", "M", "G", "R", "S", ",", "S", ","])]},
                {"title": "Arabhi D–Ṡ Ceiling", "notation": [adi(["R", "M", "P", "D", "Ṡ", ",", "Ṡ", ","]), adi(["Ṡ", "N", "D", "P", "M", "G", "R", "S"]), adi(["D", "Ṡ", "N", "D", "P", "M", "G", "R"]), adi(["M", "G", "R", "S", "S", ",", "S", ","])]},
                {"title": "Arabhi Cadence M G R S", "notation": [adi(["S", "R", "M", "P", "D", "P", "M", "G"]), adi(["R", "S", "R", "M", "P", "D", "Ṡ", "N"]), adi(["D", "P", "M", "G", "R", "S", "R", "M"]), adi(["P", "M", "G", "R", "S", ",", "S", ","])]},
            ],
            2: [
                {"title": "Arabhi Ascent Janta (no G, no N)", "notation": [adi(["S", "S", "R", "R", "M", "M", "P", "P"]), adi(["R", "R", "M", "M", "P", "P", "D", "D"]), adi(["M", "M", "P", "P", "D", "D", "Ṡ", "Ṡ"]), adi(["Ṡ", "Ṡ", "N", "N", "D", "D", "P", "P"]), adi(["M", "M", "G", "G", "R", "R", "S", "S"])]},
                {"title": "Arabhi Janta with Descent G and N", "notation": [adi(["S", "S", "R", "R", "M", "M", "P", "P"]), adi(["D", "D", "Ṡ", "Ṡ", "Ṡ", ",", "Ṡ", "N"]), adi(["D", "D", "P", "P", "M", "M", "G", "G"]), adi(["R", "R", "S", "S", "S", ",", "S", ","])]},
                {"title": "Arabhi Triple Janta on R M P", "notation": [adi(["S", "S", "S", "R", "R", "R", "M", "M"]), adi(["P", "P", "D", "D", "Ṡ", "Ṡ", "Ṡ", "N"]), adi(["D", "P", "M", "G", "R", "S", "R", "M"]), adi(["P", "M", "G", "R", "S", ",", "S", ","])]},
            ],
            3: [
                {"title": "Arabhi Mandra D S R M", "notation": [adi(["S", "R", "M", "P", "D", ",", "Ṡ", ","]), adi(["Ṡ", "N", "D", "P", "M", "G", "R", "S"]), adi(["S", ".D", "S", "R", "M", "P", "D", ","]), adi(["P", "M", "G", "R", "S", ",", "S", ","])]},
                {"title": "Arabhi Melsthayi R D", "notation": [adi(["D", "Ṡ", "Ṙ", "Ṡ", "N", "D", "P", "M"]), adi(["G", "R", "S", "R", "M", "P", "D", "Ṡ"]), adi(["Ṙ", "Ṡ", "N", "D", "P", "M", "G", "R"]), adi(["S", ",", "S", ",", "S", ",", "S", ","])]},
            ],
            4: [
                {"title": "Arabhi Dhatu S M R P", "notation": [adi(["S", "M", "R", "P", "M", "D", "P", "Ṡ"]), adi(["Ṡ", "N", "D", "P", "M", "G", "R", "S"]), adi(["R", "P", "M", "D", "P", "Ṡ", "N", "D"]), adi(["P", "M", "G", "R", "S", ",", "S", ","])]},
                {"title": "Arabhi Zigzag P M D P", "notation": [adi(["S", "R", "M", "P", "M", "D", "P", "D"]), adi(["Ṡ", "N", "D", "P", "M", "G", "R", "S"]), adi(["D", "P", "M", "P", "D", "Ṡ", "N", "D"]), adi(["P", "M", "G", "R", "S", ",", "S", ","])]},
            ],
            5: [
                {"title": "Arabhi Eka Alankaram", "tala": "Chaturasra Eka Tala (4)", "beats": 4, "notation": [eka(["S", "R", "M", "P"]), eka(["R", "M", "P", "D"]), eka(["M", "P", "D", "Ṡ"]), eka(["Ṡ", "N", "D", "P"]), eka(["D", "P", "M", "G"]), eka(["G", "R", "S", "S"])]},
                {"title": "Arabhi Rupaka Alankaram", "tala": "Chaturasra Rupaka Tala (2+4)", "beats": 6, "notation": [rupaka(["S", "R", "S", "R", "M", "P"]), rupaka(["R", "M", "R", "M", "P", "D"]), rupaka(["Ṡ", "N", "D", "P", "M", "G"]), rupaka(["G", "R", "S", ",", "S", ","])]},
            ],
            7: [
                {"title": "Arabhi Straight Prayoga (Sri Saraswathi idiom)", "notation": [adi(["S", "R", "M", "P", "D", "Ṡ", "N", "D"]), adi(["P", "M", "G", "R", "S", "R", "M", "P"]), adi(["D", "P", "M", "G", "R", "S", "R", "M"]), adi(["P", "D", "P", "M", "G", "R", "S", ","])], "art": "Keep G and N short; R stays plain. Do not sing P M D S — that turn belongs to Devagandhari."},
                {"title": "Arabhi Fast Medium Phrasing", "notation": [adi(["R", "M", "P", "D", "P", "M", "G", "R"]), adi(["S", "R", "M", "G", "R", "S", "R", "M"]), adi(["P", "D", "Ṡ", "N", "D", "P", "M", "G"]), adi(["R", "S", ",", "S", ",", "S", ",", ","])]},
            ],
            8: [
                {"title": "Arabhi Speed Ladder", "is_speed": True, "notation": [adi(["S", "R", "M", "P", "D", ",", "Ṡ", ","]), adi(["Ṡ", "N", "D", "P", "M", "G", "R", "S"]), adi(["SR", "MP", "DṠ", "ṠN", "DP", "MG", "RS", "S,"]), adi(["SRMP", "DṠṠN", "DPMG", "RS,S", "SRMP", "DPMG", "RS,S", "S,"])]},
                {"title": "Arabhi Fast M–P Crossings", "is_speed": True, "focus": "Bowing", "notation": [adi(["RMPM", "PDPM", "RMPD", "PMGR", "SRMP", "DṠND", "PMGR", "S,S,"]), adi(["S", "R", "M", "P", "D", ",", "Ṡ", ","]), adi(["Ṡ", "N", "D", "P", "M", "G", "R", "S"]), adi(["S", ",", "S", ",", "S", ",", "S", ","])]},
            ],
        },
    )

    items += phrase_set(
        "devagandhari",
        "DG",
        "Devagandhari",
        "Ascent S R2 M1 P D2 Ṡ. Descent Ṡ N3 D2 N₂ D2 P M1 G3 R2 S. N₂ is the low 2nd finger on Pa, only inside D–N₂–D–P turns. Elongate G3; give R2 a light kampita.",
        {
            0: [{"title": "Devagandhari Finger Placement, including N₂", "focus": "Fingering", "kala": "1st", "notation": [adi(["S", "R", "M", "P", "D", ",", "Ṡ", ","]), adi(["Ṡ", "N", "D", "N₂", "D", "P", "M", "G"]), adi(["R", "S", ",", "S", ",", "S", ",", ","])]}],
            1: [
                {"title": "Devagandhari Scale with Vakra Descent", "notation": [adi(["S", "R", "M", "P", "D", ",", "Ṡ", ","]), adi(["Ṡ", "N", "D", "N₂", "D", "P", "M", "G"]), adi(["R", "S", "R", "M", "P", "D", "Ṡ", "N"]), adi(["D", "N₂", "D", "P", "M", "G", "R", "S"])]},
                {"title": "Devagandhari S R G R S Safety Phrase", "notation": [adi(["S", "R", "G", "R", "S", "R", "M", "P"]), adi(["D", ",", "Ṡ", ",", "Ṡ", "N", "D", "N₂"]), adi(["D", "P", "M", "G", ",", "R", "S", ","]), adi(["S", "R", "M", "P", "M", "G", "R", "S"])]},
                {"title": "Devagandhari P M D S Turn", "notation": [adi(["P", "M", "D", "S", "R", "M", "P", "D"]), adi(["Ṡ", "N", "D", "N₂", "D", "P", "M", "G"]), adi(["R", "S", "R", "G", "R", "S", "R", "M"]), adi(["P", "M", "G", "R", "S", ",", "S", ","])], "tradition": "P M D S is taught as a Devagandhari phrase and is avoided in Arabhi."},
            ],
            2: [
                {"title": "Devagandhari Ascent Janta", "notation": [adi(["S", "S", "R", "R", "M", "M", "P", "P"]), adi(["D", "D", "Ṡ", "Ṡ", "Ṡ", "N", "D", "N₂"]), adi(["D", "P", "M", "G", ",", "R", "S", ","]), adi(["S", "R", "G", "R", "S", ",", "S", ","])]},
                {"title": "Devagandhari Descent Pair G G R R", "notation": [adi(["Ṡ", "N", "D", "N₂", "D", "P", "M", "G"]), adi(["G", "G", "R", "R", "S", "S", "S", ","]), adi(["S", "R", "M", "P", "D", "Ṡ", "N", "D"]), adi(["N₂", "D", "P", "M", "G", "R", "S", ","])]},
            ],
            3: [
                {"title": "Devagandhari Mandra N D S", "notation": [adi(["S", ".N", ".D", "S", "R", "M", "P", ","]), adi(["P", "D", "Ṡ", "N", "D", "N₂", "D", "P"]), adi(["M", "G", ",", "R", "S", ",", "S", ","]), adi(["S", "R", "M", "P", "M", "G", "R", "S"])]},
                {"title": "Devagandhari Tara R G", "notation": [adi(["D", "Ṡ", "Ṙ", "Ṡ", "N", "D", "N₂", "D"]), adi(["P", "M", "G", ",", "R", "S", "R", "M"]), adi(["P", "D", ",", "Ṡ", ",", "Ṡ", "N", "D"]), adi(["N₂", "D", "P", "M", "G", "R", "S", ","])]},
            ],
            4: [
                {"title": "Devagandhari Dhatu R P M D", "notation": [adi(["S", "R", "M", "P", "R", "M", "P", "D"]), adi(["Ṡ", "N", "D", "N₂", "D", "P", "M", "G"]), adi(["R", "M", "P", "D", "P", "M", "G", "R"]), adi(["S", ",", "S", ",", "S", ",", "S", ","])]},
                {"title": "Devagandhari Zigzag D N₂ D P", "notation": [adi(["P", "D", "N₂", "D", "P", "M", "G", "R"]), adi(["S", "R", "M", "P", "D", "Ṡ", "N", "D"]), adi(["N₂", "D", "P", "M", "G", ",", "R", "S"]), adi(["S", "R", "G", "R", "S", ",", "S", ","])]},
            ],
            5: [
                {"title": "Devagandhari Slow Eka Phrases", "tala": "Chaturasra Eka Tala (4)", "beats": 4, "notation": [eka(["S", "R", "M", "P"]), eka(["R", "M", "P", "D"]), eka(["Ṡ", "N", "D", "N₂"]), eka(["D", "P", "M", "G"]), eka(["G", "R", "S", "S"])]},
                {"title": "Devagandhari Rupaka Phrases", "tala": "Chaturasra Rupaka Tala (2+4)", "beats": 6, "notation": [rupaka(["S", "R", "G", "R", "S", "R"]), rupaka(["M", "P", "D", "Ṡ", "N", "D"]), rupaka(["N₂", "D", "P", "M", "G", "R"]), rupaka(["S", ",", "S", ",", "S", ","])]},
            ],
            7: [
                {"title": "Devagandhari Deergha Gandhara", "kala": "1st", "notation": [adi(["S", "R", ",", "G", ",", ",", "R", "S"]), adi(["S", "R", "M", "P", "D", ",", "Ṡ", ","]), adi(["Ṡ", "N", "D", "N₂", "D", "P", "M", "G"]), adi([",", "R", "S", ",", "S", ",", "S", ","])], "art": "Hold G3; let R2 oscillate lightly. This is the slow, gamaka-laden Devagandhari colour."},
                {"title": "Devagandhari N₂ Turning Prayoga", "notation": [adi(["Ṡ", "N", "D", "N₂", "D", "P", "M", "G"]), adi(["R", "S", "R", "M", "P", "D", "N₂", "D"]), adi(["P", "M", "G", ",", "R", "S", "R", "G"]), adi(["R", "S", ",", "S", ",", "S", ",", ","])]},
            ],
            8: [
                {"title": "Devagandhari Controlled 2nd-Speed Phrases", "is_speed": True, "notation": [adi(["SR", "MP", "DṠ", "ṠN", "DN₂", "DP", "MG", "RS"]), adi(["S", "R", "M", "P", "D", ",", "Ṡ", ","]), adi(["Ṡ", "N", "D", "N₂", "D", "P", "M", "G"]), adi(["R", "S", ",", "S", ",", "S", ",", ","])]},
                {"title": "Devagandhari Phrase Agility", "is_speed": True, "notation": [adi(["SRGR", "SRMP", "DṠṠN", "DN₂D", "PMGR", "SRGR", "S,S,", "S,S,"]), adi(["S", "R", "M", "P", "M", "G", "R", "S"]), adi(["S", ",", "S", ",", "S", ",", "S", ","])]},
            ],
        },
    )

    items += phrase_set(
        "kedaram",
        "KE",
        "Kedaram",
        "No D. Ascent S(0) M1(3) G3(2) M1 P(0) N3(2) Ṡ(3). Descent Ṡ N3 P M1 G3 R2(1) S. R2 is descent-only.",
        {
            0: [{"title": "Kedaram Finger Placement (no D; R on the way down)", "focus": "Fingering", "kala": "1st", "notation": [adi(["S", "M", "G", "M", "P", "N", "Ṡ", ","]), adi(["Ṡ", "N", "P", "M", "G", "R", "S", ","])]}],
            1: [
                {"title": "Kedaram Vakra Sarali-style Scale", "notation": [adi(["S", "M", "G", "M", "P", "N", "Ṡ", ","]), adi(["Ṡ", "N", "P", "M", "G", "R", "S", ","]), adi(["S", "M", "G", "M", "P", "M", "G", "R"]), adi(["S", ",", "S", "M", "G", "M", "P", "N"]), adi(["Ṡ", "N", "P", "M", "G", "R", "S", ","])]},
                {"title": "Kedaram M G M Pivot", "focus": "Fingering", "notation": [adi(["S", "M", "G", "M", "S", "M", "G", "M"]), adi(["P", "N", "Ṡ", "N", "P", "M", "G", "R"]), adi(["S", "M", "G", "M", "P", "N", "Ṡ", ","]), adi(["Ṡ", "N", "P", "M", "G", "R", "S", ","])]},
                {"title": "Kedaram P N Ṡ Ceiling", "notation": [adi(["M", "P", "N", "Ṡ", "N", "P", "M", "G"]), adi(["R", "S", "M", "G", "M", "P", "N", "Ṡ"]), adi(["Ṡ", "N", "P", "M", "G", "R", "S", ","]), adi(["S", "M", "G", "R", "S", ",", "S", ","])]},
            ],
            2: [
                {"title": "Kedaram Janta on S M G M", "notation": [adi(["S", "S", "M", "M", "G", "G", "M", "M"]), adi(["P", "P", "N", "N", "Ṡ", "Ṡ", "Ṡ", "N"]), adi(["P", "P", "M", "M", "G", "G", "R", "R"]), adi(["S", "S", "S", ",", "S", ",", "S", ","])]},
                {"title": "Kedaram Descent Janta with R", "notation": [adi(["Ṡ", "Ṡ", "N", "N", "P", "P", "M", "M"]), adi(["G", "G", "R", "R", "S", "S", "S", ","]), adi(["S", "M", "G", "M", "P", "N", "Ṡ", "N"]), adi(["P", "M", "G", "R", "S", ",", "S", ","])]},
            ],
            3: [
                {"title": "Kedaram Mandra N S M", "notation": [adi(["S", ".N", "S", "M", "G", "M", "P", ","]), adi(["N", "Ṡ", "N", "P", "M", "G", "R", "S"]), adi([".N", "S", "M", "G", "M", "P", "N", ","]), adi(["Ṡ", "N", "P", "M", "G", "R", "S", ","])]},
                {"title": "Kedaram Melsthayi", "notation": [adi(["P", "N", "Ṡ", "N", "Ṡ", "N", "P", "M"]), adi(["G", "R", "S", "M", "G", "M", "P", "N"]), adi(["Ṡ", "N", "P", "M", "G", "R", "S", ","]), adi(["S", ",", "S", ",", "S", ",", "S", ","])]},
            ],
            4: [
                {"title": "Kedaram Dhatu S G M P", "notation": [adi(["S", "M", "G", "M", "P", "M", "G", "M"]), adi(["P", "N", "Ṡ", "N", "P", "M", "G", "R"]), adi(["S", "M", "G", "M", "P", "N", "P", "M"]), adi(["G", "R", "S", ",", "S", ",", "S", ","])]},
                {"title": "Kedaram Zigzag N P M G", "notation": [adi(["P", "N", "P", "M", "G", "M", "P", "N"]), adi(["Ṡ", "N", "P", "M", "G", "R", "S", ","]), adi(["S", "M", "G", "M", "P", "M", "G", "R"]), adi(["S", ",", "S", ",", "S", ",", "S", ","])]},
            ],
            5: [
                {"title": "Kedaram Eka Vakra Windows", "tala": "Chaturasra Eka Tala (4)", "beats": 4, "notation": [eka(["S", "M", "G", "M"]), eka(["G", "M", "P", "N"]), eka(["M", "P", "N", "Ṡ"]), eka(["Ṡ", "N", "P", "M"]), eka(["P", "M", "G", "R"]), eka(["R", "S", "S", "S"])]},
                {"title": "Kedaram Rupaka Vakra Windows", "tala": "Chaturasra Rupaka Tala (2+4)", "beats": 6, "notation": [rupaka(["S", "M", "G", "M", "P", "N"]), rupaka(["P", "N", "Ṡ", "N", "P", "M"]), rupaka(["G", "R", "S", ",", "S", ","])]},
            ],
            7: [
                {"title": "Kedaram Rama Nipai Phrase Colour", "notation": [adi(["S", "M", ",", "G", "M", "P", "N", ","]), adi(["Ṡ", ",", "N", "P", "M", "G", "R", "S"]), adi(["S", "M", "G", "M", "P", ",", "N", "Ṡ"]), adi(["N", "P", "M", "G", "R", "S", "S", ","])]},
                {"title": "Kedaram Kampita on G and N", "kala": "1st", "notation": [adi(["S", "M", ",", "G", ",", "M", "P", ","]), adi(["N", ",", "Ṡ", ",", "N", ",", "P", ","]), adi(["M", ",", "G", ",", "R", ",", "S", ","]), adi(["S", "M", "G", "M", "P", "N", "Ṡ", "N"]), adi(["P", "M", "G", "R", "S", ",", "S", ","])]},
            ],
            8: [
                {"title": "Kedaram Speed Ladder", "is_speed": True, "notation": [adi(["S", "M", "G", "M", "P", "N", "Ṡ", ","]), adi(["Ṡ", "N", "P", "M", "G", "R", "S", ","]), adi(["SM", "GM", "PN", "ṠN", "PM", "GR", "S,", "S,"]), adi(["SMGM", "PNṠN", "PMGR", "S,S,", "SMGM", "PMGR", "S,S,", "S,"])]},
                {"title": "Kedaram Fast M–G–M Turns", "is_speed": True, "notation": [adi(["SMGM", "GMPN", "PNṠN", "PMGR", "SMGM", "PMGR", "S,S,", "S,S,"]), adi(["S", "M", "G", "M", "P", "N", "Ṡ", "N"]), adi(["P", "M", "G", "R", "S", ",", "S", ","])]},
            ],
        },
    )

    items += phrase_set(
        "begada",
        "BE",
        "Begada",
        "Ascent S G3 R2 G3 M1 P D2 P Ṡ. Descent Ṡ N3 D2 P M1 G3 R2 S. Do not climb S–R or D–N.",
        {
            0: [{"title": "Begada Finger Placement (G R G and P D P)", "focus": "Fingering", "kala": "1st", "notation": [adi(["S", "G", "R", "G", "M", "P", "D", "P"]), adi(["Ṡ", ",", "Ṡ", "N", "D", "P", "M", "G"]), adi(["R", "S", ",", "S", ",", "S", ",", ","])]}],
            1: [
                {"title": "Begada Vakra Sarali-style Scale", "notation": [adi(["S", "G", "R", "G", "M", "P", "D", "P"]), adi(["Ṡ", ",", "Ṡ", "N", "D", "P", "M", "G"]), adi(["R", "S", "G", "R", "G", "M", "P", "D"]), adi(["P", "Ṡ", "N", "D", "P", "M", "G", "R"]), adi(["S", "G", "R", "G", "M", "G", "R", "S"])]},
                {"title": "Begada G R G Pivot", "focus": "Fingering", "notation": [adi(["S", "G", "R", "G", "S", "G", "R", "G"]), adi(["M", "P", "D", "P", "Ṡ", "N", "D", "P"]), adi(["M", "G", "R", "S", "G", "R", "G", "M"]), adi(["P", "D", "P", "M", "G", "R", "S", ","])]},
                {"title": "Begada P D P Ṡ Ceiling", "notation": [adi(["M", "P", "D", "P", "Ṡ", ",", "Ṡ", "N"]), adi(["D", "P", "M", "G", "R", "S", "G", "R"]), adi(["G", "M", "P", "D", "P", "Ṡ", "N", "D"]), adi(["P", "M", "G", "R", "S", ",", "S", ","])]},
            ],
            2: [
                {"title": "Begada Janta on G R G M", "notation": [adi(["S", "S", "G", "G", "R", "R", "G", "G"]), adi(["M", "M", "P", "P", "D", "D", "P", "P"]), adi(["Ṡ", "Ṡ", "N", "N", "D", "D", "P", "P"]), adi(["M", "M", "G", "G", "R", "R", "S", "S"])]},
                {"title": "Begada Descent Janta", "notation": [adi(["Ṡ", "Ṡ", ",", ",", "Ṡ", "N", "D", "P"]), adi(["M", "G", "R", "S", "G", "R", "G", "M"]), adi(["P", "D", "P", "M", "G", "R", "S", ","]), adi(["S", ",", "S", ",", "S", ",", "S", ","])]},
            ],
            3: [
                {"title": "Begada Mandra S G R", "notation": [adi([".N", "S", "G", "R", "G", "M", "P", ","]), adi(["D", "P", "Ṡ", "N", "D", "P", "M", "G"]), adi(["R", "S", ".N", "S", "G", "R", "S", ","]), adi(["S", ",", "S", ",", "S", ",", "S", ","])]},
                {"title": "Begada Melsthayi G R", "notation": [adi(["P", "D", "P", "Ṡ", "Ġ", "Ṙ", "Ġ", "Ṁ"]), adi(["Ġ", "Ṙ", "Ṡ", "N", "D", "P", "M", "G"]), adi(["R", "S", "G", "R", "G", "M", "P", "D"]), adi(["P", "M", "G", "R", "S", ",", "S", ","])]},
            ],
            4: [
                {"title": "Begada Dhatu S G M D", "notation": [adi(["S", "G", "M", "D", "P", "M", "G", "R"]), adi(["G", "M", "P", "D", "P", "Ṡ", "N", "D"]), adi(["P", "M", "G", "R", "S", "G", "R", "G"]), adi(["M", "P", "D", "P", "M", "G", "R", "S"])]},
                {"title": "Begada Zigzag P D P M", "notation": [adi(["M", "P", "D", "P", "M", "G", "R", "G"]), adi(["M", "P", "D", "P", "Ṡ", "N", "D", "P"]), adi(["M", "G", "R", "S", ",", "S", ",", ","]), adi(["S", "G", "R", "G", "M", "P", "D", "P"]), adi(["M", "G", "R", "S", "S", ",", "S", ","])]},
            ],
            5: [
                {"title": "Begada Eka Vakra Windows", "tala": "Chaturasra Eka Tala (4)", "beats": 4, "notation": [eka(["S", "G", "R", "G"]), eka(["G", "M", "P", "D"]), eka(["P", "D", "P", "Ṡ"]), eka(["Ṡ", "N", "D", "P"]), eka(["P", "M", "G", "R"]), eka(["G", "R", "S", "S"])]},
                {"title": "Begada Rupaka Vakra Windows", "tala": "Chaturasra Rupaka Tala (2+4)", "beats": 6, "notation": [rupaka(["S", "G", "R", "G", "M", "P"]), rupaka(["P", "D", "P", "Ṡ", "N", "D"]), rupaka(["P", "M", "G", "R", "S", ","])]},
            ],
            7: [
                {"title": "Begada Characteristic G R G M P", "notation": [adi(["S", "G", ",", "R", "G", "M", "P", ","]), adi(["D", "P", "Ṡ", ",", "N", "D", "P", "M"]), adi(["G", "R", "S", "G", "R", "G", "M", "P"]), adi(["D", "P", "M", "G", "R", "S", "S", ","])]},
                {"title": "Begada Slow Descent with N3", "kala": "1st", "notation": [adi(["Ṡ", ",", "N", ",", "D", ",", "P", ","]), adi(["M", ",", "G", ",", "R", ",", "S", ","]), adi(["S", "G", "R", "G", "M", "P", "D", "P"]), adi(["Ṡ", "N", "D", "P", "M", "G", "R", "S"])]},
            ],
            8: [
                {"title": "Begada Speed Ladder", "is_speed": True, "notation": [adi(["S", "G", "R", "G", "M", "P", "D", "P"]), adi(["Ṡ", "N", "D", "P", "M", "G", "R", "S"]), adi(["SG", "RG", "MP", "DP", "ṠN", "DP", "MG", "RS"]), adi(["SGRG", "MPDP", "ṠNDP", "MGRS", "SGRG", "DPMG", "RS,S", "S,"])]},
                {"title": "Begada Fast G–R–G Turns", "is_speed": True, "notation": [adi(["SGRG", "RGMP", "PDPṠ", "ṠNDP", "MGRS", "SGRG", "MGRS", "S,S,"]), adi(["S", "G", "R", "G", "M", "P", "D", "P"]), adi(["M", "G", "R", "S", "S", ",", "S", ","])]},
            ],
        },
    )

    items += phrase_set(
        "atana",
        "AT",
        "Atana",
        "Ascent S R2 M1 P N3 Ṡ (skip G and D). Descent Ṡ N3 D2 P M1 P G3 R2 S. After M1, return to P before G3.",
        {
            0: [{"title": "Atana Finger Placement (skip G and D in ascent)", "focus": "Fingering", "kala": "1st", "notation": [adi(["S", "R", "M", "P", "N", ",", "Ṡ", ","]), adi(["Ṡ", "N", "D", "P", "M", "P", "G", "R"]), adi(["S", ",", "S", ",", "S", ",", "S", ","])]}],
            1: [
                {"title": "Atana Vakra Sarali-style Scale", "notation": [adi(["S", "R", "M", "P", "N", ",", "Ṡ", ","]), adi(["Ṡ", "N", "D", "P", "M", "P", "G", "R"]), adi(["S", "R", "M", "P", "M", "P", "G", "R"]), adi(["S", "R", "M", "P", "N", "Ṡ", "N", "D"]), adi(["P", "M", "P", "G", "R", "S", "S", ","])]},
                {"title": "Atana P M P G R Turn", "focus": "Fingering", "notation": [adi(["P", "M", "P", "G", "R", "S", "R", "M"]), adi(["P", "N", "Ṡ", "N", "D", "P", "M", "P"]), adi(["G", "R", "S", "R", "M", "P", "N", "Ṡ"]), adi(["N", "D", "P", "M", "P", "G", "R", "S"])]},
                {"title": "Atana N Ṡ Ceiling", "notation": [adi(["M", "P", "N", "Ṡ", "N", "D", "P", "M"]), adi(["P", "G", "R", "S", "R", "M", "P", "N"]), adi(["Ṡ", "N", "D", "P", "M", "P", "G", "R"]), adi(["S", ",", "S", ",", "S", ",", "S", ","])]},
            ],
            2: [
                {"title": "Atana Ascent Janta", "notation": [adi(["S", "S", "R", "R", "M", "M", "P", "P"]), adi(["N", "N", "Ṡ", "Ṡ", "Ṡ", "N", "D", "P"]), adi(["M", "P", "G", "R", "S", "S", "S", ","]), adi(["S", "R", "M", "P", "N", "Ṡ", "N", "D"]), adi(["P", "M", "P", "G", "R", "S", "S", ","])]},
                {"title": "Atana Descent Janta with D", "notation": [adi(["Ṡ", "Ṡ", "N", "N", "D", "D", "P", "P"]), adi(["M", "P", "G", "G", "R", "R", "S", "S"]), adi(["S", "R", "M", "P", "N", ",", "Ṡ", ","]), adi(["Ṡ", "N", "D", "P", "M", "P", "G", "R"]), adi(["S", ",", "S", ",", "S", ",", "S", ","])]},
            ],
            3: [
                {"title": "Atana Mandra N S R", "notation": [adi([".N", "S", "R", "M", "P", "N", "Ṡ", ","]), adi(["Ṡ", "N", "D", "P", "M", "P", "G", "R"]), adi(["S", ".N", "S", "R", "M", "P", "N", ","]), adi(["Ṡ", "N", "D", "P", "M", "P", "G", "R"]), adi(["S", ",", "S", ",", "S", ",", "S", ","])]},
                {"title": "Atana Melsthayi", "notation": [adi(["P", "N", "Ṡ", "Ṙ", "Ṡ", "N", "D", "P"]), adi(["M", "P", "G", "R", "S", "R", "M", "P"]), adi(["N", "Ṡ", "N", "D", "P", "M", "P", "G"]), adi(["R", "S", ",", "S", ",", "S", ",", ","])]},
            ],
            4: [
                {"title": "Atana Dhatu S M R P", "notation": [adi(["S", "M", "R", "P", "M", "N", "P", "Ṡ"]), adi(["N", "D", "P", "M", "P", "G", "R", "S"]), adi(["R", "P", "M", "N", "Ṡ", "N", "D", "P"]), adi(["M", "P", "G", "R", "S", ",", "S", ","])]},
                {"title": "Atana Zigzag M P G R", "notation": [adi(["M", "P", "M", "P", "G", "R", "S", "R"]), adi(["M", "P", "N", "Ṡ", "N", "D", "P", "M"]), adi(["P", "G", "R", "S", ",", "S", ",", ","]), adi(["S", "R", "M", "P", "N", "Ṡ", "N", "D"]), adi(["P", "M", "P", "G", "R", "S", "S", ","])]},
            ],
            5: [
                {"title": "Atana Eka Vakra Windows", "tala": "Chaturasra Eka Tala (4)", "beats": 4, "notation": [eka(["S", "R", "M", "P"]), eka(["R", "M", "P", "N"]), eka(["M", "P", "N", "Ṡ"]), eka(["Ṡ", "N", "D", "P"]), eka(["P", "M", "P", "G"]), eka(["G", "R", "S", "S"])]},
                {"title": "Atana Rupaka Vakra Windows", "tala": "Chaturasra Rupaka Tala (2+4)", "beats": 6, "notation": [rupaka(["S", "R", "M", "P", "N", "Ṡ"]), rupaka(["Ṡ", "N", "D", "P", "M", "P"]), rupaka(["G", "R", "S", ",", "S", ","])]},
            ],
            7: [
                {"title": "Atana Martial P M P G Phrase", "notation": [adi(["S", "R", "M", "P", "N", "Ṡ", "N", "D"]), adi(["P", "M", "P", "G", ",", "R", "S", ","]), adi(["R", "M", "P", "N", "Ṡ", "Ṙ", "Ṡ", "N"]), adi(["D", "P", "M", "P", "G", "R", "S", ","])]},
                {"title": "Atana Kampita on G in Descent", "kala": "1st", "notation": [adi(["P", "M", "P", "G", ",", "R", "S", ","]), adi(["S", "R", "M", "P", "N", ",", "Ṡ", ","]), adi(["Ṡ", "N", "D", "P", "M", "P", "G", ","]), adi(["R", "S", ",", "S", ",", "S", ",", ","])]},
            ],
            8: [
                {"title": "Atana Speed Ladder", "is_speed": True, "notation": [adi(["S", "R", "M", "P", "N", ",", "Ṡ", ","]), adi(["Ṡ", "N", "D", "P", "M", "P", "G", "R"]), adi(["SR", "MP", "NṠ", "ṠN", "DP", "MP", "GR", "S,"]), adi(["SRMP", "NṠṠN", "DPMP", "GRS,", "SRMP", "MPGR", "S,S,", "S,"])]},
                {"title": "Atana Fast P–N Leaps", "is_speed": True, "notation": [adi(["SRMP", "PNṠN", "DPMP", "GRSR", "MPNṠ", "NDPM", "PGRS", "S,S,"]), adi(["S", "R", "M", "P", "N", "Ṡ", "N", "D"]), adi(["P", "M", "P", "G", "R", "S", "S", ","])]},
            ],
        },
    )

    items += phrase_set(
        "kadanakutuhalam",
        "KA",
        "Kadanakutuhalam",
        "Ascent S R2 M1 D2 N3 G3 P Ṡ. Descent Ṡ N3 D2 P M1 G3 R2 S. The ascent turn is N3 back to G3 then P.",
        {
            0: [{"title": "Kadanakutuhalam Finger Placement (vakra ascent)", "focus": "Fingering", "kala": "1st", "notation": [adi(["S", "R", "M", "D", "N", "G", "P", "Ṡ"]), adi(["Ṡ", "N", "D", "P", "M", "G", "R", "S"])]}],
            1: [
                {"title": "Kadanakutuhalam Vakra Scale", "notation": [adi(["S", "R", "M", "D", "N", "G", "P", "Ṡ"]), adi(["Ṡ", "N", "D", "P", "M", "G", "R", "S"]), adi(["S", "R", "M", "D", "N", "G", "P", "M"]), adi(["G", "R", "S", "R", "M", "D", "N", "G"]), adi(["P", "Ṡ", "N", "D", "P", "M", "G", "R"]), adi(["S", ",", "S", ",", "S", ",", "S", ","])]},
                {"title": "Kadanakutuhalam M D N G P Turn", "focus": "Fingering", "notation": [adi(["S", "R", "M", "D", "N", "G", "P", "M"]), adi(["D", "N", "G", "P", "Ṡ", "N", "D", "P"]), adi(["M", "G", "R", "S", "R", "M", "D", "N"]), adi(["G", "P", "M", "G", "R", "S", "S", ","])]},
                {"title": "Kadanakutuhalam Descent Cadence", "notation": [adi(["N", "G", "P", "Ṡ", "N", "D", "P", "M"]), adi(["G", "R", "S", "R", "M", "D", "N", "G"]), adi(["P", "Ṡ", "N", "D", "P", "M", "G", "R"]), adi(["S", ",", "S", ",", "S", ",", "S", ","])]},
            ],
            2: [
                {"title": "Kadanakutuhalam Janta on the Vakra Ascent", "notation": [adi(["S", "S", "R", "R", "M", "M", "D", "D"]), adi(["N", "N", "G", "G", "P", "P", "Ṡ", "Ṡ"]), adi(["Ṡ", "Ṡ", "N", "N", "D", "D", "P", "P"]), adi(["M", "M", "G", "G", "R", "R", "S", "S"])]},
                {"title": "Kadanakutuhalam Descent Janta", "notation": [adi(["Ṡ", "Ṡ", "N", "N", "D", "D", "P", "P"]), adi(["M", "M", "G", "G", "R", "R", "S", "S"]), adi(["S", "R", "M", "D", "N", "G", "P", "Ṡ"]), adi(["N", "D", "P", "M", "G", "R", "S", ","])]},
            ],
            3: [
                {"title": "Kadanakutuhalam Mandra", "notation": [adi([".N", "S", "R", "M", "D", "N", "G", "P"]), adi(["Ṡ", "N", "D", "P", "M", "G", "R", "S"]), adi(["S", ".D", ".N", "S", "R", "M", "D", ","]), adi(["D", "N", "G", "P", "M", "G", "R", "S"])]},
                {"title": "Kadanakutuhalam Melsthayi", "notation": [adi(["G", "P", "Ṡ", "Ṙ", "Ṁ", "Ḋ", "Ṅ", "Ġ"]), adi(["Ṗ", "Ṡ", "N", "D", "P", "M", "G", "R"]), adi(["S", "R", "M", "D", "N", "G", "P", "Ṡ"]), adi(["N", "D", "P", "M", "G", "R", "S", ","])]},
            ],
            4: [
                {"title": "Kadanakutuhalam Dhatu R D M N", "notation": [adi(["S", "R", "M", "D", "M", "N", "G", "P"]), adi(["Ṡ", "N", "D", "P", "M", "G", "R", "S"]), adi(["R", "M", "D", "N", "G", "P", "Ṡ", "N"]), adi(["D", "P", "M", "G", "R", "S", "S", ","])]},
                {"title": "Kadanakutuhalam Zigzag N G P M", "notation": [adi(["D", "N", "G", "P", "M", "G", "R", "S"]), adi(["S", "R", "M", "D", "N", "G", "P", "Ṡ"]), adi(["N", "D", "P", "M", "G", "R", "S", ","]), adi(["S", ",", "S", ",", "S", ",", "S", ","])]},
            ],
            5: [
                {"title": "Kadanakutuhalam Eka Vakra Windows", "tala": "Chaturasra Eka Tala (4)", "beats": 4, "notation": [eka(["S", "R", "M", "D"]), eka(["D", "N", "G", "P"]), eka(["G", "P", "Ṡ", "Ṡ"]), eka(["Ṡ", "N", "D", "P"]), eka(["P", "M", "G", "R"]), eka(["R", "S", "S", "S"])]},
                {"title": "Kadanakutuhalam Rupaka Vakra Windows", "tala": "Chaturasra Rupaka Tala (2+4)", "beats": 6, "notation": [rupaka(["S", "R", "M", "D", "N", "G"]), rupaka(["P", "Ṡ", "N", "D", "P", "M"]), rupaka(["G", "R", "S", ",", "S", ","])]},
            ],
            7: [
                {"title": "Kadanakutuhalam Raghuvamsha Phrase Colour", "notation": [adi(["S", "R", "M", "D", "N", "G", "P", ","]), adi(["Ṡ", ",", "N", "D", "P", "M", "G", "R"]), adi(["S", "R", "M", "D", "N", "G", "P", "Ṡ"]), adi(["N", "D", "P", "M", "G", "R", "S", ","])]},
                {"title": "Kadanakutuhalam Bright G–P Release", "notation": [adi(["M", "D", "N", "G", ",", "P", "Ṡ", ","]), adi(["N", "D", "P", "M", "G", "R", "S", ","]), adi(["S", "R", "M", "D", "N", "G", "P", "M"]), adi(["G", "R", "S", ",", "S", ",", "S", ","])]},
            ],
            8: [
                {"title": "Kadanakutuhalam Speed Ladder", "is_speed": True, "notation": [adi(["S", "R", "M", "D", "N", "G", "P", "Ṡ"]), adi(["Ṡ", "N", "D", "P", "M", "G", "R", "S"]), adi(["SR", "MD", "NG", "PṠ", "ṠN", "DP", "MG", "RS"]), adi(["SRMD", "NGPṠ", "ṠNDP", "MGRS", "SRMD", "NGPṠ", "MGRS", "S,"])]},
                {"title": "Kadanakutuhalam Fast Vakra Turns", "is_speed": True, "notation": [adi(["SRMD", "NGPṠ", "NDNG", "PMGR", "SRMD", "NGPṠ", "MGRS", "S,S,"]), adi(["S", "R", "M", "D", "N", "G", "P", "Ṡ"]), adi(["N", "D", "P", "M", "G", "R", "S", ","])]},
            ],
        },
    )

    items += phrase_set(
        "nalinakanti",
        "NA",
        "Nalinakanti",
        "No D. Ascent S G3 R2 M1 P N3 Ṡ. Descent Ṡ N3 P M1 G3 R2 S.",
        {
            0: [{"title": "Nalinakanti Finger Placement (S G R M)", "focus": "Fingering", "kala": "1st", "notation": [adi(["S", "G", "R", "M", "P", "N", "Ṡ", ","]), adi(["Ṡ", "N", "P", "M", "G", "R", "S", ","])]}],
            1: [
                {"title": "Nalinakanti Vakra Scale", "notation": [adi(["S", "G", "R", "M", "P", "N", "Ṡ", ","]), adi(["Ṡ", "N", "P", "M", "G", "R", "S", ","]), adi(["S", "G", "R", "M", "P", "M", "G", "R"]), adi(["S", "G", "R", "M", "P", "N", "Ṡ", "N"]), adi(["P", "M", "G", "R", "S", ",", "S", ","])]},
                {"title": "Nalinakanti G R M Pivot", "focus": "Fingering", "notation": [adi(["S", "G", "R", "M", "G", "R", "M", "P"]), adi(["N", "Ṡ", "N", "P", "M", "G", "R", "S"]), adi(["S", "G", "R", "M", "P", "N", "Ṡ", ","]), adi(["Ṡ", "N", "P", "M", "G", "R", "S", ","])]},
                {"title": "Nalinakanti P N Ṡ Ceiling", "notation": [adi(["M", "P", "N", "Ṡ", "N", "P", "M", "G"]), adi(["R", "S", "G", "R", "M", "P", "N", "Ṡ"]), adi(["Ṡ", "N", "P", "M", "G", "R", "S", ","]), adi(["S", ",", "S", ",", "S", ",", "S", ","])]},
            ],
            2: [
                {"title": "Nalinakanti Janta on S G R M", "notation": [adi(["S", "S", "G", "G", "R", "R", "M", "M"]), adi(["P", "P", "N", "N", "Ṡ", "Ṡ", "Ṡ", "N"]), adi(["P", "P", "M", "M", "G", "G", "R", "R"]), adi(["S", "S", "S", ",", "S", ",", "S", ","])]},
                {"title": "Nalinakanti Descent Janta", "notation": [adi(["Ṡ", "Ṡ", "N", "N", "P", "P", "M", "M"]), adi(["G", "G", "R", "R", "S", "S", "S", ","]), adi(["S", "G", "R", "M", "P", "N", "Ṡ", "N"]), adi(["P", "M", "G", "R", "S", ",", "S", ","])]},
            ],
            3: [
                {"title": "Nalinakanti Mandra", "notation": [adi([".N", "S", "G", "R", "M", "P", "N", ","]), adi(["Ṡ", "N", "P", "M", "G", "R", "S", ","]), adi(["S", ".N", ".P", "S", "G", "R", "M", ","]), adi(["M", "P", "N", "P", "M", "G", "R", "S"])]},
                {"title": "Nalinakanti Melsthayi", "notation": [adi(["P", "N", "Ṡ", "Ġ", "Ṙ", "Ṁ", "Ġ", "Ṙ"]), adi(["Ṡ", "N", "P", "M", "G", "R", "S", ","]), adi(["S", "G", "R", "M", "P", "N", "Ṡ", ","]), adi(["Ṡ", "N", "P", "M", "G", "R", "S", ","])]},
            ],
            4: [
                {"title": "Nalinakanti Dhatu S R G M", "notation": [adi(["S", "G", "R", "M", "R", "P", "M", "N"]), adi(["Ṡ", "N", "P", "M", "G", "R", "S", ","]), adi(["G", "R", "M", "P", "N", "Ṡ", "N", "P"]), adi(["M", "G", "R", "S", "S", ",", "S", ","])]},
                {"title": "Nalinakanti Zigzag P M G R", "notation": [adi(["P", "M", "G", "R", "M", "P", "N", "Ṡ"]), adi(["N", "P", "M", "G", "R", "S", "G", "R"]), adi(["M", "P", "M", "G", "R", "S", "S", ","]), adi(["S", "G", "R", "M", "P", "N", "Ṡ", "N"]), adi(["P", "M", "G", "R", "S", ",", "S", ","])]},
            ],
            5: [
                {"title": "Nalinakanti Eka Vakra Windows", "tala": "Chaturasra Eka Tala (4)", "beats": 4, "notation": [eka(["S", "G", "R", "M"]), eka(["R", "M", "P", "N"]), eka(["M", "P", "N", "Ṡ"]), eka(["Ṡ", "N", "P", "M"]), eka(["P", "M", "G", "R"]), eka(["M", "G", "R", "S"])]},
                {"title": "Nalinakanti Rupaka Vakra Windows", "tala": "Chaturasra Rupaka Tala (2+4)", "beats": 6, "notation": [rupaka(["S", "G", "R", "M", "P", "N"]), rupaka(["Ṡ", "N", "P", "M", "G", "R"]), rupaka(["S", ",", "S", ",", "S", ","])]},
            ],
            7: [
                {"title": "Nalinakanti Manaviyalakim Phrase Colour", "notation": [adi(["S", "G", ",", "R", "M", "P", "N", ","]), adi(["Ṡ", ",", "N", "P", "M", "G", "R", "S"]), adi(["M", "P", "N", "Ṡ", "N", "P", "M", "G"]), adi(["R", "S", "S", ",", "S", ",", "S", ","])]},
                {"title": "Nalinakanti Sustained M and P", "kala": "1st", "notation": [adi(["S", "G", "R", "M", ",", "P", ",", "N"]), adi(["Ṡ", ",", "N", "P", ",", "M", "G", "R"]), adi(["S", ",", "S", ",", "S", ",", "S", ","]), adi(["S", "G", "R", "M", "P", "N", "Ṡ", "N"]), adi(["P", "M", "G", "R", "S", ",", "S", ","])]},
            ],
            8: [
                {"title": "Nalinakanti Speed Ladder", "is_speed": True, "notation": [adi(["S", "G", "R", "M", "P", "N", "Ṡ", ","]), adi(["Ṡ", "N", "P", "M", "G", "R", "S", ","]), adi(["SG", "RM", "PN", "ṠN", "PM", "GR", "S,", "S,"]), adi(["SGRM", "PNṠN", "PMGR", "S,S,", "SGRM", "PMGR", "S,S,", "S,"])]},
                {"title": "Nalinakanti Fast G–R–M Turns", "is_speed": True, "notation": [adi(["SGRM", "RMPN", "PNṠN", "PMGR", "SGRM", "PMGR", "S,S,", "S,S,"]), adi(["S", "G", "R", "M", "P", "N", "Ṡ", "N"]), adi(["P", "M", "G", "R", "S", ",", "S", ","])]},
            ],
        },
    )
    return items


def extra_existing_janyas() -> List[dict]:
    """Fill remaining levels for Mohanam, Hamsadhwani, Bilahari, Garudadhwani, Shuddha Saveri, Niroshta."""
    items: List[dict] = []
    items += pentatonic_set(
        "mohanam",
        "MO",
        "Mohanam",
        ["S", "R", "G", "P", "D"],
        ["D", "P", "G", "R", "S"],
        "Varja M and N. Sa string S(0) R2(1) G3(2) then open P(0). Pa string P(0) D2(1) then Ṡ(3).",
        skip_notes="Never drop M1 or N3.",
    )
    items += pentatonic_set(
        "hamsadhwani",
        "HA",
        "Hamsadhwani",
        ["S", "R", "G", "P", "N"],
        ["N", "P", "G", "R", "S"],
        "Varja M and D. From open P(0) leap to N3(2); Ṡ is 3rd finger on the Madhya Pa string.",
        skip_notes="Never drop M1 or D2.",
    )
    items += pentatonic_set(
        "shuddhasaveri",
        "SS",
        "Shuddha Saveri",
        ["S", "R", "M", "P", "D"],
        ["D", "P", "M", "R", "S"],
        "Varja G and N. Sa string S(0) R2(1) M1(3). Pa string P(0) D2(1) Ṡ(3).",
        skip_notes="Never drop G3 or N3.",
    )
    items += pentatonic_set(
        "niroshta",
        "NI",
        "Niroshta",
        ["S", "R", "G", "D", "N"],
        ["N", "D", "G", "R", "S"],
        "Varja M and P. After G3(2) on Sa, leap to D2(1) on the Madhya Pa string, then N3(2) and Ṡ(3).",
        skip_notes="Never use M1 or open P as a raga swara.",
    )
    items += phrase_set(
        "bilahari",
        "BI",
        "Bilahari",
        "Ascent S R2 G3 P D2 Ṡ. Descent Ṡ N3 D2 P M1 G3 R2 S. M and N are descent-only. N₂ only in P D N₂ D P or P D N₂ P D P.",
        {
            0: [{"title": "Bilahari Finger Placement", "focus": "Fingering", "kala": "1st", "notation": [adi(["S", "R", "G", "P", "D", ",", "Ṡ", ","]), adi(["Ṡ", "N", "D", "P", "M", "G", "R", "S"])]}],
            1: [
                {"title": "Bilahari Sarali-style Asymmetric Scale", "notation": [adi(["S", "R", "G", "P", "D", ",", "Ṡ", ","]), adi(["Ṡ", "N", "D", "P", "M", "G", "R", "S"]), adi(["S", "R", "G", "P", "M", "G", "R", "S"]), adi(["G", "P", "D", "Ṡ", "N", "D", "P", "M"]), adi(["G", "R", "S", ",", "S", ",", "S", ","])]},
                {"title": "Bilahari G–P–D Turns", "notation": [adi(["S", "R", "G", "P", "G", "P", "D", "Ṡ"]), adi(["N", "D", "P", "M", "G", "R", "S", ","]), adi(["S", "R", "G", "P", "D", ",", "Ṡ", ","]), adi(["Ṡ", "N", "D", "P", "M", "G", "R", "S"])]},
            ],
            3: [
                {"title": "Bilahari Mandra .D S R G", "notation": [adi(["S", ".D", "S", "R", "G", "P", "D", ","]), adi(["Ṡ", "N", "D", "P", "M", "G", "R", "S"]), adi(["S", "R", "G", "P", "D", ",", "Ṡ", ","]), adi(["Ṡ", "N", "D", "P", "M", "G", "R", "S"])]},
                {"title": "Bilahari Melsthayi", "notation": [adi(["D", "Ṡ", "Ṙ", "Ġ", "Ṙ", "Ṡ", "N", "D"]), adi(["P", "M", "G", "R", "S", "R", "G", "P"]), adi(["D", "Ṡ", "N", "D", "P", "M", "G", "R"]), adi(["S", ",", "S", ",", "S", ",", "S", ","])]},
            ],
            4: [
                {"title": "Bilahari Dhatu S G R P", "notation": [adi(["S", "G", "R", "P", "G", "D", "P", "Ṡ"]), adi(["N", "D", "P", "M", "G", "R", "S", ","]), adi(["R", "G", "P", "D", "Ṡ", "N", "D", "P"]), adi(["M", "G", "R", "S", "S", ",", "S", ","])]},
                {"title": "Bilahari Zigzag D P M G", "notation": [adi(["G", "P", "D", "P", "M", "G", "R", "S"]), adi(["S", "R", "G", "P", "D", "Ṡ", "N", "D"]), adi(["P", "M", "G", "R", "S", ",", "S", ","]), adi(["S", "R", "G", "P", "D", ",", "Ṡ", ","]), adi(["Ṡ", "N", "D", "P", "M", "G", "R", "S"])]},
            ],
            5: [
                {"title": "Bilahari Eka Alankaram", "tala": "Chaturasra Eka Tala (4)", "beats": 4, "notation": [eka(["S", "R", "G", "P"]), eka(["R", "G", "P", "D"]), eka(["G", "P", "D", "Ṡ"]), eka(["Ṡ", "N", "D", "P"]), eka(["D", "P", "M", "G"]), eka(["P", "M", "G", "R"]), eka(["G", "R", "S", "S"])]},
                {"title": "Bilahari Rupaka Alankaram", "tala": "Chaturasra Rupaka Tala (2+4)", "beats": 6, "notation": [rupaka(["S", "R", "S", "R", "G", "P"]), rupaka(["G", "P", "D", "Ṡ", "N", "D"]), rupaka(["P", "M", "G", "R", "S", ","])]},
            ],
            7: [
                {"title": "Bilahari Kampita Descent", "kala": "1st", "notation": [adi(["S", "R", "G", "P", "D", ",", "Ṡ", ","]), adi(["Ṡ", "N", ",", "D", "P", "M", "G", ","]), adi(["R", "S", ",", "S", ",", "S", ",", ","]), adi(["S", "R", "G", "P", "M", "G", "R", "S"])]},
            ],
            8: [
                {"title": "Bilahari Speed Ladder", "is_speed": True, "notation": [adi(["S", "R", "G", "P", "D", ",", "Ṡ", ","]), adi(["Ṡ", "N", "D", "P", "M", "G", "R", "S"]), adi(["SR", "GP", "DṠ", "ṠN", "DP", "MG", "RS", "S,"]), adi(["SRGP", "DṠṠN", "DPMG", "RS,S", "SRGP", "DPMG", "RS,S", "S,"])]},
                {"title": "Bilahari Fast Audava Ascent", "is_speed": True, "notation": [adi(["SRGP", "DṠND", "PMGR", "SRGP", "DṠND", "PMGR", "S,S,", "S,S,"]), adi(["S", "R", "G", "P", "D", ",", "Ṡ", ","]), adi(["Ṡ", "N", "D", "P", "M", "G", "R", "S"])]},
            ],
        },
    )
    items += phrase_set(
        "garudadhwani",
        "GA",
        "Garudadhwani",
        "Ascent is Shankarabharanam fingering. Descent is Mohanam: Ṡ D2 P G3 R2 S. Do not use M or N on the way down, including across ||.",
        {
            0: [{"title": "Garudadhwani Finger Placement", "focus": "Fingering", "kala": "1st", "notation": [adi(["S", "R", "G", "M", "P", "D", "N", "Ṡ"]), adi(["Ṡ", "D", "P", "G", "R", ",", "S", ","])]}],
            1: [
                {"title": "Garudadhwani Sarali-style Scale", "notation": [adi(["S", "R", "G", "M", "P", "D", "N", "Ṡ"]), adi(["Ṡ", "D", "P", "G", "R", ",", "S", ","]), adi(["S", "R", "G", "M", "P", "D", "P", "G"]), adi(["R", "S", "R", "G", "M", "P", "D", "N"]), adi(["Ṡ", "D", "P", "G", "R", "S", "S", ","])]},
                {"title": "Garudadhwani Ascent Neighbours", "notation": [adi(["S", "R", "S", "R", "G", "M", "P", "D"]), adi(["N", "Ṡ", "D", "P", "G", "R", "S", ","]), adi(["S", "R", "G", "M", "P", "D", "N", "Ṡ"]), adi(["Ṡ", "D", "P", "G", "R", "S", "S", ","])]},
                {"title": "Garudadhwani Descent Mohanam Cadence", "notation": [adi(["P", "D", "N", "Ṡ", "D", "P", "G", "R"]), adi(["S", "R", "G", "M", "P", "D", "Ṡ", "D"]), adi(["P", "G", "R", "S", ",", "S", ",", ","]), adi(["S", "R", "G", "M", "P", "D", "N", "Ṡ"]), adi(["D", "P", "G", "R", "S", ",", "S", ","])]},
            ],
            2: [
                {"title": "Garudadhwani Ascent Janta", "notation": [adi(["S", "S", "R", "R", "G", "G", "M", "M"]), adi(["P", "P", "D", "D", "N", "N", "Ṡ", "Ṡ"]), adi(["Ṡ", "Ṡ", "D", "D", "P", "P", "G", "G"]), adi(["R", "R", "S", "S", "S", ",", "S", ","])]},
                {"title": "Garudadhwani Descent Janta without M or N", "notation": [adi(["Ṡ", "Ṡ", "D", "D", "P", "P", "G", "G"]), adi(["R", "R", "S", "S", "S", ",", "S", ","]), adi(["S", "R", "G", "M", "P", "D", "N", "Ṡ"]), adi(["D", "P", "G", "R", "S", ",", "S", ","])]},
                {"title": "Garudadhwani Triple Janta", "notation": [adi(["S", "S", "S", "R", "R", "R", "G", "G"]), adi(["M", "M", "P", "P", "D", "D", "N", "N"]), adi(["Ṡ", "Ṡ", "D", "D", "P", "P", "G", "G"]), adi(["R", "R", "S", "S", "S", ",", "S", ","])]},
            ],
            3: [
                {"title": "Garudadhwani Mandra", "notation": [adi([".D", "S", "R", "G", "M", "P", "D", ","]), adi(["Ṡ", "D", "P", "G", "R", "S", "S", ","]), adi(["S", ".D", ".P", "S", "R", "G", "M", "P"]), adi(["D", "P", "G", "R", "S", ",", "S", ","])]},
                {"title": "Garudadhwani Melsthayi", "notation": [adi(["D", "N", "Ṡ", "Ṙ", "Ġ", "Ṙ", "Ṡ", "D"]), adi(["P", "G", "R", "S", "R", "G", "M", "P"]), adi(["D", "N", "Ṡ", "D", "P", "G", "R", "S"]), adi(["S", ",", "S", ",", "S", ",", "S", ","])]},
            ],
            4: [
                {"title": "Garudadhwani Dhatu S G R M", "notation": [adi(["S", "G", "R", "M", "P", "D", "N", "Ṡ"]), adi(["Ṡ", "D", "P", "G", "R", "S", "S", ","]), adi(["R", "M", "P", "D", "N", "Ṡ", "D", "P"]), adi(["G", "R", "S", ",", "S", ",", "S", ","])]},
                {"title": "Garudadhwani Zigzag Descent", "notation": [adi(["Ṡ", "D", "P", "D", "P", "G", "R", "G"]), adi(["R", "S", "R", "G", "M", "P", "D", "N"]), adi(["Ṡ", "D", "P", "G", "R", "S", "S", ","]), adi(["S", ",", "S", ",", "S", ",", "S", ","])]},
            ],
            5: [
                {"title": "Garudadhwani Eka Alankaram", "tala": "Chaturasra Eka Tala (4)", "beats": 4, "notation": [eka(["S", "R", "G", "M"]), eka(["P", "D", "N", "Ṡ"]), eka(["Ṡ", "D", "P", "G"]), eka(["D", "P", "G", "R"]), eka(["P", "G", "R", "S"]), eka(["S", "R", "G", "M"]), eka(["P", "D", "N", "Ṡ"]), eka(["D", "P", "G", "R"]), eka(["G", "R", "S", "S"])]},
                {"title": "Garudadhwani Rupaka Alankaram", "tala": "Chaturasra Rupaka Tala (2+4)", "beats": 6, "notation": [rupaka(["S", "R", "S", "R", "G", "M"]), rupaka(["P", "D", "N", "Ṡ", "D", "P"]), rupaka(["G", "R", "S", ",", "S", ","])]},
            ],
            7: [
                {"title": "Garudadhwani Bright Plain Phrasing", "notation": [adi(["S", "R", "G", "M", "P", "D", "N", "Ṡ"]), adi(["D", "P", "G", "R", "S", "R", "G", "M"]), adi(["P", "D", "Ṡ", "D", "P", "G", "R", "S"]), adi(["S", ",", "S", ",", "S", ",", "S", ","])], "art": "Most notes stay plain; keep the Mohanam descent clean."},
                {"title": "Garudadhwani Sustained D and G", "kala": "1st", "notation": [adi(["P", "D", ",", "Ṡ", ",", "D", "P", ","]), adi(["G", ",", "R", ",", "S", ",", "S", ","]), adi(["S", "R", "G", "M", "P", "D", "N", "Ṡ"]), adi(["D", "P", "G", "R", "S", ",", "S", ","])]},
            ],
            8: [
                {"title": "Garudadhwani Speed Ladder", "is_speed": True, "notation": [adi(["S", "R", "G", "M", "P", "D", "N", "Ṡ"]), adi(["Ṡ", "D", "P", "G", "R", ",", "S", ","]), adi(["SR", "GM", "PD", "NṠ", "ṠD", "PG", "RS", "S,"]), adi(["SRGM", "PDNṠ", "ṠDPG", "RS,S", "SRGM", "PDPG", "RS,S", "S,"])]},
                {"title": "Garudadhwani Fast Descent Skips", "is_speed": True, "notation": [adi(["SRGM", "PDNṠ", "ṠDPG", "RSRG", "MPDN", "ṠDPG", "RS,S", "S,S,"]), adi(["S", "R", "G", "M", "P", "D", "N", "Ṡ"]), adi(["D", "P", "G", "R", "S", ",", "S", ","])]},
            ],
        },
    )
    # extra levels for existing pentatonic ragas already partly covered by remapped L6
    for raga_id, prefix, name, finger in [
        ("mohanam", "MO", "Mohanam", "Varja M and N. S R2 G3 P D2 Ṡ / Ṡ D2 P G3 R2 S."),
        ("hamsadhwani", "HA", "Hamsadhwani", "Varja M and D. S R2 G3 P N3 Ṡ / Ṡ N3 P G3 R2 S."),
    ]:
        items.append(
            exercise(
                ex_id=f"{prefix}-L5-03",
                raga_id=raga_id,
                level=5,
                title=f"{name} Triputa Alankaram",
                focus="Both",
                tala="Tisra Triputa Tala (3+2+2)",
                beats=7,
                notation=[
                    "S  R  G  | S  R  | G  P  ||" if raga_id == "mohanam" else "S  R  G  | S  R  | G  P  ||",
                    "R  G  P  | R  G  | P  D  ||" if raga_id == "mohanam" else "R  G  P  | R  G  | P  N  ||",
                    "Ṡ  D  P  | Ṡ  D  | P  G  ||" if raga_id == "mohanam" else "Ṡ  N  P  | Ṡ  N  | P  G  ||",
                    "P  G  R  | P  G  | R  S  ||",
                ],
                guidance=guide(finger, "3+2+2 phrasing.", "Middle half.", "Stay on the raga scale."),
            )
        )
    return items


def fill_missing_levels(items: List[dict], ragas: List[dict]) -> List[dict]:
    """Add a minimal grammatical placeholder only if a required level is empty — should not trigger if sets are complete."""
    return items


CADENCE = {
    "arabhi": ["P", "M", "G", "R", "S", ",", "S", ","],
    "devagandhari": ["P", "M", "G", ",", "R", "S", "S", ","],
    "kedaram": ["P", "M", "G", "R", "S", ",", "S", ","],
    "begada": ["P", "M", "G", "R", "S", ",", "S", ","],
    "atana": ["P", "M", "P", "G", "R", "S", "S", ","],
    "kadanakutuhalam": ["P", "M", "G", "R", "S", ",", "S", ","],
    "nalinakanti": ["P", "M", "G", "R", "S", ",", "S", ","],
    "bilahari": ["P", "M", "G", "R", "S", ",", "S", ","],
    "garudadhwani": ["D", "P", "G", "R", "S", ",", "S", ","],
    "mohanam": ["D", "P", "G", "R", "S", ",", "S", ","],
    "hamsadhwani": ["N", "P", "G", "R", "S", ",", "S", ","],
    "shuddhasaveri": ["D", "P", "M", "R", "S", ",", "S", ","],
    "niroshta": ["N", "D", "G", "R", "S", ",", "S", ","],
    "shankarabharanam": ["M", "G", "R", "S", "S", ",", "S", ","],
}


def replace_filler_endings(exercises: List[dict]) -> None:
    filler = {
        "S  ,  S  ,  | S  ,  | S  ,  ||",
        "S  S  S  ,  | S  ,  | S  ,  ||",
        "R  S  S  ,  | S  ,  | S  ,  ||",
    }
    for ex in exercises:
        cadence = CADENCE.get(ex["ragaId"])
        if not cadence:
            continue
        notation = list(ex.get("notation") or [])
        changed = False
        for i, line in enumerate(notation):
            if line not in filler:
                continue
            previous = notation[i - 1] if i else ""
            previous_notes = [tok for tok in previous.replace("|", " ").split() if tok not in {",", "||"}]
            if previous_notes and previous_notes[-1] not in {"S", ",", "S,"}:
                continue
            notation[i] = adi(cadence)
            changed = True
        if changed:
            ex["notation"] = notation


def validate(exercises: List[dict], ragas: List[dict]) -> None:
    raga_map = {r["id"]: r for r in ragas}
    errors = []
    for ex in exercises:
        try:
            errors.extend(check_exercise(ex, raga_map[ex["ragaId"]], require_madhya_sa_ending=True))
        except Exception as exc:  # noqa: BLE001 — surface notation bugs with exercise id
            errors.append(f"[PARSE] {ex['id']}: {exc} :: {ex.get('notation')}")
    if errors:
        preview = "\n".join(errors)
        raise SystemExit(f"{len(errors)} grammar errors:\n{preview}")


def assign_order(exercises: List[dict]) -> List[dict]:
    raga_rank = {rid: i for i, rid in enumerate(["mayamalavagowla", "malahari"] + COVERED_NEW)}
    exercises = sorted(
        exercises,
        key=lambda ex: (
            raga_rank.get(ex["ragaId"], 99),
            ex["levelNum"],
            ex.get("order", 0),
            ex["id"],
        ),
    )
    for i, ex in enumerate(exercises, start=1):
        ex["order"] = i
    return exercises


def build() -> dict:
    original = json.loads(CURRICULUM_PATH.read_text(encoding="utf-8"))
    ragas = raga_defs()
    source_exercises = [ex for ex in original["exercises"] if str(ex.get("id", "")).startswith("L")]
    existing = remap_existing(source_exercises)
    new_items = []
    new_items += shankarabharanam_from_mayamalavagowla(original["exercises"])
    new_items += extra_shankarabharanam()
    new_items += extra_existing_janyas()
    new_items += vakra_curricula()

    # Drop generated pentatonic L1/L2 items that duplicate remapped L6 titles too closely? Keep both: remapped L6 stay, new ones add the missing levels.
    # Remove generated L1-01/L2-01 for mohanam/hamsadhwani/bilahari if they collide with remapped content? IDs differ, so keep.

    all_ex = existing + new_items
    replace_filler_endings(all_ex)
    # Ensure unique ids
    ids = [ex["id"] for ex in all_ex]
    if len(ids) != len(set(ids)):
        dup = sorted({i for i in ids if ids.count(i) > 1})
        raise SystemExit(f"Duplicate ids: {dup}")

    validate(all_ex, ragas)
    all_ex = assign_order(all_ex)

    counts = {}
    for ex in all_ex:
        counts.setdefault(ex["ragaId"], {}).setdefault(ex["levelNum"], 0)
        counts[ex["ragaId"]][ex["levelNum"]] += 1

    curriculum = {
        "project": original["project"],
        "tuning": original["tuning"],
        "verifiedAt": "2026-12-30",
        "verificationSummary": {
            "exercises": len(all_ex),
            "ragas": len(ragas),
            "checks": [
                "tala beat counts",
                "allowed swaras",
                "ascent/descent direction across avartanam boundaries",
                "vakra prayogas and illegal moves",
                "bhashanga anya swaras only inside attested prayogas",
                "exercise ends on madhya S",
            ],
            "countsByRaga": {rid: sum(levels.values()) for rid, levels in counts.items()},
            "countsByRagaAndLevel": counts,
        },
        "omittedRagas": [
            {
                "name": "Kannada",
                "reason": "Darbar gives an audava-vakra ascent S G M D N S, while the Wikipedia janya list and several teaching sites give S R G M P M D N S / S N S D P M G M G M R S. The two outlines disagree on R, P, and the descent turns, so Kannada is left out until one version can be taught without mixing traditions.",
            }
        ],
        "ragas": ragas,
        "exercises": all_ex,
        "tuningNote": original["tuningNote"],
        "speedBuildingMethod": original["speedBuildingMethod"],
    }
    return curriculum


def main() -> None:
    curriculum = build()
    CURRICULUM_PATH.write_text(json.dumps(curriculum, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(curriculum['exercises'])} exercises across {len(curriculum['ragas'])} ragas")
    print(json.dumps(curriculum["verificationSummary"]["countsByRaga"], indent=2))


if __name__ == "__main__":
    main()
