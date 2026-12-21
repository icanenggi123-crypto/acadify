"""Integrasi Google Calendar untuk ACADIFY.

Token OAuth disimpan di folder data pengguna (bukan di folder project/dist),
agar token milik pembuat aplikasi tidak ikut terbawa saat aplikasi dibagikan.
"""

import os
import sys
import datetime
import threading
import tempfile

SCOPES = ["https://www.googleapis.com/auth/calendar.events"]

# Melindungi proses baca/refresh/tulis token bila beberapa worker berjalan bersamaan.
_AUTH_LOCK = threading.RLock()


def _folder_aplikasi():
    """Folder executable saat frozen, atau folder file Python saat development."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


def _folder_data_pengguna():
    """Folder data lokal untuk pengguna Windows/macOS/Linux saat ini."""
    if os.name == "nt":
        base = os.getenv("LOCALAPPDATA") or os.path.expanduser("~")
        return os.path.join(base, "Acadify")
    if sys.platform == "darwin":
        return os.path.join(os.path.expanduser("~"), "Library", "Application Support", "Acadify")
    base = os.getenv("XDG_DATA_HOME") or os.path.join(os.path.expanduser("~"), ".local", "share")
    return os.path.join(base, "Acadify")


def _lokasi_credentials():
    """Cari credentials.json dari resource PyInstaller atau folder aplikasi.

    Untuk build one-file, PyInstaller mengekstrak data ke sys._MEIPASS.
    Untuk mode development, file berada di samping gcal_sync.py.
    """
    if getattr(sys, "frozen", False):
        folder_bundle = getattr(sys, "_MEIPASS", None)
        if folder_bundle:
            kandidat_bundle = os.path.join(folder_bundle, "credentials.json")
            if os.path.isfile(kandidat_bundle):
                return kandidat_bundle
    return os.path.join(_folder_aplikasi(), "credentials.json")


FILE_CREDENTIALS = _lokasi_credentials()
FILE_TOKEN = os.path.join(_folder_data_pengguna(), "token.json")


def _impor_google():
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
        return Request, Credentials, InstalledAppFlow, build
    except ImportError:
        return None


def _hapus_token_lokal():
    try:
        if os.path.isfile(FILE_TOKEN):
            os.remove(FILE_TOKEN)
    except OSError as exc:
        print(f"[GCal] Tidak dapat menghapus token lokal: {exc}")


def _simpan_token_aman(creds):
    """Simpan token secara atomik ke folder data pengguna."""
    folder = os.path.dirname(FILE_TOKEN)
    os.makedirs(folder, exist_ok=True)
    fd, path_sementara = tempfile.mkstemp(
        prefix=".token_acadify_", suffix=".tmp", dir=folder, text=True
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            file.write(creds.to_json())
            file.flush()
            os.fsync(file.fileno())
        os.replace(path_sementara, FILE_TOKEN)
    except Exception:
        try:
            os.remove(path_sementara)
        except OSError:
            pass
        raise


def apakah_terhubung():
    """Periksa apakah pengguna saat ini memiliki token OAuth lokal.

    Pemeriksaan ini tidak menjamin token belum dicabut dari Google; validitas
    server baru diketahui saat token digunakan atau diperbarui.
    """
    if not os.path.isfile(FILE_TOKEN):
        return False

    libs = _impor_google()
    if libs is None:
        # Token ada tetapi library tidak tersedia; jangan menyatakan tersambung.
        return False

    _, Credentials, _, _ = libs
    try:
        creds = Credentials.from_authorized_user_file(FILE_TOKEN, SCOPES)
        return bool(creds and (creds.valid or creds.refresh_token))
    except Exception:
        return False


def ambil_service(interaktif=False):
    """Ambil Google Calendar service; buka OAuth hanya bila interaktif=True."""
    libs = _impor_google()
    if libs is None:
        if interaktif:
            raise RuntimeError(
                "Library Google belum terinstal. Jalankan di terminal:\n"
                "pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client"
            )
        return None

    Request, Credentials, InstalledAppFlow, build = libs

    with _AUTH_LOCK:
        creds = None
        if os.path.isfile(FILE_TOKEN):
            try:
                creds = Credentials.from_authorized_user_file(FILE_TOKEN, SCOPES)
            except Exception:
                # Token rusak/tidak cocok dengan scope: minta otorisasi ulang.
                _hapus_token_lokal()
                creds = None

        if creds and not creds.valid:
            if creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                    _simpan_token_aman(creds)
                except Exception as exc:
                    print(f"[GCal] Token tidak dapat diperbarui; perlu login ulang: {exc}")
                    _hapus_token_lokal()
                    creds = None
            else:
                _hapus_token_lokal()
                creds = None

        if not creds or not creds.valid:
            if not interaktif:
                return None

            if not os.path.isfile(FILE_CREDENTIALS):
                raise FileNotFoundError(
                    "File 'credentials.json' tidak ditemukan.\n"
                    f"Lokasi yang diperiksa:\n{FILE_CREDENTIALS}\n\n"
                    "Sertakan credentials.json saat membagikan aplikasi ACADIFY."
                )

            flow = InstalledAppFlow.from_client_secrets_file(FILE_CREDENTIALS, SCOPES)
            creds = flow.run_local_server(port=0)
            _simpan_token_aman(creds)

        os.makedirs(os.path.dirname(FILE_TOKEN), exist_ok=True)
        return build("calendar", "v3", credentials=creds)


def putuskan_koneksi():
    """Logout lokal dengan menghapus token pengguna saat ini."""
    with _AUTH_LOCK:
        _hapus_token_lokal()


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
                {"method": "popup", "minutes": 1440},
                {"method": "popup", "minutes": 180},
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
                {"method": "popup", "minutes": 1440},
                {"method": "popup", "minutes": 60},
            ],
        },
    }


def kirim_event_async(item, jenis, on_sukses=None):
    """Kirim satu tugas/ujian ke Google Calendar di background thread."""
    def _worker():
        try:
            service = ambil_service(interaktif=False)
            if service is None:
                return
            body = _buat_body_tugas(item) if jenis == "tugas" else _buat_body_ujian(item)
            event = service.events().insert(calendarId="primary", body=body).execute()
            item["gcal_event_id"] = event.get("id")
            if on_sukses:
                on_sukses()
        except Exception as exc:
            print(f"[GCal Sync] Gagal mengirim event: {exc}")

    threading.Thread(target=_worker, daemon=True).start()


def sinkronkan_semua_async(daftar_tugas, daftar_ujian, on_selesai=None):
    """Kirim tugas aktif dan ujian mendatang yang belum punya gcal_event_id."""
    def _worker():
        try:
            service = ambil_service(interaktif=False)
            if service is None:
                return

            today_iso = datetime.date.today().isoformat()
            ada_perubahan = False

            for tugas in daftar_tugas:
                if not tugas.get("selesai") and not tugas.get("gcal_event_id"):
                    event = service.events().insert(
                        calendarId="primary", body=_buat_body_tugas(tugas)
                    ).execute()
                    tugas["gcal_event_id"] = event.get("id")
                    ada_perubahan = True

            for ujian in daftar_ujian:
                if ujian.get("tanggal", "") >= today_iso and not ujian.get("gcal_event_id"):
                    event = service.events().insert(
                        calendarId="primary", body=_buat_body_ujian(ujian)
                    ).execute()
                    ujian["gcal_event_id"] = event.get("id")
                    ada_perubahan = True

            if ada_perubahan and on_selesai:
                on_selesai()
        except Exception as exc:
            print(f"[GCal Sync] Gagal sinkronisasi massal: {exc}")

    threading.Thread(target=_worker, daemon=True).start()


def hapus_event_async(event_id):
    """Hapus event dari Google Calendar ketika tugas/ujian dihapus atau selesai."""
    if not event_id:
        return

    def _worker():
        try:
            service = ambil_service(interaktif=False)
            if service is None:
                return
            service.events().delete(calendarId="primary", eventId=event_id).execute()
        except Exception as exc:
            print(f"[GCal Sync] Gagal menghapus event: {exc}")

    threading.Thread(target=_worker, daemon=True).start()
