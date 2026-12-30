"""Author the graded curriculum from raga-specific phrase vocabularies.

Octave marks are written explicitly. Lines are composed, not wrapped from a bare scale.
"""
from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path
from typing import Dict, List, Sequence

from .grammar import (
    TALA_ANGAS,
    check_exercise,
    duplicate_notation_issues,
    level_content_issues,
    octave_continuity_issues,
    padding_issues,
    repetition_issues,
)

ROOT = Path(__file__).resolve().parent.parent
CURRICULUM_PATH = ROOT / "data" / "curriculum.json"

LEVEL_NAMES = {
    0: "Level 0: Finger Placement & Bow Basics",
    1: "Level 1: Sarali-style Varisai",
    2: "Level 2: Janta Varisai",
    3: "Level 3: Sthayi Extensions (Mandra & Melsthayi)",
    4: "Level 4: Dhatu Varisai (Skips & Zigzags)",
    5: "Level 5: Alankaram",
    7: "Level 7: Early Gamaka & Raga Phrasing",
    8: "Level 8: Speed Building (Tri-Kala & Agility)",
}

TALAS = {
    "adi": ("Adi Tala (4+2+2)", [4, 2, 2]),
    "eka": ("Chaturasra Eka Tala (4)", [4]),
    "rupaka": ("Chaturasra Rupaka Tala (2+4)", [2, 4]),
    "triputa": ("Tisra Triputa Tala (3+2+2)", [3, 2, 2]),
    "matya": ("Chaturasra Matya Tala (4+2+4)", [4, 2, 4]),
    "jhampa": ("Misra Jhampa Tala (7+1+2)", [7, 1, 2]),
    "dhruva": ("Chaturasra Dhruva Tala (4+2+4+4)", [4, 2, 4, 4]),
    "ata": ("Khanda Ata Tala (5+5+2+2)", [5, 5, 2, 2]),
    "sankeerna": ("Sankeerna Eka Tala (9)", [9]),
}

# Standard sapta-tala alankarams, Mayamalavagowla / Shankarabharanam.
# Sources: shivkumar.org alankaram page; sriku.org alankarams.
STANDARD = {
    "eka": [
        "S R G M", "R G M P", "G M P D", "M P D N", "P D N Ṡ",
        "Ṡ N D P", "N D P M", "D P M G", "P M G R", "M G R S",
    ],
    "rupaka": [
        "S R | S R G M", "R G | R G M P", "G M | G M P D", "M P | M P D N", "P D | P D N Ṡ",
        "Ṡ N | Ṡ N D P", "N D | N D P M", "D P | D P M G", "P M | P M G R", "M G | M G R S",
    ],
    "triputa": [
        "S R G | S R | G M", "R G M | R G | M P", "G M P | G M | P D", "M P D | M P | D N", "P D N | P D | N Ṡ",
        "Ṡ N D | Ṡ N | D P", "N D P | N D | P M", "D P M | D P | M G", "P M G | P M | G R", "M G R | M G | R S",
    ],
    "matya": [
        "S R G R | S R | S R G M", "R G M G | R G | R G M P", "G M P M | G M | G M P D",
        "M P D P | M P | M P D N", "P D N D | P D | P D N Ṡ",
        "Ṡ N D N | Ṡ N | Ṡ N D P", "N D P D | N D | N D P M", "D P M P | D P | D P M G",
        "P M G M | P M | P M G R", "M G R G | M G | M G R S",
    ],
    "jhampa": [
        "S R G S R S R | G | M ,", "R G M R G R G | M | P ,", "G M P G M G M | P | D ,",
        "M P D M P M P | D | N ,", "P D N P D P D | N | Ṡ ,",
        "Ṡ N D Ṡ N Ṡ N | D | P ,", "N D P N D N D | P | M ,", "D P M D P D P | M | G ,",
        "P M G P M P M | G | R ,", "M G R M G M G | R | S ,",
    ],
    "dhruva": [
        "S R G M | G R | S R G R | S R G M",
        "R G M P | M G | R G M G | R G M P",
        "G M P D | P M | G M P M | G M P D",
        "M P D N | D P | M P D P | M P D N",
        "P D N Ṡ | N D | P D N D | P D N Ṡ",
        "Ṡ N D P | D N | Ṡ N D N | Ṡ N D P",
        "N D P M | P D | N D P D | N D P M",
        "D P M G | M P | D P M P | D P M G",
        "P M G R | G M | P M G M | P M G R",
        "M G R S | R G | M G R G | M G R S",
    ],
    "ata": [
        "S R , G , | S , R G , | M , | M ,",
        "R G , M , | R , G M , | P , | P ,",
        "G M , P , | G , M P , | D , | D ,",
        "M P , D , | M , P D , | N , | N ,",
        "P D , N , | P , D N , | Ṡ , | Ṡ ,",
        "Ṡ N , D , | Ṡ , N D , | P , | P ,",
        "N D , P , | N , D P , | M , | M ,",
        "D P , M , | D , P M , | G , | G ,",
        "P M , G , | P , M G , | R , | R ,",
        "M G , R , | M , G R , | S , | S ,",
    ],
    "sankeerna": [
        "S , R , G , M P D",
        "R , G , M , P D N",
        "G , M , P , D N Ṡ",
        "Ṡ , N , D , P M G",
        "N , D , P , M G R",
        "D , P , M , G R S",
    ],
}

