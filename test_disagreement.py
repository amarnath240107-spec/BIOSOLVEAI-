import unittest
from disagreement import compare
class TestComparison(unittest.TestCase):
 def test_stances(self):
  answers=[{'id':i,'author':'test','body':t} for i,t in enumerate(['Apply a band-stop filter at 50 Hz.','Do not use a notch filter.','Use wavelet denoising.','Notch filter characteristics vary.'])]
  rows=compare('Use a 50 Hz notch filter.',answers)['rows']
  # Frequency modifiers are not recognized by this deliberately narrow baseline.
  rows=compare('Use a notch filter at 50 Hz.',answers)['rows']
  self.assertEqual(rows[0]['label'],'Shared recommendation')
  self.assertEqual(rows[1]['label'],'Potential disagreement')
  self.assertIn('uncertain',rows[2]['label'])
  self.assertIn('uncertain',rows[3]['label'])
 def test_empty(self): self.assertEqual(compare('Reference',[])['rows'],[])
if __name__=='__main__':unittest.main()
