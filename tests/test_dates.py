import unittest
from app import app
class DateTests(unittest.TestCase):
 def setUp(self): self.client=app.test_client();self.data={'principal':600000,'annual_rate':9,'years':5,'extra_monthly':2000,'lump_sum':50000,'lump_month':12,'loan_start_date':'2026-12-01','extra_start_date':'2027-01-01','lump_date':'2027-11-01'}
 def test_dated_prepayment(self):
  r=self.client.post('/api/prepayment',json=self.data)
  self.assertEqual(r.status_code,200,r.get_data(as_text=True)[:200]);self.assertGreater(r.json['interest_saved'],0)
 def test_date_changes_interest(self):
  early=self.client.post('/api/prepayment',json=self.data).json['interest_saved']
  later={**self.data,'extra_start_date':'2028-01-01'}
  self.assertGreater(early,self.client.post('/api/prepayment',json=later).json['interest_saved'])
 def test_outside_tenure(self):
  r=self.client.post('/api/prepayment',json={**self.data,'lump_date':'2050-01-01'})
  self.assertEqual(r.status_code,400);self.assertTrue(r.is_json)
 def test_pdf_with_dates(self):
  r=self.client.post('/api/report.pdf',json=self.data)
  self.assertEqual(r.status_code,200);self.assertTrue(r.data.startswith(b'%PDF'))
 def test_chart_exists(self):
  html=self.client.get('/').get_data(as_text=True)
  self.assertNotIn('id="repaymentChart"',html)
  self.assertIn('id="preBarChart"',html)
  self.assertIn('id="extraDate"',html)
