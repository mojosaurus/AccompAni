import json
import unittest
from pathlib import Path

from helpers.grammar import (
    check_exercise,
    check_exercises,
    duplicate_notation_issues,
    level_content_issues,
    octave_continuity_issues,
    padding_issues,
    repetition_issues,
)
from helpers.markdown_exporter import load_curriculum
from helpers.swara_generator import CarnaticSwaraGenerator, RAGA_REGISTRY, Tala

ROOT = Path(__file__).resolve().parent.parent
CATALOG_PATH = ROOT / "output" / "catalog.json"

REQUIRED_LEVELS = {0, 1, 2, 3, 4, 5, 7, 8}
COVERED_RAGAS = {
    "mayamalavagowla",
    "shankarabharanam",
    "mohanam",
    "hamsadhwani",
    "bilahari",
    "arabhi",
    "devagandhari",
    "kedaram",
    "begada",
    "atana",
    "shuddhasaveri",
    "kadanakutuhalam",
    "nalinakanti",
    "garudadhwani",
    "niroshta",
}
VAKRA_OR_PHRASE_RAGAS = {
    "devagandhari",
    "kedaram",
    "begada",
    "atana",
    "kadanakutuhalam",
    "nalinakanti",
}


class CurriculumGrammarTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.curriculum = load_curriculum()
        cls.raga_map = {r["id"]: r for r in cls.curriculum["ragas"]}

    def test_curriculum_covers_required_ragas(self) -> None:
        self.assertEqual(self.curriculum["tuning"], ".S – .P – S – P")
        self.assertTrue(COVERED_RAGAS.issubset(self.raga_map))
        self.assertIn("malahari", self.raga_map)
        omitted = {item["name"] for item in self.curriculum.get("omittedRagas") or []}
        self.assertIn("Kannada", omitted)

    def test_mayamalavagowla_keeps_original_exercises(self) -> None:
        originals = [ex for ex in self.curriculum["exercises"] if ex["ragaId"] == "mayamalavagowla" and str(ex["id"]).startswith("L")]
        self.assertEqual(len(originals), 42)
        count = sum(1 for ex in self.curriculum["exercises"] if ex["ragaId"] == "mayamalavagowla")
        self.assertGreaterEqual(count, 42)

    def test_existing_exercise_notation_is_preserved(self) -> None:
        by_id = {ex["id"]: ex for ex in self.curriculum["exercises"]}
        self.assertEqual(by_id["L1-01"]["notation"][0], "S  R  G  M  | P  D  | N  Ṡ  ||")
        self.assertEqual(by_id["L6-12"]["notation"][1], "P  D  N₂  D  | P  M  | G  R  ||")
        self.assertEqual(by_id["L6-07"]["ragaId"], "malahari")
        self.assertNotEqual(by_id["L6-01"]["levelNum"], 6)

    def test_each_covered_raga_has_every_required_level(self) -> None:
        for raga_id in COVERED_RAGAS:
            levels = {ex["levelNum"] for ex in self.curriculum["exercises"] if ex["ragaId"] == raga_id}
            self.assertTrue(REQUIRED_LEVELS.issubset(levels), msg=f"{raga_id} missing {REQUIRED_LEVELS - levels}")

    def test_shankarabharanam_has_full_sarali_and_janta(self) -> None:
        sb = [ex for ex in self.curriculum["exercises"] if ex["ragaId"] == "shankarabharanam"]
        self.assertGreaterEqual(sum(1 for ex in sb if ex["levelNum"] == 1), 14)
        self.assertGreaterEqual(sum(1 for ex in sb if ex["levelNum"] == 2), 12)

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

    def test_vakra_and_bhashanga_rules_cross_avartanam_boundaries(self) -> None:
        kedaram = self.raga_map["kedaram"]
        illegal = check_exercise(
            {
                "id": "boundary-kedaram",
                "notation": [
                    "S  M  G  M  | P  N  | Ṡ  ,  ||",
                    "S  R  G  M  | P  N  | Ṡ  S  ||",
                ],
                "beatsPerCycle": 8,
                "tala": "Adi Tala (4+2+2)",
            },
            kedaram,
        )
        self.assertTrue(any("R" in err for err in illegal), msg=illegal)

        begada = self.raga_map["begada"]
        illegal_begada = check_exercise(
            {
                "id": "boundary-begada",
                "notation": [
                    "S  G  R  G  | M  P  | D  ,  ||",
                    "N  Ṡ  N  D  | P  M  | G  R  ||",
                ],
                "beatsPerCycle": 8,
                "tala": "Adi Tala (4+2+2)",
            },
            begada,
        )
        self.assertTrue(illegal_begada)

        bilahari = self.raga_map["bilahari"]
        illegal_n2 = check_exercise(
            {
                "id": "boundary-bilahari",
                "notation": [
                    "S  R  G  P  | D  N₂  | D  P  ||",
                    "M  G  R  S  | R  G  | P  D  ||",
                ],
                "beatsPerCycle": 8,
                "tala": "Adi Tala (4+2+2)",
            },
            bilahari,
        )
        # D N2 D P is legal only as the attested turn; M after P is descent and legal.
        self.assertEqual(illegal_n2, [])

        broken_n2 = check_exercise(
            {
                "id": "boundary-bilahari-bad",
                "notation": [
                    "S  R  G  P  | D  ,  | Ṡ  N₂  ||",
                    "D  P  M  G  | R  S  | S  ,  ||",
                ],
                "beatsPerCycle": 8,
                "tala": "Adi Tala (4+2+2)",
            },
            bilahari,
        )
        self.assertTrue(any("BHASHANGA" in err or "DIR" in err for err in broken_n2), msg=broken_n2)

        atana = self.raga_map["atana"]
        illegal_atana = check_exercise(
            {
                "id": "boundary-atana",
                "notation": [
                    "S  R  M  P  | N  Ṡ  | N  D  ||",
                    "P  M  G  R  | S  ,  | S  ,  ||",
                ],
                "beatsPerCycle": 8,
                "tala": "Adi Tala (4+2+2)",
            },
            atana,
        )
        self.assertTrue(any("G" in err or "VAKRA" in err or "DIR" in err for err in illegal_atana), msg=illegal_atana)

    def test_generated_exercises_avoid_sa_padding_and_duplicates(self) -> None:
        generated = [ex for ex in self.curriculum["exercises"] if not str(ex["id"]).startswith("L")]
        pad = []
        for ex in generated:
            pad.extend(padding_issues(ex))
        self.assertEqual(pad, [])
        self.assertEqual(duplicate_notation_issues(self.curriculum["exercises"]), [])

    def test_new_exercises_keep_octave_continuity(self) -> None:
        issues = []
        for ex in self.curriculum["exercises"]:
            if str(ex["id"]).startswith("L"):
                continue
            issues.extend(octave_continuity_issues(ex))
        self.assertEqual(issues, [])

    def test_new_exercises_match_their_level_and_avoid_mechanical_repetition(self) -> None:
        issues = []
        for ex in self.curriculum["exercises"]:
            issues.extend(level_content_issues(ex))
            if not str(ex["id"]).startswith("L"):
                issues.extend(repetition_issues(ex))
        self.assertEqual(issues, [])

    def test_each_raga_has_at_least_three_exercises_per_level(self) -> None:
        for raga_id in COVERED_RAGAS | {"malahari"}:
            for level in REQUIRED_LEVELS:
                count = sum(
                    1
                    for ex in self.curriculum["exercises"]
                    if ex["ragaId"] == raga_id and ex["levelNum"] == level
                )
                self.assertGreaterEqual(count, 3, msg=f"{raga_id} level {level} has {count}")

    def test_traditional_alankarams_are_not_duplicated(self) -> None:
        mm = [ex for ex in self.curriculum["exercises"] if ex["ragaId"] == "mayamalavagowla" and ex["levelNum"] == 5]
        titles = " ".join(ex["title"] for ex in mm)
        self.assertEqual(sum(1 for ex in mm if "Eka" in ex["title"]), 1)
        self.assertEqual(sum(1 for ex in mm if "Rupaka" in ex["title"]), 1)
        self.assertIn("L5-01", {ex["id"] for ex in mm})
        self.assertNotIn("standard eka", titles.lower())

    def test_alankarams_are_ordered_from_simple_to_complex(self) -> None:
        for raga_id in COVERED_RAGAS | {"malahari"}:
            als = [ex for ex in self.curriculum["exercises"] if ex["ragaId"] == raga_id and ex["levelNum"] == 5]
            self.assertTrue(als, msg=raga_id)
            complexities = [ex.get("complexity", 0) for ex in als]
            self.assertEqual(complexities, sorted(complexities), msg=raga_id)
            self.assertTrue(any(ex.get("complexity", 0) >= 90 for ex in als), msg=raga_id)

    def test_multi_cycle_and_variable_length_lines_keep_tala(self) -> None:
        raga = self.raga_map["mayamalavagowla"]
        errors = check_exercise(
            {
                "id": "yati-demo",
                "tala": "Chaturasra Eka Tala (4)",
                "beatsPerCycle": 4,
                "notation": [
                    "S  R  G  M  ||",
                    "S  R  G  M  | P  D  N  Ṡ  ||",
                    "Ṡ  N  D  P  | M  G  R  S  ||",
                ],
            },
            raga,
            require_madhya_sa_ending=True,
        )
        self.assertEqual(errors, [])

    def test_doubtful_vakra_moves_are_rejected(self) -> None:
        begada = self.raga_map["begada"]
        errors = check_exercise(
            {
                "id": "begada-sgmd",
                "notation": ["S  G  M  D  | P  M  | G  R  ||", "S  G  R  G  | M  G  | R  S  ||"],
                "beatsPerCycle": 8,
                "tala": "Adi Tala (4+2+2)",
            },
            begada,
        )
        self.assertTrue(errors)
        kadana = self.raga_map["kadanakutuhalam"]
        errors = check_exercise(
            {
                "id": "kadana-mn",
                "notation": ["S  R  M  N  | G  P  | S  R  ||", "M  D  N  G  | P  M  | G  S  ||"],
                "beatsPerCycle": 8,
                "tala": "Adi Tala (4+2+2)",
            },
            kadana,
        )
        self.assertTrue(any("M" in err and "N" in err or "VAKRA" in err for err in errors), msg=errors)

    def test_raga_sources_are_recorded(self) -> None:
        for raga in self.curriculum["ragas"]:
            self.assertTrue(raga.get("sources"), msg=raga["id"])
            self.assertTrue(raga.get("swaraRatios"), msg=raga["id"])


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
            if raga.key in VAKRA_OR_PHRASE_RAGAS:
                self.assertEqual(produced, 0, msg=f"{raga.key} should not emit mechanical supplementary drills")
            else:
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
        self.assertEqual(len(curriculum), len(load_curriculum()["exercises"]))
        self.assertGreater(len(supplementary), 0)
        vakra_supp = [ex for ex in supplementary if ex["ragaId"] in VAKRA_OR_PHRASE_RAGAS]
        self.assertEqual(vakra_supp, [])
        errors = check_exercises(catalog["exercises"], catalog["ragas"], require_madhya_sa_ending=False)
        curriculum_errors = check_exercises(curriculum, catalog["ragas"], require_madhya_sa_ending=True)
        self.assertEqual(curriculum_errors, [])
        self.assertEqual(errors, [])
        for raga in catalog["ragas"]:
            self.assertIn("swaraRatios", raga)


if __name__ == "__main__":
    unittest.main()
