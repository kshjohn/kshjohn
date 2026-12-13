import sys, unicodedata, numpy as np, onnxruntime as ort, wave
from piper_tts.phonemize_espeak import EspeakPhonemizer
M='tts/models/vits-mimic3-ko_KO-kss_low/'
tok={}
for line in open(M+'tokens.txt',encoding='utf-8'):
    line=line.rstrip('\n')
    if not line: continue
    s,i=line.rsplit(' ',1); tok[s if s else ' ']=int(i)
ph=EspeakPhonemizer()
sess=ort.InferenceSession(M+'ko_KO-kss_low.onnx')
def ids(text):
    sents=ph.phonemize('ko',text)
    out=[tok['^'],tok['_']]
    for sent in sents:
        for c in sent:
            if c==' ': out+=[tok['#'],tok['_']]; continue
            if c in tok: out+=[tok[c],tok['_']]
            else: print('skip',repr(c),file=sys.stderr)
    out+=[tok['$']]
    return out,sents
def synth(text,length=1.0):
    x,s=ids(text)
    a=sess.run(None,{'input':np.array([x],dtype=np.int64),'input_lengths':np.array([len(x)],dtype=np.int64),'scales':np.array([0.667,length,0.8],dtype=np.float32)})[0]
    return a.squeeze(),s
if __name__=='__main__':
    a,s=synth(sys.argv[1]); print(s)
    a=(np.clip(a,-1,1)*32767).astype(np.int16)
    w=wave.open(sys.argv[2],'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(22050); w.writeframes(a.tobytes()); w.close()
    print(len(a)/22050,'s', np.abs(a).mean())
