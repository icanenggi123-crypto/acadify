"""Simulator nilai bebas Acadify berbasis CustomTkinter."""

import customtkinter as ctk

import database
import tema

BOUNDS = [
    ("A", 80),
    ("A-", 75),
    ("B+", 70),
    ("B", 65),
    ("B-", 60),
    ("C+", 55),
    ("C", 50),
    ("D", 40),
    ("E", 0),
]
TARGETS = ["A", "A-", "B+", "B", "B-", "C+", "C"]
DEFAULTS = [
    {"nama": name, "bobot": 25.0, "nilai_fix": None, "nilai_simulasi": 75.0}
    for name in ("Tugas", "USIP", "UTS", "UAS")
]


def hitung(komponen):
    """Menghitung (kontribusi_fix, kontribusi_simulasi, skor_akhir, skor_maksimal)."""
    fix = [c for c in komponen if c.get("nilai_fix") is not None]
    bebas = [c for c in komponen if c.get("nilai_fix") is None]
    dasar = sum(float(c["nilai_fix"]) * float(c.get("bobot", 0)) / 100.0 for c in fix)
    sim = sum(
        float(c.get("nilai_simulasi", 75.0)) * float(c.get("bobot", 0)) / 100.0
        for c in bebas
    )
    maks = dasar + sum(float(c.get("bobot", 0)) for c in bebas)
    return dasar, sim, dasar + sim, maks


def huruf(nilai):
    return next((grade for grade, batas in BOUNDS if nilai >= batas), "E")


