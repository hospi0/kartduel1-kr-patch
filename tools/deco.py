# 장식 글자 그림: 타이틀·엔트리·성적 단추·간판·점포
import sys,cv2,numpy as np;sys.path.insert(0,'tools');import psx,tim,draw
from PIL import Image,ImageDraw,ImageFont
NG='C:/claude/utils/font/nanum-gothic/';import os
EB=NG+[x for x in os.listdir(NG) if 'ExtraBold' in x][0] if any('ExtraBold' in x for x in os.listdir(NG)) else NG+[x for x in os.listdir(NG) if 'Bold' in x][0]
class T:
    def __init__(s,d,f,i=0,k=0):
        s.f,s.i=f,i;s.t=tim.scan(d.get(f))[i];n=256 if s.t['bpp']==8 else 16;s.raw=s.t['cl'].reshape(-1)[k*n:k*n+n];s.p=tim.c15(s.raw).astype(int);s.O=s.t['img'];s.I=s.O.copy();s.over=[]
        s.rgb=s.p[s.I].astype('f4');s.ch=np.zeros(s.I.shape,bool)
    def clear(s,rc,test,grow=3,r=4,grain=1.2):
        x0,y0,x1,y1=rc;m=np.zeros(s.I.shape,'u1');q=s.rgb[y0:y1,x0:x1];m[y0:y1,x0:x1]=test(q);m=cv2.dilate(m,np.ones((grow,grow),'u1'));z=np.zeros_like(m);z[y0-1:y1+1,x0-1:x1+1]=1;m&=z
        s.rgb=cv2.inpaint(s.rgb.astype('u1'),m,r,cv2.INPAINT_TELEA).astype('f4')
        # 메운 자리에 주변 알갱이를 얹어 매끈한 얼룩을 막음
        rng=np.random.default_rng(1);o=s.p[s.O].astype('f4');hf=(o-cv2.GaussianBlur(o,(5,5),0)).mean(2);z=np.zeros_like(m);z[max(0,y0-8):y1+8,max(0,x0-8):x1+8]=1;far=cv2.dilate(m,np.ones((5,5),'u1'))
        v=np.median(np.abs(hf[(z>0)&(far==0)])) if ((z>0)&(far==0)).any() else 0
        s.rgb[m>0]+=rng.normal(0,grain*v+1e-6,int((m>0).sum()))[:,None]
        s.ch|=m>0
    def comp(s,a,col): # a: 0~1 덮임, col: rgb 또는 (H,W,3)
        a=a[...,None];s.rgb=s.rgb*(1-a)+np.asarray(col,'f4')*a;s.ch|=a[...,0]>0.02
    def ink(s,txt,x,y,px,font=EB,sx=1.0):
        H,W=s.I.shape;S=4;f=ImageFont.truetype(font,px*S);im=Image.new('L',(int(W*S/sx)+8,H*S));ImageDraw.Draw(im).text((x*S/sx,y*S),txt,255,font=f);im=im.resize((int((W*S+8*sx)/S),H),Image.BOX) if sx!=1 else im.crop((0,0,W*S,H*S)).resize((W,H),Image.BOX);a=np.zeros((H,W),'f4');b=np.array(im)[:H,:W]/255.;a[:b.shape[0],:b.shape[1]]=b;return a
    def bit(s,txt,x,y,n):
        a=np.zeros(s.I.shape,'f4');r=draw.runs(txt)
        for i,(c,_) in enumerate(r):
            if c!=' ':
                for p,q in zip(*np.nonzero(draw.glyph(c,n))): a[y+p-1,x+q]=1
            x+=draw.adv(c,n,r[i+1][0] if i+1<len(r) else '')
        return a
    def fin(s):
        ok=np.flatnonzero(s.raw!=0) if s.t['bpp']==8 else np.arange(16);P=s.p[ok]
        for y,x in zip(*np.nonzero(s.ch)): s.I[y,x]=ok[np.abs(P-s.rgb[y,x]).sum(1).argmin()]
        return s
dl=lambda a,k=3:cv2.dilate(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE if k>3 else cv2.MORPH_RECT,(k,k)))
def title(d,f,i):
    m=T(d,f,i);wh=lambda q:q.min(2)>200
    m.clear((114,59,234,72),lambda q:(q[...,0]>150)&(q[...,1]>140)&(q[...,2]>75),5,grain=0)
    a=m.bit('아일톤 세나 카트 듀얼',121,60,9);m.comp(dl(a),(8,8,8));m.comp(a,(255,255,178))
    for rc,t,x,y in (((139,194,230,208),'아일톤 세나 재단 공인',142,196),((148,220,263,233),'페트로루브 인터내셔널 주식회사',152,222)):
        m.clear(rc,wh,5,grain=0);a=m.bit(t,x,y,10);m.comp(dl(a),(8,8,8));m.comp(a,(255,255,255))
    return m.fin()
def entry(d,f):
    m=T(d,f);yl=lambda q:(q[...,0]>q[...,2]+45)&(q[...,0]>110)
    o=m.rgb.copy();m.clear((69,90,252,143),yl,5)
    for t,y0,y1,x,y in (('엔트리를',92,115,73,91),('기다려 주세요.',117,141,72,116)):
        a=m.ink(t,x,y,23);col=np.zeros_like(m.rgb);last=None
        for yy in range(y0,y1+3):
            q=o[yy,69:252];q=q[yl(q[None])[0]]
            if len(q)>4 and yy<y1: last=np.median(q,0)
            if last is not None: col[yy]=last
        m.comp(np.clip(dl(a)*1.3,0,1),(8,8,8));m.comp(a,col)
    return m.fin()
