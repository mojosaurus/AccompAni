from dataclasses import dataclass, field
from itertools import product
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple
import json
import unicodedata

from .grammar import check_exercise


@dataclass(frozen=True)
class Raga:
    """Represents a Carnatic Raga with its Arohanam, Avarohanam, and swarasthana pitch ratios."""
    key: str
    name: str
    melakarta_info: str
    arohanam: Tuple[str, ...]
    avarohanam: Tuple[str, ...]
    swara_ratios: Dict[str, float]
    allowed_swaras: Tuple[str, ...]
    forbid_in_ascent: Tuple[str, ...] = ()
    forbid_in_descent: Tuple[str, ...] = ()
    illegal_moves: Tuple[Tuple[str, str], ...] = ()
    vakra_prayogas: Optional[dict] = None
    bhashanga_swaras: Tuple[str, ...] = ()
    anya_swara_prayogas: Optional[object] = None
    attested_transitions: Tuple[str, ...] = ()
    allow_mechanical_supplementary: bool = True
    enabled: bool = True

    def as_grammar_dict(self) -> dict:
        payload = {
            "id": self.key,
            "name": self.name,
            "allowedSwaras": list(self.allowed_swaras),
            "forbidInAscent": list(self.forbid_in_ascent),
            "forbidInDescent": list(self.forbid_in_descent),
            "illegalMoves": [list(pair) for pair in self.illegal_moves],
            "bhashangaSwaras": list(self.bhashanga_swaras),
        }
        if self.vakra_prayogas:
            payload["vakraPrayogas"] = self.vakra_prayogas
        if self.anya_swara_prayogas:
            payload["anyaSwaraPrayogas"] = self.anya_swara_prayogas
        if self.attested_transitions:
            payload["attestedTransitions"] = list(self.attested_transitions)
        return payload


# Just-intonation frequency ratios relative to Shadjam (S = 1.0)
RAGA_REGISTRY: Dict[str, Raga] = {
    "mayamalavagowla": Raga(
        key="mayamalavagowla",
        name="Mayamalavagowla",
        melakarta_info="15th Melakarta (Traditional Sarali Raga)",
        arohanam=("S", "R", "G", "M", "P", "D", "N"),
        avarohanam=("N", "D", "P", "M", "G", "R", "S"),
        swara_ratios={
            "S": 1.0,
            "R": 16 / 15,
            "G": 5 / 4,
            "M": 4 / 3,
            "P": 3 / 2,
            "D": 8 / 5,
            "N": 15 / 8,
            "Ṡ": 2.0,
        },
        allowed_swaras=("S", "R", "G", "M", "P", "D", "N"),
        enabled=True,
    ),
    "shankarabharanam": Raga(
        key="shankarabharanam",
        name="Shankarabharanam",
        melakarta_info="29th Melakarta (Dheerasankarabharanam)",
        arohanam=("S", "R", "G", "M", "P", "D", "N"),
        avarohanam=("N", "D", "P", "M", "G", "R", "S"),
        swara_ratios={
            "S": 1.0,
            "R": 9 / 8,
            "G": 5 / 4,
            "M": 4 / 3,
            "P": 3 / 2,
            "D": 5 / 3,
            "N": 15 / 8,
            "Ṡ": 2.0,
        },
        allowed_swaras=("S", "R", "G", "M", "P", "D", "N"),
        enabled=True,
    ),
    "mohanam": Raga(
        key="mohanam",
        name="Mohanam",
        melakarta_info="28th Melakarta Janya (Audava Pentatonic)",
        arohanam=("S", "R", "G", "P", "D"),
        avarohanam=("D", "P", "G", "R", "S"),
        swara_ratios={
            "S": 1.0,
            "R": 9 / 8,
            "G": 5 / 4,
            "P": 3 / 2,
            "D": 5 / 3,
            "Ṡ": 2.0,
        },
        allowed_swaras=("S", "R", "G", "P", "D"),
        enabled=True,
    ),
    "hamsadhwani": Raga(
        key="hamsadhwani",
        name="Hamsadhwani",
        melakarta_info="29th Melakarta Janya (Audava)",
        arohanam=("S", "R", "G", "P", "N"),
        avarohanam=("N", "P", "G", "R", "S"),
        swara_ratios={
            "S": 1.0,
            "R": 9 / 8,
            "G": 5 / 4,
            "P": 3 / 2,
            "N": 15 / 8,
            "Ṡ": 2.0,
        },
        allowed_swaras=("S", "R", "G", "P", "N"),
        enabled=True,
    ),
    "malahari": Raga(
        key="malahari",
        name="Malahari",
        melakarta_info="15th Melakarta Janya (Audava-Shadava)",
        arohanam=("S", "R", "M", "P", "D"),
        avarohanam=("D", "P", "M", "G", "R", "S"),
        swara_ratios={
            "S": 1.0,
            "R": 16 / 15,
            "G": 5 / 4,
            "M": 4 / 3,
            "P": 3 / 2,
            "D": 8 / 5,
            "Ṡ": 2.0,
        },
        allowed_swaras=("S", "R", "G", "M", "P", "D"),
        forbid_in_ascent=("G",),
        enabled=True,
    ),
    "bilahari": Raga(
        key="bilahari",
        name="Bilahari",
        melakarta_info="29th Melakarta Janya (Audava-Sampurna, Bhashanga)",
        arohanam=("S", "R", "G", "P", "D"),
        avarohanam=("N", "D", "P", "M", "G", "R", "S"),
        swara_ratios={
            "S": 1.0,
            "R": 9 / 8,
            "G": 5 / 4,
            "M": 4 / 3,
            "P": 3 / 2,
            "D": 5 / 3,
            "N": 15 / 8,
            "N2": 9 / 5,
            "Ṡ": 2.0,
        },
        allowed_swaras=("S", "R", "G", "M", "P", "D", "N", "N2"),
        forbid_in_ascent=("M", "N"),
        enabled=True,
    ),
}


