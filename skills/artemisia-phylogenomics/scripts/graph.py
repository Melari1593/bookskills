"""Generate evidence-labeled graph JSON and GraphML from frozen provenance and results."""
import json,xml.etree.ElementTree as E
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def build(root=ROOT):
    data=root/'assets/data'; results=root/'assets/results'
    nodes={};edges=[]
    def node(i,label,kind,**kw): nodes[i]=dict(id=i,label=label,kind=kind,**kw);return i
    def edge(s,t,r,status,source,**kw):
        assert s in nodes and t in nodes
        edges.append(dict(source=s,target=t,relation=r,status=status,evidence_source=source,**kw))
    tax='https://doi.org/10.1186/s12870-026-08951-7'; p='https://doi.org/10.1038/s41467-025-64039-0'; bio='https://pmc.ncbi.nlm.nih.gov/articles/PMC5647956/'
    node('Artemisia','Artemisia','genus');node('Annuae','sección Annuae','section');node('Seriphidium','subgénero Seriphidium','subgenus')
    edge('Annuae','Seriphidium','part_of','published',tax);edge('Seriphidium','Artemisia','part_of','published',tax)
    for s in ['Artemisia_annua','Artemisia_caruifolia','Artemisia_calcicola']:
        node(s,s.replace('_',' '),'species');edge(s,'Annuae','classified_in','published',tax)
    for row in json.loads((data/'provenance.json').read_text()):
        s=row['organism'].replace(' ','_'); node(s,row['organism'],'species')
        if s.startswith('Artemisia_') and s not in ['Artemisia_annua','Artemisia_caruifolia','Artemisia_calcicola'] and not any(e['source']==s and e['relation']=='part_of' for e in edges):edge(s,'Artemisia','part_of','database','https://www.ncbi.nlm.nih.gov/nuccore/'+row['accession'])
        gene=row['gene']; g=node('gene:'+gene,gene,'gene_family'); a=node('seq:'+row['accession']+':'+gene,row['accession']+' '+gene,'sequence',accession=row['accession'])
        url='https://www.ncbi.nlm.nih.gov/nuccore/'+row['accession']
        edge(s,a,'has_record','database',url);edge(a,g,'annotated_as','database',url)
        if row.get('protein_id'):
            prot=node('protein:'+row['protein_id'],row['protein_id'],'protein',product=row['product']);edge(a,prot,'translated_to','database',url)
    path=['FPP','amorpha-4,11-dieno','alcohol artemisínico','aldehído artemisínico','aldehído dihidroartemisínico','ácido dihidroartemisínico','artemisinina']
    for x in path:node('met:'+x,x,'metabolite')
    for i,gene in enumerate(['ADS','CYP71AV1','CYP71AV1','DBR2','ALDH1',None]):
        reaction=node('rxn:'+str(i),path[i]+' → '+path[i+1],'reaction')
        edge('met:'+path[i],reaction,'substrate','published',bio);edge(reaction,'met:'+path[i+1],'product','published',bio)
        if gene:edge('gene:'+gene,reaction,'catalysis_in_A_annua','published',bio)
        else: nodes[reaction]['label']+=' (oxidación no enzimática)'
    summary=json.loads((results/'summary.json').read_text())
    for row in summary['comparisons']:
        ref=row['reference'].split('|')[0];alt=row['comparison'].split('|')[0]; gene=row['gene']
        edge('seq:'+ref+':'+gene,'seq:'+alt+':'+gene,'protein_identity','calculated','protein_comparison.csv',identity_pct=row['identity_pct'],coverage=row['reference_coverage_pct'])
    for s in ['Artemisia_caruifolia','Artemisia_calcicola','Artemisia_afra']:
        edge(s,'met:artemisinina','test_biosynthetic_capacity','hypothesis',tax if s!='Artemisia_afra' else 'protein_comparison.csv',note='No implica producción ni eficacia clínica')
    node('Phytotherapy Academy','Phytotherapy Academy','integration');node('genome-to-proteome','genome-to-proteome','integration')
    edge('Phytotherapy Academy','Artemisia_annua','monograph_extension','proposed_integration','references/integration.md');edge('genome-to-proteome','gene:ADS','orthology_workflow','proposed_integration','references/integration.md')
    graph=dict(schema_version='1.0',nodes=list(nodes.values()),edges=edges)
    (results/'knowledge_graph.json').write_text(json.dumps(graph,ensure_ascii=False,indent=2)+'\n')
    ns='http://graphml.graphdrawing.org/xmlns';E.register_namespace('',ns); doc=E.Element('{'+ns+'}graphml')
    def el(parent,tag,**kw):return E.SubElement(parent,'{'+ns+'}'+tag,kw)
    el(doc,'key',id='n',**{'for':'node','attr.name':'properties','attr.type':'string'});el(doc,'key',id='e',**{'for':'edge','attr.name':'properties','attr.type':'string'})
    g=el(doc,'graph',id='Artemisia',edgedefault='directed')
    for n in nodes.values():el(el(g,'node',id=n['id']),'data',key='n').text=json.dumps(n,ensure_ascii=False)
    for i,e in enumerate(edges):el(el(g,'edge',id='e'+str(i),source=e['source'],target=e['target']),'data',key='e').text=json.dumps(e,ensure_ascii=False)
    E.ElementTree(doc).write(results/'knowledge_graph.graphml',encoding='utf-8',xml_declaration=True)
    print(len(nodes),len(edges))
if __name__=='__main__':build()
