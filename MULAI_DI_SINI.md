# MediGraph — GraphRAG + NeoVis (Praktikum 07)

## Neo4j (versi 5.23 atau lebih baru)
1. Buat database baru, jalankan. Buka folder `import` database tersebut (Neo4j Desktop: menu "..." > Open folder > Import).
2. Salin SEMUA `data/*.csv` ke folder `import`.
3. Jalankan isi `cypher/01_import_medis.cypher` di Neo4j Browser/Query. Tunggu sampai selesai.

## VS Code (File > Open Folder, lalu Terminal)
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env      # isi password Neo4j dan API key Groq
.\.venv\Scripts\python.exe siapkan.py        # embedding + index med_e5 (lama, bisa dilanjutkan)
.\.venv\Scripts\python.exe uji_p7.py         # uji + Hit@k -> docs/hasil_uji.md
.\.venv\Scripts\python.exe embed_server.py   # biarkan berjalan
```
Buka http://localhost:8765/graphrag_neovis.html (jangan dobel-klik file HTML).
Setelah itu jalankan `cypher/02_cek_index.cypher` dan `03_pembanding_hasil.cypher` untuk laporan.
Jangan membagikan `.env`.