class ControllerSimulator:
    def __init__(self, parent_frame, app, kurikulum=None):
        self.parent_frame = parent_frame
        self.app = app
        self.kurikulum = kurikulum
        self.mode = app.mode_tema

        data = database.load_data()
        self.state = data.setdefault("simulasi_bebas", {})
        if not isinstance(self.state, dict):
            raise TypeError("Data 'simulasi_bebas' harus berupa objek JSON.")
        self.state.setdefault("sks", 3.0)
        self.state.setdefault("target_huruf", "A")
        self.state.setdefault("komponen", [dict(item) for item in DEFAULTS])
        if not isinstance(self.state["komponen"], list):
            raise TypeError("Data 'simulasi_bebas.komponen' harus berupa daftar.")

        self.rows = []
        self.slider_rows = []
        self._build()
        self.render()
        self._save()

    @staticmethod
    def _configure_component_columns(frame):
        for column, minsize in enumerate((170, 110, 230, 38)):
            frame.grid_columnconfigure(column, weight=0, minsize=minsize)
        frame.grid_columnconfigure(4, weight=1)

    def _color(self, color):
        return tema.warna_aktif(color, self.mode)

    @staticmethod
    def _grade_colors(grade):
        if grade.startswith("A"):
            return tema.NILAI_A_BG, tema.NILAI_A_TEKS
        if grade.startswith("B"):
            return tema.NILAI_B_BG, tema.NILAI_B_TEKS
        if grade.startswith("C"):
            return tema.NILAI_C_BG, tema.NILAI_C_TEKS
        return tema.NILAI_D_BG, tema.NILAI_D_TEKS

    def _save(self):
        data = database.load_data()
        data["simulasi_bebas"] = self.state
        database.save_data(data)

    def _panel(self, parent, fg_color=None, padding=16, pady=6):
        panel = ctk.CTkFrame(
            parent,
            fg_color=self._color(fg_color or tema.KARTU_NETRAL),
            corner_radius=14,
            border_width=1,
            border_color=self._color(tema.GRAFIK_GRID),
        )
        panel.pack(fill="x", padx=4, pady=pady)
        panel.grid_columnconfigure(0, weight=1)
        content = ctk.CTkFrame(panel, fg_color="transparent")
        content.pack(fill="x", expand=True, padx=padding, pady=padding)
        return content

    def _label(self, parent, text, **kwargs):
        kwargs.setdefault("text_color", self._color(tema.TEKS_UTAMA))
        return ctk.CTkLabel(parent, text=text, **kwargs)

    def _build(self):
        self.root = ctk.CTkFrame(self.parent_frame, fg_color="transparent")
        self.root.pack(fill="both", expand=True, padx=10, pady=10)

        self._label(
            self.root,
            "Simulator Nilai",
            font=ctk.CTkFont(size=24, weight="bold"),
        ).pack(anchor="w", padx=6, pady=(0, 8))

        # --- PANEL KONTROL ATAS ---
        controls = self._panel(self.root, padding=14)
        controls.grid_columnconfigure(6, weight=1)

        self._label(
            controls,
            "SKS",
            font=ctk.CTkFont(size=13, weight="bold"),
        ).grid(row=0, column=0, padx=(0, 6), sticky="w")

        self.sks_entry = ctk.CTkEntry(controls, width=64, placeholder_text="SKS")
        self.sks_entry.grid(row=0, column=1, padx=(0, 14), sticky="w")
        self.sks_entry.bind("<KeyRelease>", self._changed)

        self._label(
            controls,
            "Target Huruf",
            font=ctk.CTkFont(size=13, weight="bold"),
        ).grid(row=0, column=2, padx=(0, 6), sticky="w")

        self.target_menu = ctk.CTkOptionMenu(
            controls,
            values=TARGETS,
            command=self._changed,
            width=120,
            fg_color=self._color(tema.AKSEN),
            button_color=self._color(tema.AKSEN),
            button_hover_color=self._color(tema.SIDEBAR_HOVER),
            text_color=self._color(tema.TEKS_TERANG),
        )
        self.target_menu.grid(row=0, column=3, padx=(0, 10), sticky="w")

        ctk.CTkButton(
            controls,
            text="+ Tambah Komponen",
            command=self.add_component,
            fg_color=self._color(tema.AKSEN),
            hover_color=self._color(tema.SIDEBAR_HOVER),
            text_color=self._color(tema.TEKS_TERANG),
            height=30,
        ).grid(row=0, column=4, padx=(0, 8), sticky="w")

        ctk.CTkButton(
            controls,
            text="Reset Komponen",
            command=self.reset_components,
            fg_color=self._color(tema.TOMBOL_RESET),
            hover_color=self._color(tema.TOMBOL_RESET_HOVER),
            text_color=self._color(tema.TEKS_TERANG),
            height=30,
        ).grid(row=0, column=5, sticky="w")

        self.weight_label = self._label(
            controls,
            "",
            font=ctk.CTkFont(size=12, weight="bold"),
        )
        self.weight_label.grid(row=0, column=6, padx=(12, 0), sticky="e")

        # --- PANEL KOMPONEN PENILAIAN ---
        component_panel = self._panel(self.root, padding=14)
        headers = ctk.CTkFrame(component_panel, fg_color="transparent")
        headers.pack(fill="x", pady=(0, 4))
        self._configure_component_columns(headers)
        for column, text in enumerate(
            ("Nama Komponen", "Bobot (%)", "Nilai Asli (Kosong = Simulasi)")
        ):
            self._label(
                headers,
                text,
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=self._color(tema.TEKS_SEKUNDER),
                anchor="w",
            ).grid(row=0, column=column, sticky="ew", padx=(0, 10))

        self.rows_container = ctk.CTkFrame(component_panel, fg_color="transparent")
        self.rows_container.pack(fill="x")

        # --- KARTU HASIL SIMULASI (BIRU MUDA / KARTU_IPK) ---
        result = self._panel(self.root, fg_color=tema.KARTU_IPK, padding=16, pady=8)

        result_header = ctk.CTkFrame(result, fg_color="transparent")
        result_header.pack(fill="x", pady=(0, 10))

        self.score = self._label(
            result_header,
            "0,00",
            width=130,
            anchor="w",
            font=ctk.CTkFont(size=38, weight="bold"),
        )
        self.score.pack(side="left", padx=(0, 10))

        self.grade = ctk.CTkFrame(
            result_header,
            width=54,
            height=46,
            corner_radius=10,
            fg_color=self._color(tema.NILAI_A_BG),
        )
        self.grade.pack_propagate(False)
        self.grade.pack(side="left", padx=(0, 14))
        self.grade_label = ctk.CTkLabel(
            self.grade,
            text="-",
            text_color=self._color(tema.NILAI_A_TEKS),
            font=ctk.CTkFont(size=14, weight="bold"),
        )
        self.grade_label.pack(expand=True)

        self.delta = self._label(
            result_header,
            "",
            font=ctk.CTkFont(size=13, weight="bold"),
        )
        self.delta.pack(side="left", padx=(0, 18))

        self.progress_area = ctk.CTkFrame(
            result,
            height=32,
            fg_color="transparent",
        )
        self.progress_area.pack(fill="x", pady=(2, 2))
        self.progress_area.pack_propagate(False)
        self.target_label = self._label(
            self.progress_area,
            "",
            font=ctk.CTkFont(size=10),
            text_color=self._color(tema.TEKS_SEKUNDER),
        )
        self.progress = ctk.CTkFrame(
            self.progress_area,
            height=12,
            fg_color=self._color(tema.GRAFIK_GRID),
            corner_radius=6,
        )
        self.progress.place(relx=0, rely=1, relwidth=1, anchor="sw")
        self.progress.pack_propagate(False)

        # --- PANEL SLIDER EKSPLORASI NILAI SIMULASI ---
        slider_panel = self._panel(self.root, padding=14)
        presets = ctk.CTkFrame(slider_panel, fg_color="transparent")
        presets.pack(fill="x", pady=(0, 10))
        for text, value in (("Reset (0)", 0), ("Standar (75)", 75), ("Maksimal (100)", 100)):
            ctk.CTkButton(
                presets,
                text=text,
                width=116,
                height=30,
                command=lambda selected=value: self.preset(selected),
                fg_color="transparent",
                hover_color=self._color(tema.KARTU_IPK),
                border_width=1,
                border_color=self._color(tema.GRAFIK_GRID),
                text_color=self._color(tema.TEKS_UTAMA),
            ).pack(side="left", padx=(0, 8))

        self.sliders_container = ctk.CTkFrame(slider_panel, fg_color="transparent")
        self.sliders_container.pack(fill="x")

    def render(self):
        self.sks_entry.delete(0, "end")
        self.sks_entry.insert(0, str(self.state.get("sks", 3.0)))
        self.target_menu.set(self.state.get("target_huruf", "A"))
        self._render_rows()
        self._render_sliders()
        self._refresh()

    def _render_rows(self):
        for widget in self.rows_container.winfo_children():
            widget.destroy()
        self.rows = []

        for component in self.state["komponen"]:
            row_frame = ctk.CTkFrame(self.rows_container, fg_color="transparent")
            row_frame.pack(fill="x", pady=3)
            self._configure_component_columns(row_frame)

            name_entry = ctk.CTkEntry(row_frame, placeholder_text="Nama komponen", width=160)
            name_entry.insert(0, str(component.get("nama", "")))
            name_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))

            weight_entry = ctk.CTkEntry(row_frame, placeholder_text="0", width=100)
            weight_entry.insert(0, str(component.get("bobot", 0)))
            weight_entry.grid(row=0, column=1, sticky="ew", padx=(0, 10))

            fixed_value = component.get("nilai_fix")
            grade_entry = ctk.CTkEntry(row_frame, placeholder_text="", width=220)
            if fixed_value is not None:
                grade_entry.insert(0, str(fixed_value))
            grade_entry.grid(row=0, column=2, sticky="ew", padx=(0, 10))

            self.rows.append(
                {
                    "component": component,
                    "name": name_entry,
                    "weight": weight_entry,
                    "grade": grade_entry,
                }
            )
            for entry in (name_entry, weight_entry, grade_entry):
                entry.bind("<KeyRelease>", self._changed)

            ctk.CTkButton(
                row_frame,
                text="🗑",
                width=32,
                height=28,
                corner_radius=6,
                fg_color=self._color(tema.TOMBOL_HAPUS_TEKS),
                hover_color=self._color(tema.TOMBOL_BAHAYA_HOVER),
                text_color=self._color(tema.TEKS_TERANG),
                command=lambda item=component: self.remove(item),
            ).grid(row=0, column=3, sticky="w")

    def _render_sliders(self):
        for widget in self.sliders_container.winfo_children():
            widget.destroy()
        self.slider_rows = []

        for component in self.state["komponen"]:
            row = ctk.CTkFrame(self.sliders_container, fg_color="transparent")
            row.pack(fill="x", pady=4)
            row.grid_columnconfigure(1, weight=1)

            label = self._label(row, "", width=155, anchor="w", font=ctk.CTkFont(size=12))
            label.grid(row=0, column=0, padx=(0, 8), sticky="w")

            field = ctk.CTkEntry(row, width=72, height=26)
            field.grid(row=0, column=2, padx=(10, 0))

            warna_komponen = self._color(
                tema.WARNA_KOMPONEN[len(self.slider_rows) % len(tema.WARNA_KOMPONEN)]
            )
            slider = ctk.CTkSlider(
                row,
                from_=0,
                to=100,
                number_of_steps=1000,
                command=lambda value, item=component, entry=field: self._slide(item, value, entry),
                progress_color=warna_komponen,
                button_color=warna_komponen,
                button_hover_color=warna_komponen,
            )
            slider.grid(row=0, column=1, sticky="ew", padx=6)

            value = float(component.get("nilai_simulasi", 75.0))
            slider.set(value)
            field.insert(0, f"{value:.1f}")
            field.bind(
                "<KeyRelease>",
                lambda _event, item=component, control=slider, entry=field: self._type_value(item, control, entry),
            )

            self.slider_rows.append(
                {"component": component, "label": label, "slider": slider, "field": field, "row": row}
            )
        self._update_slider_labels()

    @staticmethod
    def _number(value):
        return float(value.strip().replace(",", "."))

    def _set_entry_error(self, entry, invalid):
        entry.configure(
            border_color=self._color(tema.STATUS_BAHAYA if invalid else tema.GRAFIK_GRID)
        )

    def _changed(self, _=None):
        valid = True
        try:
            sks = self._number(self.sks_entry.get())
            if sks < 0:
                raise ValueError
            self._set_entry_error(self.sks_entry, False)
            self.state["sks"] = sks
        except ValueError:
            self._set_entry_error(self.sks_entry, True)
            valid = False

        target = self.target_menu.get()
        if target in TARGETS:
            self.state["target_huruf"] = target

        for row in self.rows:
            component = row["component"]
            component["nama"] = row["name"].get()
            try:
                weight = self._number(row["weight"].get() or "0")
                if weight < 0:
                    raise ValueError
                component["bobot"] = weight
                self._set_entry_error(row["weight"], False)
            except ValueError:
                self._set_entry_error(row["weight"], True)
                valid = False

            raw_grade = row["grade"].get().strip()
            if not raw_grade:
                component["nilai_fix"] = None
                self._set_entry_error(row["grade"], False)
            else:
                try:
                    fixed_value = self._number(raw_grade)
                    if not 0 <= fixed_value <= 100:
                        raise ValueError
                    component["nilai_fix"] = fixed_value
                    self._set_entry_error(row["grade"], False)
                except ValueError:
                    self._set_entry_error(row["grade"], True)
                    valid = False

        self._update_slider_labels()
        if valid:
            self._save()
            self._refresh()

    def add_component(self):
        self.state["komponen"].append(
            {
                "nama": "Komponen",
                "bobot": 0.0,
                "nilai_fix": None,
                "nilai_simulasi": 75.0,
            }
        )
        self._save()
        self._render_rows()
        self._render_sliders()
        self._refresh()

    def reset_components(self):
        self.state["komponen"] = [dict(component) for component in DEFAULTS]
        self._save()
        self._render_rows()
        self._render_sliders()
        self._refresh()

    def remove(self, component):
        self.state["komponen"].remove(component)
        self._save()
        self._render_rows()
        self._render_sliders()
        self._refresh()

    def preset(self, value):
        for component in self.state["komponen"]:
            if component.get("nilai_fix") is None:
                component["nilai_simulasi"] = float(value)
        for row in self.slider_rows:
            if row["component"].get("nilai_fix") is None:
                row["slider"].set(float(value))
                row["field"].delete(0, "end")
                row["field"].insert(0, f"{float(value):.1f}")
        self._save()
        self._refresh()

    def _slide(self, component, value, field):
        value = round(float(value), 1)
        component["nilai_simulasi"] = value
        field.delete(0, "end")
        field.insert(0, f"{value:.1f}")
        self._save()
        self._refresh()

    def _type_value(self, component, slider, field):
        try:
            value = self._number(field.get())
            if not 0 <= value <= 100:
                raise ValueError
        except ValueError:
            self._set_entry_error(field, True)
            return

        self._set_entry_error(field, False)
        component["nilai_simulasi"] = value
        slider.set(value)
        self._save()
        self._refresh()

    def _update_slider_labels(self):
        for row in self.slider_rows:
            component = row["component"]
            if component.get("nilai_fix") is not None:
                row["row"].pack_forget()
            elif row["row"].winfo_manager() != "pack":
                row["row"].pack(fill="x", pady=4)
            bobot = float(component.get("bobot", 0))
            row["label"].configure(text=f'{component.get("nama", "Komponen")} ({bobot:.1f}%)')

    def _refresh(self):
        components = self.state["komponen"]
        total_weight = sum(float(item.get("bobot", 0)) for item in components)
        valid_weight = abs(total_weight - 100.0) < 0.001
        self.weight_label.configure(
            text=f"Total Bobot: {total_weight:.2f}% / 100%",
            text_color=self._color(tema.STATUS_AMAN if valid_weight else tema.STATUS_BAHAYA),
        )

        _, _, score, maximum = hitung(components)
        target_huruf = self.state.get("target_huruf", "A")
        target = dict(BOUNDS).get(target_huruf, 80)
        grade = huruf(score)

        self.score.configure(text=f"{score:.2f}".replace(".", ","))
        grade_bg, grade_text = self._grade_colors(grade)
        self.grade.configure(fg_color=self._color(grade_bg))
        self.grade_label.configure(
            text=grade,
            text_color=self._color(grade_text),
        )

        if target > maximum:
            message = f"Target belum tercapai; maks {maximum:.2f}"
            warna_delta = tema.STATUS_BAHAYA
        elif score >= target:
            message = f"Aman! +{score - target:.2f} poin di atas target"
            warna_delta = tema.TEKS_SEKUNDER
        else:
            message = f"Kurang {target - score:.2f} poin untuk mencapai target"
            warna_delta = tema.STATUS_WASPADA
        self.delta.configure(
            text=message.replace(".", ","),
            text_color=self._color(warna_delta),
        )
        self._update_progress(components, total_weight, target)

    def _update_progress(self, components, total_weight, target):
        for widget in self.progress.winfo_children():
            widget.destroy()

        skala_penuh = total_weight if total_weight > 100 else 100.0
        if skala_penuh <= 0:
            return

        # Gambar segmen berdasarkan kontribusi nilai masing-masing komponen (bobot * nilai / 100)
        start = 0.0
        for index, component in enumerate(components):
            bobot = float(component.get("bobot", 0))
            if bobot <= 0:
                continue
            nilai = (
                float(component["nilai_fix"])
                if component.get("nilai_fix") is not None
                else float(component.get("nilai_simulasi", 75.0))
            )
            kontribusi = max(0.0, bobot * nilai / 100.0)
            fraction = kontribusi / skala_penuh
            if fraction <= 0:
                continue
            warna_segmen = self._color(tema.WARNA_KOMPONEN[index % len(tema.WARNA_KOMPONEN)])
            ctk.CTkFrame(
                self.progress,
                fg_color=warna_segmen,
                corner_radius=0,
            ).place(relx=start, rely=0, relwidth=fraction, relheight=1)
            start += fraction

        # Garis vertikal penanda batas Target Huruf
        posisi_target = max(0.0, min(1.0, float(target) / skala_penuh))
        self.target_label.configure(
            text=f"Target {self.state.get('target_huruf', 'A')} ({target})"
        )
        self.target_label.place(
            relx=max(0.12, min(0.88, posisi_target)),
            rely=0,
            anchor="n",
        )
        ctk.CTkFrame(
            self.progress,
            width=2,
            fg_color=self._color(tema.GRAFIK_LABEL),
            corner_radius=0,
        ).place(relx=posisi_target, rely=0, relheight=1, anchor="n")

    def refresh_tema(self):
        self.mode = self.app.mode_tema
        self.root.destroy()
        self.rows = []
        self.slider_rows = []
        self._build()
        self.render()