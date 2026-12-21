import unittest
from app import app
class Features(unittest.TestCase):
 def setUp(self): self.client=app.test_client()
 def test_navigation_and_tenure(self):
  html=self.client.get('/').get_data(as_text=True)
  for text in ['id="tenureMonths"','id="loans"','id="faq"','id="menuToggle"','Example starting rate']:
   self.assertIn(text,html)
 def test_66_month_loan(self):
  data=self.client.post('/api/calculate',json={'principal':600000,'annual_rate':9,'years':5.5}).get_json()
  self.assertEqual(data['months'],66)
 def test_prepayment_savings(self):
  r=self.client.post('/api/prepayment',json={'principal':600000,'annual_rate':9,'years':5.5,'extra_monthly':2000,'lump_sum':0,'lump_month':6})
  self.assertEqual(r.status_code,200)
  d=r.get_json();self.assertGreater(d['interest_saved'],0);self.assertGreater(d['months_saved'],0)
 def test_pdf(self):
  r=self.client.post('/api/report.pdf',json={'principal':600000,'annual_rate':9,'years':5.5,'extra_monthly':2000,'lump_sum':0,'lump_month':6})
  self.assertEqual(r.status_code,200);self.assertTrue(r.data.startswith(b'%PDF'))
