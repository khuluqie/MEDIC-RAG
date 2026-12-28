"""P7: ubah pertanyaan menjadi vektor E5 dan sajikan folder P7 di http://localhost:8765.

Browser tidak bisa menjalankan model PyTorch, jadi hanya langkah embedding yang ada di sini.
Model di models/multilingual-e5-small (disiapkan siapkan.py). Jalankan dari folder P7:

    .\\.venv\\Scripts\\python.exe embed_server.py

Lalu buka http://localhost:8765/graphrag_neovis.html. Ctrl+C untuk berhenti.
Jika ada .env di folder P7 (salinan .env P6), isian koneksi dan key Groq di halaman terisi otomatis.
"""
import json
import os
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from sentence_transformers import SentenceTransformer

HERE = Path(__file__).resolve().parent
# Harus model + revisi yang sama dengan P6; model lain = vektor tidak sebanding dengan yang tersimpan di Neo4j.
EXPECTED = {'model': 'intfloat/multilingual-e5-small', 'revision': 'fd1525a9fd15316a2d503bf26ab031a61d056e98', 'dimensions': 384}
# Urutan cari: E5_MODEL_DIR -> folder P7 sendiri -> lokasi asli di P6.
CANDIDATES = [os.getenv('E5_MODEL_DIR'), HERE / 'models' / 'multilingual-e5-small',
              HERE.parent / 'Praktikum_P06_Pokemon_GraphRAG' / 'app' / 'models' / 'multilingual-e5-small']
MODEL_DIR = next((Path(c) for c in CANDIDATES if c and (Path(c) / 'p6_model.json').exists()), None)
if MODEL_DIR is None:
    sys.exit('Model E5 tidak ditemukan. Jalankan siapkan.py untuk mengunduhnya (lihat MULAI_DI_SINI.md).')
# p6_model.json ditulis download_model.py P6 setelah unduhan lengkap: identitas model dicek di sini.
if json.loads((MODEL_DIR / 'p6_model.json').read_text(encoding='utf-8')) != EXPECTED:
    sys.exit(f'{MODEL_DIR} bukan model/revisi E5 yang dipakai P6.')
try:
    model = SentenceTransformer(str(MODEL_DIR), device='cpu', local_files_only=True)
except Exception as exc:  # biasanya salinan terputus: model.safetensors belum lengkap
    sys.exit(f'Model di {MODEL_DIR} tidak bisa dimuat ({exc}). Salin ulang seluruh folder model.')


def read_env(path):
    """KEY=VALUE per baris (format .env P6); komentar dan nilai contoh ISI_... diabaikan."""
    env = {}
    if path.exists():
        for line in path.read_text(encoding='utf-8').splitlines():
            key, sep, value = line.partition('=')
            value = value.strip().strip('"\'')
            if sep and not key.lstrip().startswith('#') and value and not value.startswith('ISI_'):
                env[key.strip()] = value
    return env


ENV = read_env(HERE / '.env')
CONFIG_KEYS = ('NEO4J_URI', 'NEO4J_USER', 'NEO4J_PASSWORD', 'NEO4J_DATABASE', 'GROQ_API_KEY', 'GROQ_MODEL')
LOCAL_HOSTS = ('localhost:8765', '127.0.0.1:8765')


def embed_query(text):
    # Aturan E5: pertanyaan diawali "query: " (dokumen P6 disimpan sebagai "passage: "), lalu dinormalisasi.
    return model.encode('query: ' + text, normalize_embeddings=True).tolist()


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(HERE), **kwargs)  # GET = file statis folder P7

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')  # browser selalu memuat versi terbaru halaman/kode
        super().end_headers()

    def send_json(self, data):
        body = json.dumps(data).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        # Berkas tersembunyi (.env, .impeccable, ...) tidak pernah disajikan ke browser.
        if any(part.startswith('.') for part in self.path.split('?')[0].split('/')):
            return self.send_error(404)
        if self.path == '/config':
            # Isi .env hanya untuk halaman localhost:8765 ini; Host lain (misal DNS rebinding) ditolak.
            if self.headers.get('Host') not in LOCAL_HOSTS:
                return self.send_error(403)
            return self.send_json({k: v for k, v in ENV.items() if k in CONFIG_KEYS})
        return super().do_GET()

    def do_POST(self):  # POST /embed, body = teks pertanyaan
        if self.path != '/embed':
            return self.send_error(404)
        text = self.rfile.read(int(self.headers.get('Content-Length', 0))).decode('utf-8').strip()
        if not 0 < len(text) <= 500:
            return self.send_error(400, 'Pertanyaan harus 1-500 karakter')
        self.send_json({'vector': embed_query(text)})


if __name__ == '__main__':
    assert len(embed_query('uji')) == 384, 'E5-small harus 384 dimensi, sama dengan index P6'
    print('Model:', MODEL_DIR)
    print('.env:', f'{len(ENV)} nilai dimuat' if ENV else 'tidak ada (isi koneksi di halaman)')
    print('READY: buka http://localhost:8765/graphrag_neovis.html  (Ctrl+C untuk berhenti)', flush=True)
    ThreadingHTTPServer(('127.0.0.1', 8765), Handler).serve_forever()  # hanya bisa diakses dari laptop ini
