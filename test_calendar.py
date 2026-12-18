from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from calendar_service import create_task_event

deadline = datetime.now(
    ZoneInfo("Asia/Jakarta")
) + timedelta(days=2)

event_id = create_task_event(
    title="Tes Integrasi Task Manager",
    deadline=deadline,
    description="Pengujian pengingat dari aplikasi Python."
)

print("BERHASIL!")
print("Jadwal berhasil dibuat.")
print("Event ID:", event_id)