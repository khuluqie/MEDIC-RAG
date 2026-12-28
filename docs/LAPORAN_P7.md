# Laporan Praktikum 07 — GraphRAG Medis
Nama / NIM / Kelas / Tanggal: ____

## BAB I — Pendahuluan
Informasi hubungan penyakit, obat, gejala, dan gen sulit ditelusuri dari tabel. Tujuan: chatbot berbahasa Indonesia yang menjawab hanya dari knowledge graph dan memperlihatkan buktinya. Pengguna: mahasiswa/peneliti pemula. Bukan alat diagnosis; tidak menjawab dosis, harga, penyebab, atau pencegahan.

## BAB II — Landasan teori
Graph menyimpan entitas sebagai node, hubungan sebagai relationship, dan atribut sebagai properti. Embedding mengubah teks menjadi vektor; vector index mencari vektor terdekat (cosine) sebanyak top-k. Vector search menemukan titik awal, lalu perluasan graph mengambil fakta di sekitarnya. Fakta itu menjadi bukti [E..], digambar NeoVis, dan dipakai untuk menyusun jawaban.
Rujukan: dokumentasi Neo4j Vector Index, NeoVis.js, model intfloat/multilingual-e5-small, PrimeKG (Chandak dkk., 2023).

## BAB III — Perancangan dan implementasi
Dataset: PrimeKG `kg.csv`. Dipakai subgraf klinis: Disease 17.080, Drug 6.681, Phenotype 9.433, Gene 9.823. PPI, drug-drug, anatomi, GO, pathway, dan exposure tidak dipakai agar ringan di laptop.

Skema:
(Drug)-[:INDICATION|OFF_LABEL|CONTRAINDICATION]->(Disease)
(Disease)-[:HAS_PHENOTYPE]->(Phenotype)<-[:SIDE_EFFECT]-(Drug)
(Disease)-[:ASSOCIATED_GENE]->(Gene)<-[:ACTS_ON]-(Drug)
(Disease)-[:RELATED_DISEASE]-(Disease)  (arah hierarki tidak ditafsirkan)

Profil embedding: `passage: <Label> <nama>. <relasi>: <maks. 6 tetangga>`. Index `med_e5`, label `MedE5`, 384 dimensi, cosine.
Perubahan dari P7: (1) `INDEX = 'med_e5'`; (2) pola MATCH di RETRIEVAL memakai relasi medis sesuai maksud pertanyaan, maks. 8 per jenis, plus jalur dua langkah obat ke gen; (3) `title` memakai `name`; (4) pencocokan nama dengan kamus istilah Indonesia; (5) Groq hanya memilih nomor bukti dan format, teks jawaban disusun kode (`medis.js`) sehingga tidak bisa mengarang.
Koneksi: isi URI, database, user, dan password lewat `.env`.

## BAB IV — Hasil dan pembahasan
Isi dari `docs/hasil_uji.md`, `cypher/03_pembanding_hasil.cypher`, dan screenshot Anda.

| No | Pertanyaan | Jenis | top-k | Kandidat dan skor | Query pembanding | Bukti | Jawaban | Sesuai? |
|---|---|---|---|---|---|---|---|---|
| 1 | Apa obat untuk asma? | fakta | | | | | | |
| 2 | Obat migrain dan gen targetnya? | multi-hop | | | | | | |
| 3 | Penyakit dengan gejala demam dan batuk? | semantik | | | | | | |
| 4 | Apa gejala malaria? (top-k 1/3/5, mode vektor) | perbandingan | | | | | | |
| 5 | Berapa jumlah obat asma? | jumlah | | | | | | |
| 6 | Berapa harga metformin? | tidak tersedia | | | | | | |

Hit@1 / Hit@3 / Hit@5: ____
Perubahan prompt: "Jawab ringkas dalam kalimat." menjadi "Jawab dalam bentuk butir." Bukti tetap/berubah: ____
Kegagalan yang ditemukan: ____

## BAB V — Kesimpulan dan keterbatasan
Capaian: ____
Keterbatasan: nama medis berbahasa Inggris; kamus istilah Indonesia terbatas (kata penyerta yang tidak dikenal, mis. "gestasional", dapat terabaikan, jadi periksa baris "Berdasarkan data untuk"); hanya 8 data per relasi; data bisa tidak lengkap atau usang.
Perbaikan berdasarkan pengujian: ____
