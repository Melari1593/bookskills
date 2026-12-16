import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from dart_transform import close_dart
class DartTest(unittest.TestCase):
    def test_rotation(self):
        x,y=close_dart([(1,0)],(0,0),(1,0),(0,1))[0]
        self.assertAlmostEqual(x,0)
        self.assertAlmostEqual(y,1)
