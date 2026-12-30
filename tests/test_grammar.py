import json
import unittest
from pathlib import Path

from helpers.grammar import check_exercise, check_exercises
from helpers.markdown_exporter import export_all_markdown_books, load_curriculum
from helpers.swara_generator import CarnaticSwaraGenerator, RAGA_REGISTRY, Tala

ROOT = Path(__file__).resolve().parent.parent
CATALOG_PATH = ROOT / "output" / "catalog.json"
SH_CURRICULUM_PATH = ROOT / "data" / "curricula" / "shankarabharanam.json"

OLD_GRADED_SHANKARABHARANAM = ["L3-04", "L4-03", "L4-04", "L5-04", "L7-03", "L8-02", "L8-03"]
OLD_SUPPLEMENTARY_SHANKARABHARANAM = (
    [f"SUP-MOTIF-shankarabharanam-{i:02d}" for i in range(1, 4)]
    + [f"SUP-CEIL-shankarabharanam-{i:02d}" for i in range(1, 7)]
    + [f"SUP-BOW-shankarabharanam-{i:02d}" for i in range(1, 8)]
    + [f"SUP-SKIP-shankarabharanam-{i:02d}" for i in range(1, 21)]
)


class CurriculumGrammarTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.curriculum = load_curriculum()
        cls.raga_map = {r["id"]: r for r in cls.curriculum["ragas"]}
        cls.approved = json.loads(SH_CURRICULUM_PATH.read_text(encoding="utf-8"))

    def test_curriculum_has_merged_shankarabharanam_set(self) -> None:
        exercises = self.curriculum["exercises"]
        self.assertEqual(len(exercises), 126)
        self.assertEqual(self.curriculum["tuning"], ".S – .P – S – P")
        shankarabharanam = [ex for ex in exercises if ex["ragaId"] == "shankarabharanam"]
        self.assertEqual(len(shankarabharanam), 71)
        self.assertEqual([ex["id"] for ex in shankarabharanam], [ex["id"] for ex in self.approved["exercises"]])
        self.assertEqual(
            [ex["notation"] for ex in shankarabharanam],
            [ex["notation"] for ex in self.approved["exercises"]],
        )

    def test_old_shankarabharanam_graded_exercises_are_removed(self) -> None:
        ids = {ex["id"] for ex in self.curriculum["exercises"]}
        for old_id in OLD_GRADED_SHANKARABHARANAM:
            self.assertNotIn(old_id, ids)

    def test_every_curriculum_exercise_obeys_grammar_and_tala(self) -> None:
        others = [ex for ex in self.curriculum["exercises"] if ex["ragaId"] != "shankarabharanam"]
        shankarabharanam = [ex for ex in self.curriculum["exercises"] if ex["ragaId"] == "shankarabharanam"]
        other_errors = check_exercises(others, self.curriculum["ragas"], require_madhya_sa_ending=True)
        sh_errors = check_exercises(shankarabharanam, self.curriculum["ragas"], require_madhya_sa_ending=False)
        self.assertEqual(other_errors, [])
        self.assertEqual(sh_errors, [])

    def test_shankarabharanam_endings_except_open_pa_placement(self) -> None:
        raga = self.raga_map["shankarabharanam"]
        for exercise in self.curriculum["exercises"]:
            if exercise["ragaId"] != "shankarabharanam":
                continue
            errors = check_exercise(exercise, raga, require_madhya_sa_ending=True)
            if exercise["id"] == "SH-L0-03":
                self.assertTrue(any("ends on P" in err for err in errors), errors)
            else:
                self.assertEqual(errors, [], msg=exercise["id"])

    def test_variable_length_yati_lines(self) -> None:
        by_id = {ex["id"]: ex for ex in self.curriculum["exercises"]}
        expanding = by_id["SH-L5-09"]
        contracting = by_id["SH-L5-10"]
        self.assertEqual(expanding["variableLineBeats"], [3, 4, 5, 6, 7, 8, 3, 4, 5, 6, 7, 8])
        self.assertEqual(contracting["variableLineBeats"], [8, 7, 6, 5, 4, 3, 4])
        raga = self.raga_map["shankarabharanam"]
        self.assertEqual(check_exercise(expanding, raga), [])
        self.assertEqual(check_exercise(contracting, raga), [])

    def test_shankarabharanam_level_5_is_named_alankaram(self) -> None:
        raga = self.raga_map["shankarabharanam"]
        level_5 = next(level for level in raga["levels"] if level["levelNum"] == 5)
        self.assertEqual(level_5["title"], "Alankaram")
        self.assertEqual([level["levelNum"] for level in raga["levels"]], [0, 1, 2, 3, 4, 5, 7, 8])

    def test_l0_open_string_drills_use_sa_pa_sa_pa(self) -> None:
        by_id = {ex["id"]: ex for ex in self.curriculum["exercises"]}
        l0_01 = " ".join(by_id["L0-01"]["notation"])
        l0_02 = " ".join(by_id["L0-02"]["notation"])
        self.assertIn(".S", l0_01)
        self.assertIn(".P", l0_01)
        self.assertNotIn("Ṡ", l0_01)
        self.assertIn(".S", l0_02)
        self.assertNotIn("Ṡ", l0_02)
        self.assertIn(".S – .P – S – P", by_id["L0-02"]["title"])
        sh_l0 = " ".join(by_id["SH-L0-01"]["notation"])
        self.assertIn(".S", sh_l0)
        self.assertIn(".P", sh_l0)


