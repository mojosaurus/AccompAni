import json
import unittest
from pathlib import Path

from helpers.grammar import check_exercise, check_exercises
from helpers.markdown_exporter import load_curriculum
from helpers.swara_generator import CarnaticSwaraGenerator, RAGA_REGISTRY, Tala

ROOT = Path(__file__).resolve().parent.parent
CATALOG_PATH = ROOT / "output" / "catalog.json"


class CurriculumGrammarTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.curriculum = load_curriculum()
        cls.raga_map = {r["id"]: r for r in cls.curriculum["ragas"]}

    def test_curriculum_has_62_exercises(self) -> None:
        self.assertEqual(len(self.curriculum["exercises"]), 62)
        self.assertEqual(self.curriculum["tuning"], ".S – .P – S – P")

    def test_every_curriculum_exercise_obeys_grammar_and_tala(self) -> None:
        errors = check_exercises(
            self.curriculum["exercises"],
            self.curriculum["ragas"],
            require_madhya_sa_ending=True,
        )
        self.assertEqual(errors, [])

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


class CatalogTests(unittest.TestCase):
    def test_catalog_contains_curriculum_and_supplementary(self) -> None:
        self.assertTrue(CATALOG_PATH.exists(), "Run python main.py --generate-only first")
        catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        curriculum = [ex for ex in catalog["exercises"] if not ex.get("supplementary")]
        supplementary = [ex for ex in catalog["exercises"] if ex.get("supplementary")]
        self.assertEqual(len(curriculum), 62)
        self.assertGreater(len(supplementary), 0)
        errors = check_exercises(catalog["exercises"], catalog["ragas"], require_madhya_sa_ending=False)
        # Curriculum endings are checked separately; catalog-wide grammar still applies.
        curriculum_errors = check_exercises(curriculum, catalog["ragas"], require_madhya_sa_ending=True)
        self.assertEqual(curriculum_errors, [])
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
