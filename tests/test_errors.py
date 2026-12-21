import unittest
from unittest.mock import patch
from app import app
class Errors(unittest.TestCase):
 def setUp(self): self.client=app.test_client()
 def test_invalid_prepayment_returns_json(self):
  r=self.client.post('/api/prepayment',json={'principal':'bad','annual_rate':9,'years':5,'extra_monthly':100,'lump_sum':0,'lump_month':1})
  self.assertEqual(r.status_code,400);self.assertTrue(r.is_json)
 def test_rate_limit_is_json(self):
  with app.test_request_context('/api/prepayment',method='POST'):
   from werkzeug.exceptions import TooManyRequests
   response=app.handle_user_exception(TooManyRequests())
   self.assertEqual(response[1],429)
   self.assertIn('error',response[0].get_json())
 def test_audit_unavailable_does_not_break_calculation(self):
  import sqlite3
  with patch('extra.db',side_effect=sqlite3.OperationalError('unavailable')):
   r=self.client.post('/api/prepayment',json={'principal':600000,'annual_rate':9,'years':5.5,'extra_monthly':2000,'lump_sum':0,'lump_month':6})
   self.assertEqual(r.status_code,200)
