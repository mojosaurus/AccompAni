import json
from pathlib import Path
from typing import Dict, List

from .grammar import TALA_ANGAS
from .swara_generator import CarnaticSwaraGenerator, ExerciseItem, RAGA_REGISTRY, Tala

ROOT_DIR = Path(__file__).resolve().parent.parent
CURRICULUM_PATH = ROOT_DIR / "data" / "curriculum.json"
CURRICULA_DIR = ROOT_DIR / "data" / "curricula"

LEVEL_META = {
    0: ("Open Strings & Bow Basics", "Karvai, string crossing, and first-position placement."),
    1: ("Sarali Varisai", "The 14 standard Sarali Varisai in Mayamalavagowla."),
    2: ("Janta Varisai", "Doubled-note sphuritam drills, including the extended karvai set."),
    3: ("Sthayi Extensions", "Mandra and melsthayi work on the Sa–Pa–Sa–Pa violin."),
    4: ("Dhatu Varisai", "Skips, zigzags, and string-crossing pivots."),
    5: ("Sapta Tala Alankarams", "Eka, Rupaka, Triputa, and Matya alankarams."),
    6: ("Janya Ragas", "Grammar-strict Mohanam, Hamsadhwani, Malahari, and Bilahari."),
    7: ("Gamaka & Phrasing", "Jaru, kampita, and slurred sanchara."),
    8: ("Speed Building", "Tri-kala ladders and agility drills."),
}

RAGA_LEVEL_OVERRIDES = {
    "shankarabharanam": {
        0: ("Finger Placement & Intonation", "Open-string alignment and first-position hand frames."),
        1: ("Sarali Varisai", "The 14 standard Sarali Varisai in Shankarabharanam."),
        2: ("Janta Varisai", "Doubled-note sphuritam drills in Shankarabharanam."),
        3: ("Sthayi Extensions", "Mandra and melsthayi work on the Sa–Pa–Sa–Pa violin."),
        4: ("Dhatu Varisai", "Skips, zigzags, and string-crossing pivots."),
        5: ("Alankaram", "Sapta tala, yati, and elaborate alankarams."),
        7: ("Gamaka & Phrasing", "Plain G3/N3, svastana gamaka, and slurred sanchara."),
        8: ("Speed Building", "Tri-kala ladders and agility drills."),
    },
}


def _scale_text(value) -> str:
    if isinstance(value, list):
        return " ".join(str(part) for part in value)
    return str(value or "")


def _level_title_from_exercise(ex: dict) -> str:
    level = str(ex.get("level") or "")
    if ":" in level:
        return level.split(":", 1)[1].strip()
    return level


def _raga_levels(raga_id: str, exercises: List[dict]) -> List[dict]:
    seen = []
    by_num = {}
    for ex in exercises:
        if ex.get("ragaId") != raga_id:
            continue
        level_num = int(ex.get("levelNum", 0))
        if level_num not in by_num:
            seen.append(level_num)
            default_title, default_desc = LEVEL_META.get(level_num, (f"Level {level_num}", ""))
            by_num[level_num] = {
                "levelNum": level_num,
                "title": _level_title_from_exercise(ex) or default_title,
                "description": default_desc,
            }
    overrides = RAGA_LEVEL_OVERRIDES.get(raga_id) or {}
    levels = []
    for level_num in seen:
        item = dict(by_num[level_num])
        if level_num in overrides:
            item["title"], item["description"] = overrides[level_num]
        levels.append(item)
    return levels


def load_raga_curriculum_files() -> List[dict]:
    if not CURRICULA_DIR.exists():
        return []
    loaded = []
    for path in sorted(CURRICULA_DIR.glob("*.json")):
        loaded.append(json.loads(path.read_text(encoding="utf-8")))
    return loaded


