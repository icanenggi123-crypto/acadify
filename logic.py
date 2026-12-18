import datetime

SKS_LULUS_SARJANA = 144
SP_IPK_MIN = 2.00
SP_SKS_MIN = 60
SP_D_MAKS_SKS = 9

BOBOT_NILAI = {
    "A": 4.0,
    "A-": 3.7,
    "B+": 3.3,
    "B": 3.0,
    "B-": 2.7,
    "C+": 2.3,
    "C": 2.0,
    "D": 1.0,
    "E": 0.0,
}
NILAI_LULUS = {huruf for huruf, bobot in BOBOT_NILAI.items() if bobot > 0}


def _ambil_nilai_tertinggi(riwayat):
    """Untuk tiap matkul (dikenali dari NAMA), ambil percobaan dengan nilai tertinggi.

    Parameter riwayat: dict {"Semester 1": [{"nama":..., "sks":..., "nilai":...}], ...}
    Mengembalikan: dict {nama: {"sks": int, "nilai": str, "bobot": float}}
    Entri bernilai "-" atau nilai tak dikenal dilewati.
    """
    terbaik = {}
    for daftar_matkul in riwayat.values():
        for matkul in daftar_matkul:
            nama = matkul.get("nama")
            nilai = matkul.get("nilai")
            if not nama or nilai not in BOBOT_NILAI:
                continue # jika tdk diisi nilai atau "-" maka dilewi

            bobot = BOBOT_NILAI[nilai]
            # Simpan jika matkul ini baru muncul, atau nilainya lebih tinggi dari yang tercatat
            if nama not in terbaik or bobot > terbaik[nama]["bobot"]:
                terbaik[nama] = {"sks": matkul.get("sks", 0), "nilai": nilai, "bobot": bobot}
    return terbaik


def hitung_ipk_dari_riwayat(riwayat):
    """
    Menghitung IPK Kumulatif dan IPS per semester dari seluruh data riwayat.
    - IPS per semester: memakai nilai di semester itu sendiri (tidak berubah).
    - IPK dan total SKS: tiap matkul dihitung SEKALI dengan nilai tertingginya.
    Parameter riwayat: dict {"Semester 1": [{"nama":..., "sks":..., "nilai":...}], ...}
    Mengembalikan: (ipk_kumulatif, total_sks, dict_ips_per_semester)
    """
    # --- IPS per semester ---
    ips_per_semester = {}
    for semester, daftar_matkul in riwayat.items():
        sks_sem = 0
        mutu_sem = 0
        for matkul in daftar_matkul:
            nilai = matkul.get("nilai")
            if nilai in BOBOT_NILAI:  # "-" atau nilai tak dikenal dilewati
                sks = matkul.get("sks", 0)
                sks_sem += sks
                mutu_sem += sks * BOBOT_NILAI[nilai]
        ips_per_semester[semester] = round(mutu_sem / sks_sem, 2) if sks_sem > 0 else 0.0 # jadi jika ips nya lebih dari nol, maka rumusnya berlaku, dan akan dihitung, dan jika sks_sem nya 0 atau min maka ips di semster itu adalah 0

    # IPK: satu nilai per matkul (nilai tertinggi), ini berlaku jika mengulang, karena matematika rawan mengulang
    terbaik = _ambil_nilai_tertinggi(riwayat)
    total_sks = sum(m["sks"] for m in terbaik.values())
    total_mutu = sum(m["sks"] * m["bobot"] for m in terbaik.values())
    ipk_kumulatif = round(total_mutu / total_sks, 2) if total_sks > 0 else 0.0

    return ipk_kumulatif, total_sks, ips_per_semester


def hitung_progres_sks(riwayat):
    """Progres menuju kelulusan. SKS lulus = nilai D ke atas, tiap matkul sekali (nilai tertinggi).
    Mengembalikan dict: sks_lulus, target, sisa, persen (0-100)."""
    terbaik = _ambil_nilai_tertinggi(riwayat)
    sks_lulus = sum(m["sks"] for m in terbaik.values() if m["nilai"] in NILAI_LULUS)
    persen = min(sks_lulus / SKS_LULUS_SARJANA * 100, 100.0)
    return {
        "sks_lulus": sks_lulus,
        "target": SKS_LULUS_SARJANA,
        "sisa": max(SKS_LULUS_SARJANA - sks_lulus, 0),
        "persen": round(persen, 1),
    }


