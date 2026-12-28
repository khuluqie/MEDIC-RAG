// Jalankan setelah siapkan.py
SHOW VECTOR INDEXES YIELD name, state, labelsOrTypes, properties, options WHERE name = 'med_e5'
RETURN name, state, labelsOrTypes, properties, options.indexConfig.`vector.dimensions` AS dimensi;
MATCH (n:MedE5) RETURN count(n) AS node_ber_embedding;
MATCH (n:Med) RETURN [l IN labels(n) WHERE l IN ['Disease','Drug','Phenotype','Gene']][0] AS label, count(*) AS jumlah;
MATCH ()-[r]->() RETURN type(r) AS relasi, count(*) AS jumlah ORDER BY jumlah DESC;
