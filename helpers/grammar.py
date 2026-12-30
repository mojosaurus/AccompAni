"""Grammar and tala checks for Carnatic violin exercises."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Sequence, Tuple
import unicodedata


SWARA_PITCH = {"S": 0, "R": 2, "G": 4, "M": 5, "P": 7, "D": 9, "N2": 10, "N": 11}
TARA = {"Ṡ": "S", "Ṙ": "R", "Ġ": "G", "Ṁ": "M", "Ṗ": "P", "Ḋ": "D", "Ṅ": "N"}
ANYA_PRAYOGAS = {
    "bilahari": {"N2": [["P", "D", "N2", "D", "P"], ["P", "D", "N2", "P", "D", "P"]]},
    "devagandhari": {
        "N2": [
            ["S", "N", "D", "N2", "D", "P"],
            ["N", "D", "N2", "D", "P"],
            ["D", "N2", "D", "P"],
            ["P", "D", "N2", "D", "P"],
            ["Ṡ", "N", "D", "N2", "D", "P"],
        ]
    },
}

TALA_ANGAS = {
    "Adi Tala (4+2+2)": [4, 2, 2],
    "Chaturasra Eka Tala (4)": [4],
    "Chaturasra Rupaka Tala (2+4)": [2, 4],
    "Tisra Triputa Tala (3+2+2)": [3, 2, 2],
    "Chaturasra Matya Tala (4+2+4)": [4, 2, 4],
}


@dataclass(frozen=True)
class ParsedSwara:
    raw: str
    base: str
    oct: int
    pitch: int
    is_karvai: bool = False


def nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def tokenize_group(group: str) -> List[ParsedSwara]:
    cleaned = nfc(group).replace("(", "").replace(")", "")
    out: List[ParsedSwara] = []
    i = 0
    while i < len(cleaned):
        if cleaned[i] == ",":
            out.append(ParsedSwara(raw=",", base="", oct=0, pitch=0, is_karvai=True))
            i += 1
            continue
        octv = 0
        raw = ""
        if cleaned[i] == ".":
            octv = -1
            raw += "."
            i += 1
        if i >= len(cleaned):
            raise ValueError(f"Incomplete swara in {group!r}")
        ch = cleaned[i]
        i += 1
        raw += ch
        base = ch
        if ch in TARA:
            base = TARA[ch]
            octv = 1
        if i < len(cleaned) and cleaned[i] in {"₂", "2"}:
            raw += cleaned[i]
            i += 1
            base = f"{base}2"
        if base not in SWARA_PITCH:
            raise ValueError(f"Unknown swara {raw} in {group!r}")
        out.append(
            ParsedSwara(
                raw=raw,
                base=base,
                oct=octv,
                pitch=octv * 12 + SWARA_PITCH[base],
                is_karvai=False,
            )
        )
    return out


def split_angas(line: str) -> List[str]:
    cleaned = line.replace("||", "").rstrip("|").strip()
    return [part.strip() for part in cleaned.split("|") if part.strip()]


def beats_in_line(line: str) -> int:
    total = 0
    for anga in split_angas(line):
        total += len([tok for tok in anga.split() if tok])
    return total


def stream_from_notation(notation: Sequence[str]) -> List[Tuple[ParsedSwara, int]]:
    stream: List[Tuple[ParsedSwara, int]] = []
    for idx, line in enumerate(notation, start=1):
        for anga in split_angas(line):
            for tok in anga.split():
                for note in tokenize_group(tok):
                    if not note.is_karvai:
                        stream.append((note, idx))
    return stream


def _pattern_covers(bases: Sequence[str], index: int, patterns: Sequence[Sequence[str]], swara: str) -> bool:
    for pat in patterns:
        positions = [i for i, token in enumerate(pat) if token == swara]
        for pos in positions:
            start = index - pos
            if start >= 0 and start + len(pat) <= len(bases) and list(bases[start : start + len(pat)]) == list(pat):
                return True
        doubled: List[str] = []
        for token in pat:
            doubled.extend([token, token] if token == swara else [token])
        doubled_positions = [i for i, token in enumerate(doubled) if token == swara]
        for pos in doubled_positions:
            start = index - pos
            if start >= 0 and start + len(doubled) <= len(bases) and list(bases[start : start + len(doubled)]) == doubled:
                return True
    return False


def check_exercise(
    exercise: dict,
    raga: dict,
    *,
    require_madhya_sa_ending: bool = False,
) -> List[str]:
    errors: List[str] = []
    ex_id = exercise.get("id") or exercise.get("title") or "?"
    notation = exercise.get("notation") or exercise.get("notation_lines") or []
    beats = int(exercise.get("beatsPerCycle") or exercise.get("beats_per_cycle") or 8)
    angas = exercise.get("angas")
    if not angas and exercise.get("tala") in TALA_ANGAS:
        angas = TALA_ANGAS[exercise["tala"]]

    stream = stream_from_notation(notation)
    allowed = set(raga.get("allowedSwaras") or raga.get("allowed_swaras") or [])
    forbid = list(raga.get("forbidInAscent") or raga.get("forbid_in_ascent") or [])
    forbid_desc = list(raga.get("forbidInDescent") or raga.get("forbid_in_descent") or [])
    raga_id = raga.get("id") or raga.get("key") or ""
    illegal_moves = [tuple(pair) for pair in (raga.get("illegalMoves") or [])]
    vakra_prayogas = raga.get("vakraPrayogas") or {}
    range_limit = raga.get("rangeLimit") or {}

    for idx, line in enumerate(notation, start=1):
        got = beats_in_line(line)
        if got != beats:
            errors.append(f"[TALA] {ex_id} L{idx}: expected {beats}, got {got}")
        if angas:
            parts = split_angas(line)
            if len(parts) != len(angas):
                errors.append(
                    f"[TALA] {ex_id} L{idx}: expected {len(angas)} angas, got {len(parts)}"
                )
            else:
                for anga_idx, (part, expected) in enumerate(zip(parts, angas), start=1):
                    count = len([tok for tok in part.split() if tok])
                    if count != expected:
                        errors.append(
                            f"[TALA] {ex_id} L{idx} anga {anga_idx}: expected {expected}, got {count}"
                        )

    max_pitch = range_limit.get("maxPitch")
    min_pitch = range_limit.get("minPitch")
    for note, line_no in stream:
        if note.base not in allowed:
            errors.append(f"[SWARA] {ex_id} L{line_no}: {note.raw} not in {raga.get('name')}")
        if max_pitch is not None and note.pitch > int(max_pitch):
            errors.append(f"[RANGE] {ex_id} L{line_no}: {note.raw} exceeds raga range")
        if min_pitch is not None and note.pitch < int(min_pitch):
            errors.append(f"[RANGE] {ex_id} L{line_no}: {note.raw} is below raga range")

    bases = [note.base for note, _ in stream]
    for k in range(1, len(stream)):
        prev, prev_line = stream[k - 1]
        note, line_no = stream[k]
        cross = prev_line != line_no
        where = f"L{prev_line}->L{line_no} (across ||)" if cross else f"L{line_no}"
        if note.base in forbid and note.pitch > prev.pitch:
            errors.append(f"[DIR] {ex_id} {where}: {prev.raw} -> {note.raw} ascends into {note.raw}")
        if prev.base in forbid and note.pitch > prev.pitch:
            errors.append(f"[DIR] {ex_id} {where}: {prev.raw} -> {note.raw} ascends out of {prev.raw}")
        if note.base in forbid_desc and note.pitch < prev.pitch:
            errors.append(f"[DIR] {ex_id} {where}: {prev.raw} -> {note.raw} descends into {note.raw}")
        if prev.base in forbid_desc and note.pitch < prev.pitch:
            errors.append(f"[DIR] {ex_id} {where}: {prev.raw} -> {note.raw} descends out of {prev.raw}")
        if prev.base == "N2" and note.pitch > prev.pitch:
            errors.append(f"[BHASHANGA] {ex_id} {where}: ascending from N₂")
        if (prev.base, note.base) in illegal_moves:
            errors.append(f"[VAKRA] {ex_id} {where}: illegal move {prev.raw} -> {note.raw}")

    rules = dict(ANYA_PRAYOGAS.get(raga_id) or {})
    extra_anya = raga.get("anyaSwaraPrayogas") or raga.get("anya_swara_prayogas")
    if extra_anya and isinstance(extra_anya, dict):
        rules.update(extra_anya)
    elif extra_anya and isinstance(extra_anya, list) and raga.get("bhashangaSwaras"):
        # Curriculum stores prayoga strings such as "P D N2 D P".
        grouped: Dict[str, List[List[str]]] = {}
        for phrase in extra_anya:
            tokens = str(phrase).replace("N₂", "N2").split()
            for swara in raga.get("bhashangaSwaras") or []:
                if swara in tokens:
                    grouped.setdefault(swara, []).append(tokens)
        for swara, pats in grouped.items():
            rules.setdefault(swara, [])
            for pat in pats:
                if pat not in rules[swara]:
                    rules[swara].append(pat)

    for k, (note, line_no) in enumerate(stream):
        pats = rules.get(note.base)
        if pats:
            ok = False
            for pat in pats:
                start = k - pat.index(note.base)
                if start >= 0 and start + len(pat) <= len(bases) and bases[start : start + len(pat)] == pat:
                    ok = True
                    break
            if not ok:
                joined = " / ".join(" ".join(p) for p in pats)
                errors.append(
                    f"[BHASHANGA] {ex_id} L{line_no}: {note.raw} is not inside an attested prayoga ({joined})"
                )
        vakra_pats = vakra_prayogas.get(note.base)
        if vakra_pats:
            parsed = [p.split() if isinstance(p, str) else list(p) for p in vakra_pats]
            if not _pattern_covers(bases, k, parsed, note.base):
                joined = " / ".join(" ".join(p) for p in parsed)
                errors.append(
                    f"[VAKRA] {ex_id} L{line_no}: {note.raw} is not inside an attested vakra prayoga ({joined})"
                )

    if require_madhya_sa_ending:
        if not stream:
            errors.append(f"[ENDING] {ex_id}: empty exercise")
        else:
            last, _ = stream[-1]
            if not (last.base == "S" and last.oct == 0):
                errors.append(f"[ENDING] {ex_id}: ends on {last.raw}, expected madhya S")

    return errors


def check_exercises(
    exercises: Iterable[dict],
    ragas: Sequence[dict],
    *,
    require_madhya_sa_ending: bool = False,
) -> List[str]:
    raga_map: Dict[str, dict] = {}
    for raga in ragas:
        raga_map[raga.get("id") or raga.get("key")] = raga
    errors: List[str] = []
    for exercise in exercises:
        raga_id = exercise.get("ragaId") or exercise.get("raga_id")
        raga = raga_map.get(raga_id)
        if not raga:
            errors.append(f"[RAGA] {exercise.get('id')}: unknown raga {raga_id}")
            continue
        errors.extend(
            check_exercise(
                exercise,
                raga,
                require_madhya_sa_ending=require_madhya_sa_ending,
            )
        )
    return errors
