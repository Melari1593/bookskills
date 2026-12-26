import json, tempfile, unittest
from pathlib import Path
import academy, lab, quiz
class AcademyV02(unittest.TestCase):
    def test_lab_all(self):
        self.assertEqual(sum(x["data"]=="synthetic" for x in lab.LABS.values()),8)
        with tempfile.TemporaryDirectory() as d:
            for k in lab.LABS:
                r=lab.run(k,d)
                self.assertEqual(r['status'],'passed')
                nb=json.loads(Path(r['notebook']).read_text())
                self.assertTrue(nb['cells'][1]['outputs'])
            with self.assertRaises(FileExistsError):lab.run('LAB01',d)
    def test_bank(self):
        self.assertEqual(quiz.validate(),180)
        for m in academy.MODULES:
            q=quiz.create(m['id'],10,42)
            self.assertEqual(len(q['questions']),10)
            self.assertFalse(any('answer' in x or 'feedback' in x for x in q['questions']))
            ans={x['id']:quiz.BY_ID[x['id']]['answer'] for x in q['questions']}
            self.assertEqual(quiz.grade(q,ans)['quiz_percent'],100)
            with self.assertRaises(ValueError): quiz.grade(q,{})
            q['questions'][0]['stem']='Alterada'
            with self.assertRaises(ValueError):quiz.grade(q,ans)
    def test_legacy_state(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'state.json'
            s=academy.init_state('clinico-regenerativo'); academy.write(p,s)
            self.assertEqual(academy.state(p)['version'],'0.1.0')
            self.assertEqual(academy.next_week(academy.state(p))['weeks_mastered'],0)
        self.assertEqual(academy.CONFIG['state_schema_version'],'0.1.0')
if __name__=='__main__':unittest.main()
