from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
import os
import shutil
import sqlite3

app = FastAPI()

# Izinkan Frontend mengakses Backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads"
DB_NAME = "database_beasiswa.db"

if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

# --- FUNGSI DATABASE (PENTING AGAR DATA TERCATAT) ---
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    # Membuat tabel jika belum ada dengan AUTOINCREMENT
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS klaim (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT,
            kk TEXT,
            foto_polis TEXT,
            foto_ktp TEXT,
            foto_rekening TEXT,
            foto_klaim01 TEXT,
            tanggal TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

# Jalankan inisialisasi database saat start
init_db()

@app.post("/submit-klaim")
async def submit_klaim(
    nama: str = Form(...),
    kk: str = Form(...),
    polis: UploadFile = File(...),
    ktp: UploadFile = File(...),
    rekening: UploadFile = File(...),
    klaim01: UploadFile = File(...)
):
    # 1. PROSES SIMPAN FILE FOTO DENGAN NAMA BARU
    files = {"POLIS": polis, "KTP": ktp, "REKENING": rekening, "KLM01": klaim01}
    saved_filenames = {}

    for prefix, file_data in files.items():
        ext = os.path.splitext(file_data.filename)[1]
        nama_safe = nama.replace(" ", "_")
        # Format: NAMA_NIK_JENIS.ext
        new_filename = f"{nama_safe}_{kk}_{prefix}{ext}"
        file_path = os.path.join(UPLOAD_DIR, new_filename)
        saved_filenames[prefix] = new_filename
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file_data.file, buffer)

    # 2. SIMPAN DATA KE DATABASE (AGAR MUNCUL DI SQLITE VIEWER)
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO klaim (nama, kk, foto_polis, foto_ktp, foto_rekening, foto_klaim01) 
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (nama, kk, saved_filenames["POLIS"], saved_filenames["KTP"], saved_filenames["REKENING"], saved_filenames["KLM01"]))
    conn.commit()
    conn.close()

    return {"status": "success", "message": f"Berkas {nama} BERHASIL disimpan ke database!"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)