import json
from pathlib import Path
from typing import Dict, List

from .grammar import TALA_ANGAS
from .swara_generator import CarnaticSwaraGenerator, ExerciseItem, RAGA_REGISTRY, Tala

ROOT_DIR = Path(__file__).resolve().parent.parent
CURRICULUM_PATH = ROOT_DIR / "data" / "curriculum.json"

LEVEL_META = {
    0: ("Finger Placement & Bow Basics", "Open strings, first-position placement, and each raga's own finger frame."),
    1: ("Sarali-style Varisai", "Stepwise and phrase-based scale work in the selected raga."),
    2: ("Janta Varisai", "Doubled-note drills adapted to each raga's grammar."),
    3: ("Sthayi Extensions", "Mandra and melsthayi work on the Sa–Pa–Sa–Pa violin."),
    4: ("Dhatu Varisai", "Skips, zigzags, and string-crossing pivots."),
    5: ("Alankaram", "Alankarams ordered from simplest to most complex, including sapta talas, yati, and elaborate multi-cycle patterns."),
    7: ("Gamaka & Phrasing", "Jaru, kampita, and characteristic raga sanchara."),
    8: ("Speed Building", "Tri-kala ladders and agility drills."),
}


def load_curriculum() -> dict:
    return json.loads(CURRICULUM_PATH.read_text(encoding="utf-8"))


def _exercise_from_curriculum(ex: dict) -> dict:
    guidance = ex.get("violinGuidance") or {}
    tala = ex.get("tala") or "Adi Tala (4+2+2)"
    return {
        "id": ex["id"],
        "title": f"{ex['id']}. {ex['title']}",
        "levelNum": ex.get("levelNum", 0),
        "level": ex.get("level", ""),
        "ragaId": ex["ragaId"],
        "tala": tala,
        "angas": TALA_ANGAS.get(tala, [4, 2, 2]),
        "beatsPerCycle": ex.get("beatsPerCycle", 8),
        "kala": ex.get("kala", "1st"),
        "focus": ex.get("focus", "Both"),
        "isSpeed": bool(ex.get("isSpeed")),
        "violinGuidance": guidance,
        "notation": list(ex.get("notation") or []),
        "supplementary": False,
        "order": ex.get("order", 0),
    }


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
    ]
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
            if not raga.enabled or not raga.allow_mechanical_supplementary:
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
        "omittedRagas": curriculum.get("omittedRagas", []),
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

    # Remove obsolete single-raga books and the folded janya level.
    for stale in ("bounded_motifs.md", "cumulative_ceilings.md", "bowing_and_kala.md", "bounded_thirds.md", "level_6.md"):
        stale_path = output_dir / stale
        if stale_path.exists():
            stale_path.unlink()
    for stale_path in output_dir.glob("*_*.md"):
        raga_key = stale_path.stem.split("_")[-1]
        raga = RAGA_REGISTRY.get(raga_key)
        if raga and not raga.allow_mechanical_supplementary:
            stale_path.unlink()

    return exported
