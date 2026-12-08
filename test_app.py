import unittest,tempfile
from pathlib import Path
from datetime import datetime,timedelta
import app
class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.old=app.DB; app.DB=Path(self.tmp.name)/'test.db'
        self.data=dict(patient='Demo Patient',doctor=app.DOCTORS[0],slot=(datetime.now()+timedelta(days=2)).strftime('%Y-%m-%dT%H:%M'),status='Pending')
    def tearDown(self): app.DB=self.old; self.tmp.cleanup()
    def test_create_read(self): self.assertEqual(app.records(),[]); app.save(self.data); self.assertEqual(app.records()[0]['patient'],'Demo Patient')
    def test_duplicate(self):
        app.save(self.data)
        with self.assertRaises(ValueError): app.save(self.data)
    def test_other_doctor(self): app.save(self.data); app.save(dict(self.data,doctor=app.DOCTORS[1])); self.assertEqual(len(app.records()),2)
    def test_edit(self):
        i=app.save(self.data); app.save(dict(self.data,status='Confirmed'),i); self.assertEqual(app.records()[0]['status'],'Confirmed')
    def test_cancel_rebook(self):
        i=app.save(self.data); app.cancel(i); app.save(self.data); self.assertEqual(len(app.records()),2)
    def test_past(self):
        with self.assertRaises(ValueError): app.save(dict(self.data,slot='2000-01-01T10:00'))
    def test_blank(self):
        with self.assertRaises(ValueError): app.save(dict(self.data,patient=' '))
    def test_invalid_doctor(self):
        with self.assertRaises(ValueError): app.save(dict(self.data,doctor='Unknown'))
    def test_missing_id(self):
        with self.assertRaises(ValueError): app.cancel(999)
if __name__=='__main__': unittest.main()
