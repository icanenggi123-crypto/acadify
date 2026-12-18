"""Academic Intelligence engine for ACADIFY.

The first implementation provides a non-destructive What-If GPA simulator.
It delegates GPA/IPS rules to the existing logic.py so simulation results stay
consistent with the current application.
"""

from __future__ import annotations

from copy import deepcopy
from typing import Any, Iterable

import logic


class AcademicScenarioError(ValueError):
    """Raised when a simulated academic change is invalid."""


def _find_course(
    kurikulum: dict[str, list[dict[str, Any]]],
    semester: str,
    nama: str | None,
    kode: str | None,
) -> dict[str, Any] | None:
    """Find a course in the selected semester by code first, then by name."""
    courses = kurikulum.get(semester, [])

    if kode:
        for course in courses:
            if course.get("kode") == kode:
                return course

    if nama:
        for course in courses:
            if course.get("nama") == nama:
                return course

    return None


def _same_course(
    saved_course: dict[str, Any],
    nama: str | None,
    kode: str | None,
) -> bool:
    """Match new records by code when possible; support legacy name-only data."""
    saved_code = saved_course.get("kode")
    if kode and saved_code:
        return saved_code == kode

    # Older ACADIFY records contain only nama, sks, and nilai.
    return bool(nama) and saved_course.get("nama") == nama


def build_scenario_history(
    riwayat_asli: dict[str, list[dict[str, Any]]],
    perubahan: Iterable[dict[str, str]],
    kurikulum: dict[str, list[dict[str, Any]]],
) -> dict[str, list[dict[str, Any]]]:
    """Return a simulated copy of history without mutating the original.

    Each change has:
      {"semester": "Semester 1", "nama": "Kalkulus Diferensial",
       "nilai": "A-"}

    Optional `kode` may be supplied. A grade of '-' removes that course from
    the simulated semester, matching the meaning of an unentered grade in
    the current ACADIFY grade form.
    """
    if not isinstance(riwayat_asli, dict):
        raise AcademicScenarioError("Riwayat akademik harus berbentuk dictionary.")

    hasil = deepcopy(riwayat_asli)
    perubahan_terproses: set[tuple[str, str]] = set()

    for perubahan_item in perubahan:
        if not isinstance(perubahan_item, dict):
            raise AcademicScenarioError("Setiap perubahan harus berbentuk dictionary.")

        semester = perubahan_item.get("semester", "").strip()
        nama = perubahan_item.get("nama", "").strip()
        kode = perubahan_item.get("kode", "").strip() or None
        nilai = perubahan_item.get("nilai", "").strip().upper()

        if not semester:
            raise AcademicScenarioError("Semester pada perubahan belum diisi.")
        if not nama and not kode:
            raise AcademicScenarioError("Mata kuliah harus memiliki nama atau kode.")
        if nilai != "-" and nilai not in logic.BOBOT_NILAI:
            pilihan = ", ".join(logic.BOBOT_NILAI)
            raise AcademicScenarioError(f"Nilai '{nilai}' tidak valid. Pilihan: {pilihan}, atau '-'.")

        course = _find_course(kurikulum, semester, nama or None, kode)
        if course is None:
            # Allow a course already present in history, e.g. an added retake.
            for saved in riwayat_asli.get(semester, []):
                if isinstance(saved, dict) and _same_course(saved, nama or None, kode):
                    course = saved
                    break

        if course is None:
            raise AcademicScenarioError(
                f"Mata kuliah '{nama or kode}' tidak ditemukan pada {semester}."
            )

        nama_final = course.get("nama", nama)
        kode_final = course.get("kode", kode)
        identity = kode_final or nama_final
        marker = (semester, str(identity))
        if marker in perubahan_terproses:
            raise AcademicScenarioError(
                f"Mata kuliah '{nama_final}' di {semester} diubah lebih dari sekali."
            )
        perubahan_terproses.add(marker)

        sks = course.get("sks")
        if not isinstance(sks, (int, float)) or sks < 0:
            raise AcademicScenarioError(f"Data SKS '{nama_final}' tidak valid.")

        daftar = hasil.setdefault(semester, [])
        indeks = next(
            (
                i for i, saved in enumerate(daftar)
                if isinstance(saved, dict)
                and _same_course(saved, nama_final, kode_final)
            ),
            None,
        )

        if nilai == "-":
            if indeks is not None:
                daftar.pop(indeks)
            continue

        data_baru = {
            "nama": nama_final,
            "sks": sks,
            "nilai": nilai,
        }
        if kode_final:
            data_baru["kode"] = kode_final

        if indeks is None:
            daftar.append(data_baru)
        else:
            # Keep the course's canonical name/SKS/code while replacing only
            # the simulated grade.
            daftar[indeks].update(data_baru)

    return hasil


def simulate_gpa(
    riwayat_asli: dict[str, list[dict[str, Any]]],
    perubahan: Iterable[dict[str, str]],
    kurikulum: dict[str, list[dict[str, Any]]],
) -> dict[str, Any]:
    """Calculate actual vs simulated GPA/credits/semester GPA."""
    riwayat_simulasi = build_scenario_history(riwayat_asli, perubahan, kurikulum)

    ipk_asli, sks_asli, ips_asli = logic.hitung_ipk_dari_riwayat(riwayat_asli)
    ipk_simulasi, sks_simulasi, ips_simulasi = logic.hitung_ipk_dari_riwayat(
        riwayat_simulasi
    )

    return {
        "ipk_aktual": ipk_asli,
        "ipk_simulasi": ipk_simulasi,
        "selisih_ipk": round(ipk_simulasi - ipk_asli, 2),
        "total_sks_aktual": sks_asli,
        "total_sks_simulasi": sks_simulasi,
        "ips_aktual": ips_asli,
        "ips_simulasi": ips_simulasi,
        "riwayat_simulasi": riwayat_simulasi,
    }
