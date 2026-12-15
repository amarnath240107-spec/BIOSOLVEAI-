"""Illustrative Platt-style calibration, NOT a clinically validated probability.
Each tuple is (raw support fraction, synthetic binary support judgement).
Labels are authored examples, not observations or expert assessments.
"""
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss
TRAIN=[(.03,0),(.08,0),(.12,0),(.17,0),(.20,0),(.23,1),(.27,0),(.30,0),(.33,0),(.36,1),(.39,0),(.42,1),(.45,0),(.48,1),(.51,0),(.54,1),(.57,1),(.60,0),(.63,1),(.66,1),(.69,0),(.72,1),(.75,1),(.78,1),(.81,1),(.84,0),(.87,1),(.90,1),(.95,1),(.99,1)]
TEST=[(.06,0),(.15,0),(.25,0),(.34,1),(.44,0),(.53,1),(.62,1),(.71,0),(.82,1),(.94,1)]
MODEL=LogisticRegression(C=100,random_state=0).fit(np.array([x for x,y in TRAIN]).reshape(-1,1),[y for x,y in TRAIN])
def predict(raw):
 return float(MODEL.predict_proba([[raw]])[0,1])
def evaluate():
 x=np.array([x for x,y in TEST]); y=np.array([y for x,y in TEST]); p=np.array([predict(v) for v in x]); bins=[]
 for lo,hi in [(0,.25),(.25,.5),(.5,.75),(.75,1.01)]:
  mask=(p>=lo)&(p<hi)
  if mask.any(): bins.append({'count':int(mask.sum()),'predicted':round(float(p[mask].mean()),3),'observed':round(float(y[mask].mean()),3)})
 return {'train_count':len(TRAIN),'test_count':len(TEST),'raw_brier':round(float(brier_score_loss(y,x)),4),'calibrated_brier':round(float(brier_score_loss(y,p)),4),'bins':bins,'basis':'Authored synthetic support judgements; not expert-labelled biomedical data'}
