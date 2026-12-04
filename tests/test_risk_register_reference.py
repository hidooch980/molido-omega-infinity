import unittest
from risk_register_reference import score_risk
class RiskTests(unittest.TestCase):
 def item(self):
  return {"risk_id":"R-1","description":"Example risk","owner":"human-owner","mitigation":"Contain and verify",
          "status":"OPEN","severity":"CRITICAL","likelihood":"LIKELY"}
 def test_critical_score(self): self.assertEqual(score_risk(self.item())["risk_score"],16)
 def test_critical_band(self): self.assertEqual(score_risk(self.item())["band"],"CRITICAL")
 def test_missing_owner_blocks(self):
  x=self.item(); x["owner"]=""; self.assertFalse(score_risk(x)["valid"])
 def test_invalid_severity_blocks(self):
  x=self.item(); x["severity"]="EXTREME"; self.assertFalse(score_risk(x)["valid"])
 def test_accepted_requires_approver(self):
  x=self.item(); x["status"]="ACCEPTED"; self.assertFalse(score_risk(x)["valid"])
 def test_closed_requires_evidence(self):
  x=self.item(); x["status"]="CLOSED"; self.assertFalse(score_risk(x)["valid"])
 def test_closed_with_evidence(self):
  x=self.item(); x.update(status="CLOSED",closure_evidence="evidence://close")
  self.assertTrue(score_risk(x)["valid"])
 def test_never_auto_accepts(self): self.assertFalse(score_risk(self.item())["auto_accepted"])
if __name__=="__main__": unittest.main()
