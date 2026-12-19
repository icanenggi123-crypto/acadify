import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

import simulator
import tema


class TestSimulatorTheme(unittest.TestCase):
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
