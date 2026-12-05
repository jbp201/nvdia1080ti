import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from cadence import analyze

class TestCadence(unittest.TestCase):
    def trace(self,phase=.5,n=50):
        ev=[]
        for i in range(n):
            for offset,k in [(0,'real'),(round(200_000*phase),'generated')]:
                ev.append({'event':len(ev)+1,'elapsed_us':200_000*i+offset,'kind':k})
        return ev
    def test_midpoints_not_fps(self):
        a=analyze(self.trace(),1_000_000,9_000_000);self.assertTrue(a['eligible_for_cadence_comparison']);self.assertEqual(a['complete_real_gen_real'],39);self.assertEqual(a['generated_at_fraction_median'],.5);self.assertEqual(a['fraction_middle_35_to_65'],1);self.assertEqual(a['submissions_per_s'],10)
    def test_same_count_different_cadence(self):
        a=analyze(self.trace(.9),1_000_000,9_000_000);self.assertEqual(a['fraction_middle_35_to_65'],0);self.assertEqual(a['gen_to_next_real_ms_median'],20);self.assertEqual(a['submissions_per_s'],10)
    def test_missing_duplicate_or_time_reversal(self):
        ev=self.trace();ev.pop(30);res=analyze(ev,1_000_000,9_000_000);self.assertFalse(res['eligible_for_cadence_comparison']);self.assertEqual(res['excluded_complete_real_intervals']['missing_event_id'],1)
        ev=self.trace();ev[20]['event']=19
        with self.assertRaises(ValueError): analyze(ev)
        ev=self.trace();ev[21]['elapsed_us']-=200_000
        with self.assertRaises(ValueError): analyze(ev)
    def test_truncated_trace_does_not_report_rate(self):
        a=analyze(self.trace()[:15],1_000_000,9_000_000);self.assertFalse(a['spans_window']);self.assertIsNone(a['submissions_per_s'])
    def test_no_gen_or_only_noop(self):
        ev=self.trace();ev=[r for r in ev if r['kind']=='real'];
        for j,r in enumerate(ev):r['event']=j+1
        a=analyze(ev,1_000_000,9_000_000);self.assertFalse(a['eligible_for_cadence_comparison']);self.assertEqual(a['excluded_complete_real_intervals'],{'no_generated':39});self.assertIsNone(a['fraction_middle_35_to_65'])
    def test_extra_generated_not_interpreted_as_2x(self):
        ev=self.trace();ev.insert(12,{'event':0,'elapsed_us':1_100_001,'kind':'generated'});
        for j,r in enumerate(ev):r['event']=j+1
        a=analyze(ev,1_000_000,9_000_000);self.assertEqual(a['excluded_complete_real_intervals']['multiple_generated'],1)
    def test_zero_interval_or_invalid_kind(self):
        ev=self.trace();ev[10]['elapsed_us']=ev[11]['elapsed_us']=ev[12]['elapsed_us'];self.assertEqual(analyze(ev,1_000_000,9_000_000)['excluded_complete_real_intervals']['no_elapsed_time'],1)
        ev[11]['kind']='overlay'
        with self.assertRaises(ValueError):analyze(ev)

if __name__=='__main__':unittest.main()
