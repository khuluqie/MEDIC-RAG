import pandas as pd, os, csv
O='.'
os.makedirs(O+'/data',exist_ok=True)
# relation -> (tipe Neo4j, x_type, y_type)
R={'indication':('INDICATION','drug','disease'),'contraindication':('CONTRAINDICATION','drug','disease'),
'off-label use':('OFF_LABEL','drug','disease'),'disease_phenotype_positive':('HAS_PHENOTYPE','disease','effect/phenotype'),
'disease_protein':('ASSOCIATED_GENE','disease','gene/protein'),'drug_protein':('ACTS_ON','drug','gene/protein'),
'drug_effect':('SIDE_EFFECT','drug','effect/phenotype'),'disease_disease':('RELATED_DISEASE','disease','disease')}
L={'drug':'Drug','disease':'Disease','effect/phenotype':'Phenotype','gene/protein':'Gene'}
parts={}
for c in pd.read_csv('kg.csv',chunksize=500000,dtype=str):
    c=c[c.relation.isin(R)]
    for rel,g in c.groupby('relation'):
        t,xt,yt=R[rel]
        g=g[(g.x_type==xt)&(g.y_type==yt)]
        parts.setdefault(t,[]).append(g)
nodes={}
for t,p in parts.items():
    g=pd.concat(p)
    if t=='RELATED_DISEASE':
        a=g[['x_index','y_index']].astype(int); g=g[a.x_index<a.y_index]
    for s in 'xy':
        for i,ty,n in g[[s+'_index',s+'_type',s+'_name']].drop_duplicates().itertuples(index=False): nodes[i]=(L[ty],n)
    e=g[['x_index','y_index','display_relation']].drop_duplicates()
    e.columns=['source','target','peran']
    e.to_csv(f'{O}/data/med_rel_{t.lower()}.csv',index=False); print(t,len(e))
for lab in L.values():
    rows=[(i,n) for i,(l,n) in nodes.items() if l==lab]
    with open(f'{O}/data/med_{lab.lower()}.csv','w',newline='') as f:
        w=csv.writer(f); w.writerow(['id','name']); w.writerows(rows)
    print(lab,len(rows))
