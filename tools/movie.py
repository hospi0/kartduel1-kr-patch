# KART2.STR 의 일본어 글자를 한글로 바꿔 다시 굽기(글자 있는 프레임만, 같은 섹터 안). 결과 work/mv/k2_kr.str
import sys,os,struct,subprocess,numpy as np,cv2
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
FF='C:/claude/utils/ps1/ffmpeg.exe';ENC='C:/claude/utils/ps1/psxavenc.exe';NG='C:/claude/utils/font/nanum-gothic/NanumGothicBold.ttf';W,H=320,240
# (첫 후보, 끝 후보, 지울 y0,y1, [줄], 첫 줄 y, 왼쪽 x(None=가운데), 크기)
CU=[((158,205),(205,232),187,204,['소년이 네 살이었을 때――'],188,None,14),((215,300),None,183,216,['아버지에게 손수 만든 카트를','선물 받았다.'],184,None,14),
((290,350),(345,370),172,222,['그는 모터스포츠와 그 원점인 카트를','무척이나 사랑했고――'],182,None,14),((350,425),None,183,216,['카트를 통한 모터스포츠 진흥에','힘을 쏟았다.'],184,None,14),
((419,476),None,111,128,['그는 말했다――'],112,None,14),((474,530),(528,545),172,224,['아이들에게 카트는','최고의 학교야.'],184,None,14),((530,595),(590,610),172,224,['안전한 스포츠이고 건강에도 좋고,','도전 정신을 길러 주는 아주 순수한 거야.'],180,None,14),
((600,655),(652,668),172,224,['그 아이들 가운데서 틀림없이','미래의 F1 챔피언이 태어날 거야.'],184,None,14),((655,704),None,172,224,['――아일톤 세나'],184,150,14)]
def dec(p):
    r=subprocess.run([FF,'-v','error','-f','psxstr','-i',p,'-map','0:v','-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE).stdout
    return np.frombuffer(r,'u1').reshape(-1,H,W,3)
def index(d):
    F={}
    for i in range(len(d)//2352):
        if struct.unpack_from('<I',d,i*2352+24)[0]==0x80010160: k,t,f=struct.unpack_from('<2HI',d,i*2352+28);F.setdefault(f,[]).append(i)
    return F
def ink(L,y,x,px,lh=17,S=4,w=W,h=H):
    f=ImageFont.truetype(NG,px*S);im=Image.new('L',(w*S,h*S));d=ImageDraw.Draw(im);wd=max(f.getlength(l) for l in L);x0=(w*S-wd)/2 if x is None else x*S
    assert wd<=300*S,(L,wd/S)
    for k,l in enumerate(L): d.text((x0,(y-1+k*lh)*S),l,font=f,fill=255)
    return np.asarray(im.resize((w,h),Image.BOX),'f4')/255
def frames(fr):
    Lm=fr.max(3).astype(int);out={}
    lev=lambda f,y0,y1:np.sort(Lm[f,y0:y1,40:300].ravel())[-30:].mean()
    cut=[]
    for (r0,r1),en,y0,y1,L,y,x,px in CU:
        v={f:lev(f,y0,y1) for f in range(max(r0-3,0),(en[1] if en else r1)+1)}
        a=r0;b=(min(range(*en),key=lambda f:v[f]) if en else r1)
        if cut and cut[-1]>=a: a=cut[-1]+1
        cut.append(b);mx=max(v[f] for f in range(a,b+1));A=ink(L,y,x,px);n=0;peak=250 if mx>100 else 0
        for f in range(a,b+1):
            t=v[f]/mx
            if v[f]<12: continue
            g=fr[f].astype('f4').copy();g[y0:y1]=0;c=mx if mx>100 else 235
            g=np.clip(g+(A*t*min(c,250))[...,None],0,255);out[f]=g.astype('u1');n+=1
        print(L[0],a,b,'프레임',n,'최대',int(mx))
    # 회사 이름(교차 넘김 포함)
    A=ink(['© 페트로루브 인터내셔널 주식회사'],108,None,17)
    for f in range(1188,1233):
        o=fr[f].astype('f4');m=O=None
        ref=fr[1205].astype('f4').max(2)/255;w=(ref>.5);core=cv2.erode(w.astype('u1'),np.ones((2,2)))>0
        ring=(cv2.dilate(w.astype('u1'),np.ones((9,9)))>0)&(cv2.dilate(w.astype('u1'),np.ones((5,5)))==0)
        t=float(np.percentile(o.max(2)[core],50)-np.percentile(o.max(2)[ring],50))/250
        # 배경이 남은 겹침 프레임: 글자 자리만 메움
        t=min(1,max(0,t))
        if f in COMP: t=COMP[f]
        if t<.03: continue
        mk=(cv2.dilate(w.astype('u1'),np.ones((5,5)))*255).astype('u1');g=cv2.inpaint(fr[f],mk,4,cv2.INPAINT_TELEA).astype('f4') if t<.97 else np.zeros_like(o)
        out[f]=np.clip(g*(1-A[...,None]*t)+252*(A*t)[...,None],0,255).astype('u1')
    # 로고 확대 화면의 작은 제목
    box={}
    for f in range(1509,1541):
        c=fr[f].astype(int);m=(c[...,0]>120)&(c[...,1]>120)&(c[...,2]>60)&(abs(c[...,0]-c[...,1])<40);m[:142]&=f<1519;m[:,:80]&=f<1519;m[:,240:]&=f<1519
        ys=np.flatnonzero(m.any(1));e=ys[-1];s=e
        while m[max(0,s-3):s].any() and e-s<24: s-=1
        xs=np.flatnonzero(m[s:e+1].any(0));box[f]=(s,e,int(xs[0]),int(xs[-1]))
    print({f:box[f] for f in (1509,1510,1512,1515,1518,1520,1521,1522,1530,1540)})
    F=np.arange(1511,1521);sc=np.array([(box[f][3]-box[f][2]+1)/112 for f in F]);bot=np.array([box[f][1] for f in F],float)
    ps=np.polyfit(F,sc,2);pb=np.polyfit(sc,bot,1)
    f0=ImageFont.truetype(NG,120);t='아일톤 세나 카트 듀얼';wd=f0.getlength(t);T=Image.new('L',(int(wd)+20,150));ImageDraw.Draw(T).text((10,0),t,font=f0,fill=255);T=np.asarray(T);yy=np.flatnonzero(T.max(1));xx=np.flatnonzero(T.max(0));T=T[yy[0]:yy[-1]+1,xx[0]:xx[-1]+1]
    for f in range(1499,1600):
        if f<1522: s=float(np.polyval(ps,f)) if f<1511 else (box[f][3]-box[f][2]+1)/112;b=float(np.polyval(pb,s)) if f<1511 else box[f][1]
        else: s=(box[1540][3]-box[1540][2]+1)/112;b=box[1540][1]
        y0=int(b-7*s);y1=min(H,int(b+2+s));o=fr[f].astype('f4');q=o[max(0,y0):y1];
        if y0>=H: continue
        lv=np.sort(q.max(2).ravel())[-60:].mean() if q.size else 0;tt=min(1,lv/245)
        if tt<.05: continue
        g=o.copy()
        for r in range(max(0,y0),y1): g[r]=np.percentile(o[r],20,axis=0)
        w1=104*s;h1=w1*T.shape[0]/T.shape[1];M=np.array([[w1/T.shape[1],0,160-w1/2],[0,h1/T.shape[0],b-h1+1]],'f4');K=4;M2=M*K;a=cv2.warpAffine(cv2.GaussianBlur(T,(0,0),max(.1,T.shape[0]/h1/K/2)),M2,(W*K,H*K),flags=cv2.INTER_LINEAR);a=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA).astype('f4')/255
        out[f]=np.clip(g*(1-a[...,None])+np.array((255,255,170),'f4')*(a*tt)[...,None],0,255).astype('u1')
    return out
COMP={1188:.2,1189:.45,1190:.7,1230:.8,1231:.5,1232:.2}
def main():
    src='work/k2.str';d=bytearray(open(src,'rb').read());F=index(d);fr=np.load('work/k2.npy');out=frames(fr);fs=sorted(out);np.savez('work/mv/out.npz',f=fs,a=np.stack([out[f] for f in fs]))
    S=[1181,1183,1185,1187,1188,1189,1190,1191,1228,1229,1230,1231,1232,1233,1500,1502,1504,1506,1508,1509,1510,1512,1514,1516,1518,1519,1520,1521,1522,1523,1524,1526,1530,1560,1590,1594];S=[f for f in S if f in out];sh=Image.new('RGB',(8*240,6*180))
    for k,f in enumerate(S): sh.paste(Image.fromarray(out[f]).resize((240,180)),(k%8*240,k//8*180))
    sh.save('work/v1.png');print(S);print('바꿀 프레임',len(fs))
    if len(sys.argv)>1 and sys.argv[1]=='pv': return
    N=8;parts=[fs[i::1][k*len(fs)//N if False else 0:] for k in ()];cs=np.array_split(np.arange(len(fs)),N)
    maxw=max(struct.unpack_from('<H',d,S[0]*2352+44)[0] for S in F.values())
    def job(p):
        ids=cs[p];tmp=f'work/mv/p{p}';q=subprocess.Popen([FF,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','320x240','-r','15','-i','-','-c:v','ffv1','-pix_fmt','bgr0',tmp+'.avi'],stdin=subprocess.PIPE)
        for i in list(ids)+[ids[-1]]*2: q.stdin.write(out[fs[i]].tobytes()*4)
        q.stdin.close();q.wait();R={}
        for ns in sorted({len(F[fs[i]+1]) for i in ids}):
            for r in (1,.85,.7,.55):
                sz=int(ns*2016*r)//16*16;subprocess.run([ENC,'-q','-t','sbs','-v','v2','-s','320x240','-a',str(sz),tmp+'.avi',tmp+'.sbs'],check=True);b=open(tmp+'.sbs','rb').read()
                for k,i in enumerate(ids):
                    if len(F[fs[i]+1])!=ns or fs[i] in R: continue
                    z=b[(4*k+2)*sz:(4*k+3)*sz]
                    if struct.unpack_from('<H',z)[0]<=maxw: R[fs[i]]=z.ljust(ns*2016,b'\0')
        os.remove(tmp+'.avi');os.remove(tmp+'.sbs');return R
    with ThreadPoolExecutor(8) as ex: R={k:v for r in ex.map(job,range(N)) for k,v in r.items()}
    assert len(R)==len(fs),[(f,len(F[f+1])) for f in fs if f not in R]
    for f,q in R.items():
        hw,mg,qs,ver=struct.unpack_from('<4H',q);assert mg==0x3800 and ver==2;e=len(q.rstrip(b'\0'));z=min(len(q),(e+7)//4*4)
        for j,i in enumerate(F[f+1]):
            o=i*2352+24;assert struct.unpack_from('<H',d,o+4)[0]==j;struct.pack_into('<I',d,o+12,z);d[o+20:o+28]=q[:8];d[o+32:o+2048]=q[j*2016:j*2016+2016].ljust(2016,b'\0')
    open('work/mv/k2_kr.str','wb').write(d);g=dec('work/mv/k2_kr.str');assert len(g)==len(fr)
    ps=[10*np.log10(65025/max(.01,((g[f].astype('f4')-out[f])**2).mean())) for f in fs];same=all((g[i]==fr[i]).all() for i in range(len(fr)) if i not in out)
    print('화질 최저 %.1f 평균 %.1f'%(min(ps),np.mean(ps)),[fs[i] for i in np.argsort(ps)[:6]],'나머지 같음',same,'코드 수 원본 최대',maxw)
if __name__=='__main__': main()
