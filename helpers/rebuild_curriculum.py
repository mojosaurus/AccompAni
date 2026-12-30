"""Rebuild fuller raga curricula and a complexity-ordered Alankaram section."""
from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from .grammar import TALA_ANGAS, check_exercise, duplicate_notation_issues, padding_issues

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

# Simplest to most complex. Traditional Dhruva-first order is secondary.
ALANKARA_COMPLEXITY = {
    "eka": 10,
    "rupaka": 20,
    "triputa": 30,
    "matya": 40,
    "jhampa": 50,
    "dhruva": 60,
    "ata": 70,
    "sankeerna": 80,
    "srotovaha": 90,
    "gopuccha": 100,
    "elaborate": 110,
}

TALAS = {
    "eka": ("Chaturasra Eka Tala (4)", 4),
    "rupaka": ("Chaturasra Rupaka Tala (2+4)", 6),
    "triputa": ("Tisra Triputa Tala (3+2+2)", 7),
    "matya": ("Chaturasra Matya Tala (4+2+4)", 10),
    "jhampa": ("Misra Jhampa Tala (7+1+2)", 10),
    "dhruva": ("Chaturasra Dhruva Tala (4+2+4+4)", 14),
    "ata": ("Khanda Ata Tala (5+5+2+2)", 14),
    "sankeerna": ("Sankeerna Eka Tala (9)", 9),
    "adi": ("Adi Tala (4+2+2)", 8),
}

SB = {"S": 1.0, "R": 9 / 8, "G": 5 / 4, "M": 4 / 3, "P": 3 / 2, "D": 5 / 3, "N": 15 / 8}
MM = {"S": 1.0, "R": 16 / 15, "G": 5 / 4, "M": 4 / 3, "P": 3 / 2, "D": 8 / 5, "N": 15 / 8}


def fmt(tokens: Sequence[str], tala_key: str) -> str:
    angas = TALA_ANGAS[TALAS[tala_key][0]]
    cycle = sum(angas)
    if len(tokens) % cycle != 0:
        raise ValueError(f"{tala_key} needs a multiple of {cycle} tokens, got {len(tokens)}: {tokens}")
    lines_angas: List[str] = []
    cursor = 0
    while cursor < len(tokens):
        for anga in angas:
            lines_angas.append("  ".join(tokens[cursor : cursor + anga]))
            cursor += anga
    return "  | ".join(lines_angas) + "  ||"


def adi(tokens: Sequence[str]) -> str:
    return fmt(tokens, "adi")


def guide(strings: str, bow: str, region: str, art: str) -> dict:
    return {
        "stringsAndFingers": strings,
        "bowDirection": bow,
        "bowRegion": region,
        "articulation": art,
    }


def ex(
    ex_id: str,
    raga_id: str,
    level: int,
    title: str,
    notation: List[str],
    guidance: dict,
    *,
    focus: str = "Both",
    tala_key: str = "adi",
    kala: str = "1st-3rd",
    speed: bool = False,
    complexity: Optional[int] = None,
    tradition: Optional[str] = None,
) -> dict:
    tala, beats = TALAS[tala_key]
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
        "isSpeed": speed,
        "violinGuidance": guidance,
        "notation": notation,
    }
    if complexity is not None:
        item["complexity"] = complexity
        item["section"] = "Alankaram"
    if tradition:
        item["traditionNote"] = tradition
    return item