def load_curriculum() -> dict:
    base = json.loads(CURRICULUM_PATH.read_text(encoding="utf-8"))
    exercises = list(base.get("exercises") or [])
    ragas = [dict(raga) for raga in (base.get("ragas") or [])]
    raga_index = {raga["id"]: idx for idx, raga in enumerate(ragas)}
    dedicated = []

    for curriculum in load_raga_curriculum_files():
        raga_info = dict(curriculum.get("raga") or {})
        raga_id = raga_info.get("id")
        if not raga_id:
            continue
        dedicated.append(raga_id)
        exercises = [ex for ex in exercises if ex.get("ragaId") != raga_id]
        for order, ex in enumerate(curriculum.get("exercises") or [], start=1):
            item = dict(ex)
            item["ragaId"] = item.get("ragaId") or raga_id
            item.setdefault("order", order)
            exercises.append(item)

        merged = dict(ragas[raga_index[raga_id]]) if raga_id in raga_index else {"id": raga_id}
        if raga_info.get("name"):
            merged["name"] = str(raga_info["name"]).split(" (")[0]
        if raga_info.get("melakarta") and not merged.get("classification"):
            merged["classification"] = f"{raga_info['melakarta']}th Melakarta"
        if raga_info.get("arohanam"):
            merged["arohanam"] = _scale_text(raga_info["arohanam"])
        if raga_info.get("avarohanam"):
            merged["avarohanam"] = _scale_text(raga_info["avarohanam"])
        for key in ("jivaSwaras", "nyasaSwaras", "characteristicPrayogas", "avoidances"):
            if key in raga_info:
                merged[key] = raga_info[key]
        if curriculum.get("sources"):
            merged["sources"] = list(curriculum["sources"])
        merged["curriculumFile"] = f"data/curricula/{raga_id}.json"
        merged["dedicatedCurriculum"] = True
        if raga_id in raga_index:
            ragas[raga_index[raga_id]] = merged
        else:
            raga_index[raga_id] = len(ragas)
            ragas.append(merged)

    for raga in ragas:
        raga["levels"] = _raga_levels(raga["id"], exercises)
        raga.setdefault("dedicatedCurriculum", False)

    base["ragas"] = ragas
    base["exercises"] = exercises
    base["dedicatedCurriculumRagas"] = dedicated
    if base.get("verificationSummary"):
        summary = dict(base["verificationSummary"])
        summary["exercises"] = len(exercises)
        base["verificationSummary"] = summary
    return base


def _exercise_from_curriculum(ex: dict) -> dict:
    guidance = ex.get("violinGuidance") or {}
    tala = ex.get("tala") or "Adi Tala (4+2+2)"
    title = ex["title"]
    if not str(ex["id"]).startswith("SH-") and not str(title).startswith(f"{ex['id']}."):
        title = f"{ex['id']}. {title}"
    payload = {
        "id": ex["id"],
        "title": title,
        "levelNum": ex.get("levelNum", 0),
        "level": ex.get("level", ""),
        "ragaId": ex["ragaId"],
        "tala": tala,
        "angas": list(ex.get("angas") or TALA_ANGAS.get(tala, [4, 2, 2])),
        "beatsPerCycle": ex.get("beatsPerCycle", 8),
        "kala": ex.get("kala", "1st"),
        "focus": ex.get("focus", "Both"),
        "isSpeed": bool(ex.get("isSpeed")),
        "violinGuidance": guidance,
        "notation": list(ex.get("notation") or []),
        "supplementary": False,
        "order": ex.get("order", 0),
    }
    if ex.get("origin"):
        payload["origin"] = ex["origin"]
    if ex.get("source"):
        payload["source"] = ex["source"]
    if ex.get("variableLineBeats"):
        payload["variableLineBeats"] = list(ex["variableLineBeats"])
    return payload


def _exercise_from_item(item: ExerciseItem, module_id: str) -> dict:
    return {
        "id": item.exercise_id or item.title,
        "title": item.title,
        "levelNum": 9,
        "level": "Supplementary Practice",
        "ragaId": item.raga_id,
        "tala": item.tala,
        "angas": list(item.angas),
        "beatsPerCycle": item.beats_per_cycle,
        "kala": "2nd" if item.is_speed else "1st",
        "focus": item.skill_focus,
        "isSpeed": item.is_speed,
        "violinGuidance": item.violin_guidance,
        "notation": list(item.notation_lines),
        "supplementary": True,
        "moduleId": module_id,
        "motifSwaras": item.motif_swaras,
        "patternType": item.pattern_type,
        "carnaticTerm": item.carnatic_term,
        "practiceFocus": item.focus,
        "order": 1000,
    }


def render_exercise_markdown(exercise: dict, raga_name: str) -> List[str]:
    g = exercise.get("violinGuidance") or {}
    lines = [
        f"## {exercise['title']}",
        "",
        f"- **Raga:** {raga_name}",
        f"- **Tala:** {exercise.get('tala', '')}",
        f"- **Kala:** {exercise.get('kala', '')}",
        f"- **Focus:** {exercise.get('focus', '')}",
        f"- **Speed Drill:** {'Yes' if exercise.get('isSpeed') else 'No'}",
    ]
    if exercise.get("origin"):
        lines.append(f"- **Origin:** {exercise['origin']}")
    if exercise.get("source"):
        lines.append(f"- **Source:** {exercise['source']}")
    lines.extend([
        f"- **Strings & Fingers:** {g.get('stringsAndFingers', '')}",
        f"- **Bow Direction:** {g.get('bowDirection', '')}",
        f"- **Bow Region:** {g.get('bowRegion', '')}",
        f"- **Articulation:** {g.get('articulation', '')}",
        "",
        "```text",
        *exercise.get("notation", []),
        "```",
        "",
        "---",
        "",
    ])
    return lines


