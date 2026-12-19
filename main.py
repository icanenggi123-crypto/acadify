import os
import sys
import random
import uuid
import datetime
import traceback
from tkinter import messagebox, Canvas, filedialog

import customtkinter as ctk
from PIL import Image, ImageDraw, ImageTk
from tkcalendar import DateEntry

import logic
import database
import tema
import gcal_sync
import simulator

ctk.set_default_color_theme("blue")


# =====================================================================
# DATA KURIKULUM MATEMATIKA (TOTAL 144 SKS) & KUTIPAN
# =====================================================================
NILAI_VALID = ("-", "A", "A-", "B+", "B", "B-", "C+", "C", "D", "E")

KURIKULUM = {
    "Semester 1": [
        {"kode": "MALJ001", "nama": "Landasan Matematika", "sks": 4},
        {"kode": "MALJ003", "nama": "Aljabar Linear Elementer", "sks": 3},
        {"kode": "MANL001", "nama": "Geometri Analitik Datar", "sks": 3},
        {"kode": "MANL002", "nama": "Kalkulus Diferensial", "sks": 3},
        {"kode": "FST101", "nama": "Pengantar Sains, Rekayasa, dan Teknologi", "sks": 2},
        {"kode": "TEOL101", "nama": "Pendidikan Agama", "sks": 2},
        {"kode": "FCHM101", "nama": "Formasi Cerdas Humanis 1", "sks": 0},
        {"kode": "MKDU101", "nama": "Pendidikan Kewarganegaraan", "sks": 2},
        {"kode": "MKDU102", "nama": "Pendidikan Pancasila", "sks": 2},
    ],
    "Semester 2": [
        {"kode": "FTTE107", "nama": "Teologi Moral / Filsafat Moral", "sks": 2},
        {"kode": "ALJR104", "nama": "Aljabar Linear", "sks": 4},
        {"kode": "ALJR106", "nama": "Teori Bilangan", "sks": 3},
        {"kode": "ALJR107", "nama": "Matematika Diskret", "sks": 4},
        {"kode": "ANLS102", "nama": "Geometri Analitik Ruang", "sks": 3},
        {"kode": "ANLS104", "nama": "Kalkulus Integral", "sks": 4},
        {"kode": "FCHM102", "nama": "Formasi Cerdas Humanis 2", "sks": 0},
    ],
    "Semester 3": [
        {"kode": "ANLS106", "nama": "Kalkulus Peubah Banyak", "sks": 4},
        {"kode": "ANLS105", "nama": "Barisan dan Deret", "sks": 3},
        {"kode": "STTK101", "nama": "Teori Peluang", "sks": 4},
        {"kode": "MTRP101", "nama": "Pemrograman Linear", "sks": 3},
        {"kode": "MTRP106", "nama": "Pemrograman Komputer", "sks": 3},
        {"kode": "BIND101", "nama": "Bahasa Indonesia", "sks": 3},
        {"kode": "MSDT001", "nama": "Visualisasi Data (Pilihan)", "sks": 2},
    ],
    "Semester 4": [
        {"kode": "BING101", "nama": "Bahasa Inggris", "sks": 3},
        {"kode": "ALJR109", "nama": "Teori Grup", "sks": 3},
        {"kode": "ANLS107", "nama": "Kalkulus Vektor", "sks": 3},
        {"kode": "STTK102", "nama": "Statistika Matematis", "sks": 4},
        {"kode": "MTRP104", "nama": "Persamaan Diferensial Biasa", "sks": 4},
        {"kode": "MTRP107", "nama": "Analisis Numerik", "sks": 3},
    ],
    "Semester 5": [
        {"kode": "ANLS108", "nama": "Analisis Real", "sks": 4},
        {"kode": "MTRP105", "nama": "Persamaan Diferensial Parsial", "sks": 4},
        {"kode": "STTK103", "nama": "Metode Statistika", "sks": 4},
        {"kode": "STTK105", "nama": "Proses Stokastik", "sks": 3},
        {"kode": "ALJR110", "nama": "Teori Gelombang dan Lapangan", "sks": 3},
        {"kode": "ETIK101", "nama": "Etika Profesi", "sks": 2},
    ],
    "Semester 6": [
        {"kode": "KEWR101", "nama": "Kewirausahaan", "sks": 2},
        {"kode": "ANLS109", "nama": "Analisis Kompleks", "sks": 3},
        {"kode": "STTK106", "nama": "Analisis Runtun Waktu", "sks": 3},
        {"kode": "STTK107", "nama": "Statistika Multivariat Terapan", "sks": 3},
        {"kode": "MTRP109", "nama": "Pemodelan Matematis", "sks": 3},
        {"kode": "MTMK101", "nama": "Seminar Matematika", "sks": 2},
    ],
    "Semester 7": [
        {"kode": "STDL101", "nama": "Kuliah Kerja Nyata (KKN)", "sks": 3},
        {"kode": "STTK111", "nama": "Matematika Keuangan (Pilihan)", "sks": 3},
        {"kode": "MTRP110", "nama": "Pembelajaran Mesin (Pilihan)", "sks": 3},
    ],
    "Semester 8": [
        {"kode": "STTK110", "nama": "Pengendalian Mutu Statistis", "sks": 3},
        {"kode": "MTMK104", "nama": "Kapita Selekta", "sks": 3},
        {"kode": "MTMK105", "nama": "Mata Kuliah Pilihan 1", "sks": 2},
        {"kode": "MTMK106", "nama": "Mata Kuliah Pilihan 2", "sks": 2},
        {"kode": "MTMK199", "nama": "Tugas Akhir / Skripsi", "sks": 6},
    ],
}

SEMUA_NAMA_MATKUL = sorted({mk["nama"] for daftar in KURIKULUM.values() for mk in daftar})

PETA_SKS_KURIKULUM = {
    mk["nama"]: mk["sks"]
    for daftar in KURIKULUM.values()
    for mk in daftar
}

DAFTAR_QUOTE = [
    {"teks": "Anda tidak naik ke level target Anda. Anda turun ke level sistem yang Anda bangun.", "tokoh": "James Clear", "kategori": "checkin"},
    {"teks": "Kita adalah apa yang kita lakukan secara berulang. Karena itu, keunggulan bukanlah suatu tindakan tunggal, melainkan sebuah kebiasaan.", "tokoh": "Will Durant (Aristoteles)", "kategori": "checkin"},
    {"teks": "Keindahan matematika hanya menampakkan dirinya kepada para pengikutnya yang lebih sabar.", "tokoh": "Maryam Mirzakhani", "kategori": "checkin"},
    {"teks": "Kejelasan tentang apa yang benar-benar penting akan memberikan kejelasan tentang apa yang tidak perlu dikerjakan.", "tokoh": "Cal Newport", "kategori": "tugas"},
    {"teks": "Pemahaman saja tidak membangun kelancaran; latihanlah yang membangunnya.", "tokoh": "Barbara Oakley", "kategori": "tugas"},
    {"teks": "Jika kamu belum bisa memecahkan suatu masalah, pasti ada masalah yang lebih sederhana yang bisa kamu pecahkan: temukan masalah itu.", "tokoh": "George Pólya", "kategori": "tugas"},
    {"teks": "Proses bertumbuh jauh lebih berharga daripada sekadar status sudah menjadi.", "tokoh": "Carol Dweck", "kategori": "ujian"},
    {"teks": "Kesulitan memperkuat pikiran, sebagaimana kerja keras memperkuat tubuh.", "tokoh": "Seneca", "kategori": "ujian"},
    {"teks": "Ajukan pertanyaan-pertanyaan yang tampak sederhana kepada dirimu sendiri.", "tokoh": "Terence Tao", "kategori": "ujian"},
    {"teks": "Rencana di atas kertas bisa saja meleset, tetapi proses merencanakannya adalah segalanya.", "tokoh": "Dwight D. Eisenhower", "kategori": "umum"},
]

QUOTES_MASKOT = [
    "Sedikit demi sedikit, lama-lama makin dikit. Upss!",
    "Tupai aja tupai, masa kamu tupai, dahlah, lupakan saja",
    "Istirahat sebentar boleh, asal jangan lupa balik nugas ya! ☕",
    "Satu soal selesai hari ini = satu beban berkurang besok ✨",
    "Konsisten 30 menit tiap hari jauh lebih ampuh daripada SKS (Sistem Kebut Semalam) 📚",
    "Jangan lupa minum air putih dulu biar otak tetap encer 💧",
    "IPK itu maraton, bukan lari sprint. Pelan-pelan tapi pasti! 🏃",
    "Kamu sudah sejauh ini, sayang banget kalau menyerah sekarang 💪",
    "Jangan Lupa begoooooooo",
    "gak usah ngejar deadline biar deadline yg ngejar kita... ADIOSS",
]


# =====================================================================
# UTILITAS & KOMPONEN UI
# =====================================================================
def resource_path(relative_path):
    """Mendapatkan jalur absolut aset untuk mode development maupun PyInstaller .exe."""
    try:
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)


class ScrollFrameMulus(ctk.CTkScrollableFrame):
    """CTkScrollableFrame dengan buffer scroll mousewheel halus dan dukungan keyboard."""

    _semua_instance = []
    _key_bound = False

    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self._scroll_buffer = 0.0
        self._parent_canvas.configure(yscrollincrement=4)
        ScrollFrameMulus._semua_instance.append(self)

        if not ScrollFrameMulus._key_bound:
            root = self.winfo_toplevel()
            root.bind("<Up>", lambda e: ScrollFrameMulus._scroll_keyboard(-8, "units"), add="+")
            root.bind("<Down>", lambda e: ScrollFrameMulus._scroll_keyboard(8, "units"), add="+")
            root.bind("<Prior>", lambda e: ScrollFrameMulus._scroll_keyboard(-1, "pages"), add="+")
            root.bind("<Next>", lambda e: ScrollFrameMulus._scroll_keyboard(1, "pages"), add="+")
            ScrollFrameMulus._key_bound = True

    def _mouse_wheel_all(self, event):
        if not self.winfo_viewable():
            return
        widget = self.winfo_containing(event.x_root, event.y_root)
        milik_ini = False
        while widget is not None:
            if widget in (self, self._parent_canvas, self._parent_frame):
                milik_ini = True
                break
            widget = getattr(widget, "master", None)

        if not milik_ini or self._parent_canvas.yview() == (0.0, 1.0):
            return

        if sys.platform == "darwin":
            delta = -event.delta * 4.0
        elif abs(event.delta) < 60:
            arah = -1.0 if event.delta > 0 else 1.0
            delta = arah * max(3.0, abs(event.delta) / 2.0)
        else:
            delta = -event.delta / 12.0

        self._scroll_buffer += delta
        langkah = int(self._scroll_buffer)
        if langkah != 0:
            self._parent_canvas.yview_scroll(langkah, "units")
            self._scroll_buffer -= langkah

    @classmethod
    def _scroll_keyboard(cls, jumlah, satuan):
        try:
            fokus = cls._semua_instance[0].winfo_toplevel().focus_get()
            if fokus and fokus.winfo_class() in ("Listbox", "Menu", "TCombobox", "Text"):
                return
        except Exception:
            pass

        for sf in list(cls._semua_instance):
            try:
                if sf.winfo_exists() and sf.winfo_viewable():
                    if sf._parent_canvas.yview() != (0.0, 1.0):
                        sf._parent_canvas.yview_scroll(jumlah, satuan)
            except Exception:
                pass


