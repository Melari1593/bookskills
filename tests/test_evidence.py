import unittest
from research_lab.evidence import classify,risk_of_bias,grade_outcome,screening,GRADE_DOMAINS
from research_lab.citations import audit_source_ids
class EvidenceTests(unittest.TestCase):
    def test_preclinical(self):
        self.assertEqual(classify({'design':'animal'}),'preclinical')
        self.assertEqual(risk_of_bias({'design':'animal'})['status'],'not_applicable')
    def test_missing(self):
        self.assertEqual(risk_of_bias({'design':'randomized'})['status'],'incomplete')
        self.assertEqual(grade_outcome({})['status'],'incomplete')
    def test_grade(self):
        d={k:{'downgrade':0,'rationale':'example'} for k in GRADE_DOMAINS}
        d['imprecision']['downgrade']=1
        self.assertEqual(grade_outcome({'clinical_question':'q','outcome':'y','starting_certainty':'high','domains':d})['certainty'],'moderate')
    def test_screening(self):
        with self.assertRaises(ValueError):screening([{'id':'a','decision':'fulltext_excluded'}])
        self.assertEqual(screening([{'id':'a'}])['counts']['pending'],1)
    def test_citations(self):
        self.assertEqual(audit_source_ids('L1 P2',['L1'])['unknown'],['P2'])
