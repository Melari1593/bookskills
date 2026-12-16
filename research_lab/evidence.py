"""Structured human appraisal, not automated GRADE or risk-of-bias certification."""
from collections import Counter

DOMAINS=('randomization','deviations','missing_data','measurement','selective_reporting')
GRADE_DOMAINS=('risk_of_bias','inconsistency','indirectness','imprecision','publication_bias')
LEVELS=('high','moderate','low','very_low')

def classify(study):
    design=study.get('design','unknown')
    return {'in_vitro':'preclinical','animal':'preclinical','randomized':'clinical',
            'observational':'clinical','case_report':'clinical','systematic_review':'secondary'}.get(design,'unknown')

def risk_of_bias(study):
    if study.get('design')!='randomized':
        return {'status':'not_applicable','reason':'Use a design-specific appraisal tool.'}
    ratings=study.get('bias_domains',{})
    missing=[d for d in DOMAINS if ratings.get(d,{}).get('judgment') not in ('low','some_concerns','high') or not ratings.get(d,{}).get('rationale')]
    return {'status':'incomplete' if missing else 'human_review_required',
            'missing':missing,'domains':ratings,'overall':'not_assigned',
            'note':'RoB 2-inspired worksheet; not the official signaling-question algorithm.'}

def grade_outcome(outcome):
    if not outcome.get('clinical_question') or not outcome.get('outcome'):
        return {'status':'incomplete','reason':'Specify clinical question and outcome.'}
    start=outcome.get('starting_certainty')
    ratings=outcome.get('domains',{})
    if start not in LEVELS or any(ratings.get(d,{}).get('downgrade') not in (0,1,2) or not ratings.get(d,{}).get('rationale') for d in GRADE_DOMAINS):
        return {'status':'incomplete','reason':'Human judgments and rationales required for all domains.'}
    level=LEVELS[min(3,LEVELS.index(start)+sum(ratings[d]['downgrade'] for d in GRADE_DOMAINS))]
    return {'status':'provisional_human_review_required','certainty':level,
            'note':'Downgrade-only worksheet; not full GRADE, no upgrading or automatic evidence assessment.'}

def screening(records):
    ids=[r['id'] for r in records]
    if len(ids)!=len(set(ids)):raise ValueError('Duplicate screening IDs')
    allowed={'pending','duplicate','title_excluded','fulltext_unavailable','fulltext_excluded','included'}
    for r in records:
        if r.get('decision','pending') not in allowed:raise ValueError('Unknown decision')
        if r.get('decision') in ('title_excluded','fulltext_excluded') and not r.get('reason'):raise ValueError('Exclusion reason required')
    counts=Counter(r.get('decision','pending') for r in records)
    return {'identified':len(records),'counts':dict(counts),'exclusion_reasons':dict(Counter(r['reason'] for r in records if r.get('decision') in ('title_excluded','fulltext_excluded'))),'note':'PRISMA-inspired tracking; not a complete PRISMA flow diagram.'}
