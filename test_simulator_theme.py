import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

import main
import simulator
import tema


class TestSimulatorTheme(unittest.TestCase):
    def test_theme_button_icons_are_drawn_on_transparent_images(self):
        app = SimpleNamespace(mode_tema="dark")
        with patch("main.ctk.CTkImage", side_effect=lambda **kwargs: kwargs):
            sun = main.AplikasiMalacsi._buat_ikon_tema(app, "sun")["light_image"]
            moon = main.AplikasiMalacsi._buat_ikon_tema(app, "moon")["light_image"]

        self.assertEqual(sun.size, (32, 32))
        self.assertEqual(sun.getpixel((16, 16)), (255, 255, 255, 255))
        self.assertEqual(moon.getpixel((8, 16)), (255, 255, 255, 255))
        self.assertEqual(moon.getpixel((16, 16)), (0, 0, 0, 0))

    def test_dark_palette_uses_requested_colors_and_preserves_light_colors(self):
        palette = {
            "SIDEBAR": ("#1B2A4E", "#0B1220"),
            "SIDEBAR_AKTIF": ("#2F5FE3", "#2E5FE3"),
            "LATAR_KONTEN": ("#EEF2FB", "#0F172B"),
            "KARTU_NETRAL": ("#FFFFFF", "#1E293C"),
            "KARTU_IPK": ("#E3ECFF", "#1B2A55"),
            "GRAFIK_GRID": ("#D9E1F2", "#334155"),
            "AKSEN": ("#2F5FE3", "#3C82F5"),
            "STATUS_AMAN": ("#2E9E5B", "#4ADE80"),
            "STATUS_WASPADA": ("#B45309", "#FBBF24"),
            "STATUS_BAHAYA": ("#C96A6A", "#F87171"),
            "TEKS_UTAMA": ("#111827", "#F8FAFC"),
            "TEKS_SEKUNDER": ("#5B6478", "#A3B1C6"),
            "GRAFIK_LATAR_FIGUR": ("#FFFFFF", "#1E293C"),
            "GRAFIK_LATAR_PLOT": ("#FFFFFF", "#1E293C"),
            "BUBBLE_BG": ("#FFFFFF", "#1E293C"),
            "BUBBLE_BORDER": ("#CBD5E1", "#3C82F5"),
        }

        for token, expected in palette.items():
            with self.subTest(token=token):
                self.assertEqual(getattr(tema, token), expected)
        self.assertEqual(tema.TEKS_STATUS_SOLID, ("#FFFFFF", "#0F172B"))

    def test_entries_use_theme_tuples_for_dark_mode(self):
        with patch("simulator.ctk.CTkEntry") as entry_factory:
            simulator.ControllerSimulator._entry("parent", width=72)

        kwargs = entry_factory.call_args.kwargs
        self.assertEqual(kwargs["fg_color"], tema.LATAR_KONTEN)
        self.assertEqual(kwargs["text_color"], tema.TEKS_UTAMA)
        self.assertEqual(kwargs["border_color"], tema.GRAFIK_GRID)

    def test_entry_error_border_uses_theme_tokens(self):
        controller = simulator.ControllerSimulator.__new__(
            simulator.ControllerSimulator
        )
        entry = Mock()

        controller._set_entry_error(entry, True)
        entry.configure.assert_called_once_with(border_color=tema.STATUS_BAHAYA)
        entry.configure.reset_mock()
        controller._set_entry_error(entry, False)
        entry.configure.assert_called_once_with(border_color=tema.GRAFIK_GRID)

    def test_refresh_tema_uses_latest_app_mode_without_rebuilding(self):
        controller = simulator.ControllerSimulator.__new__(
            simulator.ControllerSimulator
        )
        controller.app = SimpleNamespace(mode_tema="dark")
        controller._refresh = Mock()

        controller.refresh_tema()

        self.assertEqual(controller.mode, "dark")
        controller._refresh.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