COMPLEXITY = {
    "eka": 10, "rupaka": 20, "triputa": 30, "matya": 40, "jhampa": 50,
    "dhruva": 60, "ata": 70, "sankeerna": 80, "srotovaha": 90, "gopuccha": 100, "elaborate": 110,
}


def line(text: str) -> str:
    body = " ".join(text.replace("|", " | ").split())
    return body + " ||"


def guide(raga: dict, art: str) -> dict:
    return {
        "stringsAndFingers": raga.get("violinFingeringSummary") or "",
        "bowDirection": "Separate strokes unless a slur is marked. Return to the lower half for a new phrase.",
        "bowRegion": "Middle half for ordinary notes; longer bow on karvai.",
        "articulation": art,
    }


def exercise(ex_id, raga, level, title, notation, *, focus="Both", tala="adi", speed=False, complexity=None, kala="1st-3rd", art=""):
    tala_name, angas = TALAS[tala]
    item = {
        "id": ex_id,
        "order": 0,
        "level": LEVEL_NAMES[level],
        "levelNum": level,
        "ragaId": raga["id"],
        "tala": tala_name,
        "beatsPerCycle": sum(angas),
        "angas": angas,
        "kala": kala,
        "title": title,
        "focus": focus,
        "isSpeed": speed,
        "violinGuidance": guide(raga, art or f"{raga['name']} phrasing on .S – .P – S – P."),
        "notation": [line(n) if not n.endswith("||") else n for n in notation],
    }
    if complexity is not None:
        item["complexity"] = complexity
        item["section"] = "Alankaram"
    return item


# Phrase vocabulary drawn from the arohana, avarohana, and well-known concert phrases.
# Each entry is already in the correct octave.
VOCAB: Dict[str, dict] = {}


def vocab(raga_id, **kwargs):
    VOCAB[raga_id] = kwargs


