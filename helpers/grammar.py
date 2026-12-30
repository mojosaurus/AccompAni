"""Grammar and tala checks for Carnatic violin exercises."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Sequence, Tuple
import unicodedata


SWARA_PITCH = {"S": 0, "R": 2, "G": 4, "M": 5, "P": 7, "D": 9, "N2": 10, "N": 11}
TARA = {"Ṡ": "S", "Ṙ": "R", "Ġ": "G", "Ṁ": "M", "Ṗ": "P", "Ḋ": "D", "Ṅ": "N"}
ANYA_PRAYOGAS = {
    "bilahari": {"N2": [["P", "D", "N2", "D", "P"], ["P", "D", "N2", "P", "D", "P"]]},
}

TALA_ANGAS = {
    "Adi Tala (4+2+2)": [4, 2, 2],
    "Chaturasra Eka Tala (4)": [4],
    "Chaturasra Rupaka Tala (2+4)": [2, 4],
    "Tisra Triputa Tala (3+2+2)": [3, 2, 2],
    "Chaturasra Matya Tala (4+2+4)": [4, 2, 4],
    "Misra Jhampa Tala (7+1+2)": [7, 1, 2],
    "Chaturasra Dhruva Tala (4+2+4+4)": [4, 2, 4, 4],
    "Khanda Ata Tala (5+5+2+2)": [5, 5, 2, 2],
    "Sankirna Eka Tala (9)": [9],
    "Misra Chapu Tala (3+4)": [3, 4],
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
    raga_id = raga.get("id") or raga.get("key") or ""
    variable_beats = exercise.get("variableLineBeats") or exercise.get("variable_line_beats")

    if variable_beats:
        if len(variable_beats) != len(notation):
            errors.append(
                f"[TALA] {ex_id}: variableLineBeats has {len(variable_beats)} entries for {len(notation)} lines"
            )
        for idx, line in enumerate(notation, start=1):
            if idx > len(variable_beats):
                break
            expected = int(variable_beats[idx - 1])
            got = beats_in_line(line)
            if got != expected:
                errors.append(f"[TALA] {ex_id} L{idx}: expected {expected}, got {got}")
    else:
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

    for note, line_no in stream:
        if note.base not in allowed:
            errors.append(f"[SWARA] {ex_id} L{line_no}: {note.raw} not in {raga.get('name')}")

    for k in range(1, len(stream)):
        prev, prev_line = stream[k - 1]
        note, line_no = stream[k]
        cross = prev_line != line_no
        where = f"L{prev_line}->L{line_no} (across ||)" if cross else f"L{line_no}"
        if note.base in forbid and note.pitch > prev.pitch:
            errors.append(f"[DIR] {ex_id} {where}: {prev.raw} -> {note.raw} ascends into {note.raw}")
        if prev.base in forbid and note.pitch > prev.pitch:
            errors.append(f"[DIR] {ex_id} {where}: {prev.raw} -> {note.raw} ascends out of {prev.raw}")
        if prev.base == "N2" and note.pitch > prev.pitch:
            errors.append(f"[BHASHANGA] {ex_id} {where}: ascending from N₂")

    rules = ANYA_PRAYOGAS.get(raga_id) or {}
    bases = [note.base for note, _ in stream]
    for k, (note, line_no) in enumerate(stream):
        pats = rules.get(note.base)
        if not pats:
            continue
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
