"""Explainable baseline; lexical/semantic relatedness is not factual agreement."""
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

METHODS = {'notch filter':r'\b(?:notch|band[- ]?stop)\b','wavelet':r'\bwavelets?\b','ICA':r'\b(?:ica|independent component analysis)\b','EOG regression':r'\b(?:regression|eog)\b','non-local means':r'\bnon[- ]local means\b','median filter':r'\bmedian filter\b'}
METHODS.update({'adaptive filtering':r'\badaptive filtering\b','signal quality gating':r'\bsignal quality gating\b','mechanical stabilization':r'\bmechanical stabilization\b','adaptive thresholding':r'\badaptive thresholding\b','refractory interval':r'\brefractory interval\b'})
NEG = re.compile(r'\b(?:do not use|should not use|avoid|never use|must not use|reject|not recommended to use)\s+(?:a\s+|an\s+|the\s+)?(?:\d+(?:\.\d+)?\s*hz\s+)?',re.I)
POS = re.compile(r'\b(?:use|apply|recommend|employ|select)\s+(?:a\s+|an\s+|the\s+)?(?:\d+(?:\.\d+)?\s*hz\s+)?',re.I)
def stance(text, pattern):
    values=set()
    for match in re.finditer(pattern,text,re.I):
        prefix=text[max(0,match.start()-70):match.start()]
        if any(m.end()==len(prefix) for m in NEG.finditer(prefix)): values.add(-1)
        elif any(m.end()==len(prefix) for m in POS.finditer(prefix)): values.add(1)
    return values

def compare(reference, answers, model=None):
    texts=[reference]+[a['body'] for a in answers]
    if not answers: return {'method':'No community answers','rows':[]}
    if model is not None:
        vec=model.encode(texts,normalize_embeddings=True); method='Sentence Transformer + explicit stance rules'
    else:
        vec=TfidfVectorizer(ngram_range=(1,2),token_pattern=r'(?u)\b\w+\b').fit_transform([t+' token' for t in texts]); method='TF-IDF + explicit stance rules'
    scores=cosine_similarity(vec)[0,1:]
    rows=[]
    for a,s in zip(answers,scores):
        conflicts=[]; aligned=[]
        for name,pattern in METHODS.items():
            left,right=stance(reference,pattern),stance(a['body'],pattern)
            if left in ({1},{-1}) and right in ({1},{-1}):
                (aligned if left==right else conflicts).append(name)
        if conflicts: label='Potential disagreement'; reason='Opposing explicit recommendations: '+', '.join(conflicts)
        elif aligned: label='Shared recommendation'; reason='Matching explicit recommendations: '+', '.join(aligned)
        elif s>=.35: label='Related / uncertain'; reason='Text overlap or semantic relatedness; stance not established.'
        else: label='Different / uncertain'; reason='Limited similarity; may be an alternative approach, not a contradiction.'
        rows.append({'id':a['id'],'author':a['author'],'body':a['body'],'similarity':round(float(s),3),'label':label,'reason':reason})
    return {'method':method,'rows':rows}
