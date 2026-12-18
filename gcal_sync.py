import os
import sys
import datetime
import threading

SCOPES = ["https://www.googleapis.com/auth/calendar.events"]


def _folder_aplikasi():
    """Menentukan folder penyimpanan credentials.json & token.json (aman untuk .py maupun .exe)."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


FILE_CREDENTIALS = os.path.join(_folder_aplikasi(), "credentials.json")
FILE_TOKEN = os.path.join(_folder_aplikasi(), "token.json")


def _impor_google():
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
        return Request, Credentials, InstalledAppFlow, build
    except ImportError:
        return None


def apakah_terhubung():
    """Mengembalikan True jika token login Google sudah tersimpan."""
    return os.path.exists(FILE_TOKEN)


def ambil_service(interaktif=False):
    """Mengembalikan objek service Google Calendar, atau None jika belum siap."""
    libs = _impor_google()
    if libs is None:
        if interaktif:
            raise RuntimeError(
                "Library Google belum terinstal. Jalankan di terminal:\n"
                "pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client"
            )
        return None

    Request, Credentials, InstalledAppFlow, build = libs
    creds = None

    if os.path.exists(FILE_TOKEN):
        creds = Credentials.from_authorized_user_file(FILE_TOKEN, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception:
                creds = None
                if os.path.exists(FILE_TOKEN):
                    os.remove(FILE_TOKEN)

        if not creds:
            if not interaktif:
                return None
            if not os.path.exists(FILE_CREDENTIALS):
                raise FileNotFoundError(
                    f"File 'credentials.json' tidak ditemukan di:\n{FILE_CREDENTIALS}\n\n"
                    "Pastikan file JSON dari Google Cloud Console sudah ditaruh di folder aplikasi."
                )
            flow = InstalledAppFlow.from_client_secrets_file(FILE_CREDENTIALS, SCOPES)
            creds = flow.run_local_server(port=0)

        with open(FILE_TOKEN, "w", encoding="utf-8") as f:
            f.write(creds.to_json())

    return build("calendar", "v3", credentials=creds)


def putuskan_koneksi():
    """Menghapus token lokal untuk logout dari akun Google."""
    if os.path.exists(FILE_TOKEN):
        os.remove(FILE_TOKEN)


def _buat_body_tugas(tugas):
    tz_lokal = datetime.datetime.now().astimezone().tzinfo
    tgl = datetime.date.fromisoformat(tugas["deadline"])
    mulai = datetime.datetime(tgl.year, tgl.month, tgl.day, 23, 0, tzinfo=tz_lokal)
    selesai = datetime.datetime(tgl.year, tgl.month, tgl.day, 23, 59, tzinfo=tz_lokal)

    matkul = tugas.get("matkul") or "Umum"
    return {
        "summary": f"[Tugas] {tugas['judul']}",
        "description": f"Mata Kuliah: {matkul}\nDibuat otomatis oleh ACADIFY.",
        "start": {"dateTime": mulai.isoformat()},
        "end": {"dateTime": selesai.isoformat()},
        "reminders": {
            "useDefault": False,
            "overrides": [
                {"method": "popup", "minutes": 1440},  # Notif HP H-1 (24 jam sebelum)
                {"method": "popup", "minutes": 180},   # Notif HP H-3 jam sebelum
            ],
        },
    }


def _buat_body_ujian(ujian):
    tz_lokal = datetime.datetime.now().astimezone().tzinfo
    tgl = datetime.date.fromisoformat(ujian["tanggal"])
    jam_str = ujian.get("jam", "08:00")
    jam_obj = datetime.datetime.strptime(jam_str, "%H:%M").time()

    mulai = datetime.datetime.combine(tgl, jam_obj, tzinfo=tz_lokal)
    selesai = mulai + datetime.timedelta(hours=2)

    return {
        "summary": f"[{ujian['jenis']}] {ujian['matkul']}",
        "description": f"Jadwal {ujian['jenis']} - {ujian['matkul']}\nDibuat otomatis oleh ACADIFY.",
        "start": {"dateTime": mulai.isoformat()},
        "end": {"dateTime": selesai.isoformat()},
        "reminders": {
            "useDefault": False,
            "overrides": [
                {"method": "popup", "minutes": 1440},  # Notif HP H-1
                {"method": "popup", "minutes": 60},    # Notif HP 1 jam sebelum ujian
            ],
        },
    }


def kirim_event_async(item, jenis, on_sukses=None):
    """Mengirim satu Tugas/Ujian ke Google Calendar di background thread."""
    def _worker():
        try:
            service = ambil_service(interaktif=False)
            if not service:
                return
            body = _buat_body_tugas(item) if jenis == "tugas" else _buat_body_ujian(item)
            event = service.events().insert(calendarId="primary", body=body).execute()
            item["gcal_event_id"] = event.get("id")
            if on_sukses:
                on_sukses()
        except Exception as e:
            print(f"[GCal Sync] Gagal mengirim event: {e}")

    threading.Thread(target=_worker, daemon=True).start()


def sinkronkan_semua_async(daftar_tugas, daftar_ujian, on_selesai=None):
    """Mengirim semua tugas aktif & ujian mendatang yang belum punya gcal_event_id."""
    def _worker():
        try:
            service = ambil_service(interaktif=False)
            if not service:
                return
            today_iso = datetime.date.today().isoformat()
            ada_perubahan = False

            for t in daftar_tugas:
                if not t.get("selesai") and not t.get("gcal_event_id"):
                    event = service.events().insert(calendarId="primary", body=_buat_body_tugas(t)).execute()
                    t["gcal_event_id"] = event.get("id")
                    ada_perubahan = True

            for u in daftar_ujian:
                if u.get("tanggal", "") >= today_iso and not u.get("gcal_event_id"):
                    event = service.events().insert(calendarId="primary", body=_buat_body_ujian(u)).execute()
                    u["gcal_event_id"] = event.get("id")
                    ada_perubahan = True

            if ada_perubahan and on_selesai:
                on_selesai()
        except Exception as e:
            print(f"[GCal Sync] Gagal sinkronisasi massal: {e}")

    threading.Thread(target=_worker, daemon=True).start()


def hapus_event_async(event_id):
    """Menghapus event dari Google Calendar saat tugas selesai atau dihapus."""
    if not event_id:
        return

    def _worker():
        try:
            service = ambil_service(interaktif=False)
            if not service:
                return
            service.events().delete(calendarId="primary", eventId=event_id).execute()
        except Exception as e:
            print(f"[GCal Sync] Gagal menghapus event: {e}")

    threading.Thread(target=_worker, daemon=True).start()