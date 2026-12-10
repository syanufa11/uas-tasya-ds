# Panduan CI/CD dan Deployment (Railway)

## Alur
```text
push / PR ke main -> GitHub Actions (.github/workflows/ci.yml)
  compileall, ruff, pytest, validasi railway.json + route FastAPI, check_privacy
push ke main + CI lulus -> Railway build (Railpack, pip install -r requirements.txt)
  -> uvicorn web.main:app --host 0.0.0.0 --port $PORT -> healthcheck /
```

## Setup satu kali di Railway
1. New Project > Deploy from GitHub repo > pilih repositori ini, branch `main`.
2. Settings > Source: aktifkan **Wait for CI** agar deploy menunggu workflow GitHub Actions lulus.
3. Settings > Networking > Generate Domain.
4. Konfigurasi build/start dibaca dari `railway.json`; tidak perlu variabel lingkungan khusus (`PORT` diisi Railway).

## Lokal
```bash
pip install -r requirements.txt
uvicorn web.main:app --reload
```
Tes dan lint: `pip install -r requirements/dev.txt`, lalu `ruff check . ; pytest ; python scripts/check_privacy.py`.

## Privasi
CSV Samsung Health tidak boleh di-commit; pengguna mengunggahnya lewat browser. `.gitignore` dan `scripts/check_privacy.py` menjaga hal ini.

## Streamlit legacy
Folder `dashboard/` dan tes terkaitnya masih memakai Streamlit (hanya di `requirements/dev.txt`), tidak ikut deployment produksi.
