# 고친 그림의 원본이 다른 파일에 사본으로 남아 있는지 + 원본 대비 바뀐 섹터가 의도한 파일뿐인지 + 전 섹터 EDC/ECC
import sys,numpy as np;sys.path.insert(0,'tools');import psx,build as B
a=np.memmap(psx.P,'u1','r').reshape(-1,2352);b=np.memmap('build/kr.bin','u1','r').reshape(-1,2352);ch=np.flatnonzero((a!=b).any(1));d=psx.Disc();k=psx.Disc('build/kr.bin')
own={}
for f,(l,z) in d.files.items():
    for s in range(l,l+(z+2047)//2048): own.setdefault(s,f)
st=d.files['KART2.STR'][0];fs={}
for s in ch: f=own.get(int(s),'KART2.STR' if s>=st else '?');fs[f]=fs.get(f,0)+1
print(len(fs),fs)
bad=[int(s) for s in ch if bytes(B.fix(bytearray(b[s].tobytes())))!=b[s].tobytes()];print('EDC 오류',len(bad))
all_=b''.join(k.get(f).ljust(1,b'\0') for f in k.files if k.files[f][1]<1<<25);R=[]
for f in fs:
    if f in('KART2.STR','SLPS_003.80') or 'SHOP.DAT' in f or 'ENTRY_A' in f: continue
    o,n=np.frombuffer(d.get(f),'u1'),np.frombuffer(k.get(f),'u1');D=np.flatnonzero(o!=n);hit=0
    for q in D[::max(1,len(D)//40)]:
        t=o[max(0,q-20):q+20].tobytes()
        if len(set(t))>6 and all_.find(t)>=0: hit+=1
    if hit: R.append((f,hit))
print('원문 그림 사본 의심',R)
