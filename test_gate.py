import json,pathlib,tempfile,unittest,shutil
from gate import ROOT,classify,verified_rule,demo
RULE={'revision':2,'max_employees':12,'max_request_usd':10000,'minimum_months_open':12,'allowed_region':'North Hollow','deadline_utc':'2027-01-26T00:00:00Z'}
GOOD={'employees':12,'request_usd':10000,'months_open':12,'region':'North Hollow','owner_consent':True}
NOW='2027-01-20T12:00:00Z'
class Tests(unittest.TestCase):
 def test_actual_replay(self):
  r=demo();self.assertEqual(r['version_1']['status'],'STALE_RULE')
  self.assertEqual(r['version_2']['failed'],['employees','request_usd'])
 def test_old_hypothetical(self):
  old=json.loads((ROOT/'proof/v1/receipt.json').read_text())['pack']
  rule,status=verified_rule(ROOT/'proof/v1',ROOT/'sandbox-home/receiver1',old)
  self.assertEqual(status,'VERIFIED_RULE')
  a={**GOOD,'employees':17,'request_usd':12000}
  self.assertEqual(classify(rule,a,NOW)['status'],'PRELIMINARY_PASS')
 def test_boundaries(self):
  self.assertEqual(classify(RULE,GOOD,NOW)['status'],'PRELIMINARY_PASS')
  self.assertEqual(classify(RULE,GOOD,'2027-01-26T00:00:00Z')['failed'],['deadline'])
 def test_missing(self):
  for key in GOOD:
   a={k:v for k,v in GOOD.items() if k!=key}
   self.assertEqual(classify(RULE,a,NOW)['missing'],[key])
 def test_invalid(self):
  for key,value in [('employees',True),('request_usd',0),('months_open',11),('region','Elsewhere'),('owner_consent',False)]:
   self.assertIn(key,classify(RULE,{**GOOD,key:value},NOW)['failed'])
 def test_tampered_image(self):
  active=json.loads((ROOT/'trusted-current-demo.json').read_text())
  with tempfile.TemporaryDirectory() as tmp:
   d=pathlib.Path(tmp);shutil.copyfile(ROOT/'proof/v2/receipt.json',d/'receipt.json')
   buf=bytearray((ROOT/'proof/v2/skills.v5').read_bytes());buf[-1]^=1;(d/'skills.v5').write_bytes(buf)
   with self.assertRaises(ValueError):verified_rule(d,ROOT/'sandbox-home/receiver2',active)
 def test_tampered_receipt(self):
  active=json.loads((ROOT/'trusted-current-demo.json').read_text())
  with tempfile.TemporaryDirectory() as tmp:
   d=pathlib.Path(tmp);shutil.copyfile(ROOT/'proof/v2/skills.v5',d/'skills.v5')
   data=json.loads((ROOT/'proof/v2/receipt.json').read_text());data['receipt']['queryResult']['hits'][0]['objectId']='sha256-'+'0'*64
   (d/'receipt.json').write_text(json.dumps(data))
   with self.assertRaises(ValueError):verified_rule(d,ROOT/'sandbox-home/receiver2',active)
if __name__=='__main__':unittest.main()
