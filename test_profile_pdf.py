import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import matplotlib

matplotlib.use("Agg", force=True)

from matplotlib import colors as mpl_colors
from matplotlib.backends.backend_pdf import PdfPages

import database
import main
import tema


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
    def test_summary_badge_and_graph_omit_ungraded_semesters(self):
        class Dropdown:
            def get(self):
                return "Semester 3"

        class FakeApp:
            state_riwayat = {
                "Semester 1": [{"nama": "Aljabar", "sks": 3, "nilai": "C"}],
                "Semester 2": [{"nama": "Kalkulus", "sks": 3, "nilai": "-"}],
                "Semester 3": [{"nama": "Geometri", "sks": 3, "nilai": "C"}],
            }
            dropdown_semester = Dropdown()
            nama_lengkap = "Nama Mahasiswa"
            nama_user = "Panggilan"
            nim = ""

        figures = []

        def capture_figure(_pdf, figure, **_kwargs):
            figures.append(figure)

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "laporan.pdf"
            with patch(
                "matplotlib.backends.backend_pdf.PdfPages.savefig",
                new=capture_figure,
            ):
                main.AplikasiMalacsi._gambar_laporan_satu_halaman(
                    FakeApp(), str(path), "Panggilan"
                )

        ax_induk, ax_grafik = figures[0].axes[:2]
        self.assertEqual(
            [label.get_text() for label in ax_grafik.get_xticklabels()],
            ["S1", "S3"],
        )
        self.assertEqual(
            [text.get_text() for text in ax_grafik.texts],
            ["2,00", "2,00"],
        )
        self.assertEqual(
            [
                text.get_text()
                for text in ax_induk.texts
                if text.get_text().startswith("IPK ")
            ],
            ["IPK 2,00 · SKS 6/60 · D 0/9"],
        )
        self.assertTrue(
            all(text.get_text() != "Bahaya" for text in ax_induk.texts)
        )
        badge = next(
            patch for patch in ax_induk.patches
            if abs(patch.get_width() - 0.088) < 1e-9
        )
        self.assertAlmostEqual(badge.get_width(), 0.088)
        self.assertAlmostEqual(badge.get_height(), 0.022)
        self.assertEqual(badge.get_alpha(), 1.0)
        self.assertEqual(
            badge.get_facecolor(),
            mpl_colors.to_rgba(tema.warna_terang(tema.STATUS_BAHAYA)),
        )
        row_texts = [
            text for text in ax_induk.texts
            if text.get_text() in ("SESI PROGRAM", "Waspada")
            or text.get_text().startswith("IPK 2,00 ·")
        ]
        self.assertEqual({text.get_position()[1] for text in row_texts}, {0.529})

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

        figures = []
        savefig_original = PdfPages.savefig

        def capture_figure(pdf, figure, **kwargs):
            figures.append(figure)
            return savefig_original(pdf, figure, **kwargs)

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "laporan.pdf"
            with patch(
                "matplotlib.backends.backend_pdf.PdfPages.savefig",
                new=capture_figure,
            ):
                main.AplikasiMalacsi._gambar_laporan_satu_halaman(
                    FakeApp(), str(path), "Panggilan"
                )
            content = path.read_bytes()

        self.assertTrue(content.startswith(b"%PDF-"))
        self.assertEqual(len(re.findall(rb"/Type\s*/Page\b", content)), 1)
        graph_axis = figures[0].axes[1]
        self.assertEqual(graph_axis.get_xlim(), (0.5, 1.5))
        self.assertEqual([text.get_text() for text in graph_axis.texts], ["4,00"])
        self.assertTrue(
            any(artist.__class__.__name__ == "AnnotationBbox"
                for artist in figures[0].axes[0].artists)
        )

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

        figures = []
        savefig_original = PdfPages.savefig

        def capture_figure(pdf, figure, **kwargs):
            figures.append(figure)
            return savefig_original(pdf, figure, **kwargs)

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "laporan.pdf"
            with patch(
                "matplotlib.backends.backend_pdf.PdfPages.savefig",
                new=capture_figure,
            ):
                main.AplikasiMalacsi._gambar_laporan_satu_halaman(
                    FakeApp(), str(path), "Panggilan"
                )
            content = path.read_bytes()

        self.assertTrue(content.startswith(b"%PDF-"))
        self.assertEqual(len(re.findall(rb"/Type\s*/Page\b", content)), 3)
        halaman_lanjutan = figures[-1].axes[0]
        self.assertIn(
            "ACADIFY · Laporan Progres Akademik",
            [text.get_text() for text in halaman_lanjutan.texts],
        )
        self.assertTrue(
            {"SEM", "MATA KULIAH", "SKS", "NILAI"}.issubset(
                {text.get_text() for text in halaman_lanjutan.texts}
            )
        )
        posisi_baris = [
            text.get_position()[1]
            for text in halaman_lanjutan.texts
            if text.get_text().startswith("Mata Kuliah")
        ]
        self.assertEqual(len(posisi_baris), 11)
        self.assertTrue(
            all(
                abs(posisi_baris[index] - posisi_baris[index + 1] - 0.028) < 1e-9
                for index in range(len(posisi_baris) - 1)
            )
        )
        lebar_kolom = [0.90 * width for width in (0.12, 0.56, 0.14, 0.18)]
        x_kolom = [0.05]
        for width in lebar_kolom[:-1]:
            x_kolom.append(x_kolom[-1] + width)
        x_teks = [
            x_kolom[index] + (0.012 if index == 1 else width / 2)
            for index, width in enumerate(lebar_kolom)
        ]
        perataan = ("center", "left", "center", "center")
        for figure in figures:
            axes = figure.axes[0]
            texts = axes.texts
            row_course = next(
                text for text in texts
                if text.get_text().startswith("Mata Kuliah")
            )
            row_y = row_course.get_position()[1]
            row_cells = [
                text for text in texts
                if abs(text.get_position()[1] - row_y) < 1e-9
            ]
            row_values = (
                next(text for text in row_cells if text.get_text().startswith("S")),
                row_course,
                next(text for text in row_cells if text.get_text() == "3"),
                next(text for text in row_cells if text.get_text() == "A"),
            )
            for index, header_label in enumerate(
                ("SEM", "MATA KULIAH", "SKS", "NILAI")
            ):
                header = next(
                    text for text in texts if text.get_text() == header_label
                )
                self.assertAlmostEqual(header.get_position()[0], x_teks[index])
                self.assertAlmostEqual(
                    row_values[index].get_position()[0], x_teks[index]
                )
                self.assertEqual(header.get_ha(), perataan[index])
                self.assertEqual(row_values[index].get_ha(), perataan[index])


if __name__ == "__main__":
    unittest.main()
