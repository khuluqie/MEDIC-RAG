"""Siapkan data + embedding E5 + vector index. Aman dijalankan berulang (melanjutkan yang belum).
Jalankan: .\\.venv\\Scripts\\python.exe siapkan.py"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
MODEL_DIR = HERE / 'models' / 'multilingual-e5-small'
MODEL, REVISION = 'intfloat/multilingual-e5-small', 'fd1525a9fd15316a2d503bf26ab031a61d056e98'
if not (MODEL_DIR / 'p6_model.json').exists():
    from sentence_transformers import SentenceTransformer
    print('Mengunduh model E5 (sekali, ~471 MB)...', flush=True)
    SentenceTransformer(MODEL, revision=REVISION, device='cpu').save_pretrained(str(MODEL_DIR))
    (MODEL_DIR / 'p6_model.json').write_text(json.dumps({'model': MODEL, 'revision': REVISION, 'dimensions': 384}), encoding='utf-8')
import embed_server as srv
from neo4j import GraphDatabase
env = srv.ENV
if not env.get('NEO4J_PASSWORD'):
    sys.exit('Isi .env dahulu (salin dari .env.example).')
driver = GraphDatabase.driver(env.get('NEO4J_URI', 'bolt://localhost:7687'), auth=(env.get('NEO4J_USER', 'neo4j'), env['NEO4J_PASSWORD']),
                              notifications_min_severity='OFF')
driver.verify_connectivity()
db = env.get('NEO4J_DATABASE') or 'neo4j'


def run(query, **params):
    with driver.session(database=db) as s:  # auto-commit, perlu untuk CALL ... IN TRANSACTIONS
        return list(s.run(query, params))


if run('MATCH (n:Med) RETURN count(n) AS n')[0]['n'] == 0:
    print('Database kosong: menjalankan cypher/01_import_medis.cypher ...', flush=True)
    text = (HERE / 'cypher' / '01_import_medis.cypher').read_text(encoding='utf-8')
    text = '\n'.join(l for l in text.splitlines() if not l.startswith('//'))
    for stmt in filter(str.strip, text.split(';\n')):
        stmt = stmt.strip().rstrip(';').removeprefix(':auto ')
        try:
            run(stmt)
        except Exception as exc:
            sys.exit(f'Import gagal: {exc}\nPastikan semua data/*.csv sudah disalin ke folder import Neo4j.')

ids = [r['id'] for r in run('MATCH (n:Med) WHERE n.e5_embedding IS NULL RETURN elementId(n) AS id')]
print(f'Node belum ber-embedding: {len(ids)} (bisa puluhan menit di CPU; boleh dihentikan lalu dilanjutkan)', flush=True)
PROFILE = '''UNWIND $ids AS id MATCH (n) WHERE elementId(n) = id
CALL (n) { OPTIONAL MATCH (n)-[r]-(m) WITH type(r) AS t, collect(m.name)[..6] AS names WHERE t IS NOT NULL RETURN collect(t + ': ' + reduce(s = '', x IN names | s + x + '; ')) AS facts }
RETURN id, [l IN labels(n) WHERE l IN ['Disease','Drug','Phenotype','Gene']][0] AS label, n.name AS name, facts'''
for i in range(0, len(ids), 256):
    rows = [{'id': r['id'], 'text': f"{r['label']} {r['name']}. " + ' '.join(r['facts'])} for r in run(PROFILE, ids=ids[i:i + 256])]
    for row, v in zip(rows, srv.model.encode(['passage: ' + r['text'] for r in rows], normalize_embeddings=True)):
        row['vector'] = v.tolist()
    run('UNWIND $rows AS b MATCH (n) WHERE elementId(n) = b.id SET n:MedE5, n.e5_text = b.text, n.e5_embedding = b.vector', rows=rows)
    print(f'  {min(i + 256, len(ids))}/{len(ids)}', flush=True)
run("""CREATE VECTOR INDEX med_e5 IF NOT EXISTS FOR (n:MedE5) ON n.e5_embedding
       OPTIONS {indexConfig: {`vector.dimensions`: 384, `vector.similarity_function`: 'cosine'}}""")
run("CALL db.awaitIndex('med_e5', 1800)")
print('SIAP:', run('MATCH (n:MedE5) RETURN count(n) AS n')[0]['n'], 'node ber-embedding, index med_e5 ONLINE.')
driver.close()