def cek_sesi_program(riwayat):
    """Cek tiga syarat Sesi Program: IPK, SKS lulus, dan batas SKS bernilai D.
    Matkul yang diulang dihitung dengan nilai tertingginya (D lama yang sudah
    diperbaiki tidak lagi dihitung sebagai D)."""
    ipk, _, _ = hitung_ipk_dari_riwayat(riwayat)
    terbaik = _ambil_nilai_tertinggi(riwayat)

    sks_lulus = sum(m["sks"] for m in terbaik.values() if m["nilai"] in NILAI_LULUS)
    sks_d = sum(m["sks"] for m in terbaik.values() if m["nilai"] == "D")

    lolos_ipk = ipk >= SP_IPK_MIN
    lolos_sks = sks_lulus >= SP_SKS_MIN
    lolos_d = sks_d <= SP_D_MAKS_SKS

    return {
        "ipk": ipk,
        "sks_lulus": sks_lulus,
        "sks_d": sks_d,
        "jatah_d": max(SP_D_MAKS_SKS - sks_d, 0),   # sisa SKS D yang masih boleh
        "lolos_ipk": lolos_ipk,
        "lolos_sks": lolos_sks,
        "lolos_d": lolos_d,
        "lolos_semua": lolos_ipk and lolos_sks and lolos_d,
    }


def CNT(target_ipk, ipk_lama, sks_lama, sks_baru):
    total_sks = sks_baru + sks_lama
    mutu_impian = target_ipk * total_sks
    mutu_lama = ipk_lama * sks_lama

    mutu_dibutuhkan = mutu_impian - mutu_lama
    r2_bobot = mutu_dibutuhkan / sks_baru

    if r2_bobot > 4.0:
        return "TIDAK MUNGKIN", 0.0
    elif r2_bobot <= 0:
        return "MASIH MUNGKIN", 0.0
    else:
        Nilai_huruf_dibutuhkan = KB(r2_bobot)
        return Nilai_huruf_dibutuhkan, round(r2_bobot, 2)


def KB(bobot_target):
    """Huruf nilai TERENDAH yang bobotnya masih memenuhi bobot_target.
    Contoh: target 2.5 -> B- (2.7), bukan A."""
    urutan_naik = sorted(BOBOT_NILAI.items(), key=lambda x: x[1])  # dari E (terendah) ke A
    for huruf, bobot in urutan_naik:
        # toleransi kecil: 3.3000000000000003 tidak boleh melompat dari B+ ke A-
        if bobot + 1e-9 >= bobot_target:
            return huruf
    return "A"


# =====================================================================
# STATUS SESI PROGRAM (Aman / Waspada / Bahaya) -- untuk badge di Home
# =====================================================================
# Ambang batas disepakati:
#   IPK        : >=2.25 Aman | 2.00-2.24 Waspada | <2.00 Bahaya
#   SKS lulus  : >=50 Aman   | <50 "Berjalan" (netral, bukan bahaya)
#   SKS nilai D: <=6 Aman    | 7-10 Waspada       | >10 Bahaya
# Status keseluruhan = status TERBURUK antara IPK dan D (SKS lulus tidak
# ikut menentukan keseluruhan karena statusnya netral/"Berjalan").

_URUTAN_KEPARAHAN = {"Aman": 0, "Berjalan": 0, "Waspada": 1, "Bahaya": 2}


def _status_ipk(ipk):
    if ipk >= 2.25:
        return "Aman"
    elif ipk >= 2.00:
        return "Waspada"
    else:
        return "Bahaya"


def _status_sks_lulus(sks_lulus):
    return "Aman" if sks_lulus >= SP_SKS_MIN else "Berjalan"


def _status_sks_d(sks_d):
    if sks_d <= 6:
        return "Aman"
    elif sks_d <= SP_D_MAKS_SKS:
        return "Waspada"
    else:
        return "Bahaya"


def status_sesi_program(riwayat):
    """Versi badge Aman/Waspada/Bahaya untuk kartu Sesi Program di Home.
    Berbeda dari cek_sesi_program() (yang pakai lolos/tidak-lolos boolean,
    tetap dipertahankan apa adanya untuk dipakai di tempat lain bila perlu).
    """
    terbaik = _ambil_nilai_tertinggi(riwayat)
    if not terbaik:
        return {
            "ada_data": False,
            "status_keseluruhan": "Belum ada data",
        }

    ipk, total_sks_lulus_mentah, _ = hitung_ipk_dari_riwayat(riwayat)
    sks_lulus = sum(m["sks"] for m in terbaik.values() if m["nilai"] in NILAI_LULUS)
    sks_d = sum(m["sks"] for m in terbaik.values() if m["nilai"] == "D")

    status_ipk = _status_ipk(ipk)
    status_sks = _status_sks_lulus(sks_lulus)
    status_d = _status_sks_d(sks_d)

    status_keseluruhan = max([status_ipk, status_d], key=lambda s: _URUTAN_KEPARAHAN[s])

    return {
        "ada_data": True,
        "ipk": ipk,
        "status_ipk": status_ipk,
        "sks_lulus": sks_lulus,
        "status_sks": status_sks,
        "sks_d": sks_d,
        "jatah_d": max(SP_D_MAKS_SKS - sks_d, 0),
        "status_d": status_d,
        "status_keseluruhan": status_keseluruhan,
    }


