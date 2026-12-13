import sys,json,os,re,subprocess,numpy as np,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ko
from piper_tts import PiperVoice, SynthesisConfig
SR=22050
pl=PiperVoice.load('tts/models/vits-piper-pl_PL-gosia-medium/pl_PL-gosia-medium.onnx')
PLC=SynthesisConfig(length_scale=1.12)
cache={}
def P(t):
    k=('p',t)
    if k not in cache: cache[k]=np.concatenate([c.audio_float_array for c in pl.synthesize(t,syn_config=PLC)])
    return cache[k]
def K(t):
    k=('k',t)
    if k not in cache: cache[k]=ko.synth(t,1.05)[0]
    return cache[k]
def sil(s): return np.zeros(int(SR*s),dtype=np.float32)
def norm(a):
    m=np.abs(a).max() or 1; return a/m*0.85
def kclean(t): return re.sub(r'\s+',' ',re.sub(r'[/·…]',', ',t)).strip(' ,')
words=json.load(open('tts/words.json'))
LEVELS=sys.argv[1].split(',')
TARGET=float(sys.argv[2])*60
out='tts/out'; os.makedirs(out,exist_ok=True)
def word_clip(w):
    p=P(w['p']); k=K(kclean(w['k']) or w['p'])
    return [norm(p),sil(.7),norm(p),sil(.9),norm(k),sil(.7),norm(p),sil(1.5)]
def secs(parts): return sum(len(x) for x in parts)/SR
index=[]; tracknum=0
def write(level,n,decks,parts):
    global tracknum; tracknum+=1
    name=f"{tracknum:02d}_{level}_{n:02d}.mp3"
    a=np.concatenate(parts); a=(np.clip(a,-1,1)*32767).astype(np.int16)
    title=f"{level} {n:02d} · "+", ".join(d['title'] for d in decks)
    if len(title)>120: title=title[:118]+"…"
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','s16le','-ar',str(SR),'-ac','1','-i','-','-c:a','libmp3lame','-b:a','48k',
      '-metadata',f'title={title}','-metadata','album=폴란드어 단어 걷기 A1–B1','-metadata','artist=Polski A1–C1','-metadata',f'track={tracknum}',
      os.path.join(out,name)],input=a.tobytes(),check=True)
    index.append({'file':name,'level':level,'min':round(len(a)/SR/60,1),'decks':[(d['title'],d['pl'],d['n']) for d in decks]})
    print(name,round(len(a)/SR/60,1),'min',flush=True)
for lv in LEVELS:
    ds=[d for d in words if d['level']==lv and d['n']]
    n=0; cur=[]; curd=[]
    for d in ds:
        dp=[norm(K(f"{d['title']}")),sil(.5),norm(P(d['pl'])),sil(1.5)]
        for w in d['words']: dp+=word_clip(w)
        if curd and secs(cur)+secs(dp)>TARGET*1.15:
            n+=1; write(lv,n,curd,[norm(K(f"{lv} {n}번 트랙")),sil(1.2)]+cur+[norm(K("트랙 끝")),sil(1)]); cur=[]; curd=[]
        cur+=dp; curd.append(d)
    if curd: n+=1; write(lv,n,curd,[norm(K(f"{lv} {n}번 트랙")),sil(1.2)]+cur+[norm(K("트랙 끝")),sil(1)])
json.dump(index,open(os.path.join(out,'index.json'),'w'),ensure_ascii=False,indent=1)
