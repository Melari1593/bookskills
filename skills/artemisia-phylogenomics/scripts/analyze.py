"""Codon-aware plastid NJ/bootstrap and within-family protein comparisons."""
import argparse,csv,json,hashlib
from pathlib import Path
from collections import Counter
import numpy as np
from Bio import SeqIO,Phylo
from Bio.Seq import Seq
from Bio.SeqRecord import SeqRecord
from Bio.Phylo.TreeConstruction import DistanceMatrix,DistanceTreeConstructor
from pyfamsa import Aligner,Sequence
from retrieve import LOCI
ROOT=Path(__file__).resolve().parents[1]
OUTGROUP='Chrysanthemum_indicum'
def align(records, codon=False):
    by={r.id:str(r.seq) for r in records}
    if len(by)!=len(records): raise ValueError('Duplicate IDs')
    aa={k:str(Seq(v).translate()).rstrip('*') if codon else v for k,v in by.items()}
    if any('*' in s for s in aa.values()): raise ValueError('Internal stop')
    aligned=Aligner(threads=1).align([Sequence(k.encode(),v.encode()) for k,v in aa.items()])
    result={}
    for r in aligned:
        k=r.id.decode(); s=r.sequence.decode()
        if codon:
            i=0; chunks=[]
            for c in s:
                if c=='-': chunks.append('---')
                else: chunks.append(by[k][i:i+3]);i+=3
            if i!=len(aa[k])*3: raise ValueError('Backtranslation mismatch')
            s=''.join(chunks)
        result[k]=s
    return result
def nj(names,x):
    n=len(names)
    matrix=[]
    for i in range(n):
        matrix.append([float(np.mean(x[i]!=x[j])) if i!=j else 0.0 for j in range(i+1)])
    return DistanceTreeConstructor().nj(DistanceMatrix(names,matrix))
def splits(tree,names):
    alln=frozenset(names); result={}
    for c in tree.get_nonterminals():
        side=frozenset(t.name for t in c.get_terminals());other=alln-side
        if min(len(side),len(other))<2: continue
        key=min((tuple(sorted(side)),tuple(sorted(other))),key=lambda z:(len(z),z))
        result[key]=c
    return result
def analysis(data,out,replicates=500,seed=42):
    if replicates<1: raise ValueError('replicates must be positive')
    out.mkdir(parents=True,exist_ok=True); concat={}; stats=[]
    for locus in LOCI:
        a=align(list(SeqIO.parse(data/(locus+'.fasta'),'fasta')),True)
        names=sorted(a)
        if concat and set(concat)!=set(names): raise ValueError('taxon mismatch')
        x=np.array([list(a[n]) for n in names])
        keep=np.all(np.isin(x,list('ACGT')),axis=0); y=x[:,keep]
        stats.append(dict(locus=locus,aligned_sites=int(x.shape[1]),retained_sites=int(y.shape[1]),variable_sites=int(np.sum(np.any(y!=y[0],axis=0)))))
        for i,n in enumerate(names): concat[n]=concat.get(n,'')+''.join(y[i])
    x=np.array([list(concat[n]) for n in names],dtype='U1')
    SeqIO.write([SeqRecord(Seq(concat[n]),id=n,description='') for n in names],out/'plastid_alignment.fasta','fasta')
    t=nj(names,x); counts=Counter(); rng=np.random.default_rng(seed)
    for _ in range(replicates):
        boot=nj(names,x[:,rng.integers(0,x.shape[1],size=x.shape[1])]);counts.update(splits(boot,names).keys())
    t.root_with_outgroup(OUTGROUP)
    support=[]
    for key,c in splits(t,names).items():
        c.confidence=round(100*counts[key]/replicates,2);support.append(dict(split=list(key),bootstrap=c.confidence))
    for c in t.get_nonterminals(): c.name=None
    Phylo.write(t,out/'plastid_nj_bootstrap.nwk','newick')
    with (out/'distance_matrix.csv').open('w') as f:
        w=csv.writer(f);w.writerow(['taxon']+names)
        for i,n in enumerate(names):w.writerow([n]+[round(float(np.mean(x[i]!=x[j])),8) for j in range(len(names))])
    refs={'ADS':'AF138959.1','CYP71AV1':'DQ453967.1','DBR2':'EU704257.1','ALDH1':'FJ809784.1'}
    proteins=list(SeqIO.parse(data/'proteins.fasta','fasta')); comparisons=[]
    for gene,acc in refs.items():
        subset=[r for r in proteins if r.id.split('|')[1]==gene]
        a=align(subset); ref=next(k for k in a if k.split('|')[0]==acc)
        SeqIO.write([SeqRecord(Seq(v),id=k,description='') for k,v in a.items()],out/(gene+'_aa_aligned.fasta'),'fasta')
        for key,v in a.items():
            if key==ref:continue
            pairs=[(p,q) for p,q in zip(a[ref],v) if p!='-' and q!='-']
            comparisons.append(dict(gene=gene,reference=ref,comparison=key,aligned_residues=len(pairs),identity_pct=round(100*sum(p==q for p,q in pairs)/len(pairs),3),reference_coverage_pct=round(100*len(pairs)/len(a[ref].replace('-','')),3),gap_columns=sum(p=='-' or q=='-' for p,q in zip(a[ref],v)),status='calculated_similarity_not_orthology'))
    with (out/'protein_comparison.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(comparisons[0]));w.writeheader();w.writerows(comparisons)
    summary=dict(method='NJ uncorrected p-distance; codon-aware FAMSA protein MSA; complete deletion; site bootstrap',taxa=names,loci=stats,sites=x.shape[1],variable_sites=int(np.sum(np.any(x!=x[0],axis=0))),bootstrap_replicates=replicates,seed=seed,outgroup=OUTGROUP,support=support,negative_branches=[c.branch_length for c in t.find_clades() if c.branch_length is not None and c.branch_length<0],comparisons=comparisons,limitations=['Plastid linked loci, not a nuclear species tree','A. caruifolia and A. calcicola excluded from plastid dataset','No time calibration','Protein similarity does not establish orthology or activity'])
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    return summary
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,default=ROOT/'assets/data');p.add_argument('--out',type=Path,default=ROOT/'assets/results');p.add_argument('--replicates',type=int,default=500);p.add_argument('--seed',type=int,default=42);a=p.parse_args();print(json.dumps(analysis(a.data,a.out,a.replicates,a.seed),indent=2))