# =====================================================================
# APLIKASI UTAMA
# =====================================================================
class AplikasiMalacsi(ctk.CTk):
    def __init__(self):
        super().__init__()
        self._startup_loading = True
        self._fig_home = None

        data_db = database.load_data()
        self.mode_tema = data_db.get("appearance_mode", "light")
        ctk.set_appearance_mode(self.mode_tema)
        self._tampilkan_splash()

        self.halaman_aktif = "home"
        self.configure(fg_color=tema.LATAR_KONTEN)
        self.title("ACADIFY - Student Academic Management System")
        lebar, tinggi = self._ukuran_awal()
        try:
            self.iconbitmap(resource_path("acadify.ico"))
        except Exception:
            pass

        self.geometry(f"{lebar}x{tinggi}")
        self.minsize(1100, 660)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- STATE / MEMORI SEMENTARA ---
        self.state_riwayat = data_db.get("riwayat", {})
        self.state_tugas = data_db.get("tugas", [])
        self.state_ujian = data_db.get("ujian", [])
        self.daftar_checkin = data_db.get("checkin", [])
        self.catatan_teks = data_db.get("catatan", "")
        self.nama_user = data_db.get("nama", "")
        self.nama_lengkap = data_db.get("nama_lengkap") or self.nama_user
        self.nim = data_db.get("nim", "")
        self.ipk_tersembunyi = data_db.get("ipk_hidden", True)
        self._target_tersimpan = data_db.get("target_ipk")
        self.is_dirty = False

        # --- SIDEBAR KIRI ---
        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0, fg_color=tema.SIDEBAR)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(5, weight=1)

        self.logo_label = ctk.CTkLabel(
            self.sidebar_frame,
            text="🎓 ACADIFY",
            text_color=tema.TEKS_TERANG,
            font=ctk.CTkFont(size=20, weight="bold"),
        )
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 30))

        self.sidebar_buttons = {}
        daftar_nav = [
            ("home", "🏠 Home"),
            ("acad", "📚 Academics"),
            ("planner", "📝 Planner & Task"),
            ("simulasi", "🧮 Simulator Nilai"),
        ]
        for i, (kunci, teks) in enumerate(daftar_nav, start=1):
            btn = ctk.CTkButton(
                self.sidebar_frame,
                text=teks,
                anchor="w",
                corner_radius=8,
                fg_color="transparent",
                hover_color=tema.SIDEBAR_HOVER,
                text_color=tema.TEKS_TERANG,
                command=lambda k=kunci: self.tampilkan_halaman(k),
            )
            btn.grid(row=i, column=0, padx=20, pady=5, sticky="ew")
            self.sidebar_buttons[kunci] = btn

        self.ikon_mode_terang = self._buat_ikon_tema("sun")
        self.ikon_mode_gelap = self._buat_ikon_tema("moon")
        self.btn_tema = ctk.CTkButton(
            self.sidebar_frame,
            text="Mode Terang" if self.mode_tema == "dark" else "Mode Gelap",
            image=self.ikon_mode_terang if self.mode_tema == "dark" else self.ikon_mode_gelap,
            compound="left",
            anchor="w",
            corner_radius=8,
            fg_color="transparent",
            hover_color=tema.SIDEBAR_HOVER,
            text_color=tema.TEKS_TERANG,
            border_width=1,
            border_color=tema.SIDEBAR_HOVER,
            command=self.toggle_mode_tema,
        )
        self.btn_tema.grid(row=5, column=0, padx=20, pady=(10, 8), sticky="sew")

        self.canvas_maskot = None
        self._buat_maskot_gambar()

        # --- AREA KONTEN KANAN ---
        self.main_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.main_frame.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        self.main_frame.grid_rowconfigure(0, weight=1)
        self.main_frame.grid_columnconfigure(0, weight=1)

        self.halaman = {}
        self._halaman_sisa_dibuat = False
        self.buat_semua_halaman(lazy=True)
        self._muat_catatan_home()

        self.bind("<Control-s>", self._shortcut_simpan)
        self.bind("<Control-S>", self._shortcut_simpan)

        if gcal_sync.apakah_terhubung():
            gcal_sync.sinkronkan_semua_async(
                self.state_tugas,
                self.state_ujian,
                on_selesai=lambda: self.after(0, self.simpan_planner),
            )

        self.tampilkan_halaman("home")

        if not self.nama_user:
            self.dialog_input_nama()

        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        self._tutup_splash()

    def _tampilkan_splash(self):
        splash = ctk.CTkToplevel(self)
        splash.withdraw()
        splash.overrideredirect(True)
        splash.configure(fg_color=tema.SIDEBAR)
        lebar, tinggi = 360, 120
        x = (splash.winfo_screenwidth() - lebar) // 2
        y = (splash.winfo_screenheight() - tinggi) // 2
        splash.geometry(f"{lebar}x{tinggi}+{x}+{y}")
        ctk.CTkLabel(
            splash,
            text="🎓 ACADIFY",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=tema.TEKS_TERANG,
        ).pack(pady=(20, 8))
        ctk.CTkLabel(
            splash,
            text="Menyiapkan aplikasi...",
            text_color=tema.SPLASH_SUBTEKS,
        ).pack()
        splash.update_idletasks()
        splash.deiconify()
        splash.update()
        self._splash = splash

    def _tutup_splash(self):
        splash = getattr(self, "_splash", None)
        if splash and splash.winfo_exists():
            splash.destroy()
        self._startup_loading = False
        if getattr(self, "frame_grafik_home", None):
            self.after(100, self.gambar_grafik_home)

    def _shortcut_simpan(self, event=None):
        """Menyimpan data dengan pintasan keyboard Ctrl + S."""
        if getattr(self, "_catatan_job", None):
            self.after_cancel(self._catatan_job)
            self._simpan_catatan()
        if self.halaman_aktif == "acad" or getattr(self, "is_dirty", False):
            self.simpan_data_akademik()
        elif self.halaman_aktif == "planner":
            self.simpan_planner()
        return "break"

    def _buat_ikon_tema(self, jenis):
        warna = tema.warna_aktif(tema.TEKS_TERANG, self.mode_tema)
        gambar = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
        gambar_draw = ImageDraw.Draw(gambar)

        if jenis == "sun":
            gambar_draw.ellipse((10, 10, 22, 22), fill=warna)
            for x1, y1, x2, y2 in (
                (16, 2, 16, 7),
                (16, 25, 16, 30),
                (2, 16, 7, 16),
                (25, 16, 30, 16),
                (6, 6, 9, 9),
                (23, 23, 26, 26),
                (23, 6, 26, 9),
                (6, 23, 9, 26),
            ):
                gambar_draw.line((x1, y1, x2, y2), fill=warna, width=2)
        else:
            gambar_draw.ellipse((5, 4, 27, 27), fill=warna)
            gambar_draw.ellipse((13, 0, 32, 19), fill=(0, 0, 0, 0))

        return ctk.CTkImage(
            light_image=gambar,
            dark_image=gambar,
            size=(16, 16),
        )

    def toggle_mode_tema(self):
        """Mengganti tampilan antara Mode Terang dan Mode Gelap secara langsung."""
        self.mode_tema = "dark" if self.mode_tema == "light" else "light"
        ctk.set_appearance_mode(self.mode_tema)
        self.btn_tema.configure(
            text="Mode Terang" if self.mode_tema == "dark" else "Mode Gelap",
            image=self.ikon_mode_terang if self.mode_tema == "dark" else self.ikon_mode_gelap,
        )
        self._buat_maskot_gambar()
        if self.halaman_aktif == "home":
            self.gambar_grafik_home()
        simulasi_ctrl = getattr(self, "simulasi_ctrl", None)
        if simulasi_ctrl:
            simulasi_ctrl.mode = self.mode_tema
            simulasi_ctrl.refresh_tema()

        data = database.load_data()
        data["appearance_mode"] = self.mode_tema
        database.save_data(data)

    def _pusatkan_dialog(self, dialog, lebar, tinggi):
        """Menempatkan dialog pop-up tepat di tengah jendela utama ACADIFY."""
        self.update_idletasks()
        x = self.winfo_rootx() + (self.winfo_width() - lebar) // 2
        y = self.winfo_rooty() + (self.winfo_height() - tinggi) // 2
        dialog.geometry(f"{lebar}x{tinggi}+{max(0, x)}+{max(0, y)}")

    @staticmethod
    def _interp_warna(warna_a, warna_b, t):
        """Interpolasi linear antara dua warna hex, t=0 -> warna_a, t=1 -> warna_b."""
        a = tema.warna_aktif(warna_a).lstrip("#")
        b = tema.warna_aktif(warna_b).lstrip("#")
        r1, g1, b1 = int(a[0:2], 16), int(a[2:4], 16), int(a[4:6], 16)
        r2, g2, b2 = int(b[0:2], 16), int(b[2:4], 16), int(b[4:6], 16)
        r = int(r1 + (r2 - r1) * t)
        g = int(g1 + (g2 - g1) * t)
        b_ = int(b1 + (b2 - b1) * t)
        return f"#{r:02x}{g:02x}{b_:02x}"

    def _gaya_dropdown_nilai(self, widget, nilai):
        """Memberi warna lembut pada dropdown sesuai mutu nilai dari modul tema."""
        if nilai in ("A", "A-"):
            fg, btn, txt = tema.NILAI_A_BG, tema.NILAI_A_BTN, tema.NILAI_A_TEKS
        elif nilai in ("B+", "B", "B-"):
            fg, btn, txt = tema.NILAI_B_BG, tema.NILAI_B_BTN, tema.NILAI_B_TEKS
        elif nilai in ("C+", "C"):
            fg, btn, txt = tema.NILAI_C_BG, tema.NILAI_C_BTN, tema.NILAI_C_TEKS
        elif nilai in ("D", "E"):
            fg, btn, txt = tema.NILAI_D_BG, tema.NILAI_D_BTN, tema.NILAI_D_TEKS
        else:
            fg, btn, txt = tema.LATAR_KONTEN, tema.GRAFIK_GRID, tema.TEKS_SEKUNDER

        widget.configure(
            fg_color=fg,
            button_color=btn,
            button_hover_color=btn,
            text_color=txt,
            dropdown_fg_color=tema.KARTU_NETRAL,
            dropdown_text_color=tema.TEKS_UTAMA,
            dropdown_hover_color=tema.LATAR_KONTEN,
        )

    def _buat_maskot_gambar(self):
        """Menggambar speech bubble reaktif + lingkaran gradasi + maskot yang bisa diklik."""
        if getattr(self, "wadah_maskot", None) and self.wadah_maskot.winfo_exists():
            self.wadah_maskot.destroy()

        skala = 1.0
        try:
            skala = self._get_widget_scaling()
        except Exception:
            try:
                skala = self._get_window_scaling()
            except Exception:
                pass

        self.wadah_maskot = ctk.CTkFrame(self.sidebar_frame, fg_color="transparent")
        self.wadah_maskot.grid(row=6, column=0, padx=14, pady=(4, 14), sticky="sew")

        self.bubble_frame = ctk.CTkFrame(
            self.wadah_maskot,
            fg_color=tema.BUBBLE_BG,
            border_width=1,
            border_color=tema.BUBBLE_BORDER,
            corner_radius=12,
            height=76,
        )
        self.bubble_frame.pack(fill="x", padx=4, pady=(0, 6))
        self.bubble_frame.pack_propagate(False)

        self.lbl_bubble_maskot = ctk.CTkLabel(
            self.bubble_frame,
            text="Halo! Klik aku kalau butuh semangat 🌰",
            text_color=tema.BUBBLE_TEKS,
            font=ctk.CTkFont(size=11, weight="bold"),
            wraplength=165,
            justify="center",
            height=58,
        )
        self.lbl_bubble_maskot.pack(fill="both", expand=True, padx=10, pady=8)

        ukuran = int(175 * skala)
        ukuran_halo = int(166 * skala)

        warna_sidebar = tema.warna_aktif(tema.SIDEBAR, self.mode_tema)
        warna_hover = tema.warna_aktif(tema.SIDEBAR_HOVER, self.mode_tema)

        self.canvas_maskot = Canvas(
            self.wadah_maskot,
            width=ukuran,
            height=ukuran,
            bg=warna_sidebar,
            highlightthickness=0,
            cursor="hand2",
        )
        self.canvas_maskot.pack(anchor="center")

        offset_halo = (ukuran - ukuran_halo) // 2
        lapisan = 6
        for i in range(lapisan, 0, -1):
            t = (lapisan - i) / (lapisan - 1)
            warna = self._interp_warna(warna_sidebar, warna_hover, t)
            margin = offset_halo + int((lapisan - i) * 11 * skala)
            self.canvas_maskot.create_oval(
                margin, margin, ukuran - margin, ukuran - margin,
                fill=warna, outline="",
            )

        path_ditemukan = resource_path("maskot.PNG")
        if not os.path.exists(path_ditemukan):
            path_ditemukan = resource_path("maskot.png")

        try:
            if not os.path.exists(path_ditemukan):
                raise FileNotFoundError(f"maskot tidak ditemukan di: {path_ditemukan}")

            img = Image.open(path_ditemukan).convert("RGBA")
            resample = getattr(Image, "Resampling", Image).LANCZOS
            img = img.resize((ukuran, ukuran), resample)

            self.gambar_maskot = ImageTk.PhotoImage(img)
            self.canvas_maskot.create_image(ukuran // 2, ukuran // 2, image=self.gambar_maskot)
        except Exception as e:
            print(f"Gagal memuat gambar maskot: {e}")
            self.canvas_maskot.create_text(
                ukuran // 2,
                ukuran // 2,
                text="🦉",
                font=("Segoe UI", int(52 * skala)),
                fill=tema.warna_aktif(tema.TEKS_TERANG, self.mode_tema),
            )

        def klik_maskot(event=None):
            if not getattr(self, "lbl_bubble_maskot", None):
                return
            daftar_quote = [f'“{q["teks"]}” — {q["tokoh"]}' for q in DAFTAR_QUOTE]
            quotes = QUOTES_MASKOT + daftar_quote
            pilihan = [q for q in quotes if q != self.lbl_bubble_maskot.cget("text")]
            pesan_baru = random.choice(pilihan or quotes)
            self._tetapkan_teks_maskot(pesan_baru)
            if getattr(self, "_job_reset_bubble", None):
                self.after_cancel(self._job_reset_bubble)
            self._job_reset_bubble = self.after(7000, self.perbarui_mood_maskot)

        self.canvas_maskot.bind("<Button-1>", klik_maskot)
        self.bubble_frame.bind("<Button-1>", klik_maskot)
        self.lbl_bubble_maskot.bind("<Button-1>", klik_maskot)

        self.perbarui_mood_maskot()

    def _tetapkan_teks_maskot(self, pesan):
        """Mengatur teks bubble tanpa mengubah ukuran atau posisi maskot."""
        if not getattr(self, "lbl_bubble_maskot", None) or not self.lbl_bubble_maskot.winfo_exists():
            return
        self.lbl_bubble_maskot.configure(text=pesan)

    def _ambil_target_ipk(self, default=3.50):
        """Membaca target IPK dari widget aktif atau fallback ke nilai tersimpan."""
        widget = getattr(self, "entry_target", None)
        raw = widget.get().strip() if widget is not None else str(self._target_tersimpan or default)
        try:
            return float(raw.replace(",", "."))
        except (ValueError, TypeError):
            return default

    def perbarui_mood_maskot(self):
        """Memperbarui pesan speech bubble maskot sesuai kondisi akademik terkini."""
        if not getattr(self, "lbl_bubble_maskot", None) or not self.lbl_bubble_maskot.winfo_exists():
            return

        hari_ini = datetime.date.today()
        tugas_aktif = logic.urutkan_tugas_aktif(self.state_tugas)
        ujian_mendatang = logic.urutkan_ujian_mendatang(self.state_ujian)

        tugas_telat = [t for t in tugas_aktif if datetime.date.fromisoformat(t["deadline"]) < hari_ini]
        tugas_hari_ini = [t for t in tugas_aktif if datetime.date.fromisoformat(t["deadline"]) == hari_ini]
        ujian_dekat = [
            u for u in ujian_mendatang
            if 0 <= (datetime.date.fromisoformat(u["tanggal"]) - hari_ini).days <= 2
        ]

        streak, _, status_streak, _ = self._analisis_streak_tiktok()
        ipk, total_sks, _ = logic.hitung_ipk_dari_riwayat(self.state_riwayat)
        target_ipk = self._ambil_target_ipk()

        if tugas_telat:
            pesan = f"Waduh, ada {len(tugas_telat)} tugas lewat deadline! Yuk cicil sekarang 👀"
        elif tugas_hari_ini:
            pesan = "Heh, ada tugas deadline hari ini! Kerjain dulu yuk 👀"
        elif ujian_dekat:
            pesan = f"Ujian {ujian_dekat[0]['matkul']} sudah dekat! Siapin catatan ya 📖"
        elif status_streak == "terancam":
            pesan = f"Streak {streak} hari hampir padam! Check-in dulu yuk ⏳"
        elif total_sks > 0 and ipk >= target_ipk:
            pesan = "Gokil, IPK kamu tembus target! Traktir kacang dong 🌰"
        elif status_streak == "menyala" and streak >= 7:
            pesan = f"{streak} hari berturut-turut! Kamu lagi on fire 🔥"
        elif status_streak == "menyala" and streak >= 1:
            pesan = f"Mantap, streak {streak} hari menyala! Pertahankan ya 🔥"
        else:
            pesan = "Semua aman terkendali! Klik aku kalau butuh semangat 🌰"

        self._tetapkan_teks_maskot(pesan)

    def _ukuran_awal(self):
        skala = 1.0
        try:
            skala = self._get_window_scaling()
        except Exception:
            pass
        lebar = min(1240, int(self.winfo_screenwidth() * 0.92 / skala))
        tinggi = min(760, int(self.winfo_screenheight() * 0.88 / skala))
        return max(lebar, 1100), max(tinggi, 660)

    def tampilkan_halaman(self, nama_halaman):
        if nama_halaman != "home" and not getattr(self, "_halaman_sisa_dibuat", False):
            self.buat_semua_halaman(lazy=False)
        self.halaman_aktif = nama_halaman
        for hal in self.halaman.values():
            hal.grid_forget()
        self.halaman[nama_halaman].grid(row=0, column=0, sticky="nsew")

        for kunci, btn in self.sidebar_buttons.items():
            btn.configure(fg_color=tema.SIDEBAR_AKTIF if kunci == nama_halaman else "transparent")

        if nama_halaman == "home":
            self.perbarui_home()
        elif nama_halaman == "planner":
            self.muat_ulang_planner()
        elif nama_halaman == "simulasi" and getattr(self, "simulasi_ctrl", None):
            self.simulasi_ctrl.render()

    def buat_semua_halaman(self, lazy=False):
        if "home" not in self.halaman:
            self.buat_halaman_home()

        if lazy:
            self.halaman["acad"] = ctk.CTkFrame(self.main_frame, fg_color="transparent")
            self.halaman["planner"] = ctk.CTkFrame(self.main_frame, fg_color="transparent")
            self.halaman["simulasi"] = ctk.CTkFrame(self.main_frame, fg_color="transparent")
            self._halaman_sisa_dibuat = False
            return

        for key in ("acad", "planner", "simulasi"):
            placeholder = self.halaman.get(key)
            if placeholder:
                placeholder.destroy()

        # 2. HALAMAN ACADEMICS
        self.halaman["acad"] = ScrollFrameMulus(self.main_frame, fg_color="transparent")
        wadah_acad = self.halaman["acad"]

        self.frame_header = ctk.CTkFrame(wadah_acad, fg_color=tema.KARTU_IPK, corner_radius=15)
        self.frame_header.pack(fill="x", pady=(0, 10))
        self.frame_header.grid_columnconfigure(0, weight=1)
        self.frame_header.grid_columnconfigure(1, weight=1)

        kiri_ipk = ctk.CTkFrame(self.frame_header, fg_color="transparent")
        kiri_ipk.grid(row=0, column=0, sticky="w", padx=20, pady=12)

        baris_angka = ctk.CTkFrame(kiri_ipk, fg_color="transparent")
        baris_angka.pack(anchor="w")
        self.lbl_ipk_besar = ctk.CTkLabel(
            baris_angka, text="0,00",
            font=ctk.CTkFont(size=46, weight="bold"),
            text_color=tema.TEKS_UTAMA,
        )
        self.lbl_ipk_besar.pack(side="left")
        self.lbl_predikat_acad = ctk.CTkLabel(
            baris_angka, text=" Belum ada data ",
            fg_color=tema.TEKS_SEKUNDER,
            text_color=tema.TEKS_STATUS_SOLID,
            corner_radius=8,
            font=ctk.CTkFont(size=11, weight="bold"),
        )
        self.lbl_predikat_acad.pack(side="left", padx=12, pady=(8, 0))

        self.lbl_ipk_info = ctk.CTkLabel(
            kiri_ipk, text="Total 0 SKS",
            font=ctk.CTkFont(size=13),
            text_color=tema.TEKS_SEKUNDER,
        )
        self.lbl_ipk_info.pack(anchor="w")

        kanan_ipk = ctk.CTkFrame(self.frame_header, fg_color=tema.KARTU_NETRAL, corner_radius=12)
        kanan_ipk.grid(row=0, column=1, sticky="e", padx=20, pady=14)
        self.lbl_acad_lulus = ctk.CTkLabel(
            kanan_ipk, text="🎓 Progres Kelulusan: 0 / 144 SKS (0%)",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=tema.TEKS_UTAMA,
        )
        self.lbl_acad_lulus.pack(anchor="w", padx=14, pady=(10, 4))
        self.bar_acad_lulus = ctk.CTkProgressBar(
            kanan_ipk, width=230, height=8,
            progress_color=tema.AKSEN, fg_color=tema.GRAFIK_GRID,
        )
        self.bar_acad_lulus.pack(padx=14, pady=(0, 10))
        self.bar_acad_lulus.set(0)

        self.frame_kontrol = ctk.CTkFrame(wadah_acad, fg_color=tema.KARTU_NETRAL, corner_radius=10)
        self.frame_kontrol.pack(fill="x", pady=(0, 10))

        self.frame_semester = ctk.CTkFrame(self.frame_kontrol, fg_color="transparent")
        self.frame_semester.pack(fill="x", padx=15, pady=10)

        ctk.CTkLabel(
            self.frame_semester, text="Pilih Semester Aktif:",
            font=ctk.CTkFont(weight="bold"), text_color=tema.TEKS_UTAMA,
        ).pack(side="left")
        self.dropdown_semester = ctk.CTkOptionMenu(
            self.frame_semester, values=list(KURIKULUM.keys()), command=self.ganti_semester
        )
        self.dropdown_semester.pack(side="left", padx=20)

        self.btn_save = ctk.CTkButton(
            self.frame_semester, text="💾 Simpan Data",
            fg_color=tema.TOMBOL_SIMPAN, hover_color=tema.TOMBOL_SIMPAN_HOVER,
            command=self.simpan_data_akademik,
        )
        self.btn_save.pack(side="right")

        self.btn_cetak = ctk.CTkButton(
            self.frame_semester, text="🖨️ Cetak Laporan",
            fg_color=tema.AKSEN, hover_color=tema.SIDEBAR_HOVER,
            command=self.ekspor_laporan_pdf,
        )
        self.btn_cetak.pack(side="right", padx=(0, 10))

        self.frame_target = ctk.CTkFrame(self.frame_kontrol, fg_color="transparent")
        self.frame_target.pack(fill="x", padx=15, pady=(0, 10))

        ctk.CTkLabel(
            self.frame_target, text="Target IPK:",
            font=ctk.CTkFont(weight="bold"), text_color=tema.TEKS_UTAMA,
        ).pack(side="left")
        self.entry_target = ctk.CTkEntry(self.frame_target, width=80)
        self.entry_target.insert(0, "3.50")
        self.entry_target.pack(side="left", padx=10)
        self.entry_target.bind("<KeyRelease>", self.hitung_realtime)

        self.lbl_target_status = ctk.CTkLabel(self.frame_target, text="", text_color=tema.TEKS_SEKUNDER)
        self.lbl_target_status.pack(side="left", padx=10)

        self.frame_matkul_list = ctk.CTkFrame(wadah_acad, fg_color=tema.KARTU_NETRAL, corner_radius=10)
        self.frame_matkul_list.pack(fill="x")

        frame_list_header = ctk.CTkFrame(self.frame_matkul_list, fg_color="transparent")
        frame_list_header.pack(fill="x", padx=15, pady=(10, 5))
        self.lbl_semester_aktif = ctk.CTkLabel(
            frame_list_header, text="Daftar Matkul",
            font=ctk.CTkFont(size=14, weight="bold"), text_color=tema.TEKS_UTAMA,
        )
        self.lbl_semester_aktif.pack(side="left")
        self.lbl_ips_sem_ini = ctk.CTkLabel(
            frame_list_header, text="IPS 0,00 | 0 SKS",
            font=ctk.CTkFont(size=13), text_color=tema.TEKS_UTAMA,
        )
        self.lbl_ips_sem_ini.pack(side="right")

        self.scroll_matkul = ctk.CTkFrame(self.frame_matkul_list, fg_color="transparent")
        self.scroll_matkul.pack(fill="x", padx=5, pady=(0, 10))

        self.dropdown_matkul_dict = {}
        self.accordion_frames = {}
        self.accordion_buttons = {}
        self.accordion_headers = {}
        self.accordion_info_labels = {}

        # 3. HALAMAN PLANNER & SIMULATOR
        self.buat_halaman_planner()
        self.halaman["simulasi"] = ScrollFrameMulus(self.main_frame, fg_color="transparent")
        self.simulasi_ctrl = simulator.ControllerSimulator(self.halaman["simulasi"], self)
        self._halaman_sisa_dibuat = True

        if self._target_tersimpan:
            self.entry_target.delete(0, "end")
            self.entry_target.insert(0, str(self._target_tersimpan))
        self.ganti_semester(self.dropdown_semester.get())

    # =====================================================================
    # HALAMAN PLANNER & TASK
    # =====================================================================
    def buat_halaman_planner(self):
        self.halaman["planner"] = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        wadah_planner = self.halaman["planner"]

        header_planner = ctk.CTkFrame(wadah_planner, fg_color="transparent")
        header_planner.pack(fill="x", pady=(0, 15))

        ctk.CTkLabel(
            header_planner, text="📝 Planner & Task",
            font=ctk.CTkFont(size=24, weight="bold"), text_color=tema.TEKS_UTAMA,
        ).pack(side="left")

        terhubung = gcal_sync.apakah_terhubung()
        self.btn_gcal = ctk.CTkButton(
            header_planner,
            text="✅ Google Calendar Terhubung" if terhubung else "📅 Hubungkan Google Calendar",
            fg_color=tema.STATUS_AMAN if terhubung else tema.AKSEN,
            hover_color=tema.SIDEBAR_HOVER,
            text_color=tema.TEKS_STATUS_SOLID,
            command=self.aksi_hubungkan_gcal,
        )
        self.btn_gcal.pack(side="right")

        self.tabview_planner = ctk.CTkTabview(
            wadah_planner,
            anchor="w",
            fg_color=tema.KARTU_NETRAL,
            segmented_button_fg_color=tema.TAB_NETRAL,
            segmented_button_selected_color=tema.AKSEN,
            segmented_button_selected_hover_color=tema.SIDEBAR_HOVER,
            segmented_button_unselected_color=tema.TAB_NETRAL,
            segmented_button_unselected_hover_color=tema.TAB_NETRAL_HOVER,
            text_color=tema.TEKS_TERANG,
        )
        self.tabview_planner.pack(fill="both", expand=True)
        self.tabview_planner._segmented_button.configure(
            height=36, font=ctk.CTkFont(size=13, weight="bold")
        )
        tab_tugas = self.tabview_planner.add("Tugas")
        tab_ujian = self.tabview_planner.add("Ujian")

        frame_header_tugas = ctk.CTkFrame(tab_tugas, fg_color="transparent")
        frame_header_tugas.pack(fill="x", pady=(0, 10))
        ctk.CTkButton(
            frame_header_tugas, text="+ Tambah Tugas",
            fg_color=tema.AKSEN, command=self.dialog_tambah_tugas,
        ).pack(side="left")

        self.scroll_tugas = ScrollFrameMulus(tab_tugas, fg_color="transparent")
        self.scroll_tugas.pack(fill="both", expand=True)

        frame_header_ujian = ctk.CTkFrame(tab_ujian, fg_color="transparent")
        frame_header_ujian.pack(fill="x", pady=(5, 10))
        ctk.CTkButton(
            frame_header_ujian, text="+ Tambah Ujian",
            fg_color=tema.AKSEN, command=self.dialog_tambah_ujian,
        ).pack(side="left")

        self.scroll_ujian = ScrollFrameMulus(tab_ujian, fg_color="transparent")
        self.scroll_ujian.pack(fill="both", expand=True)

    def aksi_hubungkan_gcal(self):
        if gcal_sync.apakah_terhubung():
            if messagebox.askyesno("Google Calendar", "Akun Google sudah terhubung.\nPutuskan koneksi dari akun ini?"):
                gcal_sync.putuskan_koneksi()
                self.btn_gcal.configure(
                    text="📅 Hubungkan Google Calendar", fg_color=tema.AKSEN,
                    text_color=tema.TEKS_STATUS_SOLID,
                )
            return

        try:
            gcal_sync.ambil_service(interaktif=True)
            self.btn_gcal.configure(
                text="✅ Google Calendar Terhubung", fg_color=tema.STATUS_AMAN,
                text_color=tema.TEKS_STATUS_SOLID,
            )
            gcal_sync.sinkronkan_semua_async(
                self.state_tugas,
                self.state_ujian,
                on_selesai=lambda: self.after(0, self.simpan_planner),
            )
            messagebox.showinfo(
                "Berhasil Terhubung",
                "Google Calendar berhasil dihubungkan!\n"
                "Semua Tugas aktif & Ujian mendatang disinkronkan ke kalender HP kamu.",
            )
        except Exception as e:
            messagebox.showerror("Gagal Menghubungkan", str(e))

    def muat_ulang_planner(self):
        for widget in self.scroll_tugas.winfo_children():
            widget.destroy()
        for widget in self.scroll_ujian.winfo_children():
            widget.destroy()

        tugas_aktif = logic.urutkan_tugas_aktif(self.state_tugas)
        tugas_selesai = [t for t in self.state_tugas if t.get("selesai")]

        if not tugas_aktif and not tugas_selesai:
            ctk.CTkLabel(
                self.scroll_tugas,
                text='Belum ada tugas. Klik "+ Tambah Tugas" untuk memulai.',
                text_color=tema.TEKS_SEKUNDER,
            ).pack(pady=20)
        else:
            for t in tugas_aktif:
                self._buat_baris_tugas(self.scroll_tugas, t, selesai=False)
            if tugas_selesai:
                ctk.CTkLabel(
                    self.scroll_tugas, text="Tugas Selesai",
                    font=ctk.CTkFont(size=13, weight="bold"),
                    text_color=tema.TEKS_SEKUNDER,
                ).pack(anchor="w", pady=(15, 5))
                for t in tugas_selesai:
                    self._buat_baris_tugas(self.scroll_tugas, t, selesai=True)

        daftar_ujian_urut = sorted(self.state_ujian, key=lambda u: (u["tanggal"], u.get("jam", "")))
        if not daftar_ujian_urut:
            ctk.CTkLabel(
                self.scroll_ujian,
                text='Belum ada jadwal ujian. Klik "+ Tambah Ujian" untuk memulai.',
                text_color=tema.TEKS_SEKUNDER,
            ).pack(pady=20)
        else:
            for u in daftar_ujian_urut:
                self._buat_baris_ujian(self.scroll_ujian, u)
        self.perbarui_mood_maskot()

    def _buat_baris_tugas(self, induk, t, selesai):
        if not selesai:
            label, terlambat = logic.label_tenggat(t["deadline"])
            hari_lagi = (datetime.date.fromisoformat(t["deadline"]) - datetime.date.today()).days
            if terlambat:
                warna_aksen = tema.STATUS_BAHAYA
            elif hari_lagi <= 2:
                warna_aksen = tema.STATUS_WASPADA
            else:
                warna_aksen = tema.AKSEN
        else:
            label = ""
            warna_aksen = tema.TEKS_SEKUNDER

        bungkus = ctk.CTkFrame(
            induk, fg_color=tema.LATAR_KONTEN, corner_radius=8,
            border_width=1, border_color=tema.GRAFIK_GRID,
        )
        bungkus.pack(fill="x", pady=4, padx=2)

        row = ctk.CTkFrame(bungkus, fg_color="transparent")
        row.pack(fill="x")

        ctk.CTkFrame(row, width=4, height=1, fg_color=warna_aksen, corner_radius=0).pack(side="left", fill="y")

        var_selesai = ctk.BooleanVar(value=selesai)
        chk = ctk.CTkCheckBox(
            row, text="", variable=var_selesai, width=22, height=22,
            corner_radius=6, border_width=2, fg_color=tema.AKSEN,
            hover_color=tema.SIDEBAR_HOVER, checkmark_color=tema.TEKS_TERANG,
            command=lambda: self.toggle_tugas_selesai(t["id"], var_selesai.get()),
        )
        chk.pack(side="left", padx=(10, 5), pady=10)

        info = ctk.CTkFrame(row, fg_color="transparent")
        info.pack(side="left", fill="x", expand=True, pady=8)

        ctk.CTkLabel(
            info, text=t["judul"],
            font=ctk.CTkFont(weight="bold", overstrike=selesai),
            text_color=tema.TEKS_SEKUNDER if selesai else tema.TEKS_UTAMA,
            anchor="w",
        ).pack(fill="x")

        subtext = (t.get("matkul") or "-") if selesai else f"{t.get('matkul') or '-'}  ·  {t['deadline']}"
        ctk.CTkLabel(
            info, text=subtext, font=ctk.CTkFont(size=11),
            text_color=tema.TEKS_SEKUNDER, anchor="w",
        ).pack(fill="x")

        if not selesai:
            ctk.CTkLabel(
                row, text=label, font=ctk.CTkFont(size=11, weight="bold"),
                text_color=warna_aksen,
            ).pack(side="left", padx=10)

        ctk.CTkButton(
            row, text="🗑", width=32, fg_color="transparent",
            hover_color=tema.TOMBOL_HAPUS_HOVER, text_color=tema.TOMBOL_HAPUS_TEKS,
            command=lambda: self.hapus_tugas(t["id"]),
        ).pack(side="right", padx=(2, 10))

        ctk.CTkButton(
            row, text="✎", width=32, font=ctk.CTkFont(size=15),
            fg_color="transparent", hover_color=tema.KARTU_IPK, text_color=tema.AKSEN,
            command=lambda tugas=t: self.dialog_edit_tugas(tugas),
        ).pack(side="right", padx=2)

    def _buat_baris_ujian(self, induk, u):
        today_iso = datetime.date.today().isoformat()
        sudah_lewat = u["tanggal"] < today_iso

        row = ctk.CTkFrame(
            induk, fg_color=tema.LATAR_KONTEN, corner_radius=8,
            border_width=1, border_color=tema.GRAFIK_GRID,
        )
        row.pack(fill="x", pady=4, padx=2)

        info = ctk.CTkFrame(row, fg_color="transparent")
        info.pack(side="left", fill="x", expand=True, padx=15, pady=10)

        ctk.CTkLabel(
            info, text=f"{u['matkul']}  ·  {u['jenis']}",
            font=ctk.CTkFont(weight="bold"),
            text_color=tema.TEKS_SEKUNDER if sudah_lewat else tema.TEKS_UTAMA,
            anchor="w",
        ).pack(fill="x")
        ctk.CTkLabel(
            info, text=f"{u['tanggal']}  pukul {u.get('jam', '-')}",
            font=ctk.CTkFont(size=11), text_color=tema.TEKS_SEKUNDER, anchor="w",
        ).pack(fill="x")

        if not sudah_lewat:
            label, _ = logic.label_tenggat(u["tanggal"])
            ctk.CTkLabel(
                row, text=label, font=ctk.CTkFont(size=11, weight="bold"),
                text_color=tema.AKSEN,
            ).pack(side="left", padx=10)
        else:
            ctk.CTkLabel(
                row, text="Sudah lewat", font=ctk.CTkFont(size=11),
                text_color=tema.TEKS_SEKUNDER,
            ).pack(side="left", padx=10)

        ctk.CTkButton(
            row, text="🗑", width=32, fg_color="transparent",
            hover_color=tema.TOMBOL_HAPUS_HOVER, text_color=tema.TOMBOL_HAPUS_TEKS,
            command=lambda: self.hapus_ujian(u["id"]),
        ).pack(side="right", padx=(2, 10))
        ctk.CTkButton(
            row, text="✎", width=32, font=ctk.CTkFont(size=15),
            fg_color="transparent", hover_color=tema.KARTU_IPK, text_color=tema.AKSEN,
            command=lambda ujian=u: self.dialog_edit_ujian(ujian),
        ).pack(side="right", padx=2)

    def simpan_planner(self):
        data = database.load_data()
        data["tugas"] = self.state_tugas
        data["ujian"] = self.state_ujian
        database.save_data(data)

    def toggle_tugas_selesai(self, tugas_id, status_selesai):
        for t in self.state_tugas:
            if t.get("id") == tugas_id:
                t["selesai"] = bool(status_selesai)
                t["tanggal_selesai"] = datetime.date.today().isoformat() if status_selesai else None
                if status_selesai:
                    gcal_sync.hapus_event_async(t.pop("gcal_event_id", None))
                    hari_ini_iso = datetime.date.today().isoformat()
                    if hari_ini_iso not in self.daftar_checkin:
                        self.aksi_checkin()
                else:
                    gcal_sync.kirim_event_async(
                        t, "tugas", on_sukses=lambda: self.after(0, self.simpan_planner)
                    )
                break
        self.simpan_planner()
        self.muat_ulang_planner()

    def hapus_tugas(self, tugas_id):
        for t in self.state_tugas:
            if t.get("id") == tugas_id:
                gcal_sync.hapus_event_async(t.get("gcal_event_id"))
                break
        self.state_tugas = [t for t in self.state_tugas if t.get("id") != tugas_id]
        self.simpan_planner()
        self.muat_ulang_planner()

    def hapus_ujian(self, ujian_id):
        for u in self.state_ujian:
            if u.get("id") == ujian_id:
                gcal_sync.hapus_event_async(u.get("gcal_event_id"))
                break
        self.state_ujian = [u for u in self.state_ujian if u.get("id") != ujian_id]
        self.simpan_planner()
        self.muat_ulang_planner()

    def dialog_tambah_tugas(self):
        self._buka_dialog_tugas(tugas_edit=None)

    def dialog_edit_tugas(self, tugas):
        self._buka_dialog_tugas(tugas_edit=tugas)

    def _buka_dialog_tugas(self, tugas_edit=None):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Edit Tugas" if tugas_edit else "Tambah Tugas")
        self._pusatkan_dialog(dialog, 380, 320)
        dialog.transient(self)
        dialog.grab_set()
        dialog.focus()

        ctk.CTkLabel(dialog, text="Judul Tugas", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=20, pady=(20, 5))
        entry_judul = ctk.CTkEntry(dialog, width=320)
        entry_judul.pack(padx=20)
        entry_judul.focus()

        ctk.CTkLabel(dialog, text="Mata Kuliah", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=20, pady=(15, 5))
        combo_matkul = ctk.CTkComboBox(dialog, width=320, values=SEMUA_NAMA_MATKUL)
        combo_matkul.set("")
        combo_matkul.pack(padx=20)

        ctk.CTkLabel(dialog, text="Deadline", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=20, pady=(15, 5))
        kalender = DateEntry(
            dialog, width=18, date_pattern="yyyy-mm-dd",
            background=tema.warna_aktif(tema.AKSEN, self.mode_tema),
            foreground=tema.warna_aktif(tema.TEKS_TERANG, self.mode_tema),
            font=("Segoe UI", 12),
        )
        kalender.pack(padx=20, anchor="w")

        if tugas_edit:
            entry_judul.insert(0, tugas_edit.get("judul", ""))
            combo_matkul.set(tugas_edit.get("matkul", ""))
            try:
                kalender.set_date(datetime.date.fromisoformat(tugas_edit["deadline"]))
            except Exception:
                pass

        def simpan(event=None):
            judul = entry_judul.get().strip()
            if not judul:
                messagebox.showwarning("Peringatan", "Judul tugas tidak boleh kosong.", parent=dialog)
                return

            if tugas_edit is not None:
                tugas_edit["judul"] = judul
                tugas_edit["matkul"] = combo_matkul.get().strip()
                tugas_edit["deadline"] = kalender.get_date().isoformat()
                self.simpan_planner()
                if not tugas_edit.get("selesai"):
                    gcal_sync.perbarui_event_async(
                        tugas_edit, "tugas", on_sukses=lambda: self.after(0, self.simpan_planner)
                    )
            else:
                tugas_baru = {
                    "id": str(uuid.uuid4())[:8],
                    "judul": judul,
                    "matkul": combo_matkul.get().strip(),
                    "deadline": kalender.get_date().isoformat(),
                    "selesai": False,
                    "tanggal_selesai": None,
                }
                self.state_tugas.append(tugas_baru)
                self.simpan_planner()
                gcal_sync.kirim_event_async(
                    tugas_baru, "tugas", on_sukses=lambda: self.after(0, self.simpan_planner)
                )

            self.muat_ulang_planner()
            dialog.destroy()

        dialog.bind("<Return>", simpan)
        entry_judul.bind("<Return>", simpan)
        ctk.CTkButton(
            dialog, text="Simpan", command=simpan,
            fg_color=tema.TOMBOL_SIMPAN, hover_color=tema.TOMBOL_SIMPAN_HOVER,
        ).pack(pady=25)

    def dialog_input_nama(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Profil Mahasiswa")
        self._pusatkan_dialog(dialog, 420, 400)
        dialog.transient(self)
        dialog.grab_set()
        dialog.focus()

        data_awal = database.load_data()
        nama_panggilan_awal = getattr(self, "nama_user", None) or data_awal.get("nama", "")
        nama_lengkap_awal = (
            getattr(self, "nama_lengkap", None)
            or data_awal.get("nama_lengkap")
            or nama_panggilan_awal
        )
        nim_awal = getattr(self, "nim", None)
        if nim_awal is None:
            nim_awal = data_awal.get("nim", "")
        nim_awal = str(nim_awal or "")

        ctk.CTkLabel(
            dialog, text="Lengkapi profil akademik",
            font=ctk.CTkFont(size=18, weight="bold"),
        ).pack(pady=(20, 12))

        ctk.CTkLabel(dialog, text="Nama Lengkap").pack(anchor="w", padx=45, pady=(4, 0))
        entry_nama_lengkap = ctk.CTkEntry(dialog, width=330, placeholder_text="Nama Lengkap")
        entry_nama_lengkap.insert(0, nama_lengkap_awal or "")
        entry_nama_lengkap.pack(pady=5)
        ctk.CTkLabel(dialog, text="Nama Panggilan").pack(anchor="w", padx=45, pady=(4, 0))
        entry_nama = ctk.CTkEntry(dialog, width=330, placeholder_text="Nama Panggilan")
        entry_nama.insert(0, nama_panggilan_awal or "")
        entry_nama.pack(pady=5)
        ctk.CTkLabel(dialog, text="NIM (opsional)").pack(anchor="w", padx=45, pady=(4, 0))
        entry_nim = ctk.CTkEntry(dialog, width=330, placeholder_text="NIM (opsional)")
        entry_nim.insert(0, nim_awal or "")
        entry_nim.pack(pady=5)
        entry_nama_lengkap.focus()

        def simpan_nama(event=None):
            nama_lengkap_baru = entry_nama_lengkap.get().strip()
            nama_panggilan_baru = entry_nama.get().strip()
            nim_baru = entry_nim.get().strip()
            if not nama_lengkap_baru or not nama_panggilan_baru:
                messagebox.showwarning(
                    "Peringatan",
                    "Nama Lengkap dan Nama Panggilan tidak boleh kosong.",
                    parent=dialog,
                )
                return

            data = database.load_data()
            data["nama_lengkap"] = nama_lengkap_baru
            data["nama"] = nama_panggilan_baru
            data["nim"] = nim_baru
            database.save_data(data)
            self.nama_lengkap = nama_lengkap_baru
            self.nama_user = nama_panggilan_baru
            self.nim = nim_baru
            self.perbarui_home()
            dialog.destroy()

        dialog.bind("<Return>", simpan_nama)
        ctk.CTkButton(
            dialog, text="Simpan Profil", command=simpan_nama,
            fg_color=tema.TOMBOL_SIMPAN, hover_color=tema.TOMBOL_SIMPAN_HOVER,
        ).pack(pady=(18, 20))

    def dialog_tambah_ujian(self):
        self._buka_dialog_ujian(ujian_edit=None)

    def dialog_edit_ujian(self, ujian):
        self._buka_dialog_ujian(ujian_edit=ujian)

    def _buka_dialog_ujian(self, ujian_edit=None):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Edit Jadwal Ujian" if ujian_edit else "Tambah Jadwal Ujian")
        self._pusatkan_dialog(dialog, 380, 400)
        dialog.transient(self)
        dialog.grab_set()
        dialog.focus()

        ctk.CTkLabel(dialog, text="Mata Kuliah", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=20, pady=(20, 5))
        combo_matkul = ctk.CTkComboBox(dialog, width=320, values=SEMUA_NAMA_MATKUL)
        combo_matkul.set("")
        combo_matkul.pack(padx=20)

        ctk.CTkLabel(dialog, text="Jenis Ujian", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=20, pady=(15, 5))
        dropdown_jenis = ctk.CTkOptionMenu(dialog, width=320, values=["UTS", "UAS", "Kuis"])
        dropdown_jenis.pack(padx=20)

        ctk.CTkLabel(dialog, text="Tanggal", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=20, pady=(15, 5))
        kalender = DateEntry(
            dialog, width=18, date_pattern="yyyy-mm-dd",
            background=tema.warna_aktif(tema.AKSEN, self.mode_tema),
            foreground=tema.warna_aktif(tema.TEKS_TERANG, self.mode_tema),
            font=("Segoe UI", 12),
        )
        kalender.pack(padx=20, anchor="w")

        ctk.CTkLabel(
            dialog, text="Jam (format 24 jam, contoh 10:00)",
            font=ctk.CTkFont(weight="bold"),
        ).pack(anchor="w", padx=20, pady=(15, 5))
        entry_jam = ctk.CTkEntry(dialog, width=320)
        entry_jam.insert(0, "08:00")
        entry_jam.pack(padx=20)

        if ujian_edit:
            combo_matkul.set(ujian_edit.get("matkul", ""))
            dropdown_jenis.set(ujian_edit.get("jenis", "UTS"))
            try:
                kalender.set_date(datetime.date.fromisoformat(ujian_edit["tanggal"]))
            except Exception:
                pass
            entry_jam.delete(0, "end")
            entry_jam.insert(0, ujian_edit.get("jam", "08:00"))

        def simpan(event=None):
            matkul = combo_matkul.get().strip()
            jam = entry_jam.get().strip().replace(".", ":")
            if not matkul:
                messagebox.showwarning("Peringatan", "Mata kuliah tidak boleh kosong.", parent=dialog)
                return
            try:
                jam_normal = datetime.datetime.strptime(jam, "%H:%M").strftime("%H:%M")
            except ValueError:
                messagebox.showwarning("Peringatan", "Format jam harus HH:MM, contoh 10:00 atau 10.00.", parent=dialog)
                return

            if ujian_edit is not None:
                ujian_edit["matkul"] = matkul
                ujian_edit["jenis"] = dropdown_jenis.get()
                ujian_edit["tanggal"] = kalender.get_date().isoformat()
                ujian_edit["jam"] = jam_normal
                self.simpan_planner()
                gcal_sync.perbarui_event_async(
                    ujian_edit, "ujian", on_sukses=lambda: self.after(0, self.simpan_planner)
                )
            else:
                ujian_baru = {
                    "id": str(uuid.uuid4())[:8],
                    "matkul": matkul,
                    "jenis": dropdown_jenis.get(),
                    "tanggal": kalender.get_date().isoformat(),
                    "jam": jam_normal,
                }
                self.state_ujian.append(ujian_baru)
                self.simpan_planner()
                gcal_sync.kirim_event_async(
                    ujian_baru, "ujian", on_sukses=lambda: self.after(0, self.simpan_planner)
                )

            self.muat_ulang_planner()
            dialog.destroy()

        dialog.bind("<Return>", simpan)
        entry_jam.bind("<Return>", simpan)
        ctk.CTkButton(
            dialog, text="Simpan", command=simpan,
            fg_color=tema.TOMBOL_SIMPAN, hover_color=tema.TOMBOL_SIMPAN_HOVER,
        ).pack(pady=25)

    # =====================================================================
    # HALAMAN HOME
    # =====================================================================
    def _kartu(self, induk, warna, **tata):
        kartu = ctk.CTkFrame(
            induk, fg_color=warna, corner_radius=16,
            border_width=1, border_color=tema.GRAFIK_GRID,
        )
        kartu.grid(**tata)
        return kartu

    def _judul_kartu(self, kartu, teks):
        ctk.CTkLabel(
            kartu, text=teks, text_color=tema.TEKS_SEKUNDER,
            font=ctk.CTkFont(size=13, weight="bold"),
        ).pack(anchor="w", padx=16, pady=(14, 0))

    def buat_halaman_home(self):
        self.halaman["home"] = ctk.CTkFrame(self.main_frame, fg_color=tema.LATAR_KONTEN, corner_radius=16)
        home = self.halaman["home"]
        home.grid_columnconfigure(0, weight=2)
        home.grid_columnconfigure(1, weight=1, minsize=300)
        home.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(home, fg_color="transparent")
        header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=20, pady=(16, 8))

        baris_sapaan = ctk.CTkFrame(header, fg_color="transparent")
        baris_sapaan.pack(anchor="w")
        self.lbl_sapaan = ctk.CTkLabel(
            baris_sapaan, text="Selamat datang!", text_color=tema.TEKS_UTAMA,
            font=ctk.CTkFont(size=26, weight="bold"),
        )
        self.lbl_sapaan.pack(side="left")
        ctk.CTkButton(
            baris_sapaan, text="✏️", width=32, height=32, fg_color="transparent",
            hover_color=tema.KARTU_IPK, text_color=tema.TEKS_SEKUNDER,
            command=self.dialog_input_nama,
        ).pack(side="left", padx=8)
        ctk.CTkLabel(
            header, text="Pantau progres akademikmu di sini!",
            text_color=tema.TEKS_SEKUNDER, font=ctk.CTkFont(size=13),
        ).pack(anchor="w")

        kiri = ctk.CTkFrame(home, fg_color="transparent")
        kiri.grid(row=1, column=0, sticky="nsew", padx=(20, 8), pady=(0, 16))
        kiri.grid_columnconfigure(0, weight=1)
        kiri.grid_columnconfigure(1, weight=1)
        kiri.grid_columnconfigure(2, weight=1)
        kiri.grid_rowconfigure(1, weight=1)

        # Kartu IPK
        kartu_ipk = self._kartu(kiri, tema.KARTU_IPK, row=0, column=0, sticky="nsew", padx=(0, 6))
        header_ipk = ctk.CTkFrame(kartu_ipk, fg_color="transparent")
        header_ipk.pack(fill="x", padx=16, pady=(14, 0))
        ctk.CTkLabel(
            header_ipk, text="📊  IPK", text_color=tema.TEKS_SEKUNDER,
            font=ctk.CTkFont(size=13, weight="bold"),
        ).pack(side="left")

        self.btn_toggle_ipk = ctk.CTkButton(
            header_ipk, text="👁", width=28, height=24, corner_radius=6,
            fg_color="transparent", hover_color=tema.GRAFIK_GRID,
            text_color=tema.TEKS_SEKUNDER, font=ctk.CTkFont(size=13),
            command=self.toggle_ipk_home,
        )
        self.btn_toggle_ipk.pack(side="right")

        self.lbl_ipk_home = ctk.CTkLabel(
            kartu_ipk, text="*,**", text_color=tema.TEKS_UTAMA,
            font=ctk.CTkFont(size=36, weight="bold"),
        )
        self.lbl_ipk_home.pack(anchor="w", padx=16)
        self.lbl_sks_home = ctk.CTkLabel(
            kartu_ipk, text="Total 0 SKS", text_color=tema.TEKS_SEKUNDER,
            font=ctk.CTkFont(size=12),
        )
        self.lbl_sks_home.pack(anchor="w", padx=16, pady=(0, 14))

        # Kartu Kelulusan
        kartu_kelulusan = self._kartu(kiri, tema.KARTU_SESI, row=0, column=1, sticky="nsew", padx=6)
        self._judul_kartu(kartu_kelulusan, "🎓  Kelulusan")
        self.lbl_kelulusan_angka = ctk.CTkLabel(
            kartu_kelulusan, text="0 / 144", text_color=tema.TEKS_UTAMA,
            font=ctk.CTkFont(size=28, weight="bold"),
        )
        self.lbl_kelulusan_angka.pack(anchor="w", padx=16, pady=(4, 0))
        self.bar_sp_sks = ctk.CTkProgressBar(
            kartu_kelulusan, height=8, progress_color=tema.AKSEN, fg_color=tema.GRAFIK_GRID
        )
        self.bar_sp_sks.pack(fill="x", padx=16, pady=(10, 2))
        self.bar_sp_sks.set(0)
        self.lbl_sp_progres = ctk.CTkLabel(
            kartu_kelulusan, text="0 SKS (0%)",
            text_color=tema.TEKS_SEKUNDER, font=ctk.CTkFont(size=11),
        )
        self.lbl_sp_progres.pack(anchor="w", padx=16, pady=(0, 14))

        # Kartu Streak
        kartu_streak = self._kartu(kiri, tema.KARTU_STREAK, row=0, column=2, sticky="nsew", padx=(6, 0))
        self._judul_kartu(kartu_streak, "⭐  Streak")
        self.lbl_streak = ctk.CTkLabel(
            kartu_streak, text="0", text_color=tema.TEKS_UTAMA,
            font=ctk.CTkFont(size=36, weight="bold"),
        )
        self.lbl_streak.pack(anchor="w", padx=16)
        self.lbl_rekor = ctk.CTkLabel(
            kartu_streak, text="Rekor: 0 hari",
            text_color=tema.TEKS_SEKUNDER, font=ctk.CTkFont(size=12),
        )
        self.lbl_rekor.pack(anchor="w", padx=16)
        self.btn_checkin = ctk.CTkButton(
            kartu_streak, text="Check-in hari ini", height=30,
            fg_color=tema.AKSEN,
            text_color=tema.TEKS_STATUS_SOLID,
            text_color_disabled=tema.TEKS_STATUS_SOLID,
            command=self.aksi_checkin,
        )
        self.btn_checkin.pack(fill="x", padx=16, pady=(8, 14))

        # Kartu grafik IPS per semester
        self.kartu_grafik_home = self._kartu(
            kiri, tema.KARTU_NETRAL, row=1, column=0, columnspan=3, sticky="nsew", pady=(12, 0)
        )
        self._judul_kartu(self.kartu_grafik_home, "📈  IPS per Semester")
        self.frame_grafik_home = ctk.CTkFrame(self.kartu_grafik_home, fg_color="transparent")
        self.frame_grafik_home.pack(fill="both", expand=True, padx=12, pady=(4, 12))

        # Kolom kanan
        kanan = ctk.CTkFrame(home, fg_color="transparent")
        kanan.grid(row=1, column=1, sticky="nsew", padx=(8, 20), pady=(0, 16))
        kanan.grid_columnconfigure(0, weight=1)
        kanan.grid_rowconfigure(0, weight=3, minsize=170)
        kanan.grid_rowconfigure(1, weight=3, minsize=180)
        kanan.grid_rowconfigure(2, weight=0)
        kanan.grid_rowconfigure(3, weight=0)

        self.kartu_tugas_home = self._kartu(kanan, tema.KARTU_NETRAL, row=0, column=0, sticky="nsew")
        self._judul_kartu(self.kartu_tugas_home, "📝  Tugas")
        self.frame_tugas_home_isi = ctk.CTkFrame(self.kartu_tugas_home, fg_color="transparent")
        self.frame_tugas_home_isi.pack(fill="both", expand=True, padx=12, pady=(6, 12))

        self.kartu_ujian_home = self._kartu(kanan, tema.KARTU_NETRAL, row=1, column=0, sticky="nsew", pady=(12, 0))
        self._judul_kartu(self.kartu_ujian_home, "🗓  Jadwal Ujian")
        self.frame_ujian_home_isi = ctk.CTkFrame(self.kartu_ujian_home, fg_color="transparent")
        self.frame_ujian_home_isi.pack(fill="both", expand=True, padx=12, pady=(6, 12))

        self.kartu_sesi_home = self._kartu(kanan, tema.KARTU_SESI, row=2, column=0, sticky="nsew", pady=(12, 0))
        baris_judul = ctk.CTkFrame(self.kartu_sesi_home, fg_color="transparent")
        baris_judul.pack(fill="x", padx=16, pady=(14, 6))
        ctk.CTkLabel(
            baris_judul, text="🎓  Sesi Program", text_color=tema.TEKS_SEKUNDER,
            font=ctk.CTkFont(size=13, weight="bold"),
        ).pack(side="left")
        self.lbl_sp_badge = ctk.CTkLabel(
            baris_judul, text="-", text_color=tema.TEKS_STATUS_SOLID,
            fg_color=tema.TEKS_SEKUNDER, corner_radius=8,
            font=ctk.CTkFont(size=11, weight="bold"),
        )
        self.lbl_sp_badge.pack(side="right")

        self.sp_baris = {}
        for kunci, label in (("ipk", "IPK"), ("sks", "SKS lulus"), ("d", "Nilai D")):
            baris = ctk.CTkFrame(self.kartu_sesi_home, fg_color="transparent")
            baris.pack(fill="x", padx=16, pady=1)
            ctk.CTkLabel(baris, text=label, text_color=tema.TEKS_SEKUNDER, font=ctk.CTkFont(size=12)).pack(side="left")
            lbl_nilai = ctk.CTkLabel(
                baris, text="-", text_color=tema.TEKS_SEKUNDER,
                font=ctk.CTkFont(size=12, weight="bold"),
            )
            lbl_nilai.pack(side="right")
            self.sp_baris[kunci] = lbl_nilai
        ctk.CTkLabel(self.kartu_sesi_home, text="", height=6).pack(pady=(0, 8))

        self.kartu_catatan_home = self._kartu(kanan, tema.KARTU_NETRAL, row=3, column=0, sticky="nsew", pady=(12, 0))
        self._judul_kartu(self.kartu_catatan_home, "💬  Catatan")
        self._placeholder_catatan = "Tulis kata-kata harianmu di sini…"
        self.txt_catatan = ctk.CTkTextbox(
            self.kartu_catatan_home, height=80, fg_color=tema.LATAR_KONTEN,
            text_color=tema.TEKS_SEKUNDER, wrap="word", border_width=0,
            font=ctk.CTkFont(size=12),
        )
        self.txt_catatan.pack(fill="both", expand=True, padx=16, pady=(6, 16))
        self.txt_catatan.bind("<KeyRelease>", self._on_catatan_ketik)
        self.txt_catatan.bind("<FocusIn>", self._on_catatan_focus_in)
        self.txt_catatan.bind("<FocusOut>", self._on_catatan_focus_out)
        self._catatan_job = None

    def toggle_ipk_home(self):
        self.ipk_tersembunyi = not self.ipk_tersembunyi
        data = database.load_data()
        data["ipk_hidden"] = self.ipk_tersembunyi
        database.save_data(data)

        self._perbarui_tampilan_ipk()
        self._perbarui_kartu_sesi()

    def _perbarui_tampilan_ipk(self):
        ipk, total_sks, _ = logic.hitung_ipk_dari_riwayat(self.state_riwayat)
        if self.ipk_tersembunyi:
            self.lbl_ipk_home.configure(text="*,**")
            self.btn_toggle_ipk.configure(text="👁")
        else:
            self.lbl_ipk_home.configure(text=f"{ipk:.2f}".replace(".", ","))
            self.btn_toggle_ipk.configure(text="🙈")
        self.lbl_sks_home.configure(text=f"Total {total_sks} SKS")

    def perbarui_home(self):
        jam = datetime.datetime.now().hour
        if jam < 11:
            waktu = "pagi"
        elif jam < 15:
            waktu = "siang"
        elif jam < 19:
            waktu = "sore"
        else:
            waktu = "malam"
        nama_tampil = getattr(self, "nama_user", None) or "Mahasiswa"
        self.lbl_sapaan.configure(text=f"Selamat {waktu}, {nama_tampil}")

        self._perbarui_tampilan_ipk()
        self._perbarui_kartu_kelulusan()
        self._perbarui_kartu_sesi()
        self._perbarui_kartu_streak()
        if not getattr(self, "_startup_loading", False):
            self.gambar_grafik_home()
        self._perbarui_panel_tugas_home()
        self._perbarui_panel_ujian_home()
        self.perbarui_mood_maskot()

    def _perbarui_kartu_kelulusan(self):
        progres = logic.hitung_progres_sks(self.state_riwayat)
        self.bar_sp_sks.set(progres["persen"] / 100)
        self.lbl_kelulusan_angka.configure(text=f"{progres['sks_lulus']} / {progres['target']}")
        self.lbl_sp_progres.configure(text=f"{progres['sks_lulus']} SKS tercapai ({progres['persen']:.0f}%)")

    def _perbarui_kartu_sesi(self):
        status = logic.status_sesi_program(self.state_riwayat)

        if not status["ada_data"]:
            self.lbl_sp_badge.configure(
                text=" Kosong ", fg_color=tema.TEKS_SEKUNDER,
                text_color=tema.TEKS_STATUS_SOLID,
            )
            for lbl in self.sp_baris.values():
                lbl.configure(text="-", text_color=tema.TEKS_SEKUNDER)
            return

        keseluruhan = status["status_keseluruhan"]
        self.lbl_sp_badge.configure(
            text=f" {keseluruhan} ",
            fg_color=tema.WARNA_STATUS.get(keseluruhan, tema.TEKS_SEKUNDER),
            text_color=tema.TEKS_STATUS_SOLID,
        )

        ipk_str = "*,**" if self.ipk_tersembunyi else f"{status['ipk']:.2f}".replace(".", ",")
        self.sp_baris["ipk"].configure(
            text=ipk_str,
            text_color=tema.WARNA_STATUS.get(status["status_ipk"], tema.TEKS_SEKUNDER),
        )
        self.sp_baris["sks"].configure(
            text=f"{status['sks_lulus']}/{logic.SP_SKS_MIN}",
            text_color=tema.WARNA_STATUS.get(status["status_sks"], tema.TEKS_SEKUNDER),
        )
        self.sp_baris["d"].configure(
            text=f"{status['sks_d']} / {logic.SP_D_MAKS_SKS} SKS",
            text_color=tema.WARNA_STATUS.get(status["status_d"], tema.TEKS_SEKUNDER),
        )

    def _info_level_tiktok(self, n):
        if n <= 0:
            return tema.TEKS_SEKUNDER, "Belum menyala"
        if n < 3:
            return tema.STREAK_PEMANASAN, "Pemanasan"
        if n < 10:
            return tema.STREAK_MENYALA, "Api Menyala"
        if n < 30:
            return tema.STREAK_MEMBARA, "Membara"
        if n < 100:
            return tema.STREAK_SUPER, "Super Streak"
        return tema.STREAK_LEGENDARIS, "Legendaris"

    def _analisis_streak_tiktok(self):
        tanggal_valid = set()
        for tgl in self.daftar_checkin:
            try:
                tanggal_valid.add(datetime.date.fromisoformat(tgl))
            except (ValueError, TypeError):
                continue

        rekor = 0
        streak_urut = 0
        prev = None
        for tgl in sorted(tanggal_valid):
            streak_urut = streak_urut + 1 if (prev and (tgl - prev).days == 1) else 1
            rekor = max(rekor, streak_urut)
            prev = tgl

        hari_ini = datetime.date.today()
        kemarin = hari_ini - datetime.timedelta(days=1)
        dua_hari_lalu = hari_ini - datetime.timedelta(days=2)

        def hitung_mundur(mulai_dari):
            total = 0
            cursor = mulai_dari
            while cursor in tanggal_valid:
                total += 1
                cursor -= datetime.timedelta(days=1)
            return total

        if hari_ini in tanggal_valid:
            streak = hitung_mundur(hari_ini)
            return streak, max(rekor, streak), "menyala", 0
        if kemarin in tanggal_valid:
            streak = hitung_mundur(kemarin)
            return streak, max(rekor, streak), "terancam", 0
        streak_putus = hitung_mundur(dua_hari_lalu) if dua_hari_lalu in tanggal_valid else 0
        return 0, rekor, "mati", streak_putus

    def _perbarui_kartu_streak(self):
        streak, rekor, status, streak_putus = self._analisis_streak_tiktok()
        warna, level = self._info_level_tiktok(streak)

        hari_ini = datetime.date.today()
        data = database.load_data()
        bulan_ini = hari_ini.strftime("%Y-%m")
        jatah_restore_ada = data.get("streak_restore_bulan") != bulan_ini

        if status == "menyala":
            self.lbl_streak.configure(text=f"{streak} 🔥", text_color=warna)
            self.lbl_rekor.configure(text=f"{level} · Rekor: {rekor} hari")
            self.btn_checkin.configure(
                text="Sudah check-in ✓", state="disabled",
                fg_color=tema.STATUS_AMAN, command=self.aksi_checkin,
            )
        elif status == "terancam":
            self.lbl_streak.configure(text=f"{streak} ⏳", text_color=tema.STREAK_TERANCAM)
            self.lbl_rekor.configure(text="⏳ Check-in hari ini biar tak padam!")
            self.btn_checkin.configure(
                text="🔥 Nyalakan Streak", state="normal",
                fg_color=tema.STREAK_MENYALA, command=self.aksi_checkin,
            )
        else:
            self.lbl_streak.configure(text="0", text_color=tema.TEKS_SEKUNDER)
            if streak_putus > 0 and jatah_restore_ada:
                self.lbl_rekor.configure(text=f"Streak {streak_putus} hari padam")
                self.btn_checkin.configure(
                    text="🔥 Pulihkan Streak (1x/bln)", state="normal",
                    fg_color=tema.STREAK_SUPER, command=self.pulihkan_streak,
                )
            else:
                self.lbl_rekor.configure(text=f"Belum menyala · Rekor: {rekor} hari")
                self.btn_checkin.configure(
                    text="Check-in hari ini", state="normal",
                    fg_color=tema.AKSEN, command=self.aksi_checkin,
                )

    def aksi_checkin(self):
        hari_ini_iso = datetime.date.today().isoformat()
        if hari_ini_iso not in self.daftar_checkin:
            self.daftar_checkin.append(hari_ini_iso)
        data = database.load_data()
        data["checkin"] = self.daftar_checkin
        database.save_data(data)
        self._perbarui_kartu_streak()

    def pulihkan_streak(self):
        hari_ini = datetime.date.today()
        kemarin_iso = (hari_ini - datetime.timedelta(days=1)).isoformat()
        hari_ini_iso = hari_ini.isoformat()

        for tgl in (kemarin_iso, hari_ini_iso):
            if tgl not in self.daftar_checkin:
                self.daftar_checkin.append(tgl)

        data = database.load_data()
        data["checkin"] = self.daftar_checkin
        data["streak_restore_bulan"] = hari_ini.strftime("%Y-%m")
        database.save_data(data)

        self._perbarui_kartu_streak()
        messagebox.showinfo("Streak Dipulihkan!", "Streak berhasil disambung kembali dan check-in hari ini tercatat! 🔥")

    # --- GRAFIK IPS BESAR DI HOME ---
    def gambar_grafik_home(self):
        import matplotlib.pyplot as plt
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

        _, _, ips_per_sem = logic.hitung_ipk_dari_riwayat(self.state_riwayat)
        target_val = self._ambil_target_ipk()
        dropdown_semester = getattr(self, "dropdown_semester", None)
        sem_aktif = dropdown_semester.get() if dropdown_semester else "Semester 8"

        cache_key = (self.mode_tema, sem_aktif, target_val, repr(ips_per_sem))
        if getattr(self, "_cache_kunci_grafik", None) == cache_key:
            return
        self._cache_kunci_grafik = cache_key

        if self._fig_home is not None:
            plt.close(self._fig_home)
            self._fig_home = None

        for widget in self.frame_grafik_home.winfo_children():
            widget.destroy()

        angka_aktif = int(sem_aktif.split(" ")[1])
        semesters = [f"Semester {i}" for i in range(1, angka_aktif + 1)]
        nilai_ips = [ips_per_sem.get(s, 0.0) for s in semesters]
        x_labels = [s.replace("Semester ", "Sem ") for s in semesters]
        x_pos = list(range(len(x_labels)))

        w_fig = tema.warna_aktif(tema.GRAFIK_LATAR_FIGUR, self.mode_tema)
        w_plot = tema.warna_aktif(tema.GRAFIK_LATAR_PLOT, self.mode_tema)
        w_garis = tema.warna_aktif(tema.GRAFIK_GARIS, self.mode_tema)
        w_area = tema.warna_aktif(tema.GRAFIK_AREA, self.mode_tema)
        w_label = tema.warna_aktif(tema.GRAFIK_LABEL, self.mode_tema)
        w_grid = tema.warna_aktif(tema.GRAFIK_GRID, self.mode_tema)
        w_aman = tema.warna_aktif(tema.STATUS_AMAN, self.mode_tema)

        fig, ax = plt.subplots(figsize=(6.5, 2.8), dpi=100)
        self._fig_home = fig
        fig.patch.set_facecolor(w_fig)
        ax.set_facecolor(w_plot)

        ax.plot(x_pos, nilai_ips, marker="o", color=w_garis, linewidth=2.5, markersize=7, zorder=3)
        ax.fill_between(x_pos, nilai_ips, 0, color=w_area, alpha=0.6, zorder=1)

        for x, y in zip(x_pos, nilai_ips):
            ax.annotate(
                f"{y:.2f}".replace(".", ","),
                (x, y),
                textcoords="offset points",
                xytext=(0, 10),
                ha="center",
                fontsize=9,
                fontweight="bold",
                color=w_label,
            )

        ax.set_xticks(x_pos)
        ax.set_xticklabels(x_labels, color=w_label)
        ax.tick_params(colors=w_label, length=0)
        ax.grid(True, axis="y", linestyle="--", alpha=0.4, color=w_grid)
        for spine in ax.spines.values():
            spine.set_visible(False)

        default_xlim = (-0.5, len(x_pos) - 0.5) if x_pos else (-0.5, 0.5)
        default_ylim = (0.0, 4.4)
        ax.set_xlim(*default_xlim)
        ax.set_yticks([0, 1, 2, 3, 4])
        ax.set_ylim(*default_ylim)

        if 0 < target_val <= 4.0:
            ax.axhline(target_val, color=w_aman, linestyle=":", linewidth=1.3, alpha=0.8, zorder=2)
            ax.text(
                len(x_pos) - 0.52, target_val + 0.08,
                f"Target {target_val:.2f}".replace(".", ","),
                fontsize=8, color=w_aman, ha="right", fontweight="bold",
            )

        LIMIT_XLIM = (-1.0, (len(x_pos) if x_pos else 1) + 0.5)
        LIMIT_YLIM = (-0.5, 4.8)
        MIN_X_SPAN = 1.0
        MIN_Y_SPAN = 0.5

        fig.tight_layout(pad=1.2)
        canvas = FigureCanvasTkAgg(fig, master=self.frame_grafik_home)
        canvas.draw()
        widget_canvas = canvas.get_tk_widget()
        widget_canvas.pack(fill="both", expand=True)

        def _clamp(lo, hi, batas_lo, batas_hi, min_span):
            span = hi - lo
            if span < min_span:
                tengah = (lo + hi) / 2
                lo, hi = tengah - min_span / 2, tengah + min_span / 2
                span = min_span
            if lo < batas_lo:
                lo, hi = batas_lo, batas_lo + span
            if hi > batas_hi:
                hi, lo = batas_hi, batas_hi - span
            return lo, hi

        def on_scroll(event):
            faktor = 0.9 if event.delta > 0 else 1.1
            xlim, ylim = ax.get_xlim(), ax.get_ylim()
            x_tengah, y_tengah = sum(xlim) / 2, sum(ylim) / 2
            x_span = (xlim[1] - xlim[0]) * faktor
            y_span = (ylim[1] - ylim[0]) * faktor
            ax.set_xlim(*_clamp(x_tengah - x_span / 2, x_tengah + x_span / 2, *LIMIT_XLIM, MIN_X_SPAN))
            ax.set_ylim(*_clamp(y_tengah - y_span / 2, y_tengah + y_span / 2, *LIMIT_YLIM, MIN_Y_SPAN))
            canvas.draw_idle()

        def on_shift_scroll(event):
            xlim = ax.get_xlim()
            span = xlim[1] - xlim[0]
            geser = span * 0.1 if event.delta > 0 else -span * 0.1
            ax.set_xlim(*_clamp(xlim[0] + geser, xlim[1] + geser, *LIMIT_XLIM, span))
            canvas.draw_idle()

        def reset_view():
            ax.set_xlim(*default_xlim)
            ax.set_ylim(*default_ylim)
            canvas.draw_idle()

        widget_canvas.bind("<MouseWheel>", on_scroll)
        widget_canvas.bind("<Shift-MouseWheel>", on_shift_scroll)

        btn_reset = ctk.CTkButton(
            self.frame_grafik_home, text="⟲", width=28, height=24,
            fg_color=tema.AKSEN, hover_color=tema.SIDEBAR_HOVER, command=reset_view,
        )
        btn_reset.place(relx=0.99, rely=0.02, anchor="ne")

    def _perbarui_panel_tugas_home(self):
        for widget in self.frame_tugas_home_isi.winfo_children():
            widget.destroy()

        MAKS = 2
        tugas_aktif = logic.urutkan_tugas_aktif(self.state_tugas)
        if not tugas_aktif:
            ctk.CTkLabel(
                self.frame_tugas_home_isi, text="Tidak ada tugas aktif 🎉",
                text_color=tema.TEKS_SEKUNDER, font=ctk.CTkFont(size=12),
            ).pack(pady=10)
            return

        for t in tugas_aktif[:MAKS]:
            row = ctk.CTkFrame(self.frame_tugas_home_isi, fg_color="transparent")
            row.pack(fill="x", pady=3)
            label, terlambat = logic.label_tenggat(t["deadline"])
            warna = tema.STATUS_BAHAYA if terlambat else tema.AKSEN
            ctk.CTkLabel(
                row, text=t["judul"], text_color=tema.TEKS_UTAMA,
                font=ctk.CTkFont(size=12, weight="bold"), anchor="w",
            ).pack(side="left", fill="x", expand=True)
            ctk.CTkLabel(
                row, text=label, text_color=warna,
                font=ctk.CTkFont(size=11, weight="bold"),
            ).pack(side="right")

    def _perbarui_panel_ujian_home(self):
        for widget in self.frame_ujian_home_isi.winfo_children():
            widget.destroy()

        MAKS = 2
        mendatang = logic.urutkan_ujian_mendatang(self.state_ujian)
        if not mendatang:
            ctk.CTkLabel(
                self.frame_ujian_home_isi, text="Tidak ada jadwal ujian mendatang",
                text_color=tema.TEKS_SEKUNDER, font=ctk.CTkFont(size=12),
            ).pack(pady=10)
            return

        tampil = mendatang[:MAKS]
        sisa = len(mendatang) - len(tampil)

        for u in tampil:
            row = ctk.CTkFrame(self.frame_ujian_home_isi, fg_color="transparent")
            row.pack(fill="x", pady=3)
            label, _ = logic.label_tenggat(u["tanggal"])
            info = ctk.CTkFrame(row, fg_color="transparent")
            info.pack(side="left", fill="x", expand=True)
            ctk.CTkLabel(
                info, text=f"{u['matkul']} · {u['jenis']}", text_color=tema.TEKS_UTAMA,
                font=ctk.CTkFont(size=12, weight="bold"), anchor="w",
            ).pack(fill="x")
            ctk.CTkLabel(
                row, text=label, text_color=tema.AKSEN,
                font=ctk.CTkFont(size=11, weight="bold"),
            ).pack(side="right")

        if sisa > 0:
            ctk.CTkButton(
                self.frame_ujian_home_isi, text=f"+ {sisa} lagi", fg_color="transparent",
                text_color=tema.AKSEN, hover_color=tema.KARTU_IPK, anchor="w",
                command=lambda: self.tampilkan_halaman("planner"),
            ).pack(fill="x", pady=(6, 0))

    def _muat_catatan_home(self):
        self.txt_catatan.delete("1.0", "end")
        if self.catatan_teks:
            self.txt_catatan.insert("1.0", self.catatan_teks)
            self.txt_catatan.configure(text_color=tema.TEKS_UTAMA)
        else:
            self.txt_catatan.insert("1.0", self._placeholder_catatan)
            self.txt_catatan.configure(text_color=tema.TEKS_SEKUNDER)

    def _on_catatan_focus_in(self, event):
        isi_sekarang = self.txt_catatan.get("1.0", "end-1c")
        if isi_sekarang == self._placeholder_catatan and not self.catatan_teks:
            self.txt_catatan.delete("1.0", "end")
            self.txt_catatan.configure(text_color=tema.TEKS_UTAMA)

    def _on_catatan_focus_out(self, event):
        isi = self.txt_catatan.get("1.0", "end-1c").strip()
        if not isi:
            self.txt_catatan.delete("1.0", "end")
            self.txt_catatan.insert("1.0", self._placeholder_catatan)
            self.txt_catatan.configure(text_color=tema.TEKS_SEKUNDER)

    def _on_catatan_ketik(self, event):
        if getattr(self, "_catatan_job", None):
            self.after_cancel(self._catatan_job)
        self._catatan_job = self.after(800, self._simpan_catatan)

    def _simpan_catatan(self):
        isi = self.txt_catatan.get("1.0", "end-1c").strip()
        if isi == self._placeholder_catatan:
            isi = ""
        self.catatan_teks = isi
        data = database.load_data()
        data["catatan"] = isi
        database.save_data(data)
        self._catatan_job = None

    # --- FUNGSI-FUNGSI ACADEMICS ---
    def ganti_semester(self, semester_terpilih):
        for widget in self.scroll_matkul.winfo_children():
            widget.destroy()

        self.dropdown_matkul_dict.clear()
        self.accordion_frames = {}
        self.accordion_buttons = {}
        self.accordion_headers = {}
        self.accordion_info_labels = {}

        angka_sem_terpilih = int(semester_terpilih.split(" ")[1])

        for i in range(1, angka_sem_terpilih + 1):
            nama_sem = f"Semester {i}"
            try:
                daftar_matkul = KURIKULUM.get(nama_sem, [])
                raw_tersimpan = self.state_riwayat.get(nama_sem, [])
                data_tersimpan = raw_tersimpan if isinstance(raw_tersimpan, list) else []

                nilai_tersimpan = {
                    m["nama"]: str(m.get("nilai", "-"))
                    for m in data_tersimpan
                    if isinstance(m, dict) and isinstance(m.get("nama"), str)
                }

                header_frame = ctk.CTkFrame(self.scroll_matkul, fg_color=tema.LATAR_KONTEN, corner_radius=8)
                header_frame.pack(fill="x", pady=(10, 0))
                self.accordion_headers[nama_sem] = header_frame

                is_active = nama_sem == semester_terpilih
                panah = "▲" if is_active else "▼"

                lbl_info = ctk.CTkLabel(
                    header_frame, text="", text_color=tema.TEKS_SEKUNDER,
                    font=ctk.CTkFont(size=12),
                )
                lbl_info.pack(side="right", padx=15, pady=5)
                self.accordion_info_labels[nama_sem] = lbl_info

                btn_toggle = ctk.CTkButton(
                    header_frame, text=f"{nama_sem}  {panah}", anchor="w",
                    fg_color="transparent", hover_color=tema.GRAFIK_GRID,
                    text_color=tema.TEKS_UTAMA,
                    command=lambda s=nama_sem: self.toggle_accordion(s),
                )
                btn_toggle.pack(side="left", fill="x", expand=True, padx=(10, 0), pady=5)

                content_frame = ctk.CTkFrame(self.scroll_matkul, fg_color="transparent")
                if is_active:
                    content_frame.pack(fill="x", padx=10, pady=(5, 10))

                self.accordion_frames[nama_sem] = content_frame
                self.accordion_buttons[nama_sem] = btn_toggle

                for mk in daftar_matkul:
                    row = ctk.CTkFrame(content_frame, fg_color="transparent")
                    row.pack(fill="x", pady=4)

                    info_frame = ctk.CTkFrame(row, fg_color="transparent")
                    info_frame.pack(side="left", fill="x", expand=True)
                    ctk.CTkLabel(
                        info_frame, text=mk["nama"], font=ctk.CTkFont(weight="bold"),
                        anchor="w", text_color=tema.TEKS_UTAMA,
                    ).pack(fill="x")
                    ctk.CTkLabel(
                        info_frame, text=f"{mk['kode']}, {mk['sks']} SKS",
                        font=ctk.CTkFont(size=11), text_color=tema.TEKS_SEKUNDER, anchor="w",
                    ).pack(fill="x")

                    dropdown = ctk.CTkOptionMenu(
                        row, values=list(NILAI_VALID), width=100,
                        command=lambda val, m=mk, s=nama_sem: self.ubah_nilai(m, s, val),
                    )
                    nilai_awal = nilai_tersimpan.get(mk["nama"], "-")
                    nilai_aman = nilai_awal if nilai_awal in NILAI_VALID else "-"
                    dropdown.set(nilai_aman)
                    self._gaya_dropdown_nilai(dropdown, nilai_aman)
                    dropdown.pack(side="right", padx=10)

                    self.dropdown_matkul_dict[(nama_sem, mk["nama"])] = {"widget": dropdown, "sks": mk["sks"]}
                    ctk.CTkFrame(content_frame, height=1, fg_color=tema.GRAFIK_GRID).pack(fill="x", pady=2)

                nama_matkul_reguler = {mk["nama"] for mk in daftar_matkul}
                for m in data_tersimpan:
                    if not isinstance(m, dict) or not isinstance(m.get("nama"), str):
                        continue
                    if m["nama"] not in nama_matkul_reguler:
                        raw_sks = m.get("sks", PETA_SKS_KURIKULUM.get(m["nama"], 0))
                        sks_mk = raw_sks if isinstance(raw_sks, (int, float)) else 0
                        nilai_mk = str(m.get("nilai", "-"))
                        nilai_aman = nilai_mk if nilai_mk in NILAI_VALID else "-"
                        data_m_aman = {"nama": m["nama"], "sks": sks_mk, "nilai": nilai_aman}

                        row = ctk.CTkFrame(content_frame, fg_color=tema.KARTU_RETAKE, corner_radius=5)
                        row.pack(fill="x", pady=5)

                        info_frame = ctk.CTkFrame(row, fg_color="transparent")
                        info_frame.pack(side="left", fill="x", expand=True, padx=10, pady=4)
                        ctk.CTkLabel(
                            info_frame, text=f"🔄 {m['nama']} (Mengulang)",
                            font=ctk.CTkFont(weight="bold"), anchor="w", text_color=tema.TEKS_RETAKE,
                        ).pack(fill="x")
                        ctk.CTkLabel(
                            info_frame, text=f"{sks_mk} SKS",
                            font=ctk.CTkFont(size=11), text_color=tema.TEKS_RETAKE, anchor="w",
                        ).pack(fill="x")

                        dropdown = ctk.CTkOptionMenu(
                            row, values=list(NILAI_VALID), width=100,
                            command=lambda val, m_data=data_m_aman, s=nama_sem: self.ubah_nilai(m_data, s, val),
                        )
                        dropdown.set(nilai_aman)
                        self._gaya_dropdown_nilai(dropdown, nilai_aman)

                        ctk.CTkButton(
                            row, text="🗑", width=28, fg_color="transparent",
                            hover_color=tema.TOMBOL_HAPUS_HOVER, text_color=tema.TOMBOL_HAPUS_TEKS,
                            command=lambda s=nama_sem, nm=m["nama"]: self.hapus_matkul_mengulang(s, nm),
                        ).pack(side="right", padx=(0, 6))
                        dropdown.pack(side="right", padx=10)

                        self.dropdown_matkul_dict[(nama_sem, m["nama"])] = {"widget": dropdown, "sks": sks_mk}

                ctk.CTkButton(
                    content_frame, text="+ Tambah Matkul Mengulang",
                    fg_color="transparent", hover_color=tema.LATAR_KONTEN,
                    text_color=tema.AKSEN, border_width=1, border_color=tema.AKSEN,
                    command=lambda s=nama_sem: self.buka_dialog_mengulang(s),
                ).pack(pady=10)

            except Exception as e:
                traceback.print_exc()
                messagebox.showerror("Error Memuat Semester", f"Gagal memuat {nama_sem}:\n{type(e).__name__}: {e}")

        self.hitung_realtime()

    def toggle_accordion(self, nama_sem):
        frame_konten = self.accordion_frames[nama_sem]
        header = self.accordion_headers[nama_sem]
        btn = self.accordion_buttons[nama_sem]

        if frame_konten.winfo_manager():
            frame_konten.pack_forget()
            btn.configure(text=f"{nama_sem}  ▼")
        else:
            frame_konten.pack(fill="x", padx=10, pady=(5, 10), after=header)
            btn.configure(text=f"{nama_sem}  ▲")

    def buka_dialog_mengulang(self, semester_sekarang):
        angka_sem = int(semester_sekarang.split(" ")[1])

        nilai_sebelumnya = {}
        for i in range(1, angka_sem):
            for m in self.state_riwayat.get(f"Semester {i}", []):
                if isinstance(m, dict) and "nama" in m:
                    nilai_sebelumnya[m["nama"]] = m.get("nilai", "-")

        matkul_bisa_diulang = [
            mk
            for i in range(1, angka_sem)
            if (i % 2) == (angka_sem % 2)
            for mk in KURIKULUM.get(f"Semester {i}", [])
        ]

        if not matkul_bisa_diulang:
            messagebox.showinfo("Info", "Tidak ada matkul dari semester lalu yang bisa diulang.")
            return

        dialog = ctk.CTkToplevel(self)
        dialog.title("Tambah Matkul Mengulang")
        self._pusatkan_dialog(dialog, 430, 250)
        dialog.transient(self)
        dialog.grab_set()
        dialog.focus()

        ctk.CTkLabel(
            dialog, text=f"Pilih Matkul untuk diulang di {semester_sekarang}:",
            font=ctk.CTkFont(weight="bold"),
        ).pack(pady=20)

        peta_opsi = {}
        opsi_matkul = []
        for mk in matkul_bisa_diulang:
            n_lama = nilai_sebelumnya.get(mk["nama"], "-")
            label = f"{mk['nama']} ({mk['sks']} SKS) · Nilai: {n_lama}"
            opsi_matkul.append(label)
            peta_opsi[label] = mk

        dropdown_pilihan = ctk.CTkOptionMenu(dialog, values=opsi_matkul, width=360)
        dropdown_pilihan.pack(pady=10)

        def proses_tambah(event=None):
            mk = peta_opsi.get(dropdown_pilihan.get())
            if not mk:
                return
            self.state_riwayat.setdefault(semester_sekarang, [])
            if any(m["nama"] == mk["nama"] for m in self.state_riwayat[semester_sekarang]):
                messagebox.showwarning("Peringatan", "Matkul ini sudah ada di semester ini!", parent=dialog)
                return

            self.state_riwayat[semester_sekarang].append({"nama": mk["nama"], "sks": mk["sks"], "nilai": "-"})
            self.is_dirty = True
            self.ganti_semester(self.dropdown_semester.get())
            if semester_sekarang in self.accordion_frames and not self.accordion_frames[semester_sekarang].winfo_manager():
                self.toggle_accordion(semester_sekarang)
            dialog.destroy()

        dialog.bind("<Return>", proses_tambah)
        ctk.CTkButton(
            dialog, text="Tambahkan", command=proses_tambah,
            fg_color=tema.TOMBOL_SIMPAN, hover_color=tema.TOMBOL_SIMPAN_HOVER,
        ).pack(pady=20)

    def ubah_nilai(self, mk_data, semester, nilai_baru):
        self.is_dirty = True
        kunci = (semester, mk_data["nama"])
        if kunci in self.dropdown_matkul_dict:
            self._gaya_dropdown_nilai(self.dropdown_matkul_dict[kunci]["widget"], nilai_baru)

        daftar_matkul = self.state_riwayat.setdefault(semester, [])
        for i, m in enumerate(daftar_matkul):
            if m["nama"] == mk_data["nama"]:
                if nilai_baru == "-":
                    daftar_matkul.pop(i)
                else:
                    m["nilai"] = nilai_baru
                break
        else:
            if nilai_baru != "-":
                daftar_matkul.append({"nama": mk_data["nama"], "sks": mk_data["sks"], "nilai": nilai_baru})

        self.hitung_realtime()

    def hapus_matkul_mengulang(self, semester, nama_mk):
        if semester in self.state_riwayat:
            self.state_riwayat[semester] = [
                m for m in self.state_riwayat[semester] if m.get("nama") != nama_mk
            ]
            self.is_dirty = True
            self.ganti_semester(self.dropdown_semester.get())
            if semester in self.accordion_frames and not self.accordion_frames[semester].winfo_manager():
                self.toggle_accordion(semester)

    def hitung_realtime(self, *args):
        ipk, total_sks, ips_per_sem = logic.hitung_ipk_dari_riwayat(self.state_riwayat)

        for sem, lbl in self.accordion_info_labels.items():
            sks_s = sum(m.get("sks", 0) for m in self.state_riwayat.get(sem, []) if m.get("nilai", "-") != "-")
            ips_s_str = f"{ips_per_sem.get(sem, 0.0):.2f}".replace(".", ",")
            lbl.configure(text=f"IPS: {ips_s_str} | {sks_s} SKS")

        sem_aktif = self.dropdown_semester.get()
        ips_sem_aktif = ips_per_sem.get(sem_aktif, 0.0)
        sks_sem_aktif = sum(m.get("sks", 0) for m in self.state_riwayat.get(sem_aktif, []) if m.get("nilai", "-") != "-")

        self.lbl_ipk_besar.configure(text=f"{ipk:.2f}".replace(".", ","))
        self.lbl_ipk_info.configure(text=f"Total {total_sks} SKS. (Simulasi)")
        ips_aktif_str = f"{ips_sem_aktif:.2f}".replace(".", ",")
        self.lbl_ips_sem_ini.configure(text=f"IPS {sem_aktif}: {ips_aktif_str} | {sks_sem_aktif} SKS")

        progres = logic.hitung_progres_sks(self.state_riwayat)
        self.lbl_acad_lulus.configure(
            text=f"🎓 Progres Kelulusan: {progres['sks_lulus']} / {progres['target']} SKS ({progres['persen']:.0f}%)"
        )
        self.bar_acad_lulus.set(progres["persen"] / 100)

        if total_sks == 0:
            predikat, warna_pred = " Belum ada data ", tema.TEKS_SEKUNDER
        elif ipk >= 3.51:
            predikat, warna_pred = " Cum Laude ", tema.STATUS_AMAN
        elif ipk >= 3.01:
            predikat, warna_pred = " Sangat Memuaskan ", tema.AKSEN
        elif ipk >= 2.76:
            predikat, warna_pred = " Memuaskan ", tema.STATUS_WASPADA
        else:
            predikat, warna_pred = " Perlu Peningkatan ", tema.STATUS_BAHAYA
        self.lbl_predikat_acad.configure(text=predikat, fg_color=warna_pred)

        try:
            target_user = float(self.entry_target.get().strip().replace(",", "."))
            if ipk >= target_user:
                self.lbl_target_status.configure(text="Sudah terpenuhi", text_color=tema.STATUS_AMAN)
            else:
                selisih_str = f"{(target_user - ipk):.2f}".replace(".", ",")
                angka_sem_aktif = int(sem_aktif.split(" ")[1])
                semester_lama = [f"Semester {i}" for i in range(1, angka_sem_aktif)]
                riwayat_lama = {s: self.state_riwayat[s] for s in semester_lama if s in self.state_riwayat}
                ipk_lama, sks_lama, _ = logic.hitung_ipk_dari_riwayat(riwayat_lama)

                nama_reguler = {mk["nama"] for mk in KURIKULUM.get(sem_aktif, [])}
                sks_mengulang = sum(
                    m.get("sks", 0) for m in self.state_riwayat.get(sem_aktif, [])
                    if m.get("nama") not in nama_reguler
                )
                sks_baru = sum(mk["sks"] for mk in KURIKULUM.get(sem_aktif, [])) + sks_mengulang

                if sks_baru <= 0:
                    self.lbl_target_status.configure(
                        text=f"{selisih_str} | Data SKS semester tidak tersedia",
                        text_color=tema.TEKS_SEKUNDER,
                    )
                else:
                    huruf, bobot = logic.CNT(target_user, ipk_lama, sks_lama, sks_baru)
                    if huruf == "TIDAK MUNGKIN":
                        self.lbl_target_status.configure(
                            text=f"{selisih_str} | Tidak memungkinkan (IPS 4,00 di semester ini belum cukup)",
                            text_color=tema.TEKS_SEKUNDER,
                        )
                    else:
                        bobot_str = f"{bobot:.2f}".replace(".", ",")
                        self.lbl_target_status.configure(
                            text=f"{selisih_str} | IPS semester ini minimal {bobot_str}",
                            text_color=tema.TEKS_SEKUNDER,
                        )
        except ValueError:
            self.lbl_target_status.configure(text="Input target tidak valid.", text_color=tema.STATUS_BAHAYA)

    def simpan_data_akademik(self):
        target_str = self.entry_target.get().strip()
        self._target_tersimpan = target_str
        self._cache_kunci_grafik = None
        data = database.load_data()
        data["riwayat"] = self.state_riwayat
        data["target_ipk"] = target_str
        database.save_data(data)
        self.is_dirty = False
        self.lbl_target_status.configure(text="✅ Data berhasil disimpan ke Database!", text_color=tema.STATUS_AMAN)
        self.perbarui_mood_maskot()

    # =====================================================================
    # CETAK LAPORAN PDF
    # =====================================================================
    def ekspor_laporan_pdf(self):
        nama_user = getattr(self, "nama_user", None) or "Mahasiswa"
        nama_lengkap = getattr(self, "nama_lengkap", None) or nama_user
        nama_file_aman = "".join(ch if ch.isalnum() else "_" for ch in nama_lengkap)
        tanggal_str = datetime.date.today().strftime("%Y%m%d")
        nama_default = f"Laporan_Akademik_{nama_file_aman}_{tanggal_str}.pdf"

        folder_unduhan = os.path.join(os.path.expanduser("~"), "Downloads")
        if not os.path.isdir(folder_unduhan):
            folder_unduhan = os.path.expanduser("~")

        path_simpan = filedialog.asksaveasfilename(
            title="Simpan Laporan Sebagai",
            initialdir=folder_unduhan,
            initialfile=nama_default,
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
        )
        if not path_simpan:
            return

        try:
            self._gambar_laporan_satu_halaman(path_simpan, nama_user)
            messagebox.showinfo("Laporan Dicetak", f"Laporan berhasil disimpan:\n{path_simpan}")
        except Exception as e:
            messagebox.showerror("Gagal Mencetak", f"Terjadi kesalahan saat membuat laporan:\n{e}")

    def _gambar_laporan_satu_halaman(self, path_simpan, nama_user):
        import matplotlib.pyplot as plt
        from matplotlib import font_manager
        from matplotlib.backends.backend_pdf import PdfPages
        from matplotlib.offsetbox import AnnotationBbox, OffsetImage
        from matplotlib.patches import FancyBboxPatch, Rectangle

        def pilih_font(prioritas):
            for nama_font in prioritas:
                try:
                    font_manager.findfont(
                        font_manager.FontProperties(family=nama_font),
                        fallback_to_default=False,
                    )
                except ValueError:
                    continue
                return nama_font
            return prioritas[-1]

        font_serif = pilih_font(
            ["Georgia", "Palatino Linotype", "Times New Roman", "DejaVu Serif"]
        )
        font_sans = pilih_font(
            ["Segoe UI", "Calibri", "Arial", "DejaVu Sans"]
        )

        ipk, total_sks, ips_per_sem = logic.hitung_ipk_dari_riwayat(self.state_riwayat)
        progres = logic.hitung_progres_sks(self.state_riwayat)
        status = logic.status_sesi_program(self.state_riwayat)
        dropdown_semester = getattr(self, "dropdown_semester", None)
        semester_aktif = dropdown_semester.get() if dropdown_semester else "Semester 1"
        angka_sem_aktif = int(semester_aktif.rsplit(" ", 1)[1])
        nama_lengkap = (
            getattr(self, "nama_lengkap", None)
            or nama_user
            or getattr(self, "nama_user", None)
            or "Mahasiswa"
        )
        nama_lengkap = str(nama_lengkap).strip()
        if nama_lengkap.islower():
            nama_lengkap = nama_lengkap.title()
        nim = str(getattr(self, "nim", None) or "").strip() or "-"
        tanggal_cetak = datetime.date.today().strftime("%d %b %Y").upper()
        warna_putih = tema.warna_terang(tema.KARTU_NETRAL)
        warna_navy = tema.warna_terang(tema.SIDEBAR)
        warna_header_teks = tema.warna_terang(tema.TEKS_TERANG)
        warna_teks = tema.warna_terang(tema.TEKS_UTAMA)
        warna_sekunder = tema.warna_terang(tema.TEKS_SEKUNDER)
        warna_garis = tema.warna_terang(tema.GRAFIK_GRID)
        warna_aksen = tema.warna_terang(tema.GRAFIK_GARIS)
        warna_grafik_label = tema.warna_terang(tema.GRAFIK_LABEL)
        warna_status = {
            "Aman": tema.warna_terang(tema.STATUS_AMAN),
            "Waspada": tema.warna_terang(tema.STATUS_BAHAYA),
        }

        semua_baris = [
            [f"S{i}", matkul["nama"], str(matkul["sks"]), matkul.get("nilai", "-")]
            for i in range(1, angka_sem_aktif + 1)
            for matkul in self.state_riwayat.get(f"Semester {i}", [])
        ]
        jumlah_baris_hal_pertama = 10
        jumlah_baris_lanjutan = 27
        potongan_baris = [semua_baris[:jumlah_baris_hal_pertama]]
        sisa_baris = semua_baris[jumlah_baris_hal_pertama:]
        while sisa_baris:
            potongan_baris.append(sisa_baris[:jumlah_baris_lanjutan])
            sisa_baris = sisa_baris[jumlah_baris_lanjutan:]

        MARGIN_X, CONTENT_W = 0.05, 0.90
        COL_WIDTHS = (0.12, 0.56, 0.14, 0.18)
        lebar_kolom = tuple(CONTENT_W * lebar for lebar in COL_WIDTHS)
        x_kolom = []
        x_berikutnya = MARGIN_X
        for lebar in lebar_kolom:
            x_kolom.append(x_berikutnya)
            x_berikutnya += lebar
        posisi_teks_kolom = tuple(
            x_kolom[index] + (0.012 if index == 1 else lebar / 2)
            for index, lebar in enumerate(lebar_kolom)
        )
        perataan_kolom = ("center", "left", "center", "center")

        def tambah_tabel(ax, baris, posisi_atas, tinggi_baris, tinggi_header, ukuran_font):
            bawah_header = posisi_atas - tinggi_header
            ax.add_patch(
                Rectangle(
                    (MARGIN_X, bawah_header), CONTENT_W, tinggi_header,
                    transform=ax.transAxes,
                    facecolor=warna_navy,
                    edgecolor=warna_navy,
                    linewidth=0,
                )
            )
            for index, label in enumerate(("SEM", "MATA KULIAH", "SKS", "NILAI")):
                ax.text(
                    posisi_teks_kolom[index],
                    bawah_header + tinggi_header / 2, label,
                    transform=ax.transAxes, fontsize=ukuran_font,
                    color=warna_header_teks, fontweight="bold",
                    fontfamily=font_sans, ha=perataan_kolom[index], va="center",
                )

            for index_baris, baris in enumerate(baris):
                atas_baris = bawah_header - index_baris * tinggi_baris
                tengah_baris = atas_baris - tinggi_baris / 2
                for index_kolom, nilai in enumerate(baris):
                    ax.text(
                        posisi_teks_kolom[index_kolom], tengah_baris, nilai,
                        transform=ax.transAxes, fontsize=ukuran_font,
                        color=warna_teks, fontfamily=font_sans,
                        ha=perataan_kolom[index_kolom], va="center",
                    )
                ax.plot(
                    [MARGIN_X, MARGIN_X + CONTENT_W],
                    [atas_baris - tinggi_baris, atas_baris - tinggi_baris],
                    transform=ax.transAxes, color=warna_garis, linewidth=0.45,
                )

        with Image.open(resource_path("acadify.ico")) as berkas_logo:
            gambar_logo = berkas_logo.convert("RGBA")
        # Crop the checkerboard baked around the central mark in this icon asset.
        margin_x = round(gambar_logo.width * 0.15625)
        margin_y = round(gambar_logo.height * 0.15625)
        gambar_logo = gambar_logo.crop(
            (
                margin_x,
                margin_y,
                gambar_logo.width - margin_x,
                gambar_logo.height - margin_y,
            )
        )

        with PdfPages(path_simpan) as pdf:
            for nomor_halaman, baris_halaman in enumerate(potongan_baris, start=1):
                fig = plt.figure(figsize=(8.27, 11.69), facecolor=warna_putih)
                try:
                    ax_induk = fig.add_axes([0, 0, 1, 1])
                    ax_induk.set_xlim(0, 1)
                    ax_induk.set_ylim(0, 1)
                    ax_induk.set_facecolor(warna_putih)
                    ax_induk.axis("off")

                    if nomor_halaman == 1:
                        x_logo, lebar_logo, jarak_logo = 0.05, 0.05, 0.015
                        x_teks = x_logo + lebar_logo + jarak_logo
                        y_logo, tinggi_logo = 0.939, 0.036
                        ax_induk.add_patch(
                            Rectangle(
                                (0, 0.875), 1, 0.125,
                                transform=ax_induk.transAxes,
                                facecolor=warna_navy,
                                edgecolor=warna_navy,
                                linewidth=0,
                            )
                        )
                        ax_induk.add_patch(
                            FancyBboxPatch(
                                (x_logo, y_logo - tinggi_logo / 2),
                                lebar_logo, tinggi_logo,
                                boxstyle="round,pad=0,rounding_size=0.006",
                                transform=ax_induk.transAxes,
                                facecolor=warna_putih,
                                edgecolor=warna_putih,
                                linewidth=0,
                            )
                        )
                        ax_induk.add_artist(
                            AnnotationBbox(
                                OffsetImage(gambar_logo, zoom=0.18),
                                (x_logo + lebar_logo / 2, y_logo),
                                xycoords="axes fraction",
                                frameon=False,
                                pad=0,
                            )
                        )
                        ax_induk.text(
                            x_teks, 0.967, "A C A D I F Y",
                            fontsize=8.5, color=warna_header_teks,
                            fontweight="bold", fontfamily=font_serif, va="top",
                        )
                        ax_induk.text(
                            x_teks, 0.925, "Laporan Progres Akademik",
                            fontsize=20, color=warna_header_teks,
                            fontweight="bold", fontfamily=font_serif, va="center",
                        )
                        ax_induk.plot(
                            [0.77, 0.93], [0.955, 0.955],
                            color=warna_header_teks, linewidth=0.8,
                        )
                        ax_induk.text(
                            0.77, 0.927, "ACADEMIC REPORT",
                            fontsize=8, color=warna_header_teks,
                            fontweight="bold", fontfamily=font_sans, va="center",
                        )
                    else:
                        ax_induk.text(
                            0.05, 0.96, "ACADIFY \u00b7 Laporan Progres Akademik",
                            fontsize=13, color=warna_navy,
                            fontweight="bold", fontfamily=font_serif, va="top",
                        )
                        ax_induk.plot(
                            [0.05, 0.95], [0.936, 0.936],
                            color=warna_garis, linewidth=0.65,
                        )

                    if nomor_halaman == 1:
                        ax_induk.text(
                            0.05, 0.848, "STUDENT INFORMATION",
                            fontsize=8, color=warna_aksen,
                            fontweight="bold", fontfamily=font_sans, va="top",
                        )
                        gap_x, gap_y = 0.018, 0.014
                        lebar_kotak = (0.90 - gap_x) / 2
                        tinggi_kotak = 0.062
                        y_bawah = 0.688
                        y_atas = y_bawah + tinggi_kotak + gap_y
                        informasi = (
                            (0.05, y_atas, "NAMA MAHASISWA", nama_lengkap),
                            (0.05 + lebar_kotak + gap_x, y_atas, "NIM", nim),
                            (0.05, y_bawah, "PROGRAM STUDI", "Matematika"),
                            (
                                0.05 + lebar_kotak + gap_x, y_bawah,
                                "SEMESTER AKTIF", semester_aktif,
                            ),
                        )
                        for x, y, label, nilai in informasi:
                            ax_induk.add_patch(
                                Rectangle(
                                    (x, y), lebar_kotak, tinggi_kotak,
                                    facecolor=warna_putih,
                                    edgecolor=warna_garis,
                                    linewidth=0.7,
                                )
                            )
                            ax_induk.text(
                                x + 0.018, y + tinggi_kotak - 0.014, label,
                                fontsize=6.2, color=warna_sekunder,
                                fontweight="bold", fontfamily=font_sans, va="top",
                            )
                            ax_induk.text(
                                x + 0.018, y + 0.014, nilai,
                                fontsize=9, color=warna_teks,
                                fontweight="bold", fontfamily=font_sans, va="bottom",
                            )

                        ax_induk.text(
                            0.05, 0.672, "ACADEMIC SUMMARY",
                            fontsize=9, color=warna_teks,
                            fontweight="bold", fontfamily=font_sans, va="top",
                        )
                        ax_induk.plot(
                            [0.05, 0.95], [0.65, 0.65],
                            color=warna_aksen, linewidth=0.8,
                        )
                        for x in (0.275, 0.50, 0.725):
                            ax_induk.plot(
                                [x, x], [0.568, 0.63],
                                color=warna_garis, linewidth=0.55,
                            )
                        metrik = (
                            (0.05, "IPK", f"{ipk:.2f}".replace(".", ",")),
                            (0.275, "TOTAL SKS", str(total_sks)),
                            (0.50, "SKS LULUS", str(progres["sks_lulus"])),
                            (0.725, "PROGRES", f"{progres['persen']:.0f}%"),
                        )
                        for x, label, nilai in metrik:
                            ax_induk.text(
                                x + 0.022, 0.626, label,
                                fontsize=6.5, color=warna_sekunder,
                                fontweight="bold", fontfamily=font_sans, va="top",
                            )
                            ax_induk.text(
                                x + 0.022, 0.596, nilai,
                                fontsize=15, color=warna_teks,
                                fontweight="bold", fontfamily=font_sans, va="top",
                            )

                        status_teks = (
                            status["status_keseluruhan"]
                            if status["status_keseluruhan"] in warna_status
                            else "Belum ada data"
                        )
                        warna_badge = {
                            "Aman": tema.warna_terang(tema.STATUS_AMAN),
                            "Waspada": tema.warna_terang(tema.STATUS_BAHAYA),
                        }.get(status_teks, warna_sekunder)
                        ringkasan_sesi = (
                            f"IPK {status['ipk']:.2f}".replace(".", ",")
                            + f" · SKS {status['sks_lulus']}/{logic.SP_SKS_MIN}"
                            + f" · D {status['sks_d']}/{logic.SP_D_MAKS_SKS}"
                        )
                        ax_induk.text(
                            0.05, 0.529, "SESI PROGRAM",
                            fontsize=7, color=warna_sekunder,
                            fontweight="bold", fontfamily=font_sans, va="center",
                        )
                        lebar_badge = 0.088 if status_teks in warna_status else 0.15
                        x_badge, y_badge, tinggi_badge = 0.165, 0.518, 0.022
                        ax_induk.add_patch(
                            FancyBboxPatch(
                                (x_badge, y_badge), lebar_badge, tinggi_badge,
                                boxstyle="round,pad=0,rounding_size=0.005",
                                transform=ax_induk.transAxes,
                                facecolor=warna_badge,
                                edgecolor=warna_badge,
                                linewidth=0,
                                alpha=1.0,
                            )
                        )
                        ax_induk.text(
                            x_badge + lebar_badge / 2,
                            y_badge + tinggi_badge / 2,
                            status_teks, fontsize=6.8,
                            color=warna_header_teks, fontfamily=font_sans,
                            fontweight="bold", ha="center", va="center",
                        )
                        ax_induk.text(
                            x_badge + lebar_badge + 0.018,
                            y_badge + tinggi_badge / 2,
                            ringkasan_sesi,
                            fontsize=7, color=warna_teks,
                            fontfamily=font_sans, va="center",
                        )

                        ax_induk.text(
                            0.05, 0.49, "ACADEMIC PERFORMANCE",
                            fontsize=9, color=warna_teks,
                            fontweight="bold", fontfamily=font_sans, va="top",
                        )
                        ax_grafik = fig.add_axes([0.09, 0.315, 0.82, 0.15])
                        ax_grafik.set_facecolor(warna_putih)
                        semester_terisi = [
                            i
                            for i in range(1, angka_sem_aktif + 1)
                            if any(
                                isinstance(matkul, dict)
                                and matkul.get("nilai", "-") != "-"
                                for matkul in self.state_riwayat.get(f"Semester {i}", [])
                            )
                        ]
                        semester = [f"Semester {i}" for i in semester_terisi]
                        nilai_ips = [ips_per_sem[item] for item in semester]
                        x_pos = list(range(1, len(semester) + 1))
                        x_labels = [f"S{i}" for i in semester_terisi]
                        ax_grafik.plot(
                            x_pos, nilai_ips, marker="o", color=warna_aksen,
                            linewidth=1.8, markersize=4.5,
                        )
                        for x, nilai in zip(x_pos, nilai_ips):
                            ax_grafik.annotate(
                                f"{nilai:.2f}".replace(".", ","),
                                (x, nilai),
                                textcoords="offset points",
                                xytext=(0, 5),
                                ha="center",
                                va="bottom",
                                fontsize=6.3,
                                fontfamily=font_sans,
                                color=warna_grafik_label,
                            )
                        ax_grafik.set_xticks(x_pos)
                        ax_grafik.set_xticklabels(
                            x_labels, color=warna_grafik_label,
                            fontsize=7, fontfamily=font_sans,
                        )
                        if len(x_pos) == 1:
                            ax_grafik.set_xlim(0.5, 1.5)
                        elif x_pos:
                            ax_grafik.set_xlim(0.7, len(x_pos) + 0.3)
                        else:
                            ax_grafik.set_xlim(0.5, 1.5)
                        ax_grafik.set_ylim(0, 4.5)
                        ax_grafik.set_yticks((0, 1, 2, 3, 4))
                        ax_grafik.grid(
                            True, axis="y", linestyle="--",
                            linewidth=0.5, color=warna_garis,
                        )
                        ax_grafik.tick_params(
                            axis="y", colors=warna_grafik_label,
                            labelsize=6, length=0,
                        )
                        for label in ax_grafik.get_yticklabels():
                            label.set_fontfamily(font_sans)
                        ax_grafik.tick_params(axis="x", length=0, pad=7)
                        for spine in ax_grafik.spines.values():
                            spine.set_visible(False)

                        ax_induk.text(
                            0.05, 0.278, "ACADEMIC COURSE RECORD",
                            fontsize=9, color=warna_teks,
                            fontweight="bold", fontfamily=font_sans, va="top",
                        )
                        if baris_halaman:
                            tambah_tabel(
                                ax_induk, baris_halaman,
                                posisi_atas=0.253,
                                tinggi_baris=0.014,
                                tinggi_header=0.018,
                                ukuran_font=7.5,
                            )
                        else:
                            ax_induk.text(
                                0.07, 0.235, "Belum ada data nilai.",
                                fontsize=8, color=warna_sekunder,
                                fontfamily=font_sans, va="top",
                            )
                    else:
                        ax_induk.text(
                            0.05, 0.916, "ACADEMIC COURSE RECORD · CONTINUED",
                            fontsize=8.5, color=warna_sekunder,
                            fontweight="bold", fontfamily=font_sans, va="top",
                        )
                        tambah_tabel(
                            ax_induk, baris_halaman,
                            posisi_atas=0.89,
                            tinggi_baris=0.028,
                            tinggi_header=0.032,
                            ukuran_font=8,
                        )

                    ax_induk.plot(
                        [0.06, 0.94], [0.055, 0.055],
                        color=warna_garis, linewidth=0.65,
                    )
                    ax_induk.text(
                        0.06, 0.034, "ACADIFY \u00b7 ACADEMIC MANAGEMENT",
                        fontsize=6.5, color=warna_sekunder,
                        fontfamily=font_sans, va="center",
                    )
                    ax_induk.text(
                        0.94, 0.034,
                        f"{tanggal_cetak}  \u00b7  PAGE {nomor_halaman:02d}",
                        fontsize=6.5, color=warna_sekunder,
                        fontfamily=font_sans, ha="right", va="center",
                    )
                    pdf.savefig(fig, facecolor=warna_putih)
                finally:
                    plt.close(fig)

    def on_closing(self):
        if getattr(self, "_catatan_job", None):
            self.after_cancel(self._catatan_job)
            self._simpan_catatan()
        if getattr(self, "is_dirty", False):
            if messagebox.askyesno("Belum Disimpan", "Ada perubahan nilai yang belum disimpan. Simpan sekarang?"):
                self.simpan_data_akademik()
        if self._fig_home is not None:
            import matplotlib.pyplot as plt
            plt.close(self._fig_home)
        self.destroy()


if __name__ == "__main__":
    app = AplikasiMalacsi()
    app.mainloop()