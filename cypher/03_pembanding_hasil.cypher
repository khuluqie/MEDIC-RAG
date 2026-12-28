// Query pembanding TANPA vektor/LLM. Jalankan per statement, cocokkan dengan bukti di aplikasi.
MATCH (o:Drug)-[:INDICATION]->(d:Disease {name_lc:'asthma'}) RETURN o.name;
MATCH (o:Drug {name_lc:'metformin'})-[:INDICATION]->(d) RETURN d.name;
MATCH (d:Disease {name_lc:'malaria'})-[:HAS_PHENOTYPE]->(p) RETURN p.name;
MATCH (o:Drug {name_lc:'ibuprofen'})-[:SIDE_EFFECT]->(p) RETURN count(p) AS total;
MATCH path=(d:Disease {name_lc:'migraine disorder'})<-[:INDICATION]-(:Drug)-[:ACTS_ON]->(:Gene) RETURN path LIMIT 25;
MATCH (o:Drug)-[:CONTRAINDICATION]->(d:Disease {name_lc:'asthma'}) RETURN count(o) AS total;