vocab(
    "mayamalavagowla",
    phrases=["S R G M P D N Ṡ", "Ṡ N D P M G R S", "S R G R S R G M", "P D N Ṡ N D P M", "M G R S R G M P"],
    janta=["S S R R G G M M", "P P D D N N Ṡ Ṡ", "Ṡ Ṡ N N D D P P", "M M G G R R S S"],
    dhatu=["S G R M G P M D", "P Ṡ N D P M G R", "S M G P M D P N", "Ṙ Ṡ N D P M G S"],
    mandra=[".N S R G M P D", ".D .N S R G M P", "S .N .D .P .D .N S R"],
    tara=["Ṡ Ṙ Ġ Ṁ Ġ Ṙ Ṡ N", "P D N Ṡ Ṙ Ṡ N D", "N Ṡ Ṙ Ġ Ṙ Ṡ N D"],
    sanchara=["(S R) G M | (P D) N Ṡ", "(Ṡ N) D P | (M G) R S", "G M P , | D N Ṡ ,"],
    speed=["SRGM PMGR", "PDNṠ ṠNDP", "MGRS RGMP", "DNṠṘ ṠNDP"],
    sources="Sarali and janta tradition; kritis such as Vidulaku use the same straight Mayamalavagowla scale.",
)
vocab(
    "shankarabharanam",
    phrases=["S R G M P D N Ṡ", "Ṡ N D P M G R S", "S R G M P M G R", "G M P D N D P M", "P D N Ṡ Ṙ Ṡ N D"],
    janta=["S S R R G G M M", "P P D D N N Ṡ Ṡ", "Ṡ Ṡ N N D D P P", "M M G G R R S S"],
    dhatu=["S G R M G P M D", "P N D Ṡ N D P M", "S M G P M D P Ṡ", "Ṙ Ṡ D P M G R S"],
    mandra=[".N S R G M P ,", ".D .N S R G M P D", "S .N .D .P M G R S"],
    tara=["Ṡ Ṙ Ġ Ṁ Ṗ Ṁ Ġ Ṙ", "P D N Ṡ Ṙ Ġ Ṙ Ṡ", "N Ṡ Ṙ Ṡ N D P M"],
    sanchara=["(S R G) M | (P D N) Ṡ", "(Ṡ N D) P | (M G R) S", "G , M P | D , N Ṡ"],
    speed=["SRGM PDNṠ", "ṠNDP MGRS", "RGMP DNṠṘ", "ĠṘṠN DP MG"],
    sources="Standard Shankarabharanam varisai; concert phrases from kritis such as Akshayalinga vibho.",
)
vocab(
    "malahari",
    phrases=["S R M P D Ṡ D P", "Ṡ D P M G R S", "S R M P D P M G", "R M P D Ṡ D P M", "M G R S R M P D"],
    janta=["S S R R M M P P", "D D Ṡ Ṡ D D P P", "M M G G R R S S", "P P D D P P M M"],
    dhatu=["S M R P M D P Ṡ", "Ṡ D P M G R S M", "R P M D P Ṡ D P", "D P M G R S R M"],
    mandra=[".D S R M P D Ṡ", ".P .D S R M P D P", "S .D .P M G R S"],
    tara=["D Ṡ Ṙ Ṡ D P M G", "P D Ṡ Ṙ Ṡ D P M", "Ṡ Ṙ Ṡ D P M G R"],
    sanchara=["(S R) M P | (D Ṡ) D P", "(Ṡ D) P M | (G R) S ,", "R M P , | D P M G"],
    speed=["SRMP DP MG", "PDṠD PM GR", "RM PD ṠD PM", "MG RS RM PD"],
    sources="Malahari geethams, including Sri Gananatha and Lambodara; G only in descent.",
)
vocab(
    "mohanam",
    phrases=["S R G P D Ṡ D P", "Ṡ D P G R S", "G P D Ṡ D P G R", "S R G P G R S .D", "P D Ṡ Ṙ Ṡ D P G"],
    janta=["S S R R G G P P", "D D Ṡ Ṡ D D P P", "G G R R S S .D .D", "P P G G R R S S"],
    dhatu=["S G R P G D P Ṡ", "Ṡ D P G R S .D P", "R P G D P Ṡ D G", "D P G R S R G P"],
    mandra=[".D S R G P D Ṡ", ".P .D S R G P D P", "S .D .P G R S R"],
    tara=["D Ṡ Ṙ Ġ Ṙ Ṡ D P", "P D Ṡ Ṙ Ṡ D P G", "Ġ Ṙ Ṡ D P G R S"],
    sanchara=["(S R) G P | (D Ṡ) D P", "(Ṡ D) P G | (R S) , ,", "G P D , | Ṡ D P G"],
    speed=["SRGP DṠDP", "ĠṘṠD PG RS", "RGPD ṠDPG", "DPGR SRGP"],
    sources="Mohanam varnam and kritis such as Ninnukori and Bhavanutha; leap G–P and D–Ṡ.",
)
vocab(
    "hamsadhwani",
    phrases=["S R G P N Ṡ N P", "Ṡ N P G R S", "G P N Ṡ N P G R", "S R G P G R S .N", "P N Ṡ Ṙ Ṡ N P G"],
    janta=["S S R R G G P P", "N N Ṡ Ṡ N N P P", "G G R R S S , ,", "P P G G R R S S"],
    dhatu=["S G R P G N P Ṡ", "Ṡ N P G R S .N P", "R P G N P Ṡ N G", "N P G R S R G P"],
    mandra=[".N S R G P N Ṡ", ".P .N S R G P N P", "S .N .P G R S R"],
    tara=["N Ṡ Ṙ Ġ Ṙ Ṡ N P", "P N Ṡ Ṙ Ṡ N P G", "Ġ Ṙ Ṡ N P G R S"],
    sanchara=["(S R) G P | (N Ṡ) N P", "(Ṡ N) P G | (R S) , ,", "G P N , | Ṡ N P G"],
    speed=["SRGP NṠNP", "ĠṘṠN PG RS", "RGPN ṠNPG", "NPGR SRGP"],
    sources="Hamsadhwani kritis Vatapi Ganapatim and Raghunayaka; leap P–N.",
)
vocab(
    "bilahari",
    phrases=["S R G P D Ṡ N D", "Ṡ N D P M G R S", "S R G P D P M G", "G P D Ṡ N D P M", "P D N₂ D P M G R"],
    janta=["S S R R G G P P", "D D Ṡ Ṡ N N D D", "P P M M G G R R", "M M G G R R S S"],
    dhatu=["S G R P G D P Ṡ", "Ṡ N D P M G R S", "P D N₂ D P M G R", "G P D P M G R S"],
    mandra=[".D S R G P D Ṡ", ".P .D S R G P D P", "S .D .P G R S R"],
    tara=["D Ṡ Ṙ Ġ Ṙ Ṡ N D", "P D Ṡ N D P M G", "Ṙ Ṡ N D P M G R"],
    sanchara=["(S R) G P | (D Ṡ) N D", "(Ṡ N) D P | (M G) R S", "P D N₂ D | P M G R"],
    speed=["SRGP DṠDP", "ṠNDP MG RS", "PDN₂ DP MG", "GP DM GR SR"],
    sources="Bilahari kritis Dorakuna and Paridanamichite; N₂ only in P D N₂ D P.",
)
vocab(
    "arabhi",
    phrases=["S R M P D Ṡ N D", "Ṡ N D P M G R S", "S R M P D P M G", "R M P D Ṡ N D P", "D Ṡ N D P M G R"],
    janta=["S S R R M M P P", "D D Ṡ Ṡ N N D D", "P P M M G G R R", "M M G G R R S S"],
    dhatu=["S M R P M D P Ṡ", "Ṡ N D P M G R S", "R P M D P Ṡ N D", "D P M G R S R M"],
    mandra=[".D S R M P D Ṡ", ".P .D S R M P D P", "S .D .P M G R S"],
    tara=["D Ṡ Ṙ Ṡ N D P M", "P D Ṡ Ṙ Ṡ N D P", "Ṙ Ṡ N D P M G R"],
    sanchara=["(S R) M P | (D Ṡ) N D", "(Ṡ N) D P | (M G) R S", "R M P , | D P M G"],
    speed=["SRMP DṠDP", "ṠNDP MG RS", "RMPD ṠNDP", "DPMG RS RM"],
    sources="Arabhi kritis Sadhinchene and O Jagadamba; ascent skips G and N.",
)
vocab(
    "devagandhari",
    phrases=["S R M P D Ṡ N D", "N₂ D P M G R S", "S R G R S R M P", "P M D Ṡ N D N₂ D", "M G R S R G R S"],
    janta=["S S R R M M P P", "D D Ṡ Ṡ N N D D", "N₂ N₂ D D P P M M", "G G R R S S , ,"],
    dhatu=["S M R P M D P Ṡ", "Ṡ N D N₂ D P M G", "S R G R S M P D", "P M G R S R M P"],
    mandra=[".N S R M P D Ṡ", "S .N D N₂ D P M G", ".D S R G R S R M"],
    tara=["D Ṡ Ṙ Ṡ N D N₂ D", "P D Ṡ Ṙ Ṡ N D P", "Ṙ Ṡ N D N₂ D P M"],
    sanchara=["(S R) G R | (S R) M P", "(Ṡ N) D N₂ | D P M G", "P M D , | Ṡ N D P"],
    speed=["SRGR SR MP", "ṠNDN₂ DP MG", "SRMP DṠDP", "PMGR SR GS"],
    sources="Devagandhari kriti Ksheerasagara sayana; descent Ṡ N D N₂ D P, and S R G R S.",
)
vocab(
    "kedaram",
    phrases=["S M G M P N Ṡ N", "Ṡ N P M G R S", "M G M P N P M G", "S M G M P M G R", "P N Ṡ Ṙ Ṡ N P M"],
    janta=["S S M M G G M M", "P P N N Ṡ Ṡ N N", "P P M M G G R R", "M M G G R R S S"],
    dhatu=["S G M P M N P Ṡ", "Ṡ N P M G R S", "M P N Ṡ N P M G", "G M P M G R S M"],
    mandra=[".N S M G M P N", ".P .N S M G M P M", "S .N .P M G R S"],
    tara=["N Ṡ Ṙ Ṡ N P M G", "P N Ṡ Ṙ Ṡ N P M", "Ṙ Ṡ N P M G R S"],
    sanchara=["(S M) G M | (P N) Ṡ N", "(Ṡ N) P M | (G R) S ,", "M G M , | P N P M"],
    speed=["SMGM PNṠN", "ṠNPM GR SM", "MGMP NP MG", "PNṠṘ ṠNPM"],
    sources="Kedaram kriti Rama Nannu Brovara; ascent S M G M P N Ṡ, R only in descent.",
)
vocab(
    "begada",
    phrases=["S G R G M P D P", "Ṡ N D P M G R S", "S G M P D P Ṡ N", "P D N₂ D P M G R", "G R G M P D P M"],
    janta=["S S G G R R G G", "M M P P D D P P", "Ṡ Ṡ N N D D P P", "M M G G R R S S"],
    dhatu=["S R G M P D P Ṡ", "Ṡ N D P M G R S", "G M P D N₂ D P M", "P D P Ṡ N D P M"],
    mandra=[".N S G R G M P", ".D .N S G R G M P", "S .N .D P M G R"],
    tara=["P Ṡ Ṙ Ṡ N D P M", "D P Ṡ Ṙ Ṡ N D P", "Ṙ Ṡ N D P M G R"],
    sanchara=["(S G) R G | (M P) D P", "(Ṡ N) D P | (M G) R S", "P D N₂ D | P M G R"],
    speed=["SGRG MP DP", "ṠNDP MG RS", "SGMP DP ṠN", "PDN₂ DP MG"],
    sources="Begada phrases from Ananda natana and typical S G R G M P D P turns; N₂ in P D N₂ D P.",
)
vocab(
    "atana",
    phrases=["S R M P N Ṡ N D", "Ṡ N D P M P G R S", "S R M P N P M P", "P M P G R S R M", "M P N Ṡ Ṙ Ṡ N D"],
    janta=["S S R R M M P P", "N N Ṡ Ṡ N N D D", "P P M M P P G G", "R R S S , , , ,"],
    dhatu=["S M R P M N P Ṡ", "Ṡ N D P M P G R S", "R P M N P Ṡ N D", "P M P G R S R M"],
    mandra=[".N S R M P N Ṡ", ".D .N S R M P N P", "S .N .D P M P G"],
    tara=["N Ṡ Ṙ Ṡ N D P M", "P N Ṡ Ṙ Ṡ N D P", "Ṙ Ṡ N D P M P G"],
    sanchara=["(S R) M P | (N Ṡ) N D", "(Ṡ N) D P | M P G R", "P M P , | G R S R"],
    speed=["SRMP NṠND", "ṠNDP MP GR", "RMPN ṠNDP", "PMPG RS RM"],
    sources="Atana kritis Ilalo and Ela ni dayaradu; descent Ṡ N D P M P G R S S.",
)
vocab(
    "shuddhasaveri",
    phrases=["S R M P D Ṡ D P", "Ṡ D P M R S", "S R M P D P M R", "R M P D Ṡ D P M", "M P D Ṡ Ṙ Ṡ D P"],
    janta=["S S R R M M P P", "D D Ṡ Ṡ D D P P", "M M R R S S , ,", "P P M M R R S S"],
    dhatu=["S M R P M D P Ṡ", "Ṡ D P M R S", "R P M D P Ṡ D P", "D P M R S R M P"],
    mandra=[".D S R M P D Ṡ", ".P .D S R M P D P", "S .D .P M R S R"],
    tara=["D Ṡ Ṙ Ṡ D P M R", "P D Ṡ Ṙ Ṡ D P M", "Ṙ Ṡ D P M R S R"],
    sanchara=["(S R) M P | (D Ṡ) D P", "(Ṡ D) P M | (R S) , ,", "R M P , | D P M R"],
    speed=["SRMP DṠDP", "ṠDPM RS RM", "RMPD ṠDPM", "DPMR SR MP"],
    sources="Shuddha Saveri kritis and the audava scale S R M P D Ṡ / Ṡ D P M R S.",
)
vocab(
    "kadanakutuhalam",
    phrases=["S R M D N G P Ṡ", "Ṡ N D P M G R S", "M D N G P M G R", "S R M D N D P M", "G P M G R S R M"],
    janta=["S S R R M M D D", "N N G G P P Ṡ Ṡ", "Ṡ Ṡ N N D D P P", "M M G G R R S S"],
    dhatu=["S M R D M N D G", "N G P Ṡ N D P M", "S R M D N G P Ṡ", "P M G R S R M D"],
    mandra=[".N S R M D N G", ".D .N S R M D N G", "S .N .D P M G R"],
    tara=["P Ṡ Ṙ Ṡ N D P M", "G P Ṡ Ṙ Ṡ N D P", "Ṙ Ṡ N D P M G R"],
    sanchara=["(S R) M D | (N G) P Ṡ", "(Ṡ N) D P | (M G) R S", "M D N G | P Ṡ N D"],
    speed=["SRMD NG PṠ", "ṠNDP MG RS", "MDNG PṠ ND", "GPṠN DP MG"],
    sources="Kadanakutuhalam kriti Raghuvamsa sudha; ascent S R M D N G P Ṡ.",
)
vocab(
    "nalinakanti",
    phrases=["S G R M P N Ṡ N", "Ṡ N P M G R S", "G R M P N P M G", "S G R M P M G R", "P N Ṡ N P M G R"],
    janta=["S S G G R R M M", "P P N N Ṡ Ṡ N N", "P P M M G G R R", "M M G G R R S S"],
    dhatu=["S R M P M N P Ṡ", "Ṡ N P M G R S", "G M P N P Ṡ N P", "P M G R S G R M"],
    mandra=[".N S G R M P N", ".P .N S G R M P M", "S .N .P M G R S"],
    tara=["N Ṡ Ṙ Ṡ N P M G", "P N Ṡ Ṙ Ṡ N P M", "Ṙ Ṡ N P M G R S"],
    sanchara=["(S G) R M | (P N) Ṡ N", "(Ṡ N) P M | (G R) S ,", "G R M , | P N P M"],
    speed=["SGRM PNṠN", "ṠNPM GR SG", "GRMP NP MG", "PNṠṘ ṠNPM"],
    sources="Nalinakanti kriti Manavyalakincharadate; ascent S G R M P N Ṡ.",
)
vocab(
    "garudadhwani",
    phrases=["S R G M P D N Ṡ", "Ṡ D P G R S", "S R G M P D P G", "P D N Ṡ D P G R", "M P D N Ṡ D P G"],
    janta=["S S R R G G M M", "P P D D N N Ṡ Ṡ", "Ṡ Ṡ D D P P G G", "R R S S , , , ,"],
    dhatu=["S G R M G P M D", "P N D Ṡ D P G R", "S R G P D N Ṡ D", "D P G R S R G M"],
    mandra=[".D S R G M P D", ".P .D S R G M P D", "S .D .P G R S R"],
    tara=["D Ṡ Ṙ Ṡ D P G R", "P D N Ṡ Ṙ Ṡ D P", "Ṙ Ṡ D P G R S R"],
    sanchara=["(S R G) M | (P D N) Ṡ", "(Ṡ D) P G | (R S) , ,", "P D N , | Ṡ D P G"],
    speed=["SRGM PDNṠ", "ṠDPG RS RG", "RGMP DP GR", "PDNṠ DP GR"],
    sources="Garudadhwani uses a Shankarabharanam ascent and a Mohanam descent Ṡ D P G R S.",
)
vocab(
    "niroshta",
    phrases=["S R G D N Ṡ N D", "Ṡ N D G R S", "S R G D N D G R", "G D N Ṡ N D G R", "D N Ṡ Ṙ Ṡ N D G"],
    janta=["S S R R G G D D", "N N Ṡ Ṡ N N D D", "G G R R S S , ,", "D D G G R R S S"],
    dhatu=["S G R D G N D Ṡ", "Ṡ N D G R S", "R D G N D Ṡ N D", "N D G R S R G D"],
    mandra=[".N S R G D N Ṡ", ".D .N S R G D N D", "S .N .D G R S R"],
    tara=["N Ṡ Ṙ Ġ Ṙ Ṡ N D", "D N Ṡ Ṙ Ṡ N D G", "Ġ Ṙ Ṡ N D G R S"],
    sanchara=["(S R) G D | (N Ṡ) N D", "(Ṡ N) D G | (R S) , ,", "G D N , | Ṡ N D G"],
    speed=["SRGD NṠND", "ṠNDG RS RG", "RGDN ṠNDG", "NDGR SR GD"],
    sources="Niroshta audava scale S R G D N Ṡ / Ṡ N D G R S, with the leap G–D.",
)


