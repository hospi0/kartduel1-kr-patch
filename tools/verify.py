# 만든 이미지 되읽기: 훅 흉내(unicorn) + 상점·메시지·지역 이름을 게임 글꼴로 그려 보기 + 남은 가나 검사
import sys,struct,hashlib,numpy as np;sys.path.insert(0,'tools');import psx,tim
from PIL import Image
from unicorn import *;from unicorn.mips_const import *
import build as B
d=psx.Disc('build/kr.bin');E=d.get(B.EXE);FB=d.get(B.FONTF);u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN);u.mem_map(0,0x200000)
wr=lambda a,b:u.mem_write(a&0x1fffff,bytes(b))
import capstone
md=capstone.Cs(capstone.CS_ARCH_MIPS,capstone.CS_MODE_MIPS32|capstone.CS_MODE_LITTLE_ENDIAN);c,h1,h2=B.code(0);c=E[B.F(B.CODE):B.F(B.CEND)]
if 'asm' in sys.argv:
    for i in md.disasm(c[20:],B.CODE+20): print(hex(i.address),i.mnemonic,i.op_str)
wr2=lambda a,b:u.mem_write(a&0x1fffff,bytes(b));wr2(0x80010000,E[0x800:]);wr2(0x80100000,FB)
log=[]
def stop(uc,a,s,x):
    a=a&0x1fffff|0x80000000
    if a in (0x8003F958,0x800403AC,0x80040C70,0x80063CE8):
        a0=uc.reg_read(UC_MIPS_REG_A0);log.append((hex(a),bytes(uc.mem_read(a0&0x1fffff,18)) if a==0x800403AC else hex(a0)))
        if a==0x800403AC: uc.reg_write(UC_MIPS_REG_V0,RET[0])
        if a==0x80063CE8: uc.reg_write(UC_MIPS_REG_V0,0xBFC00000)
        uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA))
u.hook_add(UC_HOOK_CODE,stop)
def run(a,a0,end):
    u.reg_write(UC_MIPS_REG_SP,0x801FFF00);u.reg_write(UC_MIPS_REG_A0,a0);u.reg_write(UC_MIPS_REG_RA,end);u.emu_start(a,end,count=2000000);return u.reg_read(UC_MIPS_REG_V0)
RET=[0]
u.reg_write(UC_MIPS_REG_SP,0x801FFF00);run(B.LOAD,0x80010a6c,B.LOAD+8);print('적재 실패 갈래',log,hex(u.reg_read(UC_MIPS_REG_SP)));log.clear()
RET=[0x80100000];run(B.LOAD,0x80010a6c,B.LOAD+8);print('적재 갈래',log,hex(u.reg_read(UC_MIPS_REG_SP)));log.clear()
n=0x801E7200;b=bytes(u.mem_read(n&0x1fffff,len(FB)));k=len(FB.rstrip(b'\0'));print('복사 같음',b[:k]==FB[:k],'끝',hex(n+k))
gc={}
def glyph(cc):
    if cc not in gc:
        wr2(0x801FE000,cc);v=run(0x80063650,0x801FE000,0x80170000);gc[cc]=v
    return gc[cc]
import functools
from PIL import ImageDraw,ImageFont
JF=ImageFont.truetype('C:/Windows/Fonts/msgothic.ttc',15)
@functools.lru_cache(None)
def bmp(cc):
    v=glyph(cc)
    if v==0xBFC00000:
        im=Image.new('1',(16,15));ImageDraw.Draw(im).text((0,0),cc.decode('cp932'),1,font=JF);return np.array(im)
    q=np.frombuffer(u.mem_read(v&0x1fffff,30),'u1').reshape(15,2);return np.unpackbits(q,axis=1)>0
def draw(L,w=320):
    I=np.zeros((len(L)*18+4,w),bool)
    for r,(x,s) in enumerate(L):
        for i in range(0,len(s),2):
            if s[i]==0 or x+16>w: break
            I[r*18+2:r*18+17,x:x+15]|=bmp(bytes(s[i:i+2]))[:,:15];x+=16
    return Image.fromarray((I*255).astype('u1'))
cs=lambda a,b=E,o=0:b[a:a+40].split(b'\0')[0]
S=d.get(B.SHOP);P=[]
for i in map(int,(sys.argv[1] if len(sys.argv)>1 and sys.argv[1][0].isdigit() else '0,1,4,96,131,191,200,202').split(',')): P.append(draw([(16 if k==0 else 64,S[i*364+4+k*40:i*364+44+k*40]) for k in range(9)]))
im=Image.new('L',(1300,340),90)
for i,p in enumerate(P): im.paste(p,(i%4*324,i//4*170))
im.resize((1950,510)).save('work/v1.png') if 0 else im.save('work/v1.png')
O=[int(l.split('|')[0],16) for l in open('data/msg_kr.txt',encoding='utf-8')];M=[draw([(8,cs(o)) for o in O[k:k+17]]) for k in (0,17)]
pt=struct.unpack_from('<45I',E,B.F(B.TAB));N=[bytes(u.mem_read(p&0x1fffff,24)).split(b'\0')[0] for p in pt];M+=[draw([(8,x) for x in N[k:k+15]],150) for k in (0,15,30)]
im=Image.new('L',(1120,320),90);x=0
for m in M: im.paste(m,(x,0));x+=m.width+4
im.save('work/v2.png')
# 전수: 상점 모든 글자 코드가 글꼴에 있고 빈 글자 아님, 가나·한자 남은 곳
bad=[];jp=[]
for i in range(203):
    for k in range(9):
        s=S[i*364+4+k*40:i*364+44+k*40].split(b'\0')[0]
        for j in range(0,len(s),2):
            c=s[j:j+2]
            if c[0]>=0xF0:
                if not bmp(c).any(): bad.append((i,k,c))
            elif c.decode('cp932')>='ぁ' and c.decode('cp932')<'\uff00': jp.append((i,k,s))
print('빈 글자',bad,'남은 일문',len(jp),jp[:3])
