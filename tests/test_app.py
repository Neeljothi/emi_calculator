import unittest
from app import app
class LoanTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()
    def test_zero_interest(self):
        d=self.client.post('/api/calculate',json={'principal':12000,'annual_rate':0,'years':1}).get_json()
        self.assertEqual(d['emi'],1000)
        self.assertEqual(d['total_interest'],0)
        self.assertEqual(len(d['schedule']),12)
    def test_standard_loan(self):
        d=self.client.post('/api/calculate',json={'principal':100000,'annual_rate':12,'years':1}).get_json()
        self.assertAlmostEqual(d['emi'],8884.88,places=2)
        self.assertEqual(d['schedule'][-1]['balance'],0)
    def test_invalid(self):
        self.assertEqual(self.client.post('/api/calculate',json={'principal':-1,'annual_rate':5,'years':2}).status_code,400)
    def test_health(self):
        self.assertEqual(self.client.get('/health').status_code,200)
if __name__=='__main__': unittest.main()