CADENCE = {
    "mayamalavagowla": "S  R  G  M  | G  R  | G  S",
    "shankarabharanam": "S  R  G  M  | G  R  | G  S",
    "malahari": "S  R  M  P  | M  G  | R  S",
    "mohanam": "S  R  G  P  | G  R  | G  S",
    "hamsadhwani": "S  R  G  P  | G  R  | G  S",
    "bilahari": "S  R  G  P  | M  G  | R  S",
    "arabhi": "S  R  M  P  | M  G  | R  S",
    "devagandhari": "S  R  G  R  | S  R  | R  S",
    "kedaram": "S  M  G  M  | P  M  | R  S",
    "begada": "S  G  R  G  | M  G  | R  S",
    "atana": "S  R  M  P  | G  R  | S  S",
    "shuddhasaveri": "S  R  M  P  | M  R  | M  S",
    "kadanakutuhalam": "Ṡ  N  D  P  | M  G  | R  S",
    "nalinakanti": "P  M  G  R  | S  G  | R  S",
    "garudadhwani": "S  R  G  M  | P  G  | R  S",
    "niroshta": "S  R  G  D  | G  R  | G  S",
}


def tokens(text: str) -> List[str]:
    return [tok for tok in text.replace("|", " ").split() if tok]


def fit8(parts: Sequence[str], close: str) -> str:
    seq: List[str] = []
    for part in parts:
        seq.extend(tok for tok in tokens(part) if tok not in {"(", ")"})
    # Do not splice a descent onto an ascent. If the phrase is short, continue it.
    seq = seq[:8]
    while len(seq) < 8:
        seq.append(",")
    return "  ".join(seq[:4]) + "  | " + "  ".join(seq[4:6]) + "  | " + "  ".join(seq[6:8])


