"""Deterministic checks of the shared representative/paired aggregation logic."""
import unittest
from plot_g13a_g14a import representative, relative_gain, two_seed_median, split_h4_cases


class ComparisonTests(unittest.TestCase):
    def test_representative_and_tie(self):
        rows=[dict(repetition=2,J=2.,Pd=.8),dict(repetition=0,J=2.,Pd=.7),
              dict(repetition=1,J=2.,Pd=.6)]
        self.assertEqual(representative(rows)["repetition"],1)
        self.assertEqual(representative(rows)["Pd"],.6)
        with self.assertRaises(ValueError):representative(rows[:2])

    def test_signed_gain_and_zero(self):
        self.assertAlmostEqual(relative_gain(10,8),.2)
        self.assertAlmostEqual(relative_gain(10,11),-.1)
        self.assertEqual(relative_gain(10,10),0.)
        with self.assertRaises(ValueError):relative_gain(0,0)

    def test_two_seed_date(self):
        self.assertAlmostEqual(two_seed_median([dict(seed=1,gain=.02),dict(seed=2,gain=-.01)]),.005)
        with self.assertRaises(ValueError):two_seed_median([dict(seed=1,gain=.02),dict(seed=1,gain=.03)])

    def test_display_partition_preserves_all_dates_and_risk_cases(self):
        blocks=["lake_h4_d1","lake_h4_d2","lake_h4_d3",
                "hudson_h4_d1","hudson_h4_d2","hudson_h4_d3"]
        dates=["2025-07-29","2025-08-19","2025-10-07",
               "2025-08-22","2025-08-29","2025-10-10"]
        cfg={"g14a":{"positive_blocks":[blocks[1],blocks[3]],
                     "positive_dates":[dates[1],dates[3]],
                     "limitation_blocks":[blocks[i] for i in (0,2,4,5)],
                     "risk_seeds":[5402,5601]}}
        rows=[dict(batch="H4",pair=pair,block_id=block,date=dates[i],
                   passes=(i in (1,3) if pair=="Gated_vs_C0" else i==3))
              for i,block in enumerate(blocks) for pair in ("Gated_vs_C0","Gated_vs_Lazy")]
        seeds=[dict(batch="H4",pair="Gated_vs_Lazy",seed=5402,baseline_Pd=.2,arm_Pd=.18496472),
               dict(batch="H4",pair="Gated_vs_Lazy",seed=5601,baseline_Pd=.07,arm_Pd=.0630736)]
        pos,lim,risk=split_h4_cases(cfg,rows,seeds)
        self.assertEqual(len(pos),2)
        self.assertEqual(len(lim),4)
        self.assertEqual({r["block_id"] for r in pos+lim},set(blocks))
        self.assertEqual(len(rows),12)
        self.assertEqual([r["seed"] for r in risk],[5402,5601])
        with self.assertRaises(ValueError):split_h4_cases(cfg,rows[:-2],seeds)
        with self.assertRaises(ValueError):split_h4_cases(cfg,rows,seeds[:1])

