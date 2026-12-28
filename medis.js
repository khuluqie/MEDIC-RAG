// Logika tanpa DOM: pahami pertanyaan dan susun jawaban Indonesia HANYA dari bukti.
const ISTILAH = [
  ['(diabetes|kencing manis) (melitus |mellitus )?tipe (2|dua|ii)', 'type 2 diabetes mellitus'], ['(diabetes|kencing manis) (melitus |mellitus )?tipe (1|satu|i)', 'type 1 diabetes mellitus'],
  ['kencing manis|diabetes( melitus| mellitus)?', 'diabetes mellitus'], ['darah tinggi|hipertensi', 'hypertension hypertensive disorder'], ['asma', 'asthma'],
  ['tuberkulosis|tbc|tb paru', 'tuberculosis'], ['migrain', 'migraine migraine disorder'], ['demam berdarah|dbd', 'dengue disease'], ['demam', 'fever'],
  ['sakit kepala|nyeri kepala', 'headache headache disorder'], ['batuk', 'cough'], ['kejang', 'seizure'], ['mual', 'nausea'], ['muntah', 'vomiting'], ['diare', 'diarrhea'],
  ['sesak napas|sesak nafas', 'dyspnea'], ['kelelahan', 'fatigue'], ['nyeri perut|sakit perut', 'abdominal pain'], ['epilepsi|ayan', 'epilepsy'], ['asam urat', 'gout'],
  ['radang paru( paru)?', 'pneumonia'], ['maag|radang lambung', 'gastritis'], ['obesitas|kegemukan', 'obesity obesity disorder'], ['flu', 'influenza'], ['strok', 'stroke stroke disorder'],
  ['kanker payudara', 'breast cancer'], ['kanker paru( paru)?', 'lung cancer'], ['gagal jantung', 'congestive heart failure'], ['penyakit ginjal', 'kidney disease'],
  ['penyakit hati|penyakit liver', 'liver disease'], ['parasetamol|paracetamol', 'acetaminophen'], ['aspirin|asetosal', 'acetylsalicylic acid'], ['amlodipin', 'amlodipine']
];
const INTENT = [
  [/efek samping/, ['SIDE_EFFECT']],
  [/kontra ?indikasi|tidak boleh|dilarang|dihindari/, ['CONTRAINDICATION']],
  [/gejala|tanda|fenotipe|ciri/, ['HAS_PHENOTYPE']],
  [/\bgen\b|genetik|protein|target|bekerja pada/, ['ASSOCIATED_GENE', 'ACTS_ON']],
  [/subtipe|jenis|terkait dengan|berkaitan/, ['RELATED_DISEASE']],
  [/obat|terapi|diobati|mengobati|indikasi|digunakan|kegunaan|fungsi|manfaat|off.?label/, ['INDICATION', 'OFF_LABEL']]
];
INTENT.push([/untuk penyakit/, ['INDICATION']], [/profil|informasi|data tentang/, ['INDICATION', 'OFF_LABEL', 'CONTRAINDICATION', 'SIDE_EFFECT', 'HAS_PHENOTYPE', 'ASSOCIATED_GENE', 'ACTS_ON', 'RELATED_DISEASE']]);
const SEMUA = ['INDICATION', 'OFF_LABEL', 'CONTRAINDICATION', 'SIDE_EFFECT', 'HAS_PHENOTYPE', 'ASSOCIATED_GENE', 'ACTS_ON', 'RELATED_DISEASE'];
// Informasi yang TIDAK ada di dataset: ditolak sebelum retrieval/LLM.
const TIDAK_ADA = /apa itu|definisi|pengertian|dosis|takaran|harga|biaya|berapa|jumlah|cara (minum|pakai|mencegah)|aturan (minum|pakai)|pencegahan|mencegah|penyebab|hamil|menyusui|peluang sembuh|apakah saya/;
const TOLAK = 'Maaf, saya tidak memiliki referensi untuk menjawab pertanyaan itu di dataset ini.';
const BUKAN_DOKTER = 'Informasi dari knowledge graph untuk pembelajaran, bukan diagnosis atau resep. Konsultasikan ke dokter atau apoteker.';