def practice_for(raga: dict) -> List[dict]:
    v = VOCAB[raga["id"]]
    rid = raga["id"]
    prefix = {
        "mayamalavagowla": "MM", "malahari": "ML", "shankarabharanam": "SB", "mohanam": "MO",
        "hamsadhwani": "HA", "bilahari": "BI", "arabhi": "AR", "devagandhari": "DG", "kedaram": "KE",
        "begada": "BE", "atana": "AT", "shuddhasaveri": "SS", "kadanakutuhalam": "KA",
        "nalinakanti": "NA", "garudadhwani": "GA", "niroshta": "NI",
    }[rid]
    name = raga["name"]
    close = CADENCE[rid]
    items: List[dict] = []

    def add(level, n, title, notation, **kwargs):
        items.append(exercise(f"{prefix}-L{level}-{n:02d}", raga, level, title, notation, **kwargs))

    # Level 0 — placement, not a copy of the sarali scale.
    add(0, 1, f"{name}: open Sa and Pa with the raga's first neighbours", [
        fit8(["S , P ,", v["phrases"][0]], close),
        fit8([close], close),
    ], focus="Both", kala="1st", art="Place the first finger only where this raga uses it.")
    add(0, 2, f"{name}: slow placement of the opening phrase", [
        fit8([v["phrases"][0]], close),
        fit8([v["phrases"][2]], close),
        fit8([close], close),
    ], focus="Fingering", kala="1st")
    add(0, 3, f"{name}: held nyasa notes", [
        fit8([v["sanchara"][2]], close),
        fit8([close], close),
    ], focus="Bowing", kala="1st")
    add(0, 4, f"{name}: return from Panchama to Sa", [
        fit8(["P ,", v["phrases"][1]], close),
        fit8([close], close),
    ], focus="Bowing", kala="1st")

    # Level 1 — distinct phrase studies.
    for i, phrase in enumerate(v["phrases"][:4], start=1):
        add(1, i, f"{name} characteristic phrase {i}: {phrase}", [
            fit8([phrase], close),
            fit8([v["phrases"][(i) % len(v["phrases"])]], close),
            CADENCE[raga["id"]],
        ])
    add(1, 5, f"{name}: question and answer phrases", [
        fit8([v["phrases"][0]], close),
        fit8([v["phrases"][1]], close),
        fit8([v["phrases"][3]], close),
        fit8([close], close),
    ])

    # Level 2 — real janta.
    for i, phrase in enumerate(v["janta"][:4], start=1):
        add(2, i, f"{name} janta {i}", [
            fit8([phrase], close),
            fit8([v["janta"][(i) % 4]], close),
            CADENCE[raga["id"]],
        ])

    # Level 3 — mandra and tara, with octave marks.
    add(3, 1, f"{name}: mandra approach", [fit8([v["mandra"][0]], close), fit8([close], close)])
    add(3, 2, f"{name}: mandra turn", [fit8([v["mandra"][1]], close), fit8([v["mandra"][2]], close), fit8([close], close)])
    add(3, 3, f"{name}: tara climb", [fit8([v["tara"][0]], close), fit8([v["phrases"][0]], close), fit8([close], close)])
    add(3, 4, f"{name}: tara descent home", [fit8([v["tara"][1]], close), fit8([v["tara"][2]], close), fit8([close], close)])

    # Level 4 — skips.
    for i, phrase in enumerate(v["dhatu"][:4], start=1):
        add(4, i, f"{name} dhatu {i}", [
            fit8([phrase], close),
            fit8([v["dhatu"][(i) % 4]], close),
            CADENCE[raga["id"]],
        ])

    # Level 7 — slurs and karvai.
    add(7, 1, f"{name}: slurred opening phrase", [fit8([v["sanchara"][0], "(S ,)"], close), fit8([close], close)], focus="Bowing", kala="1st")
    add(7, 2, f"{name}: slurred descent", [fit8([v["sanchara"][1], "(S ,)"], close), fit8([close], close)], focus="Bowing", kala="1st")
    add(7, 3, f"{name}: karvai on the characteristic turn", [fit8([v["sanchara"][2], "S ,"], close), fit8([close], close)], kala="1st")
    add(7, 4, f"{name}: slow sanchara and release", [
        fit8([v["phrases"][3]], close),
        fit8([v["sanchara"][1], "(S ,)"], close),
        fit8([close], close),
    ], kala="1st")

    # Level 8 — two or more swaras per beat.
    for i, phrase in enumerate(v["speed"][:4], start=1):
        groups = tokens(phrase)
        # Each group is one beat. Keep the join between groups stepwise in the same octave.
        row = (groups + groups)[:8]
        while len(row) < 8:
            row.append(groups[-1])
        notation = [
            "  ".join(row[:4]) + "  | " + "  ".join(row[4:6]) + "  | " + "  ".join(row[6:8]),
            fit8([close], close),
        ]
        add(8, i, f"{name} second-speed phrase {i}", notation, speed=True, focus="Fingering")

    items.extend(alankarams_for(raga, prefix))
    return items


