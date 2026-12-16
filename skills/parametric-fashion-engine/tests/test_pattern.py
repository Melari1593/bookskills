import unittest, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from pattern import geometry
class TestPattern(unittest.TestCase):
    def test_dimensions(self):
        g=geometry(100,75,60)
        self.assertAlmostEqual(g["width"],830)
        self.assertAlmostEqual(g["height"],670)
        self.assertEqual(g["quantity"],2)
    def test_invalid(self):
        with self.assertRaises(ValueError): geometry(-1,75,60)
    def test_opening(self):
        with self.assertRaises(ValueError): geometry(80,100,60,ease=0,gather=1)
if __name__=="__main__": unittest.main()
