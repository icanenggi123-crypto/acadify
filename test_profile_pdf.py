import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import matplotlib

matplotlib.use("Agg", force=True)

import database
import main


class TestProfileCompatibility(unittest.TestCase):
    def test_legacy_name_is_used_as_full_name_when_profile_keys_are_missing(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "legacy.json"
            path.write_text(json.dumps({"nama": "Nama Lama"}), encoding="utf-8")
            with patch.object(database, "FILE_DATA", str(path)):
                data = database.load_data()

        self.assertEqual(data["nama"], "Nama Lama")
        self.assertEqual(data["nama_lengkap"], "Nama Lama")
        self.assertEqual(data["nim"], "")


class TestAcademicReportPdf(unittest.TestCase):
    def test_single_semester_report_renders_one_page(self):
        class Dropdown:
            def get(self):
                return "Semester 1"

        class FakeApp:
            state_riwayat = {
                "Semester 1": [
                    {"nama": "Kalkulus", "sks": 3, "nilai": "A"},
                ]
            }
            dropdown_semester = Dropdown()
            nama_lengkap = "nama mahasiswa"
            nama_user = "Panggilan"
            nim = ""
            _gaya_tabel = main.AplikasiMalacsi._gaya_tabel

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "laporan.pdf"
            main.AplikasiMalacsi._gambar_laporan_satu_halaman(
                FakeApp(), str(path), "Panggilan"
            )
            content = path.read_bytes()

        self.assertTrue(content.startswith(b"%PDF-"))
        self.assertEqual(len(re.findall(rb"/Type\s*/Page\b", content)), 1)

    def test_course_records_continue_on_additional_a4_pages(self):
        class Dropdown:
            def get(self):
                return "Semester 8"

        class FakeApp:
            state_riwayat = {
                f"Semester {semester}": [
                    {"nama": f"Mata Kuliah {semester}-{index}", "sks": 3, "nilai": "A"}
                    for index in range(6)
                ]
                for semester in range(1, 9)
            }
            dropdown_semester = Dropdown()
            nama_lengkap = "Nama Lengkap Mahasiswa"
            nama_user = "Panggilan"
            nim = "1234567890"
            _gaya_tabel = main.AplikasiMalacsi._gaya_tabel

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "laporan.pdf"
            main.AplikasiMalacsi._gambar_laporan_satu_halaman(
                FakeApp(), str(path), "Panggilan"
            )
            content = path.read_bytes()

        self.assertTrue(content.startswith(b"%PDF-"))
        self.assertEqual(len(re.findall(rb"/Type\s*/Page\b", content)), 3)


if __name__ == "__main__":
    unittest.main()
