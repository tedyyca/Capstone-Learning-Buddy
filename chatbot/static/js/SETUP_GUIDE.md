# 🚀 Dicoding Learning Buddy - Setup Guide

## 📁 File Structure

```
dicoding-chatbot/
├── app.py                          # Flask backend
├── api_loader.py                   # API data loader
├── roadmap_loader.py               # Roadmap builder
├── roadmap_generator.py            # Roadmap logic
├── requirements.txt                # Dependencies
├── SETUP_GUIDE.md                  # This file
├── data/
│   └── student_progress.csv        # Student data
├── templates/
│   └── dashboard_demo.html         # Demo dashboard
└── static/
    └── js/
        └── chatbot-embed.js        # Embeddable widget
```

## 🔧 Installation

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Prepare Data File

Buat folder `data/` dan masukkan file `student_progress.csv`:

```bash
mkdir data
# Copy student_progress.csv ke folder data/
```

### 3. Run Flask Server

```bash
python app.py
```

### 4. Access Chatbot

- **Demo Dashboard**: http://localhost:5000/demo
- **API Info**: http://localhost:5000/api/info

## 📊 Data Requirements

### Student Progress CSV Format

File `data/student_progress.csv` harus memiliki kolom:
- `name` - Nama student
- `email` - Email student
- `course_name` - Nama course
- `active_tutorials` - Total tutorials
- `completed_tutorials` - Tutorials yang sudah selesai
- `is_graduated` - Status lulus (0/1)
- `exam_score` - Nilai ujian
- `submission_rating` - Rating submission (1-5)

## 🎬 Demo Usage

### Skenario 1: User Existing - Completed Course

```
User: "Halo"
Bot: "Hi, dengan siapa aku bicara?"
User: "Sari Kusuma"
Bot: [Shows progress + roadmap + next course recommendation]
```

### Skenario 2: User Existing - In Progress

```
User: "Halo"
Bot: "Hi, dengan siapa aku bicara?"
User: "Dina Wijaya"
Bot: [Shows current progress + roadmap + motivation]
```

### Skenario 3: User Baru

```
User: "Halo"
Bot: "Hi, dengan siapa aku bicara?"
User: "Budi"
Bot: [Greet new user + suggest assessment]
```

## 🔌 Embedding Chatbot

Untuk embed chatbot di website lain, tambahkan 1 baris ini:

```html
<script src="http://localhost:5000/static/js/chatbot-embed.js"></script>
```

### Contoh Embed di Website

```html
<!DOCTYPE html>
<html>
<head>
    <title>My Website</title>
</head>
<body>
    <h1>Welcome to My Website</h1>
    <!-- Your website content -->
    
    <!-- Chatbot Widget - Add this line -->
    <script src="http://localhost:5000/static/js/chatbot-embed.js"></script>
</body>
</html>
```

Chatbot akan muncul sebagai floating button di kanan bawah.

## 🐛 Troubleshooting

### API Data Tidak Ter-load

**Error:**
```
❌ Failed to fetch learning_paths: HTTP 401
❌ No data loaded from API
```

**Solusi:**
API key yang digunakan tidak valid untuk REST API. Hubungi tim capstone untuk mendapatkan `anon` key yang benar.

**Sementara:** Program akan exit jika tidak ada data dari API.

### Student Progress File Not Found

**Error:**
```
⚠️  Failed to load student progress: [Errno 2] No such file or directory
```

**Solusi:**
Pastikan file `student_progress.csv` ada di folder `data/`.

### Port Already in Use

**Error:**
```
OSError: [Errno 48] Address already in use
```

**Solusi:**
Ganti port di `app.py` baris terakhir:
```python
app.run(debug=True, port=5001)  # Ganti 5000 jadi 5001
```

## 🎥 Video Demo Script

### Setup (0:00 - 0:30)
"Di sini kita sudah setup Dicoding Learning Buddy chatbot yang terintegrasi dengan Supabase API untuk data learning paths dan courses."

### Dashboard Demo (0:30 - 1:00)
"Ini adalah dashboard learning management dummy. Perhatikan di kanan bawah ada floating button chatbot."

### Chatbot Interaction (1:00 - 2:00)
"Ketika diklik, chatbot muncul. User bisa langsung chat untuk cek progress. Misalnya saya ketik 'Sari Kusuma'..."

### Roadmap Display (2:00 - 2:30)
"Chatbot langsung menampilkan progress lengkap dengan roadmap visual, menunjukkan step mana yang sudah completed dan next course yang harus diambil."

### Closing (2:30 - 3:00)
"Chatbot ini bisa di-embed di website manapun dengan hanya 1 baris kode, making it easy to integrate ke platform learning management."

## 📝 Notes

- API akan di-fetch saat program start
- Data disimpan di memory (hilang saat program stop)
- Student progress tetap dari CSV file
- Chatbot embeddable dengan 1 line script

## 🔑 API Configuration

Untuk production, ganti API key di `api_loader.py` dengan anon key yang valid dari Supabase.

## 📞 Support

Jika ada masalah:
1. Cek terminal Flask untuk error logs
2. Cek browser console (F12) untuk JavaScript errors
3. Pastikan semua dependencies terinstall
4. Pastikan file structure sesuai

Good luck! 🚀