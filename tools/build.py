# 1편 트랙 1 한글판 만들기 → build/kr.bin (원본은 읽기만). python tools/build.py [null=무변경 왕복 검사]
import sys,os,struct,hashlib,numpy as np;sys.path.insert(0,'tools')
import psx,tim,canvas,draw;from form1 import fix
ORG='17d5857e309f33fa1e6f95b4d6e90ceb';SHOP='KART1/CNV/YAMAHA/SHOP.DAT';FONTF='KART1/MENU/ENTRY_A.TIM';EXE='SLPS_003.80'
BASE=0x801E7200;CODE=0x800940AC;CEND=0x800941FC;LOAD=0x80037264;GLY=0x80063668;TAB=0x8007E100
PREF='홋카이도 아오모리현 아키타현 이와테현 미야기현 후쿠시마현 야마가타현 이바라키현 토치기현 군마현 사이타마현 치바현 도쿄도 카나가와현 야마나시현 나가노현 니가타현 시즈오카현 아이치현 토야마현 기후현 미에현 후쿠이현 이시카와현 시가현 쿄토부 나라현 오사카부 와카야마현 효고현 히로시마현 야마구치현 오카야마현 톳토리현 시마네현 카가와현 토쿠시마현 에히메현 코치현 후쿠오카현 나가사키현 쿠마모토현 오이타현 카고시마현 미야자키현'.split()
F=lambda a:a-0x80010000+0x800
FW=lambda c:chr(ord(c)+0xFEE0)
class Font:
    def __init__(s):
        s.path='data/charmap.txt';s.k=[l.rstrip('\n') for l in open(s.path,encoding='utf-8')] if os.path.exists(s.path) else [];s.m={c:i for i,c in enumerate(s.k)}
    def code(s,t):
        if t not in s.m: s.m[t]=len(s.k);s.k.append(t)
        i=s.m[t];return bytes((0xF0+i//250,1+i%250))
    def bits(s,t):
        a=np.zeros((15,16),bool)
        if t[0]=='c':
            g=draw.glyph(t[2:],11);ys,xs=np.nonzero(g)
            for p,q in zip(ys,xs): a[p+1,5+q]=1
        elif t[0]=='h':
            for k,c in enumerate(t[2:]):
                if c!=' ':
                    n=11;g=draw.glyph(c,n);ys,xs=np.nonzero(g);w=int(xs.max()-xs.min())+1;x=k*8+(7-w+1)//2-int(xs.min());dy=12-int(ys.max()) if n==9 else 1
                    for p,q in zip(ys,xs): a[p+dy,x+q]=1
        else:
            g=draw.glyph(t[2:],14);ys,xs=np.nonzero(g);dy=-1 if ys.max()<=15 else 14-ys.max()
            for p,q in zip(ys,xs): a[p+dy,q]=1
        return np.packbits(a,axis=1).tobytes()
    def blob(s): # 번호 = (앞-0xF0)*256+뒤
        b=bytearray((0x100*(-(-len(s.k)//250)))*30)
        for i,t in enumerate(s.k): n=(i//250)*256+1+i%250;b[n*30:n*30+30]=s.bits(t)
        return bytes(b)
def enc(ft,t,half=False):
    o=b'';i=0
    while i<len(t):
        c=t[i]
        if half and c.isascii() and c!=' ':
            j=i
            while j<len(t) and t[j].isascii() and t[j]!=' ': j+=1
            r=t[i:j]
            if len(r)==1 and r.isdigit() and i==0: o+=ft.code('c:'+r);i=j;continue
            if len(r)&1: r=' '+r if r[0]=='(' or (r.isdigit() and j<len(t) and t[j]!=' ' and i) else r+' '
            for k in range(0,len(r),2): o+=ft.code('h:'+r[k:k+2])
            i=j;continue
        if c==' ': o+=b'\x81\x40'
        elif '가'<=c<='힣' or c in '.,·': o+=ft.code('g:'+c)
        else: o+=(FW(c) if c.isascii() else c).encode('cp932')
        i+=1
    return o
def wordw(o): return len(o)//2
# --- 기계어
R=dict(zero=0,v0=2,a0=4,t0=8,t1=9,t2=10,t3=11,sp=29,ra=31)
I_=lambda op,rs,rt,im:struct.pack('<I',op<<26|R[rs]<<21|R[rt]<<16|im&0xffff)
J=lambda op,a:struct.pack('<I',op<<26|(a>>2&0x3ffffff))
RT=lambda rs,rt,rd,sh,fn:struct.pack('<I',R[rs]<<21|R[rt]<<16|R[rd]<<11|sh<<6|fn)
NOP=bytes(4);jal=lambda a:J(3,a);jj=lambda a:J(2,a)
lui=lambda r,a:I_(15,'zero',r,(a+0x8000)>>16);lo=lambda r,a:I_(9,r,r,a)
def code(n):
    nm=b'MENU\\ENTRY_A.TIM\0\0\0\0';A=nm[:20]
    a1=CODE+20;o=[I_(9,'sp','sp',-0x20),I_(43,'sp','ra',0x18),I_(43,'sp','a0',0x14),jal(0x8003F958),NOP,lui('a0',CODE),jal(0x800403AC),lo('a0',CODE),None,NOP,
      lui('t1',BASE),lo('t1',BASE),lui('t2',BASE+n),lo('t2',BASE+n)]
    L=len(o);o+=[I_(35,'v0','t3',0),I_(9,'v0','v0',4),I_(43,'t1','t3',0),I_(9,'t1','t1',4),I_(5,'t1','t2',L-(L+4)-1),NOP];S=len(o)
    o+=[I_(35,'sp','a0',0x14),I_(35,'sp','ra',0x18),jj(0x80040C70),I_(9,'sp','sp',0x20)];o[8]=I_(4,'v0','zero',S-9)
    g=a1+len(o)*4;L2=[I_(13,'zero','t0',0xF000),RT('a0','t0','t1',0,0x2B),None,RT('a0','t0','t0',0,0x23),RT('zero','t0','v0',5,0),RT('zero','t0','t0',1,0),RT('v0','t0','v0',0,0x23),lui('t1',BASE),lo('t1',BASE),RT('ra','zero','zero',0,8),RT('v0','t1','v0',0,0x21),jj(0x80063CE8),NOP]
    L2[2]=I_(5,'t1','zero',11-3);b=A+b''.join(o)+b''.join(L2);assert len(b)<=CEND-CODE,len(b);return b.ljust(CEND-CODE,b'\0'),a1,g
class Patch:
    def __init__(s,d): s.d=d;s.b={};s.done={}
    def put(s,f,o,n):
        if f not in s.b: s.b[f]=bytearray(s.d.get(f));s.done[f]=[]
        assert o+len(n)<=len(s.b[f]);assert all(o+len(n)<=a or o>=b for a,b in s.done[f]),(f,hex(o));s.done[f].append((o,o+len(n)));s.b[f][o:o+len(n)]=n
def images(d):
    import pages,small,deco
    for f,ix,cv,P,e in pages.make(d).values():
        for i,t,a in zip(ix,cv.ts,cv.back()): yield pages.Y+f+'.DT',i,t,a
    assert not pages.OV,pages.OV
    for m in small.all_(d):
        assert not m.over,m.over
        yield small.C+m.f,m.i,m.t,m.cv.back()[0]
    for m in deco.all_(d): assert not m.over;yield m.f,m.i,m.t,m.I
def make(d):
    p=Patch(d);ft=Font()
    for f,i,t,a in images(d): 
        n=canvas.pack(a,t['bpp']);assert n!=b'' and len(n)==t['w16']*2*t['img'].shape[0],(f,i,len(n));p.put(f,t['pos'],n)
    # 상점
    S=bytearray(d.get(SHOP));CL=dict(l.rstrip('\n').split('|') for l in open('data/closed_kr.txt',encoding='utf-8'));T=[l.rstrip('\n').split('|') for l in open('data/shop_kr.txt',encoding='utf-8')];T=[t for t in T if len(t)>1];assert len(T)==203
    def cell(i,k,o,mx):
        assert len(o)<=38 and wordw(o)<=mx,(i,k,wordw(o));S[i*364+4+k*40:i*364+44+k*40]=o.ljust(40,b'\0')
    src=lambda i,k:S[i*364+4+k*40:i*364+44+k*40].split(b'\0')[0].decode('cp932')
    for i,t in enumerate(T):
        t+=['']*(4-len(t));cell(i,0,enc(ft,t[0]),19)
        for k,v in ((2,t[1]),(3,t[2]),(4,t[3])):
            if v!='=': 
                assert bool(v) or not src(i,k) or k==3,(i,k,src(i,k));cell(i,k,enc(ft,v,True),16)
        s=src(i,7)
        if 'Ｓ有' in s: q=s.split('Ｓ有')[0].rstrip('　');cell(i,7,q.encode('cp932')+b'\x81\x40'+enc(ft,'S있음'),16)
        s=src(i,8);v=CL[s]
        if v!='=': cell(i,8,enc(ft,v),16)
    p.put(SHOP,0,bytes(S))
    # 실행 파일
    E=d.get(EXE)
    for l in open('data/msg_kr.txt',encoding='utf-8'):
        a,t=l.rstrip('\n').split('|');a=int(a,16);n=len(E[a:].split(b'\0')[0]);o=enc(ft,t);assert len(o)<=n,(t,len(o),n);p.put(EXE,a,o.ljust(n,b'\0'))
    PS=[enc(ft,x) for x in PREF];b=bytearray(ft.blob());b+=bytes(-len(b)%4);ptr=[]
    for x in PS: ptr.append(BASE+len(b));b+=x+b'\0';b+=bytes(-len(b)%4)
    z=d.files[FONTF][1];assert len(b)<=z,(len(b),z);c,h1,h2=code(len(b));p.put(FONTF,0,bytes(b).ljust(z,b'\0'))
    p.put(EXE,F(CODE),c);p.put(EXE,F(TAB),struct.pack('<45I',*ptr))
    # Q&A 첫 쪽(R1_1) 배치표: 원래 오른쪽 조각이 64칸에서 시작해 63칸이 비어 세로줄로 보임 → 다른 쪽과 같은 63 으로
    for a in (0x80080D32,0x80080D4E): assert E[F(a):F(a)+2]==b'\x40\0',hex(a);p.put(EXE,F(a),b'\x3f\0')
    for a,old,new in ((LOAD,0x80040C70,h1),(GLY,0x80063CE8,h2)): assert E[F(a):F(a)+4]==jal(old);p.put(EXE,F(a),jal(new))
    open(ft.path,'w',encoding='utf-8').write(''.join(x+'\n' for x in ft.k));print('글자',len(ft.k),'글꼴 파일',len(b),'/',z,'훅',hex(h1),hex(h2));return p
if __name__=='__main__':
    raw=bytearray(open(psx.P,'rb').read());assert hashlib.md5(raw).hexdigest()==ORG;d=psx.Disc();ns=0
    def wsec(l,data):
        global ns
        o=l*2352;s=bytearray(raw[o:o+2352]);assert not s[18]&0x20,('form2',l)
        if s[24:2072]!=data: s[24:2072]=data;raw[o:o+2352]=fix(s);ns+=1
    if 'null' in sys.argv:
        for n in (EXE,SHOP,FONTF,'KART2.STR'):
            l,z=d.files[n]
            for k in range(0,(z+2047)//2048,max(1,z//2048//200)):
                s=bytearray(raw[(l+k)*2352:(l+k+1)*2352])
                if s[18]&0x20: continue
                assert bytes(fix(bytearray(s)))==bytes(s),(n,k)
        print('무변경 왕복 같음');sys.exit()
    p=make(d)
    for f,b in p.b.items():
        l,z=d.files[f];assert len(b)==z;b=bytes(b)
        for k in range(0,z,2048):
            q=b[k:k+2048]
            if len(q)<2048: q=q+bytes(raw[(l+k//2048)*2352+24+len(q):(l+k//2048)*2352+2072])
            wsec(l+k//2048,q)
    m=open('work/mv/k2_kr.str','rb').read();l=d.files['KART2.STR'][0]
    for k in range(len(m)//2352):
        o=(l+k)*2352;s=m[k*2352:k*2352+2352]
        if raw[o+18]&0x20: assert raw[o:o+2352]==s
        else: assert raw[o:o+24]==s[:24];wsec(l+k,s[24:2072])
    open('build/kr.bin','wb').write(raw);print('바꾼 파일',len(p.b),'섹터',ns,'md5',hashlib.md5(raw).hexdigest())
