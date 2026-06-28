# 🌿 EcoTrace — Smart Waste Management for Premium Cafes

Aplikasi web Flask untuk monitoring dan pengelolaan sampah café secara real-time dengan sensor IoT (Smart Bin), jadwal penjemputan, dan analitik limbah.

---

## ✨ Fitur

| Halaman | Fitur |
|---|---|
| **Beranda** | Monitoring kapasitas Smart Bin real-time, status AI, statistik mingguan |
| **Jadwal** | Request & kelola jadwal penjemputan, kalender, peta kurir |
| **Analitik** | Tren sampah mingguan, komposisi, carbon footprint, unduh laporan CSV |
| **Notifikasi** | Alert kapasitas penuh, konfirmasi jadwal, laporan tersedia |
| **Bins** | Daftar & kelola sensor bin, register node baru |

---

## 🛠 Tech Stack

- **Backend**: Python 3.11+ · Flask 3.0
- **Database**: TiDB (MySQL-compatible via PyMySQL)
- **File Storage**: Cloudinary (upload avatar/foto)
- **Frontend**: HTML5 · CSS3 · Vanilla JavaScript · Chart.js
- **Auth**: Flask-Login + Werkzeug password hashing

---

## 🚀 Setup Lokal

### 1. Clone repo

```bash
git clone https://github.com/YOUR_USERNAME/ecotrace.git
cd ecotrace
```

### 2. Buat virtual environment

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Konfigurasi environment

```bash
cp .env.example .env
```

Edit `.env` dengan kredensial Anda:

```env
SECRET_KEY=ganti-dengan-string-acak-panjang

# TiDB Cloud (https://tidbcloud.com)
TIDB_HOST=gateway01.ap-southeast-1.prod.aws.tidbcloud.com
TIDB_PORT=4000
TIDB_USER=username.tidb
TIDB_PASSWORD=password_tidb
TIDB_DB=ecotrace

# Cloudinary (https://cloudinary.com)
CLOUDINARY_CLOUD_NAME=nama-cloud
CLOUDINARY_API_KEY=api-key
CLOUDINARY_API_SECRET=api-secret
```

### 4. Jalankan

```bash
python app.py
```

Buka **http://localhost:5000**

> Login demo: `demo@kafeanda.com` / `demo1234`

---

## ☁️ Setup TiDB Cloud

1. Buat akun di [tidbcloud.com](https://tidbcloud.com)
2. Buat cluster **Serverless** (gratis)
3. Buat database `ecotrace`
4. Copy connection string ke `.env`
5. Tabel dibuat otomatis saat pertama kali `python app.py` dijalankan

---

## 🖼 Setup Cloudinary

1. Buat akun di [cloudinary.com](https://cloudinary.com) (gratis)
2. Dashboard → Settings → API Keys
3. Copy **Cloud Name**, **API Key**, **API Secret** ke `.env`

---

## 🐳 Deploy ke Heroku / Railway / Render

```bash
# Pastikan Procfile ada
web: gunicorn app:create_app()
```

Set environment variables di dashboard platform pilihan Anda.

---

## 📁 Struktur Proyek

```
ecotrace/
├── app.py              # App factory (Flask)
├── models.py           # SQLAlchemy models + seed data
├── requirements.txt
├── .env.example
├── routes/
│   ├── auth.py         # Login, Register, Logout
│   ├── dashboard.py    # Beranda (Smart Bin monitoring)
│   ├── bins.py         # CRUD Smart Bins
│   ├── schedule.py     # Jadwal Penjemputan
│   ├── analytics.py    # Ringkasan Analitik + CSV download
│   ├── notifications.py
│   └── api.py          # REST API endpoints
├── templates/
│   ├── base.html       # Layout utama + TopBar + BottomNav
│   ├── splash.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── bins.html
│   ├── schedule.html
│   ├── analytics.html
│   └── notifications.html
└── static/
    ├── css/main.css
    └── js/main.js
```

---

## 🤝 Kontribusi

Pull request terbuka! Pastikan:
- Ikuti coding style yang ada
- Test fitur sebelum PR
- Deskripsi jelas di PR message

---

© 2024 EcoTrace Systems. Efficiency Redefined.
