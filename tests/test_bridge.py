import unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from mt5_bridge import validate_bars, ALLOWED_ORIGINS
class BridgeTests(unittest.TestCase):
    def test_only_closed_and_valid(self):
        rows=[{'time':100,'open':200,'high':210,'low':190,'close':205},
              {'time':100,'open':200,'high':210,'low':190,'close':205},
              {'time':900,'open':200,'high':190,'low':185,'close':205},
              {'time':2000,'open':200,'high':220,'low':198,'close':212}]
        out=validate_bars(rows,900,now=2500)
        self.assertEqual([x['time'] for x in out],[100])
    def test_origin_restricted(self):
        self.assertIn('https://artinbaghery.github.io',ALLOWED_ORIGINS)
        self.assertNotIn('https://untrusted.test',ALLOWED_ORIGINS)
if __name__=='__main__':unittest.main()
