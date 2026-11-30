"""Small deterministic unit tests; no historical rerun needed."""
import unittest
import numpy as np
from figure_replay import reconstruct,prefix_at,footprint_corners


class ReplayTests(unittest.TestCase):
    def test_weight_move_repeat_and_special_mass(self):
        # 2 legal cells; IDs 10 and 20 move between ticks. Last ID is outside.
        data=dict(trajectory_id=[10,20,30],initial_weights=[.4,.4,.2],
                  cell_ids=np.array([[0,1,3],[1,0,3],[0,1,3]]))
        # q=.5; sense ID10 twice. No renormalization, special mass stays .2.
        score=dict(observations=[
            dict(tick=1,sensed_particle_indices=[0],sensed_trajectory_ids=[10],
                 mass_before=1.,mass_after=.8,detected_mass=.2),
            dict(tick=2,sensed_particle_indices=[0],sensed_trajectory_ids=[10],
                 mass_before=.8,mass_after=.7,detected_mass=.1)],
            survival=[1.,.8,.7],final_weights=[.1,.4,.2],J=1.5,pd_final=.3)
        W,M,S=reconstruct(data,score,2,.5)
        np.testing.assert_allclose(W,[[.4,.4,.2],[.2,.4,.2],[.1,.4,.2]])
        np.testing.assert_allclose(M[:,0:2],[[.4,.4],[.4,.2],[.1,.4]])
        np.testing.assert_allclose(M[:,3],[.2,.2,.2])
        np.testing.assert_allclose(S,[1,.8,.7])
        bad=dict(score);bad["observations"]=[dict(score["observations"][0],
            sensed_particle_indices=[2],sensed_trajectory_ids=[30]),score["observations"][1]]
        with self.assertRaises(ValueError):
            reconstruct(data,bad,2,.5)

    def test_prefix_interior_and_terminal_partial(self):
        segments=[dict(start_xy=[0.,0.],actual_end_xy=[1.,0.],
                       target_xy=[1.,0.],start_time_s=0.,end_time_s=1.),
                  dict(start_xy=[1.,0.],actual_end_xy=[1.5,.5],
                       target_xy=[2.,1.],start_time_s=1.,end_time_s=2.)]
        np.testing.assert_allclose(prefix_at(segments,0),[[0,0]])
        np.testing.assert_allclose(prefix_at(segments,1),[[0,0],[1,0]])
        np.testing.assert_allclose(prefix_at(segments,1.5),[[0,0],[1,0],[1.25,.25]])
        np.testing.assert_allclose(prefix_at(segments,2),[[0,0],[1,0],[1.5,.5]])
        with self.assertRaises(ValueError):
            prefix_at(segments,3)

    def test_proxy_corners(self):
        corners=footprint_corners([2,3],[1,0],2)
        np.testing.assert_allclose(corners,[[1,2],[3,2],[3,4],[1,4]])
        r=footprint_corners([2,3],[2**-.5,2**-.5],2)
        np.testing.assert_allclose(r.mean(axis=0),[2,3],atol=1e-12)
        np.testing.assert_allclose(np.linalg.norm(np.roll(r,-1,axis=0)-r,axis=1),2)
