# tema.py
# Palet warna aplikasi ACADIFY — pasangan tuple: (Mode Terang, Mode Gelap)
# Semua kode hex warna dipusatkan di sini agar main.py dan simulator.py bebas warna hardcode.

import customtkinter as ctk

# --- Sidebar & Splash ---
SIDEBAR = ("#1B2A4E", "#0B1220")
SIDEBAR_AKTIF = ("#2F5FE3", "#2E5FE3")
SIDEBAR_HOVER = ("#243A66", "#1E293B")
SPLASH_SUBTEKS = ("#CBD5E1", "#CBD5E1")

# --- Latar & kartu ---
LATAR_KONTEN = ("#EEF2FB", "#0F172B")
KARTU_NETRAL = ("#FFFFFF", "#1E293C")      # grafik, tugas, ujian, catatan
KARTU_IPK = ("#E3ECFF", "#1B2A55")         # biru
KARTU_SESI = ("#E0F5EA", "#142921")        # hijau
KARTU_STREAK = ("#FDEBD3", "#2F2215")      # oranye
KARTU_RETAKE = ("#FEF3C7", "#422006")      # kuning lembut matkul mengulang

# --- Teks ---
TEKS_UTAMA = ("#111827", "#F8FAFC")
TEKS_SEKUNDER = ("#5B6478", "#A3B1C6")
TEKS_RETAKE = ("#92400E", "#FDE68A")
TEKS_TERANG = ("#FFFFFF", "#FFFFFF")       # teks di atas sidebar, badge, dan tombol aksen
TEKS_STATUS_SOLID = ("#FFFFFF", "#0F172B")

# --- Aksen & tombol ---
AKSEN = ("#2F5FE3", "#3C82F5")             # tombol utama / link / aktif
TOMBOL_SIMPAN = ("#16a34a", "#15803D")     # hijau khusus tombol "Simpan Data"
TOMBOL_SIMPAN_HOVER = ("#15803d", "#166534")
TOMBOL_HAPUS_HOVER = ("#FDE2E2", "#451A1A")
TOMBOL_HAPUS_TEKS = ("#DC4B4B", "#DC2626")
TOMBOL_BAHAYA_HOVER = ("#B91C1C", "#991B1B")
TOMBOL_RESET = ("#B45309", "#D97706")
TOMBOL_RESET_HOVER = ("#92400E", "#B45309")

TAB_NETRAL = ("#5B6478", "#334155")
TAB_NETRAL_HOVER = ("#475569", "#475569")

# --- Status Aman / Waspada / Bahaya ---
STATUS_AMAN = ("#2E9E5B", "#4ADE80")
STATUS_WASPADA = ("#B45309", "#FBBF24")
STATUS_BAHAYA = ("#C96A6A", "#F87171")

WARNA_STATUS = {
    "Aman": STATUS_AMAN,
    "Waspada": STATUS_BAHAYA,
    "Bahaya": STATUS_BAHAYA,
    "Berjalan": AKSEN,
    "Belum ada data": TEKS_SEKUNDER,
}

# --- Warna Segmen Komponen Simulator Nilai ---
WARNA_KOMPONEN = [
    ("#3B82F6", "#60A5FA"),
    ("#8B5CF6", "#A78BFA"),
    ("#14B8A6", "#2DD4BF"),
    ("#F59E0B", "#FBBF24"),
    ("#EC4899", "#F472B6"),
]

# --- Warna Badge Dropdown Nilai Mutu ---
NILAI_A_BG = ("#DCFCE7", "#14532D")
NILAI_A_BTN = ("#86EFAC", "#166534")
NILAI_A_TEKS = ("#166534", "#BBF7D0")

NILAI_B_BG = ("#DBEAFE", "#1E3A8A")
NILAI_B_BTN = ("#93C5FD", "#1D4ED8")
NILAI_B_TEKS = ("#1E40AF", "#BFDBFE")

NILAI_C_BG = ("#FEF3C7", "#78350F")
NILAI_C_BTN = ("#FCD34D", "#B45309")
NILAI_C_TEKS = ("#92400E", "#FDE68A")

NILAI_D_BG = ("#FEE2E2", "#7F1D1D")
NILAI_D_BTN = ("#FCA5A5", "#991B1B")
NILAI_D_TEKS = ("#991B1B", "#FECACA")

# --- Warna Level & Status Streak ---
STREAK_PEMANASAN = ("#F59E0B", "#FBBF24")
STREAK_MENYALA = ("#FF6B00", "#FB923C")
STREAK_MEMBARA = ("#EF4444", "#F87171")
STREAK_SUPER = ("#EC4899", "#F472B6")
STREAK_LEGENDARIS = ("#8B5CF6", "#A78BFA")
STREAK_TERANCAM = ("#F97316", "#FB923C")

# --- Grafik (matplotlib, diatur manual krn tidak ikut tema ctk otomatis) ---
GRAFIK_GARIS = ("#2F5FE3", "#60A5FA")
GRAFIK_GRID = ("#D9E1F2", "#334155")
GRAFIK_AREA = ("#D7E3FB", "#1E3A8A")
GRAFIK_LATAR_FIGUR = ("#FFFFFF", "#1E293C")
GRAFIK_LATAR_PLOT = ("#FFFFFF", "#1E293C")
GRAFIK_LABEL = ("#111827", "#CBD5E1")

# --- Speech Bubble Maskot ---
BUBBLE_BG = ("#FFFFFF", "#1E293C")
BUBBLE_BORDER = ("#CBD5E1", "#3C82F5")
BUBBLE_TEKS = ("#0F172A", "#F8FAFC")


def warna_aktif(warna, mode=None):
    """Mengambil satu kode hex sesuai mode aktif (untuk Canvas, DateEntry, Matplotlib)."""
    if not isinstance(warna, (tuple, list)):
        return warna
    mode_sekarang = (mode or ctk.get_appearance_mode()).lower()
    return warna[1] if mode_sekarang == "dark" else warna[0]


def warna_terang(warna):
    """Selalu mengembalikan kode hex mode terang (untuk laporan cetak PDF)."""
    if isinstance(warna, (tuple, list)):
        return warna[0]
    return warna


def warna_status(status, mode=None):
    """Mengambil warna status sesuai mode aktif atau mode terang (jika mode='light')."""
    warna = WARNA_STATUS.get(status, TEKS_SEKUNDER)
    return warna_aktif(warna, mode) if mode else warna