def _letters_from_scale(scale: str) -> Tuple[str, ...]:
    tokens = []
    for raw in scale.replace("Ṡ", "S").split():
        token = "".join(ch for ch in raw if ch in {"S", "R", "G", "M", "P", "D", "N"})
        if token == "N" and ("N2" in raw or "N₂" in raw):
            token = "N2"
        if token and token not in tokens:
            tokens.append(token)
    return tuple(tokens)


def _registry_from_curriculum() -> Dict[str, Raga]:
    path = Path(__file__).resolve().parent.parent / "data" / "curriculum.json"
    if not path.exists():
        return dict(RAGA_REGISTRY)
    data = json.loads(path.read_text(encoding="utf-8"))
    registry: Dict[str, Raga] = {}
    for raga in data.get("ragas") or []:
        ratios = dict(raga.get("swaraRatios") or {})
        ratios.setdefault("Ṡ", 2.0)
        registry[raga["id"]] = Raga(
            key=raga["id"],
            name=raga["name"],
            melakarta_info=raga.get("classification") or "",
            arohanam=_letters_from_scale(raga.get("arohanam") or "S"),
            avarohanam=_letters_from_scale(raga.get("avarohanam") or "S"),
            swara_ratios=ratios,
            allowed_swaras=tuple(raga.get("allowedSwaras") or []),
            forbid_in_ascent=tuple(raga.get("forbidInAscent") or []),
            forbid_in_descent=tuple(raga.get("forbidInDescent") or []),
            illegal_moves=tuple(tuple(pair) for pair in (raga.get("illegalMoves") or [])),
            vakra_prayogas=raga.get("vakraPrayogas"),
            bhashanga_swaras=tuple(raga.get("bhashangaSwaras") or []),
            anya_swara_prayogas=raga.get("anyaSwaraPrayogas"),
            attested_transitions=tuple(raga.get("attestedTransitions") or []),
            allow_mechanical_supplementary=bool(raga.get("allowMechanicalSupplementary", True)),
            enabled=True,
        )
    return registry or dict(RAGA_REGISTRY)


RAGA_REGISTRY = _registry_from_curriculum()


@dataclass
class Tala:
    """Represents a Carnatic rhythmic cycle."""
    name: str
    angas: List[int]
    nadai: int = 1

    @property
    def beats_per_cycle(self) -> int:
        return sum(self.angas)

    @property
    def swaras_per_cycle(self) -> int:
        return self.beats_per_cycle * self.nadai


@dataclass
class ExerciseItem:
    """Represents a single grammatically complete Carnatic practice exercise."""
    title: str
    motif_swaras: str
    pattern_type: str
    carnatic_term: str
    focus: str
    notation_lines: List[str]
    raga_id: str = "mayamalavagowla"
    beats_per_cycle: int = 8
    tala: str = "Adi Tala (4+2+2)"
    angas: List[int] = field(default_factory=lambda: [4, 2, 2])
    skill_focus: str = "Both"
    is_speed: bool = False
    violin_guidance: Dict[str, str] = field(default_factory=dict)
    supplementary: bool = True
    exercise_id: str = ""


