import tempfile, unittest
from pathlib import Path
from app import Planner

class PlannerTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.p=Planner(Path(self.tmp.name)/'test.sqlite3')
    def sprint(self):
        return self.p.start_sprint({'title':'Неделя','start_date':'2026-12-07','end_date':'2026-12-13'})
    def task(self, title='Задача'):
        return self.p.create_task({'title':title,'estimate':45})
    def test_create_persistence(self):
        self.task(); self.assertEqual(Planner(self.p.path).snapshot()['tasks'][0]['status'],'backlog')
    def test_validation(self):
        with self.assertRaises(ValueError): self.task(' ')
        with self.assertRaises(ValueError): self.p.create_task({'title':'X','estimate':0})
        with self.assertRaises(ValueError): self.p.start_sprint({'title':'X','start_date':'2026-12-13','end_date':'2026-12-07'})
    def test_one_active_sprint(self):
        self.sprint()
        with self.assertRaises(ValueError): self.sprint()
    def test_transitions(self):
        self.sprint(); t=self.task()
        with self.assertRaises(ValueError): self.p.move_task(t,'done')
        for s in ('todo','doing','done','doing','todo','backlog'): self.p.move_task(t,s)
        self.assertIsNone(self.p.snapshot()['tasks'][0]['sprint_id'])
    def test_no_sprint(self):
        t=self.task()
        with self.assertRaises(ValueError): self.p.move_task(t,'todo')
    def test_wip(self):
        self.sprint(); ids=[self.task(str(i)) for i in range(4)]
        for t in ids: self.p.move_task(t,'todo')
        for t in ids[:3]: self.p.move_task(t,'doing')
        with self.assertRaises(ValueError): self.p.move_task(ids[3],'doing')
    def test_close_and_archive(self):
        self.sprint(); a,b=self.task('A'),self.task('B')
        for t in (a,b): self.p.move_task(t,'todo'); self.p.move_task(t,'doing')
        self.p.move_task(a,'done'); self.p.close_sprint('Перенести B')
        s=self.p.snapshot(); self.assertEqual((s['reviews'][0]['done'],s['reviews'][0]['total']),(1,2)); self.assertEqual(s['tasks'][1]['status'],'backlog')
        self.sprint()
        with self.assertRaises(ValueError): self.p.move_task(a,'doing')
    def test_csv(self):
        self.task('=1+1'); self.assertIn("'=1+1",self.p.export_csv().decode('utf-8-sig'))
if __name__=='__main__': unittest.main()
