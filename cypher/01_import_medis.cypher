// IMPORT DATA MEDIS (PrimeKG subgraf). Salin semua file data/*.csv ke folder "import" database Neo4j,
// lalu tempel seluruh isi file ini ke Neo4j Browser/Query (database baru) dan jalankan. Aman diulang.
CREATE CONSTRAINT disease_id IF NOT EXISTS FOR (n:Disease) REQUIRE n.id IS UNIQUE;
CREATE CONSTRAINT drug_id IF NOT EXISTS FOR (n:Drug) REQUIRE n.id IS UNIQUE;
CREATE CONSTRAINT phenotype_id IF NOT EXISTS FOR (n:Phenotype) REQUIRE n.id IS UNIQUE;
CREATE CONSTRAINT gene_id IF NOT EXISTS FOR (n:Gene) REQUIRE n.id IS UNIQUE;
CREATE INDEX med_name IF NOT EXISTS FOR (n:Med) ON (n.name_lc);
:auto LOAD CSV WITH HEADERS FROM 'file:///med_disease.csv' AS row
CALL (row) { MERGE (n:Disease {id: toInteger(row.id)}) SET n:Med, n.name = row.name, n.name_lc = replace(toLower(row.name), ' (disease)', '') } IN TRANSACTIONS OF 5000 ROWS;
:auto LOAD CSV WITH HEADERS FROM 'file:///med_drug.csv' AS row
CALL (row) { MERGE (n:Drug {id: toInteger(row.id)}) SET n:Med, n.name = row.name, n.name_lc = replace(toLower(row.name), ' (disease)', '') } IN TRANSACTIONS OF 5000 ROWS;
:auto LOAD CSV WITH HEADERS FROM 'file:///med_phenotype.csv' AS row
CALL (row) { MERGE (n:Phenotype {id: toInteger(row.id)}) SET n:Med, n.name = row.name, n.name_lc = replace(toLower(row.name), ' (disease)', '') } IN TRANSACTIONS OF 5000 ROWS;
:auto LOAD CSV WITH HEADERS FROM 'file:///med_gene.csv' AS row
CALL (row) { MERGE (n:Gene {id: toInteger(row.id)}) SET n:Med, n.name = row.name, n.name_lc = replace(toLower(row.name), ' (disease)', '') } IN TRANSACTIONS OF 5000 ROWS;
:auto LOAD CSV WITH HEADERS FROM 'file:///med_rel_indication.csv' AS row
CALL (row) { MATCH (a:Drug {id: toInteger(row.source)}), (b:Disease {id: toInteger(row.target)}) MERGE (a)-[r:INDICATION]->(b) SET r.peran = row.peran } IN TRANSACTIONS OF 5000 ROWS;
:auto LOAD CSV WITH HEADERS FROM 'file:///med_rel_contraindication.csv' AS row
CALL (row) { MATCH (a:Drug {id: toInteger(row.source)}), (b:Disease {id: toInteger(row.target)}) MERGE (a)-[r:CONTRAINDICATION]->(b) SET r.peran = row.peran } IN TRANSACTIONS OF 5000 ROWS;
:auto LOAD CSV WITH HEADERS FROM 'file:///med_rel_off_label.csv' AS row
CALL (row) { MATCH (a:Drug {id: toInteger(row.source)}), (b:Disease {id: toInteger(row.target)}) MERGE (a)-[r:OFF_LABEL]->(b) SET r.peran = row.peran } IN TRANSACTIONS OF 5000 ROWS;
:auto LOAD CSV WITH HEADERS FROM 'file:///med_rel_has_phenotype.csv' AS row
CALL (row) { MATCH (a:Disease {id: toInteger(row.source)}), (b:Phenotype {id: toInteger(row.target)}) MERGE (a)-[r:HAS_PHENOTYPE]->(b) SET r.peran = row.peran } IN TRANSACTIONS OF 5000 ROWS;
:auto LOAD CSV WITH HEADERS FROM 'file:///med_rel_associated_gene.csv' AS row
CALL (row) { MATCH (a:Disease {id: toInteger(row.source)}), (b:Gene {id: toInteger(row.target)}) MERGE (a)-[r:ASSOCIATED_GENE]->(b) SET r.peran = row.peran } IN TRANSACTIONS OF 5000 ROWS;
:auto LOAD CSV WITH HEADERS FROM 'file:///med_rel_acts_on.csv' AS row
CALL (row) { MATCH (a:Drug {id: toInteger(row.source)}), (b:Gene {id: toInteger(row.target)}) MERGE (a)-[r:ACTS_ON]->(b) SET r.peran = row.peran } IN TRANSACTIONS OF 5000 ROWS;
:auto LOAD CSV WITH HEADERS FROM 'file:///med_rel_side_effect.csv' AS row
CALL (row) { MATCH (a:Drug {id: toInteger(row.source)}), (b:Phenotype {id: toInteger(row.target)}) MERGE (a)-[r:SIDE_EFFECT]->(b) SET r.peran = row.peran } IN TRANSACTIONS OF 5000 ROWS;
:auto LOAD CSV WITH HEADERS FROM 'file:///med_rel_related_disease.csv' AS row
CALL (row) { MATCH (a:Disease {id: toInteger(row.source)}), (b:Disease {id: toInteger(row.target)}) MERGE (a)-[r:RELATED_DISEASE]->(b) SET r.peran = row.peran } IN TRANSACTIONS OF 5000 ROWS;