# =====================================================================
# CHECK-IN & STREAK
# =====================================================================
# Data disimpan sebagai list string tanggal ISO ("YYYY-MM-DD") di
# data_malacsi.json (key "checkin"). Tanggal mengikuti jam komputer.

def sudah_checkin_hari_ini(daftar_checkin):
    """True jika tanggal hari ini sudah ada di daftar checkin."""
    hari_ini = datetime.date.today().isoformat()
    return hari_ini in daftar_checkin


def lakukan_checkin(daftar_checkin):
    """Menambahkan tanggal hari ini ke daftar checkin jika belum ada.
    Mengembalikan list yang sudah diupdate (list yang sama di-mutate juga)."""
    hari_ini = datetime.date.today().isoformat()
    if hari_ini not in daftar_checkin:
        daftar_checkin.append(hari_ini)
    return daftar_checkin


def hitung_streak(daftar_checkin):
    """Menghitung streak aktif saat ini dan rekor terbaik sepanjang riwayat.
    Streak aktif tetap hidup selama check-in terakhir adalah hari ini atau
    kemarin; kalau sudah terlewat lebih dari 1 hari, streak aktif = 0.
    Mengembalikan: (streak_aktif, rekor_terbaik)
    """
    if not daftar_checkin:
        return 0, 0

    tanggal_unik = sorted(set(
        datetime.date.fromisoformat(t) for t in daftar_checkin
    ))

    # Rekor terbaik: cari rangkaian hari berurutan terpanjang di seluruh riwayat
    rekor_terbaik = 1
    rangkaian_saat_ini = 1
    for i in range(1, len(tanggal_unik)):
        if (tanggal_unik[i] - tanggal_unik[i - 1]).days == 1:
            rangkaian_saat_ini += 1
        else:
            rangkaian_saat_ini = 1
        rekor_terbaik = max(rekor_terbaik, rangkaian_saat_ini)

    # Streak aktif: hanya berlaku kalau tanggal terakhir adalah hari ini/kemarin
    hari_ini = datetime.date.today()
    tanggal_terakhir = tanggal_unik[-1]
    if (hari_ini - tanggal_terakhir).days > 1:
        streak_aktif = 0
    else:
        streak_aktif = 1
        for i in range(len(tanggal_unik) - 2, -1, -1):
            if (tanggal_unik[i + 1] - tanggal_unik[i]).days == 1:
                streak_aktif += 1
            else:
                break

    return streak_aktif, rekor_terbaik


# =====================================================================
# TUGAS & UJIAN -- helper untuk Planner dan panel Home
# =====================================================================

def label_tenggat(tanggal_iso):
    """Mengubah tanggal ISO jadi label seperti 'H-2', 'Hari ini', atau
    'Terlambat 3 hari'. Mengembalikan (teks_label, apakah_terlambat)."""
    hari_ini = datetime.date.today()
    tanggal = datetime.date.fromisoformat(tanggal_iso)
    selisih = (tanggal - hari_ini).days

    if selisih < 0:
        return f"Terlambat {abs(selisih)} hari", True
    elif selisih == 0:
        return "Hari ini", False
    else:
        return f"H-{selisih}", False


def urutkan_tugas_aktif(daftar_tugas, maks=None):
    """Mengambil tugas yang belum selesai, diurutkan dari deadline terdekat
    (termasuk yang sudah terlambat, tampil paling atas). Jika maks diisi,
    hanya mengembalikan N tugas teratas (dipakai utk panel ringkas di Home)."""
    aktif = [t for t in daftar_tugas if not t.get("selesai")]
    aktif.sort(key=lambda t: t["deadline"])
    if maks is not None:
        return aktif[:maks]
    return aktif


def urutkan_ujian_mendatang(daftar_ujian, maks=None):
    """Mengambil ujian yang belum lewat tanggalnya, diurutkan dari yang
    terdekat. Ujian yang sudah lewat disembunyikan (tidak dikembalikan)."""
    hari_ini_iso = datetime.date.today().isoformat()
    mendatang = [u for u in daftar_ujian if u["tanggal"] >= hari_ini_iso]
    mendatang.sort(key=lambda u: (u["tanggal"], u.get("jam", "")))
    if maks is not None:
        return mendatang[:maks]
    return mendatang