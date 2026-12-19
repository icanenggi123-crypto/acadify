import unittest
from unittest.mock import Mock, patch

import main


class TestPlannerDeletionCleanup(unittest.TestCase):
    def test_task_and_exam_deletion_keep_planner_behavior(self):
        cases = (
            ("hapus_tugas", "state_tugas", "task-id"),
            ("hapus_ujian", "state_ujian", "exam-id"),
        )

        for method_name, state_name, item_id in cases:
            with self.subTest(item_type=state_name):
                app = main.AplikasiMalacsi.__new__(main.AplikasiMalacsi)
                items = [
                    {"id": item_id, "gcal_event_id": "calendar-event"},
                    {"id": "keep-id", "gcal_event_id": "keep-event"},
                ]
                setattr(app, state_name, items)
                app.simpan_planner = Mock()
                app.muat_ulang_planner = Mock()

                with patch("main.gcal_sync.hapus_event_async") as delete_event:
                    getattr(app, method_name)(item_id)

                self.assertEqual(
                    getattr(app, state_name),
                    [{"id": "keep-id", "gcal_event_id": "keep-event"}],
                )
                delete_event.assert_called_once_with("calendar-event")
                app.simpan_planner.assert_called_once_with()
                app.muat_ulang_planner.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