class CarnaticSwaraGenerator:
    """
    Generates grammatically strict Carnatic violin exercises.
    Ascending lines follow arohanam; descending lines follow avarohanam.
    """

    KARVAI: str = ","

    def __init__(self, raga: Raga) -> None:
        self.raga: Raga = raga
        self.arohanam: List[str] = list(raga.arohanam)
        self.avarohanam: List[str] = list(raga.avarohanam)
        self.tara_sa: str = self._to_tara(self.arohanam[0])
        self.ascent_notes: List[str] = self.arohanam + [self.tara_sa]
        self.descent_notes: List[str] = [self.tara_sa] + [
            n for n in self.avarohanam if n != self.tara_sa
        ]
        # Combined unique ordered span used only for display.
        self.octave_notes: List[str] = list(self.ascent_notes)

    @staticmethod
    def _to_tara(swara: str) -> str:
        dotted = f"{swara[0]}\u0307{swara[1:]}"
        return unicodedata.normalize("NFC", dotted)

    def _scale_for_direction(self, descending: bool) -> List[str]:
        return self.descent_notes if descending else self.ascent_notes

    def _enumerate_grammatical_seeds(
        self,
        scale: Sequence[str],
        exact_max_leap: int,
        seed_length: int = 4,
    ) -> List[Tuple[int, ...]]:
        n_oct = len(scale)
        if n_oct < 2:
            return []
        max_leap = min(exact_max_leap, n_oct - 1)
        candidates = [
            seq
            for seq in product([0], *[range(n_oct) for _ in range(seed_length - 1)])
            if all(seq[i] != seq[i + 1] for i in range(seed_length - 1))
            and max(abs(seq[i + 1] - seq[i]) for i in range(seed_length - 1)) == max_leap
        ]
        return sorted(
            candidates,
            key=lambda s: (sum(abs(s[i + 1] - s[i]) for i in range(len(s) - 1)), max(s), s),
        )

    def _shift_chunks(self, seed: Sequence[int], scale: Sequence[str]) -> List[List[str]]:
        n_oct = len(scale)
        max_val = max(seed)
        max_shift = (n_oct - 1) - max_val
        chunks = [[scale[x + k] for x in seed] for k in range(max_shift + 1)]
        if len(chunks) % 2 == 1:
            chunks.append(list(chunks[-1]))
        return chunks

    def _descending_chunks(self, seed: Sequence[int]) -> List[List[str]]:
        """Walk the same seed contour down the raga's avarohanam, not a reversed arohanam."""
        scale = self.descent_notes
        n_oct = len(scale)
        fitted = tuple(min(x, n_oct - 1) for x in seed)
        max_shift = (n_oct - 1) - max(fitted)
        chunks: List[List[str]] = []
        for k in range(max_shift + 1):
            chunks.append([scale[x + k] for x in fitted])
        if len(chunks) % 2 == 1:
            chunks.append(list(chunks[-1]))
        return chunks

    def _format_bounded_motif_exercise(self, seed: Sequence[int], tala: Tala) -> List[str]:
        asc_chunks = self._shift_chunks(seed, self.ascent_notes)
        desc_chunks = self._descending_chunks(seed)
        lines: List[str] = []
        for chunk_list in (asc_chunks, desc_chunks):
            for i in range(0, len(chunk_list), 2):
                bar8 = chunk_list[i] + chunk_list[i + 1]
                lines.append(self._format_adi_line(bar8, tala))
        return lines

    @staticmethod
    def _format_adi_line(notes_8: List[str], tala: Tala) -> str:
        parts: List[str] = []
        cursor = 0
        for anga_len in tala.angas:
            chunk = notes_8[cursor : cursor + anga_len]
            parts.append("  ".join(chunk))
            cursor += anga_len
        return "  | ".join(parts) + "  ||"

    def _item(
        self,
        title: str,
        motif: str,
        pattern: str,
        term: str,
        focus: str,
        lines: List[str],
        tala: Tala,
        skill_focus: str = "Both",
        is_speed: bool = False,
        exercise_id: str = "",
    ) -> ExerciseItem:
        return ExerciseItem(
            title=title,
            motif_swaras=motif,
            pattern_type=pattern,
            carnatic_term=term,
            focus=focus,
            notation_lines=lines,
            raga_id=self.raga.key,
            beats_per_cycle=tala.beats_per_cycle,
            tala=f"{tala.name} Tala ({'+'.join(str(a) for a in tala.angas)})",
            angas=list(tala.angas),
            skill_focus=skill_focus,
            is_speed=is_speed,
            violin_guidance={
                "stringsAndFingers": "Use the raga's first-position frame on the Madhya Sa and Madhya Pa strings. Ṡ is the 3rd finger on the Madhya Pa string.",
                "bowDirection": "Alternate Down-bow (⊓) and Up-bow (∨) unless a slur is marked.",
                "bowRegion": "Middle half of the bow for ordinary 1st-speed work.",
                "articulation": focus,
            },
            supplementary=True,
            exercise_id=exercise_id,
        )

    def _keep_grammatical(self, items: List[ExerciseItem]) -> List[ExerciseItem]:
        kept: List[ExerciseItem] = []
        raga = self.raga.as_grammar_dict()
        for item in items:
            payload = {
                "id": item.exercise_id or item.title,
                "notation": item.notation_lines,
                "beatsPerCycle": item.beats_per_cycle,
                "angas": item.angas,
                "tala": item.tala,
            }
            if not check_exercise(payload, raga, require_madhya_sa_ending=False):
                kept.append(item)
        return kept

    def generate_bounded_motifs(self, tala: Tala) -> List[ExerciseItem]:
        descriptions: Dict[Tuple[int, ...], Tuple[str, str]] = {
            (0, 1, 0, 1): (
                "Adjacent Neighbor Oscillation (U–D–U)",
                "Rapid 1st-finger alternation without tension; strengthens left-hand agility.",
            ),
            (0, 1, 2, 1): (
                "Step-Up & Turnaround Motif (U–U–D)",
                "Classic reversal motif; builds clean finger lift and bow-change control.",
            ),
            (0, 1, 2, 3): (
                "Stepwise Linear Ascent & Descent (U–U–U)",
                "Even bow distribution across the Sa and Pa strings within one octave.",
            ),
        }
        seeds = self._enumerate_grammatical_seeds(self.ascent_notes, exact_max_leap=1, seed_length=4)
        exercises: List[ExerciseItem] = []
        for idx, seed in enumerate(seeds, start=1):
            motif_str = " – ".join(self.ascent_notes[i] for i in seed)
            p_type, focus = descriptions.get(
                seed,
                ("Stepwise Bounded Motif", "Controlled stepwise fingering strictly within one octave."),
            )
            exercises.append(
                self._item(
                    title=f"Supplementary Motif #{idx:02d}: {motif_str}",
                    motif=motif_str,
                    pattern=p_type,
                    term="Supplementary Stepwise Motifs",
                    focus=focus,
                    lines=self._format_bounded_motif_exercise(seed, tala),
                    tala=tala,
                    skill_focus="Fingering",
                    exercise_id=f"SUP-MOTIF-{self.raga.key}-{idx:02d}",
                )
            )
        return self._keep_grammatical(exercises)

    def _note(self, scale: Sequence[str], idx: int) -> Optional[str]:
        if 0 <= idx < len(scale):
            return scale[idx]
        return None

    def generate_cumulative_ceilings(self, tala: Tala) -> List[ExerciseItem]:
        """Progressive ceiling drills using the raga's own arohanam and avarohanam."""
        ascent = self.ascent_notes
        descent = self.descent_notes
        s = ascent[0]
        exercises: List[ExerciseItem] = []

        if len(ascent) == 8:
            r, g, m, p, d, n, ts = ascent[1:]
            raw = [
                (
                    "Ceiling #01: Madhyama Frame (S → M → S)",
                    f"{s} – {r} – {g} – {m}",
                    [
                        f"{s}  {r}  {g}  {m}  | {g}  {r}  | {s}  ,  ||",
                        f"{s}  {r}  {g}  {m}  | {m}  {g}  | {r}  {s}  ||",
                    ],
                ),
                (
                    "Ceiling #02: Panchama Anchor (S → P → S)",
                    f"{s} – {r} – {g} – {m} – {p}",
                    [
                        f"{s}  {r}  {g}  {m}  | {p}  ,  | {p}  ,  ||",
                        f"{s}  {r}  {g}  {m}  | {p}  {m}  | {g}  {r}  ||",
                        f"{p}  {m}  {g}  {r}  | {s}  {r}  | {g}  {m}  ||",
                        f"{p}  {m}  {g}  {r}  | {s}  ,  | {s}  ,  ||",
                    ],
                ),
                (
                    "Ceiling #03: Dhaivata Extension (S → D → S)",
                    f"{s} – {r} – {g} – {m} – {p} – {d}",
                    [
                        f"{s}  {r}  {g}  {m}  | {p}  {d}  | {p}  {m}  ||",
                        f"{g}  {r}  {s}  {r}  | {g}  {m}  | {p}  {d}  ||",
                        f"{d}  {p}  {m}  {g}  | {r}  {s}  | {r}  {g}  ||",
                        f"{d}  {p}  {m}  {g}  | {r}  ,  | {s}  ,  ||",
                    ],
                ),
                (
                    "Ceiling #04: Nishada Extension (S → N → S)",
                    f"{s} – {r} – {g} – {m} – {p} – {d} – {n}",
                    [
                        f"{s}  {r}  {g}  {m}  | {p}  {d}  | {n}  {d}  ||",
                        f"{p}  {m}  {g}  {r}  | {s}  {r}  | {g}  {m}  ||",
                        f"{s}  {r}  {g}  {m}  | {p}  {d}  | {n}  {d}  ||",
                        f"{n}  {d}  {p}  {m}  | {g}  {r}  | {s}  ,  ||",
                    ],
                ),
                (
                    "Ceiling #05: Full Cumulative Climb",
                    f"{s} → {p} → {d} → {n} → {ts} → {s}",
                    [
                        f"{s}  {r}  {g}  {m}  | {p}  ,  | {p}  ,  ||",
                        f"{s}  {r}  {g}  {m}  | {p}  {d}  | {p}  {m}  ||",
                        f"{s}  {r}  {g}  {m}  | {p}  {d}  | {n}  {d}  ||",
                        f"{s}  {r}  {g}  {m}  | {p}  {d}  | {n}  {ts}  ||",
                        f"{ts}  {n}  {d}  {p}  | {m}  {g}  | {r}  {s}  ||",
                    ],
                ),
                (
                    "Ceiling #06: Descending Tara Anchor",
                    f"{ts} → {m} → {g} → {r} → {s}",
                    [
                        f"{ts}  {n}  {d}  {p}  | {m}  ,  | {m}  ,  ||",
                        f"{ts}  {n}  {d}  {p}  | {m}  {g}  | {m}  {p}  ||",
                        f"{ts}  {n}  {d}  {p}  | {m}  {g}  | {r}  {g}  ||",
                        f"{ts}  {n}  {d}  {p}  | {m}  {g}  | {r}  {s}  ||",
                        f"{s}  {r}  {g}  {m}  | {p}  {d}  | {n}  {ts}  ||",
                    ],
                ),
            ]
            for idx, (title, motif, lines) in enumerate(raw, start=1):
                exercises.append(
                    self._item(
                        title=f"Supplementary {title}",
                        motif=motif,
                        pattern="Progressive Range Expansion",
                        term="Supplementary Sthayi Extensions",
                        focus="Progressive range expansion anchored back to Shadjam, using arohanam up and avarohanam down.",
                        lines=lines,
                        tala=tala,
                        skill_focus="Both",
                        exercise_id=f"SUP-CEIL-{self.raga.key}-{idx:02d}",
                    )
                )
            return self._keep_grammatical(exercises)

        for idx, ceil_idx in enumerate(range(1, len(ascent)), start=1):
            frame = ascent[: ceil_idx + 1]
            top = frame[-1]
            up = (frame + [self.KARVAI] * 8)[:8]
            desc_frame = [n for n in descent if n in set(frame) or (n in self.avarohanam and ascent.index(top) >= ascent.index(n) if n in ascent else True)]
            # Prefer a true avarohanam slice from the ceiling downward.
            if top in descent:
                start = descent.index(top)
                desc_frame = descent[start:]
            down = (desc_frame + [s] * 8)[:8]
            exercises.append(
                self._item(
                    title=f"Supplementary Ceiling #{idx:02d}: {s} → {top} → {s}",
                    motif=" – ".join(frame),
                    pattern="Progressive Range Expansion",
                    term="Supplementary Sthayi Extensions",
                    focus=f"Expand the working range through {top} and return through the raga avarohanam to {s}.",
                    lines=[self._format_adi_line(up, tala), self._format_adi_line(down, tala)],
                    tala=tala,
                    skill_focus="Both",
                    exercise_id=f"SUP-CEIL-{self.raga.key}-{idx:02d}",
                )
            )
        return self._keep_grammatical(exercises)

    def generate_bowing_and_kala(self, tala: Tala) -> List[ExerciseItem]:
        ascent = self.ascent_notes
        descent = self.descent_notes

        def fit8(notes: List[str]) -> List[str]:
            out = list(notes)
            while len(out) < 8:
                out.append(self.KARVAI)
            return out[:8]

        def pair_cycle(up_notes: List[str], down_notes: List[str]) -> List[str]:
            seq = list(up_notes) + list(down_notes)
            groups: List[str] = []
            i = 0
            while i < len(seq) and len(groups) < 8:
                if i + 1 < len(seq):
                    groups.append(seq[i] + seq[i + 1])
                    i += 2
                else:
                    groups.append(seq[i])
                    i += 1
            while len(groups) < 8:
                groups.append(self.KARVAI)
            return groups[:8]

        up_line = self._format_adi_line(fit8(ascent), tala)
        down_line = self._format_adi_line(fit8(descent), tala)
        second = pair_cycle(ascent, descent)

        items = [
            self._item(
                title="Supplementary Bowing #01: Separate Bows (Prathama Kala)",
                motif=" ".join(ascent),
                pattern="1 Full Bow Per Swara (⊓ / ∨)",
                term="Prathama Kala — Separate Bowing",
                focus="Use full, even bow strokes (Down ⊓, Up ∨) from frog to tip with steady tone.",
                lines=[up_line, down_line],
                tala=tala,
                skill_focus="Bowing",
                exercise_id=f"SUP-BOW-{self.raga.key}-01",
            ),
            self._item(
                title="Supplementary Bowing #02: 2-Note Slurs (Jodi Bowing)",
                motif="paired slurs",
                pattern="2 Swaras Per Bow Stroke",
                term="Jodi Bowing — Paired Legato Slurs",
                focus="Connect each pair of swaras smoothly in one bow without breaking tone during finger drops.",
                lines=[up_line, down_line],
                tala=tala,
                skill_focus="Bowing",
                exercise_id=f"SUP-BOW-{self.raga.key}-02",
            ),
            self._item(
                title="Supplementary Bowing #03: 2nd Speed Separate Bows (Dvitiya Kala)",
                motif=" ".join(second),
                pattern="2 Swaras Per Akshara (Half-Bow Strokes)",
                term="Dvitiya Kala — Separate Bows",
                focus="Compact groups with no internal space so 2nd speed occupies one akshara per pair.",
                lines=[
                    self._format_adi_line(second, tala),
                    self._format_adi_line(second, tala),
                ],
                tala=tala,
                skill_focus="Bowing",
                is_speed=True,
                exercise_id=f"SUP-BOW-{self.raga.key}-03",
            ),
        ]

        if len(ascent) == 8:
            s, r, g, m, p, d, n, ts = ascent
            items = [
                self._item(
                    title="Supplementary Bowing #01: Separate Bows (Prathama Kala)",
                    motif=f"{s} {r} {g} {m} | {p} {d} | {n} {ts}",
                    pattern="1 Full Bow Per Swara (⊓ / ∨)",
                    term="Prathama Kala — Separate Bowing",
                    focus="Use full, even bow strokes (Down ⊓, Up ∨) from frog to tip with steady tone.",
                    lines=[
                        f"{s}  {r}  {g}  {m}  | {p}  {d}  | {n}  {ts}  ||",
                        f"{ts}  {n}  {d}  {p}  | {m}  {g}  | {r}  {s}  ||",
                    ],
                    tala=tala,
                    skill_focus="Bowing",
                    exercise_id=f"SUP-BOW-{self.raga.key}-01",
                ),
                self._item(
                    title="Supplementary Bowing #02: 2-Note Slurs (Jodi Bowing)",
                    motif=f"({s} {r}) ({g} {m}) | ({p} {d}) | ({n} {ts})",
                    pattern="2 Swaras Per Bow Stroke",
                    term="Jodi Bowing — Paired Legato Slurs",
                    focus="Connect each pair of swaras smoothly in one bow without breaking tone during finger drops.",
                    lines=[
                        f"({s}  {r})  ({g}  {m})  | ({p}  {d})  | ({n}  {ts})  ||",
                        f"({ts}  {n})  ({d}  {p})  | ({m}  {g})  | ({r}  {s})  ||",
                    ],
                    tala=tala,
                    skill_focus="Bowing",
                    exercise_id=f"SUP-BOW-{self.raga.key}-02",
                ),
                self._item(
                    title="Supplementary Bowing #03: Cumulative 2-Note & 4-Note Slurs",
                    motif=f"({s} {r}) ({g} {m}) | ({p} {m}) | ({g} {r})",
                    pattern="Mixed 2-Note & 4-Note Slurs Across Bars",
                    term="Sanchara Slur Control",
                    focus="Combines 2-note slurs with 4-note slurs spanning across tala bar lines (P D | N Ṡ).",
                    lines=[
                        f"({s}  {r})  ({g}  {m})  | ({p}  {m})  | ({g}  {r})  ||",
                        f"({s}  {r}  {g}  {m})  | ({p}  {d}  | {n}  {ts})  ||",
                        f"({ts}  {n})  ({d}  {p})  | ({m}  {p})  | ({d}  {n})  ||",
                        f"({ts}  {n}  {d}  {p})  | ({m}  {g}  | {r}  {s})  ||",
                    ],
                    tala=tala,
                    skill_focus="Bowing",
                    exercise_id=f"SUP-BOW-{self.raga.key}-03",
                ),
                self._item(
                    title="Supplementary Bowing #04: 4-Note Anga Slurs",
                    motif=f"({s} {r} {g} {m}) | ({p} {d} | {n} {ts})",
                    pattern="4 Swaras Per Bow Stroke",
                    term="Anga Bowing — Half-Cycle Slurs",
                    focus="Divide bow speed evenly across 4 notes per stroke, including string crossing from M to P.",
                    lines=[
                        f"({s}  {r}  {g}  {m})  | ({p}  {d}  | {n}  {ts})  ||",
                        f"({ts}  {n}  {d}  {p})  | ({m}  {g}  | {r}  {s})  ||",
                    ],
                    tala=tala,
                    skill_focus="Bowing",
                    exercise_id=f"SUP-BOW-{self.raga.key}-04",
                ),
                self._item(
                    title="Supplementary Bowing #05: 2nd Speed Separate Bows (Dvitiya Kala)",
                    motif=f"{s}{r} {g}{m} {p}{d} {n}{ts} | {ts}{n} {d}{p} | {m}{g} {r}{s}",
                    pattern="2 Swaras Per Akshara (Half-Bow Strokes)",
                    term="Dvitiya Kala — Separate Bows",
                    focus="Completes full Arohanam and Avarohanam in one 8-beat cycle using compact 2nd-speed groups.",
                    lines=[
                        f"{s}{r}  {g}{m}  {p}{d}  {n}{ts}  | {ts}{n}  {d}{p}  | {m}{g}  {r}{s}  ||",
                        f"{s}{r}  {g}{m}  {p}{d}  {n}{ts}  | {ts}{n}  {d}{p}  | {m}{g}  {r}{s}  ||",
                    ],
                    tala=tala,
                    skill_focus="Bowing",
                    is_speed=True,
                    exercise_id=f"SUP-BOW-{self.raga.key}-05",
                ),
                self._item(
                    title="Supplementary Bowing #06: 2nd Speed 2-Note Slurs",
                    motif=f"({s}{r}) ({g}{m}) ({p}{d}) ({n}{ts})",
                    pattern="Dvitiya Kala with Jodi Slurs",
                    term="Dvitiya Kala — Paired Slurs",
                    focus="One bow stroke per akshara beat; builds fluidity for fast-tempo kriti passages.",
                    lines=[
                        f"({s}{r})  ({g}{m})  ({p}{d})  ({n}{ts})  | ({ts}{n})  ({d}{p})  | ({m}{g})  ({r}{s})  ||",
                        f"({s}{r})  ({g}{m})  ({p}{d})  ({n}{ts})  | ({ts}{n})  ({d}{p})  | ({m}{g})  ({r}{s})  ||",
                    ],
                    tala=tala,
                    skill_focus="Bowing",
                    is_speed=True,
                    exercise_id=f"SUP-BOW-{self.raga.key}-06",
                ),
                self._item(
                    title="Supplementary Bowing #07: 2nd Speed 4-Note Slurs",
                    motif=f"({s}{r}{g}{m}) ({p}{d}{n}{ts})",
                    pattern="Dvitiya Kala with 4-Note Slurs",
                    term="Dvitiya Kala — 4-Swara Slurs",
                    focus="Plays the entire Arohanam in 2 bows and Avarohanam in 2 bows.",
                    lines=[
                        f"({s}{r}  {g}{m})  ({p}{d}  {n}{ts})  | ({ts}{n}  {d}{p})  | ({m}{g}  {r}{s})  ||",
                        f"({s}{r}  {g}{m})  ({p}{d}  {n}{ts})  | ({ts}{n}  {d}{p})  | ({m}{g}  {r}{s})  ||",
                    ],
                    tala=tala,
                    skill_focus="Bowing",
                    is_speed=True,
                    exercise_id=f"SUP-BOW-{self.raga.key}-07",
                ),
            ]
        return self._keep_grammatical(items)

    @staticmethod
    def _classify_third_motif(seed: Sequence[int]) -> Tuple[str, str]:
        steps = [seed[i + 1] - seed[i] for i in range(len(seed) - 1)]
        abs_steps = [abs(s) for s in steps]
        contour = "-".join("U" if s > 0 else "D" for s in steps)
        num_skips = sum(1 for s in abs_steps if s == 2)
        if contour == "U-U-U":
            return (
                f"Ascending Single-Skip Scale ({num_skips} Third{'s' if num_skips > 1 else ''})",
                "Trains clean skip spacing without sliding out of tune on upward string crossings.",
            )
        if contour == "U-D-U":
            return (
                "Alternating Skip Zig-Zag (Up–Down–Up)",
                "Interleaves ascending skips and steps across adjacent strings; builds bow-crossing agility.",
            )
        if contour == "U-U-D":
            return (
                "Rise-and-Turn Vakra Skip (Up–Up–Down)",
                "Climbs with a skip and resolves downward; sharpens pitch memory on downward finger drops.",
            )
        return (
            "Skip-and-Cascade Vakra (Up–Down–Down)",
            "Leaps up a skip and steps down cleanly back toward the anchor finger.",
        )

    def generate_bounded_thirds(self, tala: Tala) -> List[ExerciseItem]:
        seeds = self._enumerate_grammatical_seeds(self.ascent_notes, exact_max_leap=2, seed_length=4)
        exercises: List[ExerciseItem] = []
        for idx, seed in enumerate(seeds, start=1):
            motif_str = " – ".join(self.ascent_notes[i] for i in seed)
            p_type, focus = self._classify_third_motif(seed)
            exercises.append(
                self._item(
                    title=f"Supplementary Skip #{idx:02d}: {motif_str}",
                    motif=motif_str,
                    pattern=p_type,
                    term="Supplementary Single-Skip Motifs (Leap ≤ 2)",
                    focus=focus,
                    lines=self._format_bounded_motif_exercise(seed, tala),
                    tala=tala,
                    skill_focus="Fingering",
                    exercise_id=f"SUP-SKIP-{self.raga.key}-{idx:02d}",
                )
            )
        return self._keep_grammatical(exercises)

    def generate_directional_drills(self, tala: Tala) -> List[ExerciseItem]:
        """Grammar-safe ascent/descent drills for vakra, audava, and bhashanga ragas."""
        ascent = self.ascent_notes
        descent = self.descent_notes
        s = ascent[0]
        up = (ascent + [self.KARVAI] * 8)[:8]
        down = (descent + [s] * 8)[:8]
        lines = [
            self._format_adi_line(up, tala),
            self._format_adi_line(down, tala),
        ]
        # If descent is longer than 8, keep a second descent line that still closes on S.
        if len(descent) > 8:
            extra = (descent[-8:] + [s] * 8)[:8]
            extra[-1] = s
            lines.append(self._format_adi_line(extra, tala))
        item = self._item(
            title=f"Supplementary {self.raga.name} Arohana–Avarohana",
            motif=f"{' '.join(ascent)} / {' '.join(descent)}",
            pattern="Directional Scale Drill",
            term="Supplementary Raga Grammar",
            focus="Climb on the arohanam and descend on the avarohanam so varja and directional swaras stay legal.",
            lines=lines,
            tala=tala,
            skill_focus="Both",
            exercise_id=f"SUP-DIR-{self.raga.key}-01",
        )
        return self._keep_grammatical([item])

    def generate_all_supplementary(self, tala: Tala) -> Dict[str, List[ExerciseItem]]:
        empty = {
            "bounded_motifs": [],
            "cumulative_ceilings": [],
            "bowing_and_kala": [],
            "bounded_thirds": [],
        }
        if not self.raga.allow_mechanical_supplementary:
            return empty
        motifs = self.generate_bounded_motifs(tala)
        thirds = self.generate_bounded_thirds(tala)
        directional = self.generate_directional_drills(tala)
        if not motifs:
            motifs = directional
        generated = {
            "bounded_motifs": motifs,
            "cumulative_ceilings": self.generate_cumulative_ceilings(tala),
            "bowing_and_kala": self.generate_bowing_and_kala(tala),
            "bounded_thirds": thirds or directional,
        }
        # Drop any generated line that fails the raga's full grammar, including vakra rules.
        cleaned: Dict[str, List[ExerciseItem]] = {}
        for key, items in generated.items():
            cleaned[key] = self._keep_grammatical(items)
        return cleaned