def render_book(title: str, subtitle: str, exercises: List[dict], raga_lookup: dict) -> str:
    lines = [f"# {title}", "", f"> {subtitle}", "", f"- **Total Exercises:** {len(exercises)}", "", "---", ""]
    for ex in exercises:
        raga_name = raga_lookup.get(ex["ragaId"], ex["ragaId"])
        lines.extend(render_exercise_markdown(ex, raga_name))
    return "\n".join(lines).rstrip() + "\n"


def export_all_markdown_books(
    generator: CarnaticSwaraGenerator | None = None,
    tala: Tala | None = None,
    output_dir: Path = Path("output"),
) -> Dict[str, Path]:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    tala = tala or Tala(name="Adi", angas=[4, 2, 2], nadai=1)
    curriculum = load_curriculum()
    raga_lookup = {r["id"]: r["name"] for r in curriculum["ragas"]}

    catalog_exercises = [_exercise_from_curriculum(ex) for ex in curriculum["exercises"]]
    dedicated = set(curriculum.get("dedicatedCurriculumRagas") or [])
    exported: Dict[str, Path] = {}
    modules: List[dict] = []

    for level_num, (title, subtitle) in LEVEL_META.items():
        level_exercises = [ex for ex in catalog_exercises if ex["levelNum"] == level_num]
        filename = f"level_{level_num}.md"
        path = output_dir / filename
        path.write_text(
            render_book(f"Level {level_num}: {title}", subtitle, level_exercises, raga_lookup),
            encoding="utf-8",
        )
        exported[f"level_{level_num}"] = path
        modules.append(
            {
                "id": f"level_{level_num}",
                "number": f"{level_num:02d}",
                "title": title,
                "carnatic_name": f"Level {level_num}",
                "description": subtitle,
                "accent": "#2d89ef",
                "exercise_count": len(level_exercises),
                "levelNum": level_num,
                "files": {"all": f"output/{filename}"},
            }
        )

    supplementary_modules = [
        ("bounded_motifs", "Supplementary Stepwise Motifs", "Existing stepwise motifs, kept as extra practice and labeled supplementary."),
        ("cumulative_ceilings", "Supplementary Sthayi Extensions", "Existing ceiling drills, regenerated with arohanam/avarohanam and kept as extra practice."),
        ("bowing_and_kala", "Supplementary Bowing & Kala", "Existing bowing and 2nd-speed drills, with compact 2nd-speed groups so playback stays in tala."),
        ("bounded_thirds", "Supplementary Single-Skip Motifs", "Existing leap-2 motifs, kept as extra practice rather than mixed into Sarali."),
    ]

    for module_id, title, subtitle in supplementary_modules:
        module_exercises: List[dict] = []
        files = {}
        for raga_key, raga in RAGA_REGISTRY.items():
            stale_path = output_dir / f"{module_id}_{raga_key}.md"
            if not raga.enabled or raga_key in dedicated:
                if stale_path.exists():
                    stale_path.unlink()
                continue
            gen = CarnaticSwaraGenerator(raga)
            items = gen.generate_all_supplementary(tala)[module_id]
            rendered = [_exercise_from_item(item, module_id) for item in items]
            module_exercises.extend(rendered)
            filename = f"{module_id}_{raga_key}.md"
            path = output_dir / filename
            path.write_text(render_book(title, subtitle, rendered, raga_lookup), encoding="utf-8")
            files[raga_key] = f"output/{filename}"
            exported[f"{module_id}_{raga_key}"] = path
        catalog_exercises.extend(module_exercises)
        modules.append(
            {
                "id": module_id,
                "number": "S",
                "title": title,
                "carnatic_name": "Supplementary Practice",
                "description": subtitle,
                "accent": "#da532c",
                "exercise_count": len(module_exercises),
                "levelNum": 9,
                "files": files,
            }
        )

    catalog = {
        "project": "Project AccompAni",
        "tuning": curriculum.get("tuning"),
        "tuningNote": curriculum.get("tuningNote"),
        "raga_default": "mayamalavagowla",
        "ragas": curriculum["ragas"],
        "dedicatedCurriculumRagas": list(curriculum.get("dedicatedCurriculumRagas") or []),
        "speedBuildingMethod": curriculum.get("speedBuildingMethod", []),
        "modules": modules,
        "exercises": catalog_exercises,
    }
    catalog_path = output_dir / "catalog.json"
    catalog_path.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    exported["catalog"] = catalog_path

    manifest = {
        "project": "Project AccompAni",
        "raga_default": "mayamalavagowla",
        "tuning": curriculum.get("tuning"),
        "modules": modules,
        "catalog": "output/catalog.json",
    }
    manifest_path = output_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    exported["manifest"] = manifest_path

    # Remove obsolete single-raga books from the first release if they are regenerated under new names.
    for stale in ("bounded_motifs.md", "cumulative_ceilings.md", "bowing_and_kala.md", "bounded_thirds.md"):
        stale_path = output_dir / stale
        if stale_path.exists():
            stale_path.unlink()

    return exported
