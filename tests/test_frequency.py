import unittest
from app import app
class FrequencyTests(unittest.TestCase):
 def setUp(self):
  self.c=app.test_client();self.data={'principal':800000,'annual_rate':9,'years':5,'extra_monthly':10000,'lump_sum':0,'lump_month':12,'loan_start_date':'2026-12-01','extra_start_date':'2027-01-01','lump_date':'2027-11-01'}
 def test_frequency_savings_order(self):
  savings=[]
  for frequency in ('monthly','quarterly','half_yearly'):
   r=self.c.post('/api/prepayment',json={**self.data,'extra_frequency':frequency})
   self.assertEqual(r.status_code,200);savings.append(r.json['interest_saved'])
  self.assertGreater(savings[0],savings[1]);self.assertGreater(savings[1],savings[2])
 def test_invalid_frequency(self):
  r=self.c.post('/api/prepayment',json={**self.data,'extra_frequency':'weekly'})
  self.assertEqual(r.status_code,400)
 def test_new_controls(self):
  h=self.c.get('/').get_data(as_text=True)
  for key in ('id="frequency"','id="yearFilter"','id="shareEmi"','id="sharePre"','id="preBarChart"'):
   self.assertIn(key,h)