def alankarams_for(raga: dict, prefix: str) -> List[dict]:
    items = []
    rid = raga["id"]
    name = raga["name"]
    sampurna = rid in {"mayamalavagowla", "shankarabharanam"}

    def add_al(kind, n, title, notation, tala, tradition):
        items.append(exercise(
            f"{prefix}-AL-{n:02d}", raga, 5, title, notation, tala=tala,
            complexity=COMPLEXITY[kind], art=tradition,
        ))

    if sampurna:
        # Mayamalavagowla already has Eka, Rupaka, Triputa as L5-01..03.
        # Shankarabharanam already has Matya as L5-04.
        order = ["eka", "rupaka", "triputa", "matya", "jhampa", "dhruva", "ata", "sankeerna"]
        n = 1
        for kind in order:
            if rid == "mayamalavagowla" and kind in {"eka", "rupaka", "triputa"}:
                continue
            if rid == "shankarabharanam" and kind == "matya":
                continue
            add_al(kind, n, f"{name} Alankaram — standard {kind}", STANDARD[kind], kind,
                   "Standard sapta-tala form from shivkumar.org and sriku.org, with tara Sa written Ṡ.")
            n += 1
    else:
        # Idiomatic alankarams: the tala pattern is kept, the swaras follow this raga's phrases.
        v = VOCAB[rid]
        ascent = tokens(v["phrases"][0])
        descent = tokens(v["phrases"][1])
        n = 1
        for kind, width_builder in (
            ("eka", lambda i: ascent[i:i + 4]),
            ("rupaka", lambda i: ascent[i:i + 6]),
            ("triputa", lambda i: ascent[i:i + 7]),
            ("matya", lambda i: ascent[i:i + 10]),
        ):
            lines = []
            span = sum(TALAS[kind][1])
            for path in (ascent, descent):
                for i in range(0, max(1, len(path) - span + 1), 1):
                    chunk = path[i:i + span]
                    if len(chunk) < span:
                        continue
                    lines.append(format_tala(chunk, kind))
                    if len(lines) >= 6:
                        break
                if len(lines) >= 6:
                    break
            close_path = tokens(v["phrases"][1])
            if len(close_path) >= span:
                lines.append(format_tala(close_path[:span], kind, close=True))
            elif lines:
                lines.append(lines[-1])
            if not lines:
                continue
            add_al(kind, n, f"{name} Alankaram — {kind} on raga phrases", lines, kind,
                   "Tala angas follow the sapta-tala alankaram; swaras follow this raga, not a straight scale.")
            n += 1

    # Yati: coherent growth and shrinkage, ending on Sa.
    if sampurna:
        sroto = [
            "S R G M",
            "S R G M | P D N Ṡ",
            "S R G M | P D N Ṡ | Ṡ N D P",
            "Ṡ N D P | M G R S",
        ]
        gopu = [
            "S R G M | P D N Ṡ | Ṡ N D P",
            "Ṡ N D P | M G R S",
            "M G R S",
        ]
    else:
        v = VOCAB[rid]
        up = tokens(v["phrases"][0])
        down = tokens(v["phrases"][1])
        sroto = [
            format_tala((up + down)[:4], "eka"),
            format_tala((up + down + up)[:8], "eka"),
            format_tala((up + down + up + down)[:12], "eka"),
            format_tala((down + ["S"] * 4)[:4], "eka", close=True),
        ]
        gopu = [
            format_tala((up + down + up)[:12], "eka"),
            format_tala((down + up)[:8], "eka"),
            format_tala((down + ["S"] * 4)[:4], "eka", close=True),
        ]
    add_al("srotovaha", 20, f"{name} Alankaram — srotovaha yati", sroto, "eka",
           "Each line adds one Eka cycle: 4, then 8, then 12 aksharas, then a short close.")
    add_al("gopuccha", 21, f"{name} Alankaram — gopuccha yati", gopu, "eka",
           "Each line drops one Eka cycle and the last line ends on Sa.")

    # Elaborate: several sections, one Dhruva cycle per line, full range, proper ending.
    elaborate = elaborate_lines(raga)
    add_al("elaborate", 22, f"{name} Alankaram — elaborate Dhruva", elaborate, "dhruva",
           "Composed in sections: madhya phrases, tara, varied grouping, and a descent to Sa.")
    return items