def nowload(d):
    m=T(d,'KART1/CNV/YAMAHA/NOWLOAD.DT',0,1);I=m.I;R=m.O[0:48,80:256];bg=int(np.bincount(R.ravel()).argmax());L=m.p.sum(1);dk=[v for v in np.unique(R) if v!=bg and L[v]<120];ol=int(max(dk,key=lambda v:(R==v).sum())) if dk else bg
    I[0:48,80:256]=bg
    for t,y0,y in (('엔트리를',0,1),('기다려 주세요.',24,22)):
        a=m.ink(t,82,y,22)>.5;b=dl(a.astype('u1'))>0
        g=[]
        for yy in range(y0,y0+24):
            q=m.O[yy,80:256];q=q[(q!=bg)&(q!=ol)];g.append(int(np.bincount(q).argmax()) if len(q) else -1)
        v=[z for z in g if z>=0];g=[z if z>=0 else (v[0] if k<12 else v[-1]) for k,z in enumerate(g)]
        for p,q in zip(*np.nonzero(b)):
            if p<48: I[p,q]=g[min(max(p-y0,0),23)] if a[p,q] else ol
        if np.nonzero(b)[1].max()>=255: m.over.append('nowload 폭')
    return m
def record(d):
    R=[];m=T(d,'KART1/CNV/RECORD/S_MENU.TIM');m.clear((68,25,141,46),lambda q:(q.min(2)>150)|(q[...,0]>q[...,2]+15),3)
    a=m.ink('통산 성적',71,26,17);g=cv2.GaussianBlur(dl(a,5),(5,5),0);m.comp(np.clip(g*1.1,0,1),(232,205,40));m.comp(np.clip(dl(a)*.45,0,1),(120,100,60));m.comp(a,(250,250,240));R.append(m.fin())
    m=T(d,'KART1/CNV/RECORD/S_MENUBG.TIM');q0=m.O.copy()
    m.clear((221,171,291,189),lambda q:(q[...,0]>q[...,2]+20)|(q.max(2)<30),3);a=m.ink('통산 성적',224,171,16);m.comp(np.clip(dl(a)*1.2,0,1),(12,10,8));m.comp(a,(222,156,16))
    m.clear((40,20,279,50),lambda q:(q[...,0]>70),3);t='아일톤 세나 F1 생애 성적';f=ImageFont.truetype(EB,21);w=f.getlength(t);sx=min(1,226/w);x=160-w*sx/2
    a=m.ink(t,x,23,21,sx=sx);g=cv2.GaussianBlur(dl(a,5),(5,5),0);m.comp(np.clip(g*.95,0,1),(140,104,40));m.comp(a,(255,255,250));R.append(m.fin())
    return R
def total(m): # small.Img 이어받음
    I=m.I;I[22:47,16:120]=15;f=ImageFont.truetype(EB,19);im=Image.new('L',(320*4,240*4));ImageDraw.Draw(im).text((21*4,24*4),'F1 통산 성적',255,font=ImageFont.truetype(EB,19*4));a=np.array(im.resize((320,240),Image.BOX))/255.
    c=a>.5;b=(dl(c.astype('u1'))>0)&~c
    for y,x in zip(*np.nonzero(b)): I[y,x]=3
    for y,x in zip(*np.nonzero(c)): I[y,x]=1 if y<37 else 2
    for y,x in zip(*np.nonzero((a>.12)&~c)): I[y,x]=2 if a[y,x]>.35 else 3
def tiku2(m):
    for k in range(8):
        y=24*k;m.I[y+(0 if k==0 else 1):y+24+(1 if k<7 else 0),46:80]=3
        m.stamp(draw.runs('점포'),48,y+9,14,lambda a,b:1,2)
def sign(d):
    m=T(d,'KART1/P1/T33.TIM');q=m.O[3:12,131:189].ravel();q=q[m.p[q][:,2]>m.p[q][:,0]+60];m.rgb[3:12,131:189]=m.p[np.bincount(q).argmax()];m.ch[3:12,131:189]=True
    a=m.bit('카트 코스',138,3,9);a=np.maximum(a,np.roll(a,1,1));m.comp(a,(255,255,255));return m.fin()
def all_(d):
    return [title(d,'KART1/CNV/MAIN/TITOLBG.TIM',0),title(d,'KART1/CNV/MAIN/MAIN.DT',1),entry(d,'KART1/CNV/VS_END1/ENTRY.TIM'),entry(d,'KART1/MENU/ENTRY.TIM'),nowload(d),*record(d),sign(d)]
if __name__=='__main__':
    d=psx.Disc();R=all_(d)
    for m in R:
        print(m.f,m.over,int((m.I!=m.O).sum()));a=np.hstack([m.p[m.O],m.p[m.I]]).astype('u1');Image.fromarray(a).resize((a.shape[1]*3,a.shape[0]*3),0).save('미리보기/'+m.f[6:].replace('/','_')+f'_{m.i}.png')
