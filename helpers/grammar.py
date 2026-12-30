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
    "begada": {
        "N2": [
            ["P", "D", "N2", "D", "P"],
            ["G", "M", "P", "D", "N2", "D", "P"],
            ["M", "P", "D", "N2", "D", "P"],
        ]
    },
}

TALA_ANGAS = {
    "Adi Tala (4+2+2)": [4, 2, 2],
    "Chaturasra Eka Tala (4)": [4],
    "Chaturasra Rupaka Tala (2+4)": [2, 4],
    "Tisra Triputa Tala (3+2+2)": [3, 2, 2],
    "Chaturasra Matya Tala (4+2+4)": [4, 2, 4],
    "Chaturasra Dhruva Tala (4+2+4+4)": [4, 2, 4, 4],
    "Misra Jhampa Tala (7+1+2)": [7, 1, 2],
    "Khanda Ata Tala (5+5+2+2)": [5, 5, 2, 2],
    "Sankeerna Eka Tala (9)": [9],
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
        if beats <= 0 or got == 0 or got % beats != 0:
            errors.append(f"[TALA] {ex_id} L{idx}: expected a multiple of {beats} aksharas, got {got}")
            continue
        cycles = got // beats
        if angas:
            parts = split_angas(line)
            expected_angas = list(angas) * cycles
            if len(parts) != len(expected_angas):
                errors.append(
                    f"[TALA] {ex_id} L{idx}: expected {len(expected_angas)} angas, got {len(parts)}"
                )
            else:
                for anga_idx, (part, expected) in enumerate(zip(parts, expected_angas), start=1):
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
        attested = raga.get("attestedTransitions") or []
        if attested and prev.base != note.base:
            pair_ok = False
            window = bases[max(0, k - 4) : k + 5]
            joined = " ".join(window)
            for phrase in attested:
                raw_tokens = phrase.split() if isinstance(phrase, str) else list(phrase)
                tokens = []
                for tok in raw_tokens:
                    base = tok.replace(".", "")
                    if base[:1] in TARA:
                        base = TARA[base[:1]] + base[1:]
                    if base.endswith("₂"):
                        base = base[:-1] + "2"
                    tokens.append(base.replace("N2", "N2"))
                if prev.base in tokens and note.base in tokens:
                    for i in range(len(tokens) - 1):
                        if tokens[i] == prev.base and tokens[i + 1] == note.base:
                            pair_ok = True
                            break
                if pair_ok:
                    break
            if not pair_ok:
                errors.append(
                    f"[VAKRA] {ex_id} {where}: {prev.raw} -> {note.raw} is not an attested transition"
                )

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


def octave_continuity_issues(exercise: dict) -> List[str]:
    """Reject a written octave that turns a step into a leap of an octave or more.

    Checked inside each line. A new line may restart on Sa.
    Same-letter octave leaps such as S to Ṡ are allowed.
    """
    issues: List[str] = []
    ex_id = exercise.get("id") or "?"
    for idx, line in enumerate(exercise.get("notation") or [], start=1):
        notes: List[ParsedSwara] = []
        for anga in split_angas(line):
            for tok in anga.split():
                notes.extend(note for note in tokenize_group(tok) if not note.is_karvai)
        for prev, note in zip(notes, notes[1:]):
            if prev.base == note.base or prev.oct != note.oct:
                continue
            delta = abs(note.pitch - prev.pitch)
            if delta < 8:
                continue
            alt = min(abs((note.pitch + 12) - prev.pitch), abs((note.pitch - 12) - prev.pitch))
            if alt <= 4:
                issues.append(
                    f"[OCTAVE] {ex_id} L{idx}: {prev.raw} -> {note.raw} jumps {delta} semitones; "
                    f"the neighbouring octave is only {alt} away"
                )
    return issues


def notation_key(exercise: dict) -> Tuple[str, ...]:
    lines = []
    for line in exercise.get("notation") or []:
        tokens = []
        for anga in split_angas(line):
            tokens.extend(tok for tok in anga.split() if tok)
        lines.append(" ".join(tokens))
    return tuple(lines)


def duplicate_notation_issues(exercises: Sequence[dict]) -> List[str]:
    seen: Dict[Tuple[str, Tuple[str, ...]], str] = {}
    issues: List[str] = []
    for exercise in exercises:
        key = (exercise.get("ragaId") or "", notation_key(exercise))
        prev = seen.get(key)
        if prev:
            issues.append(f"[DUP] {exercise.get('id')} repeats notation of {prev}")
        else:
            seen[key] = exercise.get("id") or "?"
    return issues


def repetition_issues(exercise: dict) -> List[str]:
    """Flag an exercise whose lines are mostly the same short cell."""
    issues: List[str] = []
    ex_id = exercise.get("id") or "?"
    lines = list(notation_key(exercise))
    if len(lines) >= 3 and len(set(lines)) == 1:
        issues.append(f"[REPEAT] {ex_id}: every line is identical")
    sounded = " ".join(lines).split()
    if len(sounded) >= 24:
        # A cell of 4-8 notes that fills most of the exercise.
        for width in (4, 6, 8):
            cells = [" ".join(sounded[i : i + width]) for i in range(0, len(sounded) - width + 1, width)]
            if cells and cells.count(cells[0]) >= max(4, int(0.7 * len(cells))):
                issues.append(f"[REPEAT] {ex_id}: the cell {cells[0]} is repeated through the exercise")
                break
    return issues


def level_content_issues(exercise: dict) -> List[str]:
    """Check that a generated exercise actually trains the skill named by its level."""
    issues: List[str] = []
    ex_id = str(exercise.get("id") or "?")
    if ex_id.startswith("L"):
        return issues
    level = int(exercise.get("levelNum") or 0)
    title = (exercise.get("title") or "").lower()
    if "phrase study" in title or ex_id.endswith("-99"):
        issues.append(f"[TITLE] {ex_id}: placeholder title")
    stream = stream_from_notation(exercise.get("notation") or [])
    notes = [note for note, _ in stream]
    if level == 2:
        doubled = sum(1 for a, b in zip(notes, notes[1:]) if a.raw == b.raw)
        if doubled < 3:
            issues.append(f"[LEVEL] {ex_id}: janta needs doubled notes")
    if level == 3 and not any(note.oct != 0 for note in notes):
        issues.append(f"[LEVEL] {ex_id}: sthayi needs mandra or tara notes")
    if level == 4:
        leaps = sum(1 for a, b in zip(notes, notes[1:]) if abs(a.pitch - b.pitch) >= 3)
        if leaps < 2:
            issues.append(f"[LEVEL] {ex_id}: dhatu needs skips")
    if level == 7:
        text = " ".join(exercise.get("notation") or [])
        if "(" not in text and "," not in text:
            issues.append(f"[LEVEL] {ex_id}: phrasing needs slurs or karvai")
    if level == 8:
        groups = 0
        for line in exercise.get("notation") or []:
            for anga in split_angas(line):
                for tok in anga.split():
                    if tok != "," and len([n for n in tokenize_group(tok) if not n.is_karvai]) >= 2:
                        groups += 1
        if groups < 2:
            issues.append(f"[LEVEL] {ex_id}: speed drill needs more than one swara per beat")
    return issues


def padding_issues(exercise: dict) -> List[str]:
    """Flag filler lines that only repeat Sa or close with empty Sa padding."""
    issues: List[str] = []
    ex_id = exercise.get("id") or "?"
    if str(ex_id).startswith("L0-"):
        return issues
    for idx, line in enumerate(exercise.get("notation") or [], start=1):
        tokens = []
        for anga in split_angas(line):
            tokens.extend(tok for tok in anga.split() if tok)
        sounded = [tok for tok in tokens if tok != ","]
        if len(sounded) >= 3 and all(tok == "S" for tok in sounded):
            issues.append(f"[PAD] {ex_id} L{idx}: filler line of repeated Sa")
        if tokens[-4:] == ["S", ",", "S", ","] and len(set(sounded)) == 1:
            issues.append(f"[PAD] {ex_id} L{idx}: trailing Sa padding")
    return issues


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
