import unittest

import logic
import main
import tema


def _riwayat(nilai, jumlah):
    return _riwayat_daftar([nilai] * jumlah)


def _riwayat_daftar(nilai_per_matkul):
    return {
        "Semester 1": [
            {"nama": f"Matkul {index}", "sks": 3, "nilai": grade}
            for index, grade in enumerate(nilai_per_matkul)
        ]
    }


def _riwayat_campuran(jumlah_a, jumlah_d):
    nilai = ["A"] * jumlah_a + ["D"] * jumlah_d
    return {
        "Semester 1": [
            {"nama": f"Matkul {index}", "sks": 3, "nilai": grade}
            for index, grade in enumerate(nilai)
        ]
    }


class _Label:
    def __init__(self):
        self.options = {}

    def configure(self, **options):
        self.options.update(options)


class TestStatusSesiProgram(unittest.TestCase):
    def test_empty_history_keeps_compatible_result_keys(self):
        status = logic.status_sesi_program({})

        self.assertFalse(status["ada_data"])
        self.assertEqual(status["status_keseluruhan"], "Belum ada data")
        self.assertTrue(
            {"ada_data", "ipk", "sks_lulus", "sks_d", "status_keseluruhan"}
            .issubset(status)
        )

    def test_waspada_requires_both_ipk_and_sks_to_be_below_threshold(self):
        status = logic.status_sesi_program(_riwayat("C", 3))

        self.assertEqual(status["ipk"], 2.0)
        self.assertEqual(status["sks_lulus"], 9)
        self.assertEqual(status["status_keseluruhan"], "Waspada")
        self.assertTrue(
            {"ada_data", "ipk", "sks_lulus", "sks_d", "status_keseluruhan"}
            .issubset(status)
        )

    def test_one_problem_factor_does_not_make_overall_status_waspada(self):
        ipk_only = logic.status_sesi_program(_riwayat("C", 20))
        sks_only = logic.status_sesi_program(_riwayat("A", 3))

        self.assertEqual(ipk_only["status_keseluruhan"], "Aman")
        self.assertEqual(sks_only["status_keseluruhan"], "Aman")

    def test_non_aman_components_use_waspada_without_affecting_overall_status(self):
        ipk_danger = logic.status_sesi_program(
            _riwayat_daftar(["C"] * 19 + ["D"])
        )
        d_warning_only = logic.status_sesi_program(_riwayat_campuran(16, 4))

        self.assertEqual(ipk_danger["ipk"], 1.95)
        self.assertEqual(ipk_danger["status_ipk"], "Waspada")
        self.assertEqual(ipk_danger["status_keseluruhan"], "Aman")
        self.assertEqual(d_warning_only["status_d"], "Waspada")
        self.assertEqual(d_warning_only["status_keseluruhan"], "Aman")
        for result in (ipk_danger, d_warning_only):
            for key in ("status_ipk", "status_sks", "status_d", "status_keseluruhan"):
                self.assertNotIn(result[key], ("Bahaya", "Berjalan"))

    def test_theme_maps_overall_waspada_to_red_and_aman_to_green(self):
        for mode in ("light", "dark"):
            self.assertEqual(
                tema.warna_status("Waspada", mode),
                tema.warna_aktif(tema.STATUS_BAHAYA, mode),
            )
            self.assertEqual(
                tema.warna_status("Aman", mode),
                tema.warna_aktif(tema.STATUS_AMAN, mode),
            )

    def test_home_ipk_and_sks_rows_show_values_without_status_labels(self):
        app = type("FakeApp", (), {})()
        app.state_riwayat = _riwayat("C", 3)
        app.ipk_tersembunyi = False
        app.lbl_sp_badge = _Label()
        app.sp_baris = {name: _Label() for name in ("ipk", "sks", "d")}

        main.AplikasiMalacsi._perbarui_kartu_sesi(app)

        self.assertEqual(app.sp_baris["ipk"].options["text"], "2,00")
        self.assertEqual(app.sp_baris["sks"].options["text"], "9/60")
        self.assertEqual(app.sp_baris["d"].options["text"], "0 / 9 SKS")
        self.assertEqual(app.lbl_sp_badge.options["text"], " Waspada ")

        app.ipk_tersembunyi = True
        main.AplikasiMalacsi._perbarui_kartu_sesi(app)
        self.assertEqual(app.sp_baris["ipk"].options["text"], "*,**")


if __name__ == "__main__":
    unittest.main()
