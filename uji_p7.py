"""Uji retrieval dengan query yang sama persis dengan aplikasi, hitung Hit@k, tulis docs/hasil_uji.md."""
import re, sys
from pathlib import Path
import embed_server as srv
from neo4j import GraphDatabase
HERE = Path(__file__).resolve().parent
html = (HERE / 'graphrag_neovis.html').read_text(encoding='utf-8')
Q = re.search(r'const RETRIEVAL = `(.*?)`;', html, re.S).group(1)
# pertanyaan, objek relevan (ditentukan sebelum tes), nama cocok, relasi
CASES = [('Apa obat untuk asma?', 'asthma', ['asthma'], ['INDICATION']),
         ('Metformin digunakan untuk penyakit apa?', 'Metformin', ['metformin'], ['INDICATION']),
         ('Apa gejala malaria?', 'malaria', ['malaria'], ['HAS_PHENOTYPE']),
         ('Apa efek samping ibuprofen?', 'Ibuprofen', ['ibuprofen'], ['SIDE_EFFECT']),
         ('Obat migrain dan gen targetnya?', 'migraine disorder', ['migraine disorder'], ['INDICATION', 'ACTS_ON'])]
env = srv.ENV
out, hit, bad = ['# Hasil uji otomatis', ''], {1: 0, 3: 0, 5: 0}, 0
with GraphDatabase.driver(env['NEO4J_URI'], auth=(env['NEO4J_USER'], env['NEO4J_PASSWORD']), notifications_min_severity='OFF') as d:
    for q, target, names, rels in CASES:
        vec = srv.embed_query(q)
        out.append(f'## {q}\nObjek relevan: {target}\n')
        for k in (1, 3, 5):
            rows = d.execute_query(Q, index='med_e5', k=k, vector=vec, names=[], rels=rels, multi=False, batas=8,
                                   database_=env.get('NEO4J_DATABASE') or 'neo4j').records
            cand = [(v['nama'], round(v['skor'], 4)) for v in rows[0]['vektor']]
            ok = any(n.lower().replace(' (disease)', '') == target.lower() for n, _ in cand)
            hit[k] += ok
            out.append(f'- vektor murni top-{k}: {cand} -> {"kena" if ok else "tidak kena"}')
        rows = d.execute_query(Q, index='med_e5', k=3, vector=vec, names=names, rels=rels, multi=len(rels) > 1, batas=8,
                               database_=env.get('NEO4J_DATABASE') or 'neo4j').records
        n = sum(len(r['paths']) for r in rows)
        bad += not n
        out.append(f'- mode ketat: {n} path bukti\n')
        print('PASS' if n else 'FAIL', q, f'({n} path)')
out += ['## Hit@k (vektor murni)', *[f'- Hit@{k} = {v}/5' for k, v in hit.items()]]
(HERE / 'docs' / 'hasil_uji.md').write_text('\n'.join(out), encoding='utf-8')
print('\n'.join(out[-4:]))
print('SEMUA LULUS' if not bad else f'{bad} GAGAL')
sys.exit(bool(bad))
