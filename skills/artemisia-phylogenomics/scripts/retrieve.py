"""Fetch pinned NCBI records and extract verified feature sequences (Python 3.11+)."""
import argparse, hashlib, json, time, urllib.parse, urllib.request
from pathlib import Path
from Bio import SeqIO
from Bio.SeqRecord import SeqRecord
ROOT=Path(__file__).resolve().parents[1]
PLASTOMES=['OP723193.1','OP723270.1','OP723250.1','NC_066024.1','PQ850015.1','NC_020320.1','NC_030785.1']
LOCI=['matK','rbcL','ndhF','rpoB','psaA','psbA']
GENES={'AF138959.1':'ADS','DQ453967.1':'CYP71AV1','EU704257.1':'DBR2','FJ809784.1':'ALDH1','AB706289.1':'CYP71AV1','DQ241826.1':'ADS','DQ872632.1':'CYP71AV1','AB926434.1':'DBR2','JX898527.1':'DBR2','JX898526.1':'DBR2'}
def fetch(ids,path):
    q=urllib.parse.urlencode(dict(db='nuccore',id=','.join(ids),rettype='gb',retmode='text',tool='artemisia_phylogenomics'))
    with urllib.request.urlopen('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?'+q,timeout=120) as res: data=res.read()
    path.write_bytes(data)
    got={r.id for r in SeqIO.parse(path,'genbank')}
    if got!=set(ids): raise ValueError(f'Accession mismatch: {got}')
    time.sleep(.4)
def extract(plastomes,enzyme_files,out):
    out.mkdir(parents=True,exist_ok=True); provenance=[]; proteins=[]; cds=[]
    records=list(SeqIO.parse(plastomes,'genbank'))
    if {r.id for r in records}!=set(PLASTOMES): raise ValueError('Unexpected plastome accessions')
    for locus in LOCI:
        seqs=[]
        for r in records:
            f=[f for f in r.features if f.type=='CDS' and f.qualifiers.get('gene',[''])[0]==locus]
            if len(f)!=1: raise ValueError((r.id,locus,len(f)))
            seq=f[0].extract(r.seq)
            if len(seq)%3 or set(str(seq))-set('ACGT'): raise ValueError((r.id,locus,'invalid CDS'))
            ident=r.annotations['organism'].replace(' ','_')
            seqs.append(SeqRecord(seq,id=ident,description=r.id+' '+locus))
            provenance.append(dict(accession=r.id,organism=r.annotations['organism'],gene=locus,location=str(f[0].location),length=len(seq),sha256=hashlib.sha256(bytes(seq)).hexdigest()))
        SeqIO.write(seqs,out/(locus+'.fasta'),'fasta')
    for file in enzyme_files:
        for r in SeqIO.parse(file,'genbank'):
            if r.id not in GENES: continue
            f=[f for f in r.features if f.type=='CDS' and 'translation' in f.qualifiers]
            if len(f)!=1: raise ValueError((r.id,'CDS ambiguous'))
            f=f[0]; gene=GENES[r.id]; p=f.qualifiers['translation'][0]; pid=f.qualifiers['protein_id'][0]
            seq=f.extract(r.seq)
            if len(seq)%3 or str(seq.translate()).rstrip('*')!=p: raise ValueError((r.id,'translation mismatch'))
            from Bio.Seq import Seq
            ident=r.id+'|'+gene+'|'+r.annotations['organism'].replace(' ','_')
            proteins.append(SeqRecord(Seq(p),id=ident,description=pid)); cds.append(SeqRecord(seq,id=ident,description=pid))
            provenance.append(dict(accession=r.id,organism=r.annotations['organism'],gene=gene,protein_id=pid,product=f.qualifiers.get('product',[''])[0],location=str(f.location),length=len(seq),sha256=hashlib.sha256(bytes(seq)).hexdigest()))
    if {r.id.split('|')[0] for r in proteins}!=set(GENES): raise ValueError('Missing enzyme accession')
    SeqIO.write(proteins,out/'proteins.fasta','fasta'); SeqIO.write(cds,out/'enzymes_cds.fasta','fasta')
    (out/'provenance.json').write_text(json.dumps(provenance,indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--raw',type=Path,required=True);p.add_argument('--out',type=Path,default=ROOT/'assets/data');p.add_argument('--fetch',action='store_true');a=p.parse_args();a.raw.mkdir(parents=True,exist_ok=True)
    if a.fetch: fetch(PLASTOMES,a.raw/'plastomes.gb');fetch(list(GENES),a.raw/'enzymes.gb')
    extract(a.raw/'plastomes.gb',[a.raw/'enzymes.gb'],a.out)
