import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from evidence import classify, rank_key
class EvidenceTests(unittest.TestCase):
    def test_unverified(self):
        self.assertEqual(classify({"polymer_carbon_traced_to_co2":True}),"U")
    def test_mass(self):
        self.assertEqual(classify({"primary_verified":True,"controls":True,"mass_loss":True}),"C")
    def test_isotope(self):
        self.assertEqual(classify({"primary_verified":True,"controls":True,"polymer_carbon_traced_to_co2":True}),"A")
    def test_annotation(self):
        self.assertEqual(classify({"primary_verified":True,"controls":True,"accession":"example"}),"U")
if __name__=="__main__": unittest.main()
