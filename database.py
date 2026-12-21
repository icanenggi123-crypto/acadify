import json
import os
import sys
import tempfile

def _folder_data():
    if getattr(sys, "frozen", False):
        local_app_data = os.getenv("LOCALAPPDATA")
        folder = os.path.join(local_app_data, "Acadify") if local_app_data else os.path.dirname(sys.executable)
        os.makedirs(folder, exist_ok=True)
        return folder
    return os.path.dirname(os.path.abspath(__file__))

FILE_DATA = os.path.join(_folder_data(), "data_malacsi.json")
print("LOKASI DATABASE ACADIFY:", FILE_DATA)


def _migrasikan_data_lama():
    if os.path.exists(FILE_DATA):
        return

    kandidat = []
    kandidat.append(os.path.join(os.getcwd(), "data_malacsi.json"))
    if getattr(sys, "frozen", False):
        kandidat.append(os.path.join(os.path.dirname(sys.executable), "data_malacsi.json"))

    for sumber in kandidat:
        if os.path.abspath(sumber) != os.path.abspath(FILE_DATA) and os.path.isfile(sumber):
            try:
                with open(sumber, "r", encoding="utf-8") as asal:
                    data = json.load(asal)
                with open(FILE_DATA, "w", encoding="utf-8") as tujuan:
                    json.dump(data, tujuan, indent=4, ensure_ascii=False)
                return
            except (OSError, json.JSONDecodeError):
                continue

_migrasikan_data_lama()

# Struktur data: setiap key top-level mewakili satu bagian data aplikasi.
# "nama" tetap menjadi nama panggilan untuk kompatibilitas dengan data lama.
DATA_AWAL = {
    "nama": "",
    "nama_lengkap": "",
    "nim": "",
    "riwayat": {
        # Format: "Semester 1": [{"nama": "...", "sks": 3, "nilai": "A"}]
    },
    "tugas": [
        # Format: {"id": "...", "judul": "...", "matkul": "...",
        #          "deadline": "2026-12-01", "selesai": False, "tanggal_selesai": None}
    ],
    "ujian": [
        # Format: {"id": "...", "matkul": "...", "jenis": "UTS",
        #          "tanggal": "2026-12-05", "jam": "10:00"}
    ],
    "checkin": [
        # Format: ["2026-11-24", "2026-11-25", ...] -- daftar tanggal check-in streak
    ],
    "catatan": ""  # catatan harian bebas, satu teks tetap
}


def load_data():
    if not os.path.exists(FILE_DATA):
        save_data(DATA_AWAL)
        return json.loads(json.dumps(DATA_AWAL))  # salinan independen

    with open(FILE_DATA, 'r', encoding='utf-8') as file:
        try:
            data = json.load(file)
        except json.JSONDecodeError:
            save_data(DATA_AWAL)
            return json.loads(json.dumps(DATA_AWAL))

    # Pastikan semua key wajib ada, supaya file data lama (sebelum fitur baru
    # ditambahkan) tetap kompatibel tanpa perlu migrasi manual.
    data.setdefault("nama", "")
    data.setdefault("nama_lengkap", data.get("nama", ""))
    data.setdefault("nim", "")
    data.setdefault("riwayat", {})
    data.setdefault("tugas", [])
    data.setdefault("ujian", [])
    data.setdefault("checkin", [])
    data.setdefault("catatan", "")

    return data


def save_data(data_baru):
    folder = os.path.dirname(FILE_DATA)
    os.makedirs(folder, exist_ok=True)
    fd, path_sementara = tempfile.mkstemp(prefix=".data_malacsi_", suffix=".tmp", dir=folder, text=True)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            json.dump(data_baru, file, indent=4, ensure_ascii=False)
            file.flush()
            os.fsync(file.fileno())
        os.replace(path_sementara, FILE_DATA)
    except Exception:
        try:
            os.remove(path_sementara)
        except OSError:
            pass
        raise