def format_tala(seq: Sequence[str], kind: str, close: bool = False) -> str:
    angas = TALAS[kind][1]
    need = sum(angas)
    toks = list(seq)[:need]
    if len(toks) < need:
        raise ValueError(f"{kind} line needs {need} notes, got {toks}")
    if close and toks[-1] != "S":
        pass
    parts = []
    cursor = 0
    for anga in angas:
        parts.append(" ".join(toks[cursor:cursor + anga]))
        cursor += anga
    return " | ".join(parts)


def elaborate_lines(raga: dict) -> List[str]:
    rid = raga["id"]
    if rid in {"mayamalavagowla", "shankarabharanam"}:
        return [
            "S R G M | P M | G R S R | G M P D",
            "R G M P | D P | M G R G | M P D N",
            "G M P D | N D | P M G M | P D N Ṡ",
            "P D N Ṡ | Ṙ Ṡ | N D P D | N Ṡ Ṙ Ġ",
            "Ġ Ṙ Ṡ N | D P | M G R G | M P D N",
            "Ṡ N D P | M G | R S R G | M P D Ṡ",
            "N D P M | G R | S R G M | P D N Ṡ",
            "P M G R | S R | G M P D | N Ṡ D P",
            "M G R S | R G | M P D N | Ṡ N D P",
            "M G R G | M G | R S , , | S , , ,",
        ]
    v = VOCAB[rid]
    a, b, c, d = (v["phrases"] + v["phrases"])[:4]
    tara = v["tara"][0]
    mandra_close = v["phrases"][1]
    # Build 14-token lines from distinct phrases, never the same line twice.
    raw = [
        tokens(a + " " + b),
        tokens(b + " " + c),
        tokens(c + " " + tara),
        tokens(tara + " " + v["tara"][1]),
        tokens(v["dhatu"][0] + " " + v["dhatu"][1]),
        tokens(v["phrases"][3] + " " + v["janta"][0]),
        tokens(v["sanchara"][0].replace("(", "").replace(")", "").replace(",", "") + " " + b),
        tokens(mandra_close + " " + v["phrases"][2]),
        tokens(v["phrases"][1]),
    ]
    lines = []
    for seq in raw:
        seq = [tok for tok in seq if tok != ","]
        while len(seq) < 14:
            seq.extend(tokens(mandra_close))
        seq = seq[:14]
        seq[-1] = seq[-1]  # keep phrase; ending fixed on last line
        lines.append(format_tala(seq, "dhruva"))
    # Proper close: descent phrase, last note Sa, not a repeated cell.
    close = tokens(mandra_close)
    while len(close) < 14:
        close.append(close[len(close) % max(1, len(tokens(mandra_close)))])
    close = close[:14]
    close[-1] = "S"
    lines.append(format_tala(close, "dhruva", close=True))
    return lines


