import unittest

import academic_engine


KURIKULUM_TEST = {
    "Semester 1": [
        {"kode": "MK001", "nama": "Kalkulus", "sks": 4},
        {"kode": "MK002", "nama": "Aljabar", "sks": 3},
    ],
    "Semester 2": [
        {"kode": "MK001", "nama": "Kalkulus", "sks": 4},
    ],
}


class TestAcademicEngine(unittest.TestCase):
    def setUp(self):
        self.history = {
            "Semester 1": [
                {"nama": "Kalkulus", "sks": 4, "nilai": "C"},
                {"nama": "Aljabar", "sks": 3, "nilai": "B"},
            ],
            "Semester 2": [],
        }

    def test_simulation_does_not_mutate_original(self):
        before = repr(self.history)
        academic_engine.simulate_gpa(
            self.history,
            [{"semester": "Semester 1", "nama": "Kalkulus", "nilai": "A"}],
            KURIKULUM_TEST,
        )
        self.assertEqual(repr(self.history), before)

    def test_simulated_grade_changes_gpa(self):
        result = academic_engine.simulate_gpa(
            self.history,
            [{"semester": "Semester 1", "nama": "Kalkulus", "nilai": "A"}],
            KURIKULUM_TEST,
        )
        self.assertGreater(result["ipk_simulasi"], result["ipk_aktual"])
        self.assertEqual(result["total_sks_aktual"], result["total_sks_simulasi"])

    def test_retake_uses_existing_logic_highest_grade_rule(self):
        result = academic_engine.simulate_gpa(
            self.history,
            [{"semester": "Semester 2", "nama": "Kalkulus", "nilai": "A-"}],
            KURIKULUM_TEST,
        )
        self.assertEqual(result["total_sks_aktual"], result["total_sks_simulasi"])
        self.assertGreater(result["ipk_simulasi"], result["ipk_aktual"])

    def test_invalid_grade_is_rejected(self):
        with self.assertRaises(academic_engine.AcademicScenarioError):
            academic_engine.simulate_gpa(
                self.history,
                [{"semester": "Semester 1", "nama": "Kalkulus", "nilai": "Z"}],
                KURIKULUM_TEST,
            )


if __name__ == "__main__":
    unittest.main()
