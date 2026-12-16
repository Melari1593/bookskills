"""Evidence-grounded research planning; no autonomous scientific claims."""
from collections import Counter
from .skill_recommender import recommend

DIMENSIONS = {
    'material': ('material','biomaterial','composition','composición'),
    'mechanism': ('mechanism','mecanismo','pathway','vía'),
    'methods': ('method','método','protocol','protocolo'),
    'safety': ('safety','seguridad','toxicity','toxicidad','biocompat'),
    'validation': ('validation','validación','control','reproduc'),
    'translation': ('clinical','clínic','regulatory','regulator','gmp'),
}

def assess_coverage(evidence):
    result=[]
    for dimension, terms in DIMENSIONS.items():
        sources=[{'path':h['path'],'offset':h['offset']} for h in evidence
                 if any(t in h['text'].casefold() for t in terms)]
        result.append({'dimension':dimension,'matches':sources,
                       'status':'mentioned' if sources else 'not retrieved'})
    return result

def plan(question, retrieval, literature=None):
    result=retrieval.query(question,20)
    hits=result['evidence']
    coverage=assess_coverage(hits)
    return {
        'question':question,
        'library_evidence':hits,
        'skills':recommend(hits,8),
        'graph_context':result['related'],
        'graphify_concepts':result['graphify_concepts'],
        'coverage':coverage,
        'candidate_gaps':[x['dimension'] for x in coverage if not x['matches']],
        'hypothesis_template':{
            'statement':'For the specified model, intervention X changes endpoint Y versus comparator C.',
            'status':'template; requires domain-specific formulation and evidence',
            'variables_to_define':['population or model','intervention','comparator','primary endpoint','time horizon','mechanism']},
        'experimental_design':{
            'steps':['Define target application and acceptance criteria','Select comparator and negative controls','Run feasibility pilot','Estimate variance and justify sample size','Prespecify endpoints and analysis','Assess safety and reproducibility'],
            'requirements':['randomization where applicable','blinding where feasible','independent biological replicates','ethics and biosafety review where applicable'],
            'status':'planning checklist, not a validated protocol'},
        'literature':literature or [],
        'limitations':['Retrieval gaps are not proof of scientific novelty.','Keyword coverage is not evidence grading.','Bibliographic metadata is not full-text appraisal.']
    }