function analisis(question) {
  const low = question.toLowerCase().replace(/[^\p{L}\p{N}\- ]/gu, ' ').replace(/\s+/g, ' ').trim();
  let en = ' ' + low + ' ';
  for (const [pola, ganti] of ISTILAH) en = en.replace(new RegExp(` (?:${pola})(?= )`, 'g'), ' ' + ganti);
  const words = en.trim().split(' '), names = new Set();
  for (let i = 0; i < words.length; i++) for (let n = 1; n <= 6 && i + n <= words.length; n++) {
    const s = words.slice(i, i + n).join(' ');
    if (s.length > 2) names.add(s);
  }
  let kena = INTENT.filter(([re]) => re.test(low)).flatMap(x => x[1]);
  // "efek samping obat X" / "kontraindikasi obat X" bukan permintaan daftar indikasi.
  if (kena.includes('SIDE_EFFECT') || kena.includes('CONTRAINDICATION')) kena = kena.filter(r => r !== 'INDICATION' && r !== 'OFF_LABEL');
  return { teks: en, names: [...names], rels: kena.length ? kena : SEMUA, adaIntent: kena.length > 0,
    multi: kena.includes('INDICATION') && kena.includes('ACTS_ON'), tidakAda: TIDAK_ADA.test(low) };
}
// Pilih nama terpanjang; simbol gen hanya sah bila ditulis HURUF BESAR (agar "ada"/"apa" tidak jadi gen).
function pilihNama(found, question) {
  const ok = found.filter(f => !f.gene || question.split(/[^A-Za-z0-9-]+/).includes(f.name.toUpperCase())).map(f => f.name);
  let sisa = analisis(question).teks;
  return ok.sort((a, b) => b.length - a.length).filter(n => {
    if (!sisa.includes(` ${n} `)) return false;
    sisa = sisa.replace(` ${n} `, ' | '); return true;
  });
}
const KALIMAT = {
  INDICATION: ['{o} tercatat terindikasi untuk', 'Obat yang tercatat terindikasi untuk {d}'],
  OFF_LABEL: ['{o} tercatat dipakai off-label (di luar izin resmi) untuk', 'Obat yang tercatat dipakai off-label (di luar izin resmi) untuk {d}'],
  CONTRAINDICATION: ['{o} tercatat KONTRAINDIKASI (tidak dianjurkan) pada', 'Obat yang tercatat KONTRAINDIKASI (tidak dianjurkan) pada {d}'],
  HAS_PHENOTYPE: ['Gejala/fenotipe yang tercatat pada {o}', 'Penyakit yang tercatat memiliki gejala/fenotipe {d}'],
  ASSOCIATED_GENE: ['Gen/protein yang tercatat berasosiasi dengan {o}', 'Penyakit yang tercatat berasosiasi dengan gen {d}'],
  ACTS_ON: ['Gen/protein yang berinteraksi dengan {o}', 'Obat yang berinteraksi dengan gen/protein {d}'],
  SIDE_EFFECT: ['Efek samping yang tercatat untuk {o}', 'Obat yang tercatat memiliki efek samping {d}'],
  RELATED_DISEASE: ['Penyakit yang berhubungan hierarkis dengan {o}', 'Penyakit yang berhubungan hierarkis dengan {d}']
};
// facts: {id, rel, from, to, anchor, total}. Semua nama berasal dari fakta; LLM tidak menulis teks jawaban.
function susun(facts, format) {
  const grup = new Map();
  for (const f of facts) {
    const arah = f.anchor === f.to && f.anchor !== f.from ? 1 : 0, key = `${f.rel}|${arah}|${arah ? f.to : f.from}`;
    if (!grup.has(key)) grup.set(key, { f, arah, item: [] });
    grup.get(key).item.push(`${arah ? f.from : f.to} [E${f.id}]`);
  }
  return [...grup.values()].map(({ f, arah, item }) => {
    const judul = KALIMAT[f.rel][arah].replace('{o}', f.from).replace('{d}', f.to);
    const sisa = f.total > item.length ? ` (menampilkan ${item.length} dari ${f.total} data)` : '';
    return format === 'butir' ? `${judul}${sisa}:\n${item.map(x => '• ' + x).join('\n')}` : `${judul}: ${item.join(', ')}${sisa}.`;
  }).join('\n\n');
}
if (typeof module !== 'undefined') module.exports = { analisis, pilihNama, susun, SEMUA };