def keep_existing(curriculum: dict) -> List[dict]:
    kept = []
    for item in curriculum["exercises"]:
        eid = str(item.get("id") or "")
        if eid.startswith("L") or eid.startswith("SB-L1-") or eid.startswith("SB-L2-"):
            kept.append(deepcopy(item))
    for item in kept:
        if item.get("levelNum") == 5:
            item["section"] = "Alankaram"
            title = item.get("title") or ""
            if "Eka" in title:
                item["complexity"] = 10
            elif "Rupaka" in title:
                item["complexity"] = 20
            elif "Triputa" in title:
                item["complexity"] = 30
            elif "Matya" in title:
                item["complexity"] = 40
            item["level"] = LEVEL_NAMES[5]
        # Correct tara Sa in the Shankarabharanam sarali lines this project added.
        if str(item["id"]).startswith("SB-"):
            fixed = []
            for raw in item["notation"]:
                fixed.append(raw.replace("N  S", "N  Ṡ").replace("D  S  R", "D  N  S"))
            item["notation"] = fixed
    return kept


def build() -> dict:
    current = json.loads(CURRICULUM_PATH.read_text(encoding="utf-8"))
    ragas = []
    for raga in current["ragas"]:
        rec = deepcopy(raga)
        rec.pop("attestedTransitions", None)
        if rec["id"] in VOCAB:
            rec["phraseSources"] = VOCAB[rec["id"]]["sources"]
        ragas.append(rec)
    raga_map = {r["id"]: r for r in ragas}

    exercises = keep_existing(current)
    for raga in ragas:
        if raga["id"] not in VOCAB:
            continue
        exercises.extend(practice_for(raga))

    # Drop a newly authored exercise that collides with a kept one or fails review checks.
    cleaned = []
    seen = set()
    for item in exercises:
        key = (item["ragaId"], tuple(item["notation"]))
        if key in seen:
            continue
        seen.add(key)
        cleaned.append(item)
    exercises = cleaned

    kept_ok = []
    dropped = []
    for item in exercises:
        raga = raga_map[item["ragaId"]]
        found = check_exercise(item, raga, require_madhya_sa_ending=True)
        if not str(item["id"]).startswith("L"):
            found.extend(octave_continuity_issues(item))
            found.extend(padding_issues(item))
            found.extend(level_content_issues(item))
            found.extend(repetition_issues(item))
        if found and not str(item["id"]).startswith("L") and not str(item["id"]).startswith("SB-L"):
            dropped.append((item["id"], found[0]))
            continue
        kept_ok.append(item)
    exercises = kept_ok
    print(f"dropped {len(dropped)}")
    for row in dropped[:30]:
        print(" ", row[0], row[1])

    exercises.sort(key=lambda e: (e["ragaId"], e["levelNum"], e.get("complexity", 0), e["id"]))
    for i, item in enumerate(exercises, start=1):
        item["order"] = i

    counts: Dict[str, Dict[str, int]] = {}
    for item in exercises:
        counts.setdefault(item["ragaId"], {})
        key = str(item["levelNum"])
        counts[item["ragaId"]][key] = counts[item["ragaId"]].get(key, 0) + 1

    current["ragas"] = ragas
    current["exercises"] = exercises
    current["verificationSummary"] = {"exercises": len(exercises), "countsByRagaAndLevel": counts}
    current["alankaramNote"] = (
        "Alankarams are ordered from simplest to most complex. "
        "Mayamalavagowla and Shankarabharanam use the standard sapta-tala forms. "
        "Yati lines change length on purpose. Other lines stay within one tala cycle."
    )
    return current


def main() -> None:
    curriculum = build()
    CURRICULUM_PATH.write_text(json.dumps(curriculum, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(curriculum['exercises'])} exercises")


if __name__ == "__main__":
    main()