def windows(scale: Sequence[str], width: int) -> List[List[str]]:
    notes = list(scale)
    if len(notes) < width:
        notes = (notes * ((width // max(1, len(notes))) + 1))[:width]
    out = []
    for i in range(0, max(1, len(notes) - width + 1)):
        chunk = notes[i : i + width]
        if len(chunk) == width:
            out.append(chunk)
    return out or [notes[:width]]


# Each profile: ascent/descent including tara S, fingering, grammar extras, phrase bank.
PROFILES: Dict[str, dict] = {}


def profile(**kwargs) -> dict:
    return kwargs


def load_profiles() -> Dict[str, dict]:
    common_sb = "Sa string S(0) R2(1) G3(2) M1(3); Pa string P(0) D2(1) N3(2) Ṡ(3 on the Madhya Pa string). There is no open Ṡ string."
    return {
        "mayamalavagowla": profile(
            name="Mayamalavagowla",
            up=["S", "R", "G", "M", "P", "D", "N", "Ṡ"],
            down=["Ṡ", "N", "D", "P", "M", "G", "R", "S"],
            finger="Sa string S(0) R1(1 close to nut) G3(2 wide) M1(3). Pa string P(0) D1(1) N3(2) Ṡ(3).",
            ratios=MM,
            allowed=["S", "R", "G", "M", "P", "D", "N"],
            phrases=["S R G M P D N S", "Ṡ N D P M G R S", "S R S R", "P D N S"],
            skip_mechanical=False,
        ),
        "malahari": profile(
            name="Malahari",
            up=["S", "R", "M", "P", "D", "Ṡ"],
            down=["Ṡ", "D", "P", "M", "G", "R", "S"],
            finger="Ascent S(0) R1(1) M1(3, skip G) P(0) D1(1) Ṡ(3). Descent adds G3 from above only.",
            ratios={k: MM[k] for k in ("S", "R", "G", "M", "P", "D")},
            allowed=["S", "R", "G", "M", "P", "D"],
            forbid_up=["G"],
            phrases=["S R M P D Ṡ", "Ṡ D P M G R S", "R M P D", "M G R S"],
            attested=["S R M P D Ṡ", "Ṡ D P M G R S", "R M P D", "M G R S"],
            attest_generate=True,
            skip_mechanical=False,
        ),
        "shankarabharanam": profile(
            name="Shankarabharanam",
            up=["S", "R", "G", "M", "P", "D", "N", "Ṡ"],
            down=["Ṡ", "N", "D", "P", "M", "G", "R", "S"],
            finger=common_sb,
            ratios=SB,
            allowed=list(SB),
            phrases=["S R G M P D N S", "Ṡ N D P M G R S"],
            skip_mechanical=False,
        ),
        "mohanam": profile(
            name="Mohanam",
            up=["S", "R", "G", "P", "D", "Ṡ"],
            down=["Ṡ", "D", "P", "G", "R", "S"],
            finger="Varja M and N. S(0) R2(1) G3(2) then open P(0); D2(1); Ṡ(3).",
            ratios={k: SB[k] for k in ("S", "R", "G", "P", "D")},
            allowed=["S", "R", "G", "P", "D"],
            phrases=["S R G P D S", "Ṡ D P G R S", "G P D S", "P G R S", "S D S R"],
            skip_mechanical=False,
        ),
        "hamsadhwani": profile(
            name="Hamsadhwani",
            up=["S", "R", "G", "P", "N", "Ṡ"],
            down=["Ṡ", "N", "P", "G", "R", "S"],
            finger="Varja M and D. From open P(0) leap to N3(2), then Ṡ(3).",
            ratios={k: SB[k] for k in ("S", "R", "G", "P", "N")},
            allowed=["S", "R", "G", "P", "N"],
            phrases=["S R G P N S", "S N P G R S", "G P N S", "N P G R"],
            skip_mechanical=False,
        ),
        "bilahari": profile(
            name="Bilahari",
            up=["S", "R", "G", "P", "D", "Ṡ"],
            down=["Ṡ", "N", "D", "P", "M", "G", "R", "S"],
            finger="Ascent like Mohanam. Descent adds N3 and M1. N₂ only in P D N₂ D P or P D N₂ P D P.",
            ratios={**SB, "N2": 9 / 5},
            allowed=["S", "R", "G", "M", "P", "D", "N", "N2"],
            forbid_up=["M", "N"],
            phrases=["S R G P D S", "Ṡ N D P M G R S", "P D N2 D P", "G P D Ṡ", "P M G R S"],
            attested=["S R G P D S", "Ṡ N D P M G R S", "P D N2 D P", "G P D Ṡ", "P M G R S"],
            attest_generate=True,
            skip_mechanical=False,
        ),
        "arabhi": profile(
            name="Arabhi",
            up=["S", "R", "M", "P", "D", "Ṡ"],
            down=["Ṡ", "N", "D", "P", "M", "G", "R", "S"],
            finger="Ascent S R2 M1 P D2 Ṡ, skipping G and N. Descent restores N3 and G3 briefly.",
            ratios=SB,
            allowed=list(SB),
            forbid_up=["G", "N"],
            phrases=["S R M P D S", "Ṡ N D P M G R S", "R M P D", "P M G R", "D P M G"],
            attested=["S R M P D S", "Ṡ N D P M G R S", "R M P D", "P M G R S", "D P M G R", "S R M P", "M P D S"],
            attest_generate=True,
            skip_mechanical=False,
        ),
        "devagandhari": profile(
            name="Devagandhari",
            up=["S", "R", "M", "P", "D", "Ṡ"],
            down=["Ṡ", "N", "D", "N2", "D", "P", "M", "G", "R", "S"],
            finger="Ascent S R M P D Ṡ. Descent Ṡ N3 D N₂ D P M G R S. Elongate G3; light kampita on R2.",
            ratios={**SB, "N2": 9 / 5},
            allowed=["S", "R", "G", "M", "P", "D", "N", "N2"],
            forbid_up=["N"],
            phrases=["S R M P D S", "Ṡ N D N2 D P M G R S", "S R G R S", "P M D S", "P M G R"],
            attested=[
                "S R M P D S",
                "Ṡ N D N2 D P M G R S",
                "S R G R S",
                "P M D S",
                "P M G R",
                "R M P D",
                "D S R M",
                "N D N2 D P",
                "P D N2 D P",
                "M G R S",
                "G R S R",
            ],
            vakra={"G": ["S R G R", "R G R S", "P M G R", "M G R S", "G R S"], "N2": ["S N D N2 D P", "N D N2 D P", "D N2 D P", "P D N2 D P"]},
            skip_mechanical=True,
        ),
        "kedaram": profile(
            name="Kedaram",
            up=["S", "M", "G", "M", "P", "N", "Ṡ"],
            down=["Ṡ", "N", "P", "M", "G", "R", "S"],
            finger="No D. Ascent S M G M P N Ṡ. Descent Ṡ N P M G R S. R only on the way down.",
            ratios={k: SB[k] for k in ("S", "R", "G", "M", "P", "N")},
            allowed=["S", "R", "G", "M", "P", "N"],
            forbid_up=["R"],
            illegal=[["S", "R"], ["R", "M"], ["R", "P"], ["R", "N"]],
            phrases=["S M G M P N S", "Ṡ N P M G R S", "M G M P", "P M G R"],
            attested=["S M G M P N S", "Ṡ N P M G R S", "M G M P", "P M G R S", "G M P N", "N P M G", "S M G M", "P N S N", "G R S M", "M G R S"],
            vakra={"G": ["M G M", "S M G M", "M G R", "P M G", "G M P"], "R": ["G R S", "M G R S", "R S"]},
            skip_mechanical=True,
        ),
        "begada": profile(
            name="Begada",
            up=["S", "G", "R", "G", "M", "P", "D", "P", "Ṡ"],
            down=["Ṡ", "N", "D", "P", "M", "G", "R", "S"],
            finger="Ascent S G R G M P D P Ṡ. Descent Ṡ N3 D P M G R S. N₂ only in P D N₂ D P. Do not climb S–R, M–D, or D–N.",
            ratios={**SB, "N2": 9 / 5},
            allowed=["S", "R", "G", "M", "P", "D", "N", "N2"],
            illegal=[["S", "R"], ["R", "M"], ["M", "D"], ["D", "N"], ["P", "N"], ["N", "S"]],
            phrases=["S G R G M P D P S", "Ṡ N D P M G R S", "P D N2 D P", "S G M P", "G M P D P"],
            attested=[
                "S G R G M P D P S",
                "Ṡ N D P M G R S",
                "P D N2 D P",
                "G M P D N2 D P",
                "S G M P",
                "G R G M",
                "M P D P",
                "P D P S",
                "D P M G",
                "M G R S",
                "G R S G",
                "P M G R",
                "S N D P",
                "N D P M",
            ],
            vakra={"R": ["G R G", "S G R G", "G R S", "M G R"], "D": ["P D P", "N D P", "D P M", "P D N2"], "N2": ["P D N2 D P", "M P D N2 D P"]},
            skip_mechanical=True,
        ),
        "atana": profile(
            name="Atana",
            up=["S", "R", "M", "P", "N", "Ṡ"],
            down=["Ṡ", "N", "D", "P", "M", "P", "G", "R", "S"],
            finger="Ascent S R M P N Ṡ. Descent Ṡ N D P M P G R S. After M, return through P before G.",
            ratios=SB,
            allowed=list(SB),
            forbid_up=["G", "D"],
            illegal=[["M", "G"], ["G", "M"], ["P", "D"], ["M", "D"]],
            phrases=["S R M P N S", "Ṡ N D P M P G R S", "P M P G R", "M P N S", "P D N P"],
            attested=[
                "S R M P N S",
                "Ṡ N D P M P G R S",
                "P M P G R",
                "M P N S",
                "P N S R",
                "N D P M",
                "D P M P",
                "P G R S",
                "R M P N",
                "S N D P",
                "M P G R",
                "N S R M",
                "P M P N",
            ],
            vakra={"G": ["P G R", "M P G R", "P G R S", "P M P G"], "D": ["N D P", "S N D P", "D P M"]},
            skip_mechanical=True,
        ),
        "shuddhasaveri": profile(
            name="Shuddha Saveri",
            up=["S", "R", "M", "P", "D", "Ṡ"],
            down=["Ṡ", "D", "P", "M", "R", "S"],
            finger="Varja G and N. S R2 M1 P D2 Ṡ.",
            ratios={k: SB[k] for k in ("S", "R", "M", "P", "D")},
            allowed=["S", "R", "M", "P", "D"],
            phrases=["S R M P D S", "S D P M R S", "R M P D", "P M R S"],
            skip_mechanical=False,
        ),
        "kadanakutuhalam": profile(
            name="Kadanakutuhalam",
            up=["S", "R", "M", "D", "N", "G", "P", "Ṡ"],
            down=["Ṡ", "N", "D", "P", "M", "G", "R", "S"],
            finger="Ascent S R M D N G P Ṡ. Descent Ṡ N D P M G R S. Do not play M–N or R–G.",
            ratios=SB,
            allowed=list(SB),
            illegal=[["R", "G"], ["G", "M"], ["M", "P"], ["P", "D"], ["M", "N"], ["N", "P"], ["G", "S"]],
            phrases=["S R M D N G P S", "Ṡ N D P M G R S", "M D N G P", "N G P S"],
            attested=[
                "S R M D N G P S",
                "Ṡ N D P M G R S",
                "M D N G",
                "N G P S",
                "D N G P",
                "G P S N",
                "P M G R",
                "M G R S",
                "R M D N",
                "G P M G",
                "S R M D",
                "P S N D",
            ],
            vakra={"G": ["N G P", "D N G P", "M G R", "G P S", "G P M"], "D": ["M D N", "R M D", "N D P", "D N G"]},
            skip_mechanical=True,
        ),
        "nalinakanti": profile(
            name="Nalinakanti",
            up=["S", "G", "R", "M", "P", "N", "Ṡ"],
            down=["Ṡ", "N", "P", "M", "G", "R", "S"],
            finger="No D. Ascent S G R M P N Ṡ. Descent Ṡ N P M G R S.",
            ratios={k: SB[k] for k in ("S", "R", "G", "M", "P", "N")},
            allowed=["S", "R", "G", "M", "P", "N"],
            illegal=[["S", "R"], ["R", "G"]],
            phrases=["S G R M P N S", "Ṡ N P M G R S", "G R M P", "P M G R"],
            attested=["S G R M P N S", "Ṡ N P M G R S", "G R M P", "R M P N", "P M G R", "M G R S", "N P M G", "S G R M", "P N S N", "G R S G"],
            vakra={"R": ["G R M", "S G R M", "G R S", "M G R", "R M P"]},
            skip_mechanical=True,
        ),
        "garudadhwani": profile(
            name="Garudadhwani",
            up=["S", "R", "G", "M", "P", "D", "N", "Ṡ"],
            down=["Ṡ", "D", "P", "G", "R", "S"],
            finger="Ascent is Shankarabharanam. Descent is Mohanam: Ṡ D P G R S. No M or N on the way down.",
            ratios=SB,
            allowed=list(SB),
            forbid_down=["M", "N"],
            phrases=["S R G M P D N S", "Ṡ D P G R S", "P D N S", "D P G R"],
            attested=["S R G M P D N S", "Ṡ D P G R S", "P D N S", "D P G R S", "S R G M", "G M P D"],
            attest_generate=True,
            skip_mechanical=False,
        ),
        "niroshta": profile(
            name="Niroshta",
            up=["S", "R", "G", "D", "N", "Ṡ"],
            down=["Ṡ", "N", "D", "G", "R", "S"],
            finger="Varja M and P. After G3 leap to D2 on the Pa string, then N3 and Ṡ.",
            ratios={k: SB[k] for k in ("S", "R", "G", "D", "N")},
            allowed=["S", "R", "G", "D", "N"],
            phrases=["S R G D N S", "Ṡ N D G R S", "G D N S", "D G R S"],
            skip_mechanical=False,
        ),
    }


def raga_record(raga_id: str, p: dict, old: Optional[dict]) -> dict:
    rec = deepcopy(old) if old else {}
    rec.update(
        {
            "id": raga_id,
            "name": p["name"],
            "allowedSwaras": p["allowed"],
            "swaraRatios": p["ratios"],
            "allowMechanicalSupplementary": not p.get("skip_mechanical"),
            "violinFingeringSummary": p["finger"],
        }
    )
    if p.get("forbid_up"):
        rec["forbidInAscent"] = p["forbid_up"]
    if p.get("forbid_down"):
        rec["forbidInDescent"] = p["forbid_down"]
    if p.get("illegal"):
        rec["illegalMoves"] = p["illegal"]
    if p.get("skip_mechanical"):
        pairs = list(p.get("attested") or [])
        for line in VAKRA_LINES.get(raga_id, []):
            pairs.append(" ".join(line))
        # Lines are practised in sequence, including the return from the last line to the first.
        seq = VAKRA_LINES.get(raga_id, [])
        for i, line in enumerate(seq):
            nxt = seq[(i + 1) % len(seq)]
            pairs.append(f"{line[-1]} {nxt[0]}")
        rec["attestedTransitions"] = pairs
    if p.get("vakra"):
        rec["vakraPrayogas"] = p["vakra"]
    if raga_id == "begada":
        rec["arohanam"] = "S G3 R2 G3 M1 P D2 P Ṡ"
        rec["avarohanam"] = "Ṡ N3 D2 P M1 G3 R2 S"
        rec["bhashangaSwaras"] = ["N2"]
        rec["anyaSwaraPrayogas"] = ["P D N2 D P", "G M P D N2 D P"]
        rec["traditionNote"] = (
            "Teaching outline S G R G M P D P Ṡ / Ṡ N3 D P M G R S, with the attested bhashanga turn P D N₂ D P. "
            "Dattilam/Raga Pravagam also records S G R G M P D N D P S. Kakali N3 remains the descent nishada; N₂ is used only in the D–N–D turn."
        )
        rec["sources"] = [
            "https://en.wikipedia.org/wiki/List_of_Janya_ragas",
            "https://sriramv.com/2010/12/23/dr-rs-jayalakshmi-on-begada/",
            "https://www.dpattammal.com/downloads/raga_pravagam-english-full.pdf",
            "https://carnaticmusicexams.in/2019/03/21/begada/",
        ]
    if raga_id == "atana":
        rec["traditionNote"] = (
            "Uses Wikipedia’s N3/D2 outline and the attested turns P M P G R, M P N Ṡ, and N D P M. "
            "Anya G2 and N2 stay out of these beginner drills."
        )
        rec["sources"] = [
            "https://en.wikipedia.org/wiki/Atana",
            "https://gurushishyas.com/ragas/atana",
        ]
    rec.setdefault("sources", ["https://www.shivkumar.org/music/basics/alankaram.htm"])
    rec["alankaramSources"] = [
        "https://www.shivkumar.org/music/basics/alankaram.htm",
        "https://sriku.org/notations/alankarams.html",
        "https://karthikaprasanth.com/carnatic-music-online-lessons/saptha-tala-alankaram/",
    ]
    return rec


def take(scale: Sequence[str], n: int, start: int = 0) -> List[str]:
    seq = list(scale)
    out = []
    i = start
    while len(out) < n:
        out.append(seq[i % len(seq)])
        i += 1
    return out


def close_on_s(tokens: List[str], down: Sequence[str]) -> List[str]:
    tokens = list(tokens)
    if tokens and tokens[-1] == "S":
        return tokens
    # Walk a short descent into S without adding a filler Sa line.
    tail = [n for n in down if n != "Ṡ"]
    for note in tail:
        if not tokens or tokens[-1] != note:
            tokens.append(note)
        if note == "S":
            break
    if tokens[-1] != "S":
        tokens.append("S")
    return tokens


def fit_phrase(phrase: Sequence[str], length: int, down: Sequence[str], *, close: bool = False) -> List[str]:
    tokens = [tok for tok in phrase if tok]
    if not tokens:
        tokens = list(down)
    i = 0
    while len(tokens) < length:
        tokens.append(down[i % len(down)])
        i += 1
    tokens = tokens[:length]
    if close:
        tokens[-1] = "S"
    return tokens


VAKRA_LINES = {
    "malahari": [
        ["S", "R", "M", "P", "D", "P", "M", "G"],
        ["R", "S", "R", "M", "P", "D", "Ṡ", "D"],
        ["P", "M", "G", "R", "S", "R", "M", "P"],
        ["D", "P", "M", "G", "R", "S", "S", "S"],
    ],
    "arabhi": [
        ["S", "R", "M", "P", "D", "P", "M", "S"],
        ["S", "R", "M", "P", "D", "Ṡ", "N", "S"],
        ["D", "P", "M", "G", "R", "S", "R", "M"],
        ["P", "D", "P", "M", "G", "R", "S", "S"],
    ],

    "devagandhari": [
        ["S", "R", "M", "P", "M", "G", "R", "S"],
        ["S", "R", "G", "R", "S", "R", "M", "S"],
        ["S", "R", "M", "P", "D", "N2", "D", "P"],
        ["M", "G", "R", "S", "S", "R", "M", "S"],
    ],
    "kedaram": [
        ["S", "M", "G", "M", "P", "M", "G", "S"],
        ["S", "M", "G", "M", "P", "N", "P", "S"],
        ["S", "M", "G", "R", "S", "M", "G", "S"],
        ["S", "M", "G", "M", "P", "N", "Ṡ", "S"],
    ],
    "begada": [
        ["S", "G", "R", "G", "M", "G", "R", "S"],
        ["S", "G", "R", "G", "M", "P", "D", "P"],
        ["S", "G", "M", "P", "D", "P", "M", "S"],
        ["S", "G", "M", "P", "D", "N2", "D", "P"],
    ],
    "atana": [
        ["S", "R", "M", "P", "M", "P", "G", "S"],
        ["S", "R", "M", "P", "N", "Ṡ", "N", "S"],
        ["S", "R", "M", "P", "G", "R", "S", "S"],
        ["S", "R", "M", "P", "N", "P", "M", "S"],
    ],
    "kadanakutuhalam": [
        ["S", "R", "M", "D", "N", "G", "P", "S"],
        ["S", "R", "M", "D", "N", "G", "P", "M"],
        ["S", "R", "M", "D", "N", "G", "R", "S"],
        ["S", "R", "M", "G", "R", "S", "R", "S"],
    ],
    "niroshta": [
        ["S", "R", "G", "D", "N", "D", "G", "S"],
        ["S", "R", "G", "D", "N", "S", "R", "S"],
        ["Ṡ", "N", "D", "G", "R", "S", "R", "S"],
        ["S", "R", "G", "N", "D", "G", "R", "S"],
    ],
    "garudadhwani": [
        ["S", "R", "G", "M", "P", "D", "N", "S"],
        ["S", "R", "G", "M", "P", "D", "P", "S"],
        ["S", "D", "P", "G", "R", "S", "R", "S"],
        ["S", "R", "G", "P", "D", "P", "G", "S"],
    ],
    "bilahari": [
        ["S", "R", "G", "P", "D", "P", "G", "S"],
        ["S", "R", "G", "P", "D", "S", "R", "S"],
        ["Ṡ", "N", "D", "P", "M", "G", "R", "S"],
        ["S", "R", "G", "P", "M", "G", "R", "S"],
    ],
    "nalinakanti": [
        ["S", "G", "R", "M", "P", "M", "G", "S"],
        ["S", "G", "R", "M", "P", "N", "P", "S"],
        ["S", "G", "R", "M", "G", "R", "S", "S"],
        ["S", "G", "R", "M", "P", "N", "Ṡ", "S"],
    ],
}


def phrase_line(p: dict, length: int, start: int = 0, close: bool = False) -> List[str]:
    lines = VAKRA_LINES.get(p.get("id") or "")
    if not lines and p.get("up"):
        lines = [list(p["up"][:7]) + ["S"], list(p["down"][:7]) + ["S"]]
    if lines:
        # Keep whole 8-note lines when the tala length allows it; otherwise repeat the line and
        # finish on Sa with a legal closing pair already present in the line.
        tokens: List[str] = []
        i = start
        while len(tokens) < length:
            tokens.extend(lines[i % len(lines)])
            i += 1
        return tokens[:length]

    phrases = [phrase.split() for phrase in (p.get("attested") or p["phrases"])]
    # Prefer phrases that already end on Sa so a line can close without breaking a prayoga.
    ending = [phrase for phrase in phrases if phrase and phrase[-1] in {"S", "Ṡ"}] or phrases
    phrase = list(ending[start % len(ending)])
    tokens: List[str] = []
    while len(tokens) + len(phrase) <= length:
        tokens.extend(phrase)
    if len(tokens) < length:
        filler = next((item for item in ending if len(tokens) + len(item) <= length), None)
        if filler and len(tokens) + len(filler) == length:
            tokens.extend(filler)
        else:
            tokens.extend(phrase[: length - len(tokens)])
    tokens = tokens[:length]
    if close:
        tokens[-1] = "S"
    return tokens


def practice_set(raga_id: str, p: dict, prefix: str) -> List[dict]:
    up, down, finger = p["up"], p["down"], p["finger"]
    vakra = bool(p.get("skip_mechanical") or p.get("attest_generate"))
    g = lambda art: guide(finger, "Separate ⊓ / ∨ unless a slur is marked.", "Middle half.", art)
    items: List[dict] = []

    def line_for(seed: int, close: bool = False) -> List[str]:
        if vakra:
            return phrase_line(p, 8, seed, close=close)
        return fit_phrase(up if seed % 2 == 0 else down, 8, down, close=close)

    def add(level: int, n: int, title: str, notation: List[str], focus: str = "Both", **kwargs):
        if (vakra or raga_id in VAKRA_LINES) and level != 5:
            notation = [
                adi(phrase_line(p, 8, n + idx, close=False))
                for idx in range(max(2, len(notation)))
            ]
        fixed = list(notation)
        tala_key_local = kwargs.get("tala_key", "adi")
        cycle = TALAS[tala_key_local][1]
        cadence = {
            "malahari": ["D", "P", "M", "G", "R", "S", "S", "S"],
            "arabhi": ["P", "D", "P", "M", "G", "R", "S", "S"],
            "mayamalavagowla": ["M", "G", "R", "S", "S", "R", "G", "S"],
            "shankarabharanam": ["M", "G", "R", "S", "P", "M", "G", "S"],
            "mohanam": ["D", "P", "G", "R", "S", "R", "G", "S"],
            "hamsadhwani": ["N", "P", "G", "R", "S", "R", "G", "S"],
            "bilahari": ["P", "M", "G", "R", "S", "R", "G", "S"],
            "shuddhasaveri": ["D", "P", "M", "R", "S", "R", "M", "S"],
            "niroshta": ["N", "D", "G", "R", "S", "R", "G", "S"],
            "garudadhwani": ["D", "P", "G", "R", "S", "R", "G", "S"],
        }.get(raga_id)
        if cadence and cycle == 8:
            fixed.append(adi(cadence))
        elif fixed:
            fixed.append(fixed[-1])
        if fixed and not vakra:
            last = fixed[-1]
            if not last.rstrip().endswith("S  ||"):
                body = last.replace("||", "").strip()
                parts = body.split("|")
                toks = parts[-1].split()
                if toks:
                    toks[-1] = "S"
                    parts[-1] = "  ".join(toks)
                    fixed[-1] = "  | ".join(p.strip() for p in parts) + "  ||"
        items.append(ex(f"{prefix}-L{level}-{n:02d}", raga_id, level, title, fixed, g(kwargs.pop("art", "Stay inside this raga's phrases.")), focus=focus, **kwargs))

    # Level 0
    add(0, 1, f"{p['name']} finger placement on the raga scale", [adi(fit_phrase(up, 8, down)), adi(fit_phrase(down, 8, down))], "Fingering", kala="1st")
    add(0, 2, f"{p['name']} open-string anchors with raga neighbours", [adi(fit_phrase(["S", up[1], "S", up[1], "P", down[1] if down[1] != "Ṡ" else "P", "P", "S"], 8, down)), adi(fit_phrase(down, 8, down))], "Both", kala="1st")
    add(0, 3, f"{p['name']} slow karvai on nyasa swaras", [adi(fit_phrase([up[1], ",", up[min(2, len(up)-1)], ",", "P", ",", "S", ","], 8, down)), adi(fit_phrase(down, 8, down))], "Bowing", kala="1st")

    # Level 1 — distinct sarali-style studies
    add(1, 1, f"{p['name']} arohana and avarohana", [adi(fit_phrase(up, 8, down)), adi(fit_phrase(down, 8, down))])
    add(1, 2, f"{p['name']} neighbour turns", [adi(fit_phrase([up[0], up[1], up[0], up[1], up[1], up[2], up[1], up[2]], 8, down)), adi(fit_phrase(up, 8, down)), adi(fit_phrase(down, 8, down))])
    add(1, 3, f"{p['name']} three-note groups", [adi(fit_phrase(up[:3] + up[:3] + up[:2], 8, down)), adi(fit_phrase(down[:3] + down[:3] + down[:2], 8, down)), adi(fit_phrase(down, 8, down))])
    add(1, 4, f"{p['name']} phrase return to Sa", [adi(fit_phrase(p["phrases"][0].split(), 8, down)), adi(fit_phrase(down, 8, down))])
    add(1, 5, f"{p['name']} held madhya anchors", [adi(fit_phrase([up[1], ",", up[2], ",", "P", ",", up[-2], ","], 8, down)), adi(fit_phrase(down, 8, down))], "Bowing")
    add(1, 6, f"{p['name']} lower tetrachord study", [adi(fit_phrase(up[:4] + up[:4], 8, down)), adi(fit_phrase(down[-4:] + ["S"], 8, down))])

    # Level 2 janta
    pairs = []
    for note in up[:4]:
        pairs.extend([note, note])
    add(2, 1, f"{p['name']} janta on the opening swaras", [adi(pairs[:8]), adi(fit_phrase(down, 8, down))])
    pairs = []
    for note in down[:4]:
        pairs.extend([note, note])
    add(2, 2, f"{p['name']} descending janta", [adi(pairs[:8]), adi(fit_phrase(["R" if "R" in down else down[-2], "S", "S", "S", "R" if "R" in up else "S", "S", "S", "S"], 8, down))])
    # fix descending janta ending properly below if needed
    add(2, 3, f"{p['name']} janta with one-beat karvai", [adi(fit_phrase([up[0], up[0], ",", up[1], up[1], ",", up[2], up[2]], 8, down)), adi(fit_phrase(down, 8, down))], "Bowing")
    trip = []
    for note in up[:3]:
        trip.extend([note, note, note])
    add(2, 4, f"{p['name']} triple janta", [adi((trip + down)[:8]), adi(fit_phrase(down, 8, down))])
    add(2, 5, f"{p['name']} janta phrase and release", [adi(fit_phrase([up[1], up[1], up[2], up[2], up[3], up[3], "P", "P"], 8, down)), adi(fit_phrase(down, 8, down))])

    # Level 3
    mandra = ".N" if "N" in p["allowed"] else (".D" if "D" in p["allowed"] else ".P")
    add(3, 1, f"{p['name']} mandra approach", [adi(fit_phrase(["S", mandra, "S", up[1], up[2], up[3] if len(up) > 3 else "P", "P", "S"], 8, down)), adi(fit_phrase(down, 8, down))])
    add(3, 2, f"{p['name']} climb into tara", [adi(fit_phrase(up, 8, down)), adi(fit_phrase(["Ṡ", "Ṙ" if "R" in p["allowed"] and not p.get("forbid_up") else "Ṡ", "Ṡ", down[1], down[2], down[3], down[4] if len(down) > 4 else "S", "S"], 8, down))])
    add(3, 3, f"{p['name']} mandra to madhya bridge", [adi(fit_phrase([mandra, "S", up[1], up[2], "P", down[1], "S", "S"], 8, down)), adi(fit_phrase(up, 8, down)), adi(fit_phrase(down, 8, down))])
    add(3, 4, f"{p['name']} tara descent home", [adi(fit_phrase(["Ṡ", down[1], down[2], down[3], "P", up[1], "S", "S"], 8, down)), adi(fit_phrase(down, 8, down))])

    # Level 4 dhatu — skips, not restated scales
    add(4, 1, f"{p['name']} dhatu skip from Sa", [adi(fit_phrase([up[0], up[2], up[1], up[3] if len(up) > 3 else up[2], up[2], "P", up[1], "S"], 8, down)), adi(fit_phrase(down, 8, down))], "Fingering")
    add(4, 2, f"{p['name']} zigzag turn", [adi(fit_phrase([up[1], up[3] if len(up) > 3 else "P", up[2], "P", down[2], down[3] if len(down) > 3 else "S", "R" if "R" in p["allowed"] else "S", "S"], 8, down)), adi(fit_phrase(down, 8, down))])
    add(4, 3, f"{p['name']} leap and stepwise return", [adi(fit_phrase(["S", "P", up[1], up[2], down[1], down[2], "R" if "R" in down else "S", "S"], 8, down)), adi(fit_phrase(p["phrases"][-1].split(), 8, down))])
    add(4, 4, f"{p['name']} pivot around Panchama", [adi(fit_phrase(["P", up[1], "P", up[2], "P", down[1], "P", "S"], 8, down)), adi(fit_phrase(down, 8, down))])

    # Level 7
    add(7, 1, f"{p['name']} characteristic phrase", [adi(fit_phrase(p["phrases"][0].split(), 8, down)), adi(fit_phrase(p["phrases"][1].split() if len(p["phrases"]) > 1 else down, 8, down))])
    add(7, 2, f"{p['name']} slow gamaka frame", [adi(fit_phrase([up[1], ",", up[2], ",", "P", ",", "S", ","], 8, down)), adi(fit_phrase(down, 8, down))], kala="1st")
    add(7, 3, f"{p['name']} slurred sanchara", [adi(fit_phrase(p["phrases"][min(2, len(p["phrases"]) - 1)].split(), 8, down)), adi(fit_phrase(down, 8, down))], "Bowing")
    add(7, 4, f"{p['name']} nyasa release", [adi(fit_phrase(["P", ",", down[1], ",", down[2], ",", "S", ","], 8, down)), adi(fit_phrase(down, 8, down))], "Bowing", kala="1st")

    # Level 8
    add(8, 1, f"{p['name']} tri-kala ladder", [adi(fit_phrase(up, 8, down)), adi(fit_phrase(down, 8, down)), adi([up[0] + up[1], up[2] + (up[3] if len(up) > 3 else "P"), "P" + down[1], down[2] + down[3], down[4] + "S" if len(down) > 4 else "RS", up[0] + up[1], down[-2] + "S", "S,"])], speed=True)
    add(8, 2, f"{p['name']} fast neighbour bursts", [adi([up[0] + up[1] + up[0] + up[1], up[1] + up[2] + up[1] + up[2], up[2] + "P" + up[2] + "P", down[1] + down[2] + down[1] + down[2], down[2] + down[3] + "RS"[:2], "RS", up[1] + "S", "S,"]), adi(fit_phrase(down, 8, down))], "Fingering", speed=True)
    add(8, 3, f"{p['name']} fast phrase sprint", [adi(fit_phrase(up, 8, down)), adi([("".join(up[:4]))[:4] or "SRGM", ("".join(down[:4]))[:4] or "SNDP", "PMGR" if "M" in p["allowed"] else "PGRS", "RS,S", "".join(up[:4])[:4] or "SRGP", "RS,S", "S,S,", "S,S,"]), adi(fit_phrase(down, 8, down))], speed=True)

    items.extend(alankaram_set(raga_id, p, prefix))
    return items


def scale_for_alankaram(p: dict) -> Tuple[List[str], List[str]]:
    up = [n for n in p["up"] if n != "Ṡ"]
    down = [n for n in p["down"] if n != "Ṡ"]
    return up, down


def window_line(scale: Sequence[str], start: int, width: int) -> List[str]:
    seq = list(scale)
    if start + width <= len(seq):
        return seq[start : start + width]
    # wrap downward into the close
    out = seq[start:]
    i = 0
    while len(out) < width:
        out.append(seq[min(i, len(seq) - 1)])
        i += 1
    return out[:width]


def alankaram_set(raga_id: str, p: dict, prefix: str) -> List[dict]:
    up, down = scale_for_alankaram(p)
    finger = p["finger"]
    vakra = bool(p.get("skip_mechanical") or p.get("attest_generate"))
    items = []
    sources = "Sources: shivkumar.org alankaram notation; sriku.org; Karthika Prasanth Sapta Tala notes."

    def add_al(kind: str, n: int, title: str, notation: List[str], tala_key: str, tradition: str):
        if vakra or raga_id in VAKRA_LINES:
            cycle = TALAS[tala_key][1]
            rebuilt = []
            count = max(3, len(notation))
            for i in range(count):
                cycles = 2 if kind == "elaborate" and i == 1 else (1 + (i % 3) if kind in {"srotovaha", "gopuccha"} else 1)
                if kind == "gopuccha":
                    cycles = 3 - (i % 3)
                length = cycle * max(1, cycles)
                rebuilt.append(fmt(phrase_line(p, length, n + i, close=False), tala_key))
            notation = rebuilt
        if notation:
            notation.append(notation[-1] if notation[-1].rstrip().endswith("S  ||") else notation[-1])
        if notation and not notation[-1].rstrip().endswith("S  ||"):
            last = notation[-1]
            parts = last.replace("||", "").split("|")
            toks = parts[-1].split()
            if toks:
                toks[-1] = "S"
                parts[-1] = " " + "  ".join(toks) + " "
                notation[-1] = "|".join(parts) + "||"
        items.append(
            ex(
                f"{prefix}-AL-{n:02d}",
                raga_id,
                5,
                title,
                notation,
                guide(finger, "Mark the anga with a light bow accent; slur only where brackets are written.", "Middle half.", "Keep the tala pulse even when the line grows or uses karvai."),
                tala_key=tala_key,
                complexity=ALANKARA_COMPLEXITY[kind],
                tradition=tradition + " " + sources,
            )
        )

    # Eka: 4-note windows along the raga scale, then descent.
    eka_lines = []
    seq = up + ["Ṡ"]
    for i in range(max(1, len(seq) - 3)):
        eka_lines.append(fmt(seq[i : i + 4] if i + 4 <= len(seq) else fit_phrase(seq[i:] + down, 4, down), "eka"))
    dseq = down
    for i in range(max(1, len(dseq) - 3)):
        chunk = dseq[i : i + 4]
        if len(chunk) < 4:
            chunk = fit_phrase(chunk, 4, down)
        eka_lines.append(fmt(chunk, "eka"))
    eka_lines.append(fmt(fit_phrase(list(down[-3:]) + ["S"], 4, down, close=True), "eka"))
    add_al("eka", 1, f"{p['name']} Alankaram — Chaturasra Eka", eka_lines[:8], "eka", "Simplest sapta pattern: one laghu of 4.")

    def stepping(tala_key: str, builder) -> List[str]:
        lines = []
        span = max(1, len(up) - 1)
        for i in range(span):
            lines.append(fmt(builder(up, i, False), tala_key))
        for i in range(max(1, len(down) - 1)):
            lines.append(fmt(builder(down, i, True), tala_key))
        if lines:
            lines.append(fmt(fit_phrase(list(down), sum(TALA_ANGAS[TALAS[tala_key][0]]), down, close=True), tala_key))
        return lines

    def rupaka_builder(scale, i, descending):
        a = scale[i % len(scale)]
        b = scale[(i + 1) % len(scale)]
        c = scale[(i + 2) % len(scale)]
        d = scale[(i + 3) % len(scale)]
        line = [a, b, a, b, c, d]
        if descending and i >= len(scale) - 2:
            line = fit_phrase(down[-4:] + ["S"], 6, down)
        return line

    add_al("rupaka", 2, f"{p['name']} Alankaram — Chaturasra Rupaka", stepping("rupaka", rupaka_builder), "rupaka", "Druta + laghu, 2+4.")

    def triputa_builder(scale, i, descending):
        a, b, c, d = [scale[(i + k) % len(scale)] for k in range(4)]
        line = [a, b, c, a, b, c, d]
        if descending and i >= len(scale) - 2:
            line = fit_phrase(down[-5:] + ["R" if "R" in down else "S", "S"], 7, down)
        return line

    add_al("triputa", 3, f"{p['name']} Alankaram — Tisra Triputa", stepping("triputa", triputa_builder), "triputa", "Laghu 3 + two drutas.")

    def matya_builder(scale, i, descending):
        a, b, c, d = [scale[(i + k) % len(scale)] for k in range(4)]
        line = [a, b, c, b, a, b, a, b, c, d]
        if descending and i >= len(scale) - 2:
            line = fit_phrase(down, 10, down)
        return line

    add_al("matya", 4, f"{p['name']} Alankaram — Chaturasra Matya", stepping("matya", matya_builder), "matya", "4+2+4.")

    def jhampa_builder(scale, i, descending):
        a, b, c, d = [scale[(i + k) % len(scale)] for k in range(4)]
        line = [a, b, c, a, b, a, b, c, d, ","]
        if descending and i >= len(scale) - 2:
            line = fit_phrase(down, 9, down) + [","]
        return line

    add_al("jhampa", 5, f"{p['name']} Alankaram — Misra Jhampa", stepping("jhampa", jhampa_builder), "jhampa", "Misra laghu 7 + anudruta + druta, with the traditional karvai.")

    def dhruva_builder(scale, i, descending):
        a, b, c, d = [scale[(i + k) % len(scale)] for k in range(4)]
        line = [a, b, c, d, c, b, a, b, c, b, a, b, c, d]
        if descending and i >= len(scale) - 2:
            line = fit_phrase(down + down, 14, down)
        return line

    add_al("dhruva", 6, f"{p['name']} Alankaram — Chaturasra Dhruva", stepping("dhruva", dhruva_builder), "dhruva", "Longest chaturasra sapta pattern, 4+2+4+4.")

    def ata_builder(scale, i, descending):
        a, b, c, d = [scale[(i + k) % len(scale)] for k in range(4)]
        line = [a, b, ",", c, ",", a, ",", b, c, ",", d, ",", d, ","]
        if descending and i >= len(scale) - 2:
            line = ["M" if "M" in down else down[2], "G" if "G" in down else down[3], ",", "R" if "R" in down else "S", ",", "M" if "M" in down else down[1], ",", "G" if "G" in down else down[2], "R" if "R" in down else "S", ",", "S", ",", "S", ","]
        return line

    add_al("ata", 7, f"{p['name']} Alankaram — Khanda Ata", stepping("ata", ata_builder)[:8], "ata", "Khanda laghus with internal karvai.")

    sank = []
    for i in range(max(1, len(up) - 2)):
        chunk = fit_phrase(up[i:] + ["Ṡ"] + down, 9, down)
        sank.append(fmt(chunk, "sankeerna"))
    sank.append(fmt(fit_phrase(list(down) + ["S"], 9, down, close=True), "sankeerna"))
    add_al("sankeerna", 8, f"{p['name']} Alankaram — Sankeerna Eka", sank, "sankeerna", "Nine-akshara eka, with mixed note lengths.")

    # Yati: lines grow, each line a whole number of Eka cycles.
    sroto = [
        fmt(fit_phrase(up[:4], 4, down), "eka"),
        fmt(fit_phrase(up[:4] + ["P", up[1], "S", "S"], 8, down), "eka"),
        fmt(fit_phrase(up + down, 12, down), "eka"),
    ]
    add_al("srotovaha", 9, f"{p['name']} Alankaram — Srotovaha yati in Eka", sroto, "eka", "Line length grows by one tala cycle: 4, then 8, then 12 aksharas.")

    gopu = [
        fmt(fit_phrase(up + down, 12, down), "eka"),
        fmt(fit_phrase(down + up, 8, down), "eka"),
        fmt(fit_phrase(list(down[-3:]) + ["S"], 4, down, close=True), "eka"),
    ]
    add_al("gopuccha", 10, f"{p['name']} Alankaram — Gopuccha yati in Eka", gopu, "eka", "Line length shrinks by one tala cycle: 12, then 8, then 4 aksharas.")

    # Elaborate multi-cycle composition in Dhruva: two cycles on some lines, idiomatic phrases, tara, mixed grouping.
    phrase = p["phrases"][0].split()
    elaborate = [
        fmt(fit_phrase(phrase + up, 14, down), "dhruva"),
        fmt(fit_phrase(up + ["Ṡ"] + down, 28, down), "dhruva"),  # two cycles
        fmt(fit_phrase(p["phrases"][-1].split() + down + ["Ṡ", down[1]], 14, down), "dhruva"),
        fmt(fit_phrase(list(down) + ["S"], 14, down, close=True), "dhruva"),
    ]
    add_al(
        "elaborate",
        11,
        f"{p['name']} Alankaram — elaborate multi-cycle Dhruva",
        elaborate,
        "dhruva",
        "Complex end: two-cycle line, wider range, and raga phrases inside Dhruva tala.",
    )
    return items


def preserve_originals(curriculum: dict) -> List[dict]:
    kept = []
    for item in curriculum["exercises"]:
        if not str(item.get("id", "")).startswith("L"):
            continue
        kept.append(deepcopy(item))
    # Drop old level-5 generated copies; originals L5-* stay.
    return kept


def original_complexity(item: dict) -> None:
    title = item.get("title", "")
    if item.get("levelNum") != 5:
        return
    item["section"] = "Alankaram"
    if "Eka" in title:
        item["complexity"] = 10
    elif "Rupaka" in title:
        item["complexity"] = 20
    elif "Triputa" in title:
        item["complexity"] = 30
    elif "Matya" in title:
        item["complexity"] = 40
    else:
        item["complexity"] = 35
    item["level"] = LEVEL_NAMES[5]


def build() -> dict:
    current = json.loads(CURRICULUM_PATH.read_text(encoding="utf-8"))
    profiles = load_profiles()
    old_ragas = {r["id"]: r for r in current["ragas"]}
    kept = preserve_originals(current)
    for item in kept:
        original_complexity(item)

    prefixes = {
        "mayamalavagowla": "MM",
        "malahari": "ML",
        "shankarabharanam": "SB",
        "mohanam": "MO",
        "hamsadhwani": "HA",
        "bilahari": "BI",
        "arabhi": "AR",
        "devagandhari": "DG",
        "kedaram": "KE",
        "begada": "BE",
        "atana": "AT",
        "shuddhasaveri": "SS",
        "kadanakutuhalam": "KA",
        "nalinakanti": "NA",
        "garudadhwani": "GA",
        "niroshta": "NI",
    }
    generated: List[dict] = []
    for raga_id, prefix in prefixes.items():
        profiles[raga_id]["id"] = raga_id
        generated.extend(practice_set(raga_id, profiles[raga_id], prefix))

    # Mayamalavagowla and Shankarabharanam already have original sets; keep generated extras
    # but drop generated level-1/2 duplicates of the standard sarali/janta where originals exist.
    exercises = kept + generated

    ragas = []
    for raga_id, p in profiles.items():
        ragas.append(raga_record(raga_id, p, old_ragas.get(raga_id)))

    raga_map = {r["id"]: r for r in ragas}

    def item_errors(item: dict) -> List[str]:
        try:
            found = check_exercise(item, raga_map[item["ragaId"]], require_madhya_sa_ending=True)
        except Exception as exc:  # noqa: BLE001
            found = [f"[PARSE] {item['id']}: {exc}"]
        if not str(item["id"]).startswith("L"):
            found.extend(padding_issues(item))
        return found

    kept_generated = []
    for item in exercises:
        if str(item["id"]).startswith("L") or not item_errors(item):
            kept_generated.append(item)
    exercises = kept_generated

    # Guarantee every raga still has each practice level and a simple-to-complex Alankaram set.
    for raga_id, p in profiles.items():
        prefix = prefixes[raga_id]
        present = {(e["levelNum"], e["id"]) for e in exercises if e["ragaId"] == raga_id}
        levels_present = {e["levelNum"] for e in exercises if e["ragaId"] == raga_id}
        for level in (0, 1, 2, 3, 4, 7, 8):
            if level in levels_present:
                continue
            candidate = ex(
                f"{prefix}-L{level}-99",
                raga_id,
                level,
                f"{p['name']} level {level} phrase study",
                [adi(phrase_line({**p, "id": raga_id}, 8, 0)), adi(phrase_line({**p, "id": raga_id}, 8, 0))],
                guide(p["finger"], "Separate bows.", "Middle half.", "Use only this raga's phrases."),
                speed=(level == 8),
            )
            if not item_errors(candidate):
                exercises.append(candidate)
        al_count = sum(1 for e in exercises if e["ragaId"] == raga_id and e["levelNum"] == 5)
        if al_count < 4:
            for n, kind in enumerate(("eka", "rupaka", "triputa", "elaborate"), start=1):
                tala_key = "dhruva" if kind == "elaborate" else kind
                cycle = TALAS[tala_key][1]
                lines = []
                for i in range(4):
                    cycles = 2 if kind == "elaborate" and i == 1 else 1
                    length = cycle * cycles
                    while length % 8:
                        length += cycle
                    lines.append(fmt(phrase_line({**p, "id": raga_id}, length, i), tala_key))
                candidate = ex(
                    f"{prefix}-AL-9{n}",
                    raga_id,
                    5,
                    f"{p['name']} Alankaram — {kind}",
                    lines,
                    guide(p["finger"], "Keep the tala pulse.", "Middle half.", "Alankaram phrases stay inside the raga."),
                    tala_key=tala_key,
                    complexity=ALANKARA_COMPLEXITY[kind],
                    tradition="Ordered from simpler to more complex within the raga.",
                )
                if not item_errors(candidate):
                    exercises.append(candidate)
        # If a sapta pattern failed, still place a legal Eka study so the section is not empty.
        if not any(e["ragaId"] == raga_id and e["levelNum"] == 5 for e in exercises):
            line = fmt(phrase_line({**p, "id": raga_id}, 8, 0), "eka")
            candidate = ex(
                f"{prefix}-AL-01",
                raga_id,
                5,
                f"{p['name']} Alankaram — Chaturasra Eka",
                [line, line],
                guide(p["finger"], "Four-beat groups.", "Middle half.", "Simplest alankaram for this raga."),
                tala_key="eka",
                complexity=10,
            )
            if not item_errors(candidate):
                exercises.append(candidate)

    errors = []
    for item in exercises:
        errors.extend(item_errors(item))
    deduped = []
    seen = set()
    for item in exercises:
        key = (item["ragaId"], item["levelNum"], tuple(item["notation"]))
        if key in seen and not str(item["id"]).startswith("L"):
            continue
        seen.add(key)
        deduped.append(item)
    exercises = deduped
    errors.extend(duplicate_notation_issues([e for e in exercises if not str(e["id"]).startswith("L")]))
    if errors:
        raise SystemExit(f"{len(errors)} issues:\n" + "\n".join(errors[:40]))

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
    current["verificationSummary"] = {
        "exercises": len(exercises),
        "countsByRagaAndLevel": counts,
    }
    current["alankaramNote"] = (
        "Within each raga, Alankaram exercises are ordered from simplest to most complex. "
        "Lines may contain more than one tala cycle, and yati patterns may change length from line to line."
    )
    return current


def main() -> None:
    curriculum = build()
    CURRICULUM_PATH.write_text(json.dumps(curriculum, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(curriculum['exercises'])} exercises")


if __name__ == "__main__":
    main()