class GeneratedOutputTests(unittest.TestCase):
    def test_generator_output_is_grammatical_for_every_raga(self) -> None:
        tala = Tala(name="Adi", angas=[4, 2, 2], nadai=1)
        for raga in RAGA_REGISTRY.values():
            gen = CarnaticSwaraGenerator(raga)
            modules = gen.generate_all_supplementary(tala)
            produced = 0
            for items in modules.values():
                for item in items:
                    produced += 1
                    errors = check_exercise(
                        {
                            "id": item.exercise_id,
                            "notation": item.notation_lines,
                            "beatsPerCycle": item.beats_per_cycle,
                            "angas": item.angas,
                        },
                        raga.as_grammar_dict(),
                    )
                    self.assertEqual(errors, [], msg=f"{raga.key} {item.exercise_id}: {errors}")
            self.assertGreater(produced, 0, msg=f"{raga.key} produced no supplementary exercises")

    def test_second_speed_groups_are_compact(self) -> None:
        gen = CarnaticSwaraGenerator(RAGA_REGISTRY["shankarabharanam"])
        bowing = gen.generate_bowing_and_kala(Tala(name="Adi", angas=[4, 2, 2]))
        second = next(item for item in bowing if "2nd Speed Separate" in item.title)
        line = second.notation_lines[0]
        self.assertIn("SR", line)
        self.assertNotIn("S R  G M", line)
        tokens = []
        for anga in line.replace("||", "").split("|"):
            tokens.extend(anga.split())
        self.assertEqual(len(tokens), 8)

    def test_regeneration_does_not_restore_shankarabharanam_supplementary(self) -> None:
        export_all_markdown_books(output_dir=ROOT / "output")
        catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        ids = {ex["id"] for ex in catalog["exercises"]}
        for old_id in OLD_SUPPLEMENTARY_SHANKARABHARANAM:
            self.assertNotIn(old_id, ids)
        leftover = [
            ex["id"]
            for ex in catalog["exercises"]
            if ex.get("supplementary") and ex.get("ragaId") == "shankarabharanam"
        ]
        self.assertEqual(leftover, [])
        for stale in (
            "bounded_motifs_shankarabharanam.md",
            "cumulative_ceilings_shankarabharanam.md",
            "bowing_and_kala_shankarabharanam.md",
            "bounded_thirds_shankarabharanam.md",
        ):
            self.assertFalse((ROOT / "output" / stale).exists(), stale)


class CatalogTests(unittest.TestCase):
    def test_catalog_contains_curriculum_and_supplementary(self) -> None:
        self.assertTrue(CATALOG_PATH.exists(), "Run python main.py --generate-only first")
        catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        curriculum = [ex for ex in catalog["exercises"] if not ex.get("supplementary")]
        supplementary = [ex for ex in catalog["exercises"] if ex.get("supplementary")]
        self.assertEqual(len(curriculum), 126)
        self.assertEqual(len(supplementary), 118)
        self.assertGreater(len(supplementary), 0)
        self.assertFalse(any(ex.get("ragaId") == "shankarabharanam" for ex in supplementary))
        other_ragas = {ex["ragaId"] for ex in supplementary}
        self.assertEqual(
            other_ragas,
            {"mayamalavagowla", "mohanam", "hamsadhwani", "malahari", "bilahari"},
        )
        errors = check_exercises(catalog["exercises"], catalog["ragas"], require_madhya_sa_ending=False)
        others = [ex for ex in curriculum if ex["ragaId"] != "shankarabharanam"]
        curriculum_errors = check_exercises(others, catalog["ragas"], require_madhya_sa_ending=True)
        sh_errors = check_exercises(
            [ex for ex in curriculum if ex["ragaId"] == "shankarabharanam"],
            catalog["ragas"],
            require_madhya_sa_ending=False,
        )
        self.assertEqual(curriculum_errors, [])
        self.assertEqual(sh_errors, [])
        self.assertEqual(errors, [])

        origins = {ex.get("origin") for ex in curriculum if ex["ragaId"] == "shankarabharanam"}
        self.assertEqual(origins, {"Traditional", "Newly Composed"})
        sourced = [ex for ex in curriculum if ex["id"] == "SH-L1-01"][0]
        self.assertEqual(sourced["origin"], "Traditional")
        self.assertTrue(sourced.get("source"))


if __name__ == "__main__":
    unittest.main()
