"""Local deterministic helpers; no new search."""
import unittest
import numpy as np
from plot_g16_g15a import thirds,first_positive,med,resource_stats

class FiguresTests(unittest.TestCase):
    def test_signed_thirds(self):
        a=np.ones(61);b=np.ones(61);b[1:21]+=.01;b[21:41]-=.02;b[41:]-=.03
        np.testing.assert_allclose(thirds(a,b),[-.2,.4,.6],atol=1e-12)
        self.assertAlmostEqual(sum(thirds(a,b)),sum(a[1:]-b[1:]))
        with self.assertRaises(ValueError):thirds(a[:-1],b[:-1])
    def test_first_positive(self):
        self.assertEqual(first_positive([1.,1.,.9]),2)
        self.assertIsNone(first_positive([1.,1.]))
    def test_even_median(self):
        self.assertEqual(med([{"a":1},{"a":2},{"a":3},{"a":9}],"a"),2.5)
    def test_resource_not_same_route_median(self):
        rows=[dict(repetition=i,J=3-i,Pd=.2+i*.1,run_id=str(i),peak_open=[5,20,10][i],
                   peak_rss_bytes=[30,10,20][i]*2**20,algorithm_wall_s=27,
                   delivered_source="bounded_completion") for i in range(3)]
        r=resource_stats(rows,"FullGated",4601)
        self.assertEqual(r["representative_run"],"1");self.assertAlmostEqual(r["Pd"],.3)
        self.assertEqual(r["OPEN"],10);self.assertEqual(r["RSS_MiB"],20)
        self.assertEqual(r["bounded_completion"],3)
