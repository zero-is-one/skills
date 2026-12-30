"""Run with python -B -m unittest discover -s tests from the skill root."""
import contextlib
import io
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from render import compile_chart
from planning import audit, route


def load(name):
    return json.loads((ROOT/'assets'/name).read_text(encoding='utf-8-sig'))


def build(**kwargs):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        page = compile_chart(dict(title='Test', **kwargs))
    data = json.JSONDecoder().raw_decode(page.split('const [ids,table,ev]=')[1])[0]
    return data[-1], json.loads(out.getvalue())


class Arranging(unittest.TestCase):
    def test_independent(self):
        # Wild Mountain Thyme: moving bass against two held notes.
        b = dict(melody=[[0,8,'R1']], backing=[[0,4,'2','3','4'],[4,4,'2a','3','4']])
        notes, report = build(bars=[b],join_backing=True)
        self.assertIn([0,16,'3',0],notes)
        self.assertIn([8,8,'2a',0],notes)
        self.assertEqual(report['backing_attacks'],4)
        self.assertEqual(build(bars=[b])[1]['backing_attacks'],6)

    def test_same_finger_overlap(self):
        def warnings(duration):
            bar = dict(melody=[[0,8,'-R1']], backing=[
                [0,4,'-3'], [0,duration,'-4'], [1,1,'-9']])
            return ' '.join(build(bars=[bar])[1]['warnings'])
        self.assertIn('same-finger overlap on left 4 + 9', warnings(2))
        self.assertNotIn('same-finger', warnings(1))

    def test_choose_free_column(self):
        # G4 is on both 5 and 8. Holding 5a occupies the column of 5.
        bar = dict(melody=[[0,8,'R1']], backing=[[0,4,'5a'],[1,1,67]])
        notes, report = build(bars=[bar])
        self.assertIn([2,2,'8',0],notes)
        self.assertNotIn('same-finger', str(report['warnings']))

    def test_repeated_g_across_barline(self):
        def pair(first):
            return build(bars=[dict(melody=[[0,7,'-R1'],[7,1,first]]),
                               dict(melody=[[0,4,'8']], backing=[[0,4,'2']])])
        notes, report = pair(67)
        self.assertIn([14,2,'8',1], notes)
        self.assertIn([16,8,'8',1], notes)
        self.assertNotIn('repeated pitch', str(report))
        self.assertIn('repeated pitch', str(pair('-4a')[1]))

    def test_repeat_jump_fingering(self):
        events = [(0,2,'8',1),(30,2,'-4a',1)]
        report = audit(events,[0,1,0],8,0,108,load('wheatstone.json'))
        self.assertIn('repeated pitch', str(report))

    def test_tempo_density(self):
        b = dict(melody=[[0,8,'R1']])
        self.assertEqual(build(bars=[b],bpm=120)[1]['total'],2)
        b['backing']=[[0,8,'2','3']]
        self.assertEqual(build(bars=[b],bpm=60)[1]['total'],12)
        self.assertTrue(build(bars=[b,b])[1]['warnings'])
        with self.assertRaisesRegex(ValueError,'four beats'):
            build(bars=[b,b],strict_air=True)

    def test_conflicts(self):
        for buttons,reason in [(['2','2'],'duplicate'),(['-3'],'conflicting'),
                               (['1','2','3','4'],'four buttons')]:
            with self.assertRaisesRegex(ValueError,reason):
                build(bars=[dict(melody=[[0,8,'5']],backing=[[2,2,*buttons]])])

    def test_register_and_repeat(self):
        bar=dict(melody=[[0,4,84]],backing=[[0,4,'2']])
        notes,_=build(bars=[bar,bar],allow_lower=True)
        self.assertEqual([n[2] for n in notes if n[3]],['R1','R1'])
        with self.assertRaisesRegex(ValueError,'No playable'):
            build(bars=[bar])

    def test_motif_with_different_bass(self):
        bars = [dict(melody=[[0,1,"-R1"],[1,1,"-9"],[2,2,"-R2"]]),
                dict(melody=[[0,4,"4"]]),
                dict(melody=[[0,1,71],[1,1,72],[2,2,74]], backing=[[0,4,55]])]
        notes,_ = build(bars=bars)
        self.assertEqual([e[2] for e in notes if e[0]>=32 and e[3]],["-R1","-9","-R2"])
        bars[2]["backing"]=[[0,4,"2"]]
        notes,_ = build(bars=bars)
        self.assertTrue(all(not e[2].startswith("-") for e in notes if e[0]>=32))

    def test_compound(self):
        c=load('compound.json')
        c.pop('title')
        notes,_=build(**c)
        self.assertEqual(route(4,c['repeats'])[0],[0,1,2,0,1,3])
        self.assertEqual(sum(n[0]==24 for n in notes),6)
        self.assertEqual(route(4,[dict(start=2,end=3)])[0],[0,1,2,1,2,3])
        with self.assertRaises(ValueError):
            route(4,[dict(start=1,end=3,second=2)])

    def test_meters(self):
        for meter,n in [('2/4',4),('3/4',6),('4/4',8),('6/8',6),('9/8',9),('12/8',12)]:
            notes,_=build(meter=meter,pickup=1,bars=[dict(melody=[[0,1,'-4']]),dict(melody=[[0,n,'5']])])
            self.assertEqual(notes[0][0],2*(n-1))
            self.assertEqual(notes[-1][1],2*n)

    def test_original_examples(self):
        files=list((ROOT/'references/examples').glob('*.pdf'))
        index=(ROOT/'references/arrangements.md').read_text(encoding='utf8')
        self.assertEqual(len(files),12)
        for f in files:
            self.assertIn(f.name,index)
            self.assertTrue(f.read_bytes().startswith(b'%PDF'))
