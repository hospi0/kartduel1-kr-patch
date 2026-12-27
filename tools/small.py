# 대사·옵션·성적표·지역 그림. 결과: {(파일, 번호): 그림 배열}
import sys,numpy as np;sys.path.insert(0,'tools');import psx,tim,canvas,draw
C='KART1/CNV/'
class Img:
    def __init__(s,d,f,i=0):
        s.f,s.i=f,i;s.t=tim.scan(d.get(C+f))[i];s.cv=canvas.Canvas([s.t]);s.I=s.cv.I;s.O=s.cv.O;s.p=tim.c15(s.t['cl'].reshape(-1)[:256 if s.t['bpp']==8 else 16]).astype(int);s.over=[]
    def ix(s,c): return int(np.abs(s.p-np.array(c)).sum(1).argmin())
    def line(s,rc,t,x=None,n=11,bg=None,ol=None,al='l',dy=0,color=None,gap=0,lim=None,fill=True):
        # rc 안의 원문을 지우고, 줄마다 원문이 쓰던 색을 그대로 써서 한글을 쓴다
        x0,y0,x1,y1=rc;R=s.O[y0:y1,x0:x1]
        if bg is None: bg=int(np.bincount(R.ravel()).argmax())
        if ol is None: q=R.ravel();q=q[q!=bg];l=s.p[q].sum(1);q=q[l<120];ol=int(np.bincount(q).argmax()) if len(q) else s.ix((8,8,8))
        G=[]
        for r in R:
            q=r[(r!=bg)&(r!=ol)];q=q[s.p[q].sum(1)>=120] if len(q) else q;G.append(int(np.bincount(q).argmax()) if len(q) else -1)
        g0=[v for v in G if v>=0];
        for k in range(len(G)):
            if G[k]<0: G[k]=(g0[0] if k<len(G)/2 else g0[-1])
        if fill: s.I[y0:y1,x0:x1]=bg
        r=draw.runs(t);w=draw.width(r,n);x=x0+1 if x is None else x
        if al=='c': x=(x0+x1-w)//2
        if al=='r': x=x1-1-w
        s.stamp(r,x,y0+dy,n,lambda yy,k:color[k] if color and k in color else G[min(max(yy-y0,0),len(G)-1)],ol)
        lim=lim or x1
        if x+w>lim: s.over.append((s.f,s.i,t,x+w-lim))
    def stamp(s,r,x,y,n,col,ol):
        H,W=s.I.shape;M={};sk=getattr(s,'skip',9999)   # skip = 게임이 안 그리는 칸: 글자가 걸치면 한 칸 건너 씀
        for i,(c,k) in enumerate(r):
            if c!=' ':
                for a,b in zip(*np.nonzero(draw.glyph(c,n))): M[(y+a-1,int(x+b))]=k
            x+=draw.adv(c,n,r[i+1][0] if i+1<len(r) else '',r[i-1][0] if i else '')
        if ol is not None:
            for (a,b) in M:
                for q in (-1,0,1):
                    for w in (-1,0,1):
                        if 0<=a+q<H and 0<=b+w<W and (a+q,b+w) not in M: s.I[a+q,min(W-1,b+w+(b+w>=sk))]=ol
        for (a,b),k in M.items():
            if 0<=a<H and 0<=b<W-(b>=sk): s.I[a,b+(b>=sk)]=col(a,k)
            else: s.over.append((s.f,s.i,'밖',a,b))
D={}
D['S_DEMO/SDEMO_F1.TIM']=(0,['야아,안녕.','네 주행은 잘 봤어.','솜씨가 훌륭하던걸.','전 레이스 우승이라니','나도 깜짝 놀랐어.','우선 축하해!','네 주행을 보니 설레서','나도 달리고 싶어졌어.','어때,나랑 한판 붙어','보지 않을래?'])
F2=['야아,안녕.','또 만났네……','여전히 훌륭한 주행을','하고 있구나.','이렇게 또 너를 만나서 난','정말 기뻐!','어때,나랑 또 승부해','주지 않을래?']
D['S_DEMO/SDEMO_F2.TIM']=(0,F2);D['S_DEMO/K_SEN1.TIM']=(0,F2)
D['VS_END1/SENNA2.TIM']=(0,['야아,내가 졌어!','넌 정말 빠른 레이서구나.','네가 꼭 받아 줬으면 하는','물건이 있어.','이건 내가 타던 카트인데','선물로 줄게.','꼭 타 봤으면 좋겠어.','야아,내가 졌어!','넌 정말 빠른 레이서구나.','무척 즐거운 레이스를','하게 해 줬어.','언젠가 또 나랑 승부해','주지 않을래?','다음엔 지지 않을 거야!'])
D['VS_END1/SENNA1.TIM']=(0,['이번엔 내가 이겼네.','하지만 언젠가 네가 이길 때도','올 거야.','그러니 자신을 믿고 또','도전해 줬으면 해.','언제든 상대가 되어 줄게!','','대단한데,축하해!!','전 코스,전 클래스에서 네','타임이 베스트 랩이야!','넌 굉장한 카트 레이서구나.','정말 놀랐어!','이건 내가 주는 스페셜','선물이야!'])
def dialogs(d,R):
    for f,(i,L) in D.items():
        m=Img(d,f,i);bk=int(m.O[0,200])
        for k,t in enumerate(L):
            if t: m.line((0,16*k,190,16*k+15),t,x=1,bg=bk,dy=2)
        R.append(m)
    m=Img(d,'C_UP/C_UP.TIM')
    A=['대충 넘기지 말고','전부 체크하는 거야.','적당히 하려는 마음을','신념으로 억누른다.','그게 바로 용기야!'];B=['레이스에 필요한 것은','완벽한 피지컬','트레이닝이야.','에너지를 한계까지','불태우는 거야!']
    for k in range(5):
        m.line((0,16*k,190,16*k+(16 if k<4 else 15)),A[k],x=1,n=14,bg=3,ol=2);y=89+16*k;m.line((0,y,190,y+16),B[k],x=1,n=14,bg=3,ol=2,dy=1)
    R.append(m)
    m=Img(d,'CARCHOIS/CAR3.TIM')
    for k,t in enumerate(['배기량 82cc 엔진을 탑재해','각지에서 렌털 카트로도','쓰이는 초보자용 카트.','']):
        y=25+14*k
        if t: m.line((0,y,190,y+14),t,x=1,bg=3,ol=2,dy=1)
        else: m.I[y:y+15,0:190]=3
    R.append(m)
def option(d,R):
    f='OPTION/OPTION.DT';m=Img(d,f,2)
    for y,t in ((10,'저장하고 게임을 종료합니다.'),(90,'저장 중에는 메모리 카드를'),(106,'절대로 뽑거나 꽂지 말아'),(122,'주세요.'),(178,'모든 데이터를 덮어써 저장하고'),(195,'게임을 종료합니다.')): m.line((8,y,199,y+15),t,x=12,bg=0x15,ol=0x14,dy=1)
    R.append(m);m=Img(d,f,5);W=int(m.O[33:40,16:60].min())
    for y,t,x in ((8,'비틀기 각도',16),(29,'위아래로 골라',16),(44,'A버튼',16),(112,'0위치 조정',16),(131,'비트는 부분을',16),(147,'똑바로 하고',16),(163,'A버튼',16)): m.line((14,y,92,y+15),t,x=x,bg=0x1e,ol=0x1a,dy=1)
    for y,t in ((208,'비틀기 각도'),(225,'유격')): m.line((0,y,63,y+14),t,x=0,bg=0x1e,ol=0x1a,dy=1,lim=64)
    R.append(m);m=Img(d,f,6);b=int(np.bincount(m.O[26:90,8:14].ravel()).argmax());q=m.O[8:24,8:96];l=m.p[q.ravel()].sum(1);o=[v for v in q.ravel() if v!=b and m.p[v].sum()<120];o=int(np.bincount(o).argmax()) if o else b
    yl=m.ix((255,255,0))
    for z,a in ((0,'몸 쪽을 향해'),(104,'바깥쪽을 향해')):
        for y,t in ((9,'최대 비틀기 조정'),(28,a),(45,'끝까지 완전히'),(62,'비틀고 {y:A버튼}')):
            m.line((8,y+z,96,y+z+15),t,x=9 if y==9 else 14,bg=b,ol=o,dy=1,color={'y':yl,'w':m.ix((255,255,255))} if y>9 else None,lim=112)
    R.append(m)
GP='''1984 브라질:리우데자네이루 남아프리카:카얄라미 벨기에:졸더 산마리노:이몰라 프랑스:디종 모나코:몬테카를로 캐나다:몬트리올 디트로이트:디트로이트 댈러스:댈러스 영국:브랜즈해치 독일:호켄하임 오스트리아:외스터라이히링 네덜란드:잔드보르트 이탈리아:몬차 유럽:뉘르부르크링 포르투갈:에스토릴
1985 브라질:리우데자네이루 포르투갈:에스토릴 산마리노:이몰라 모나코:몬테카를로 캐나다:몬트리올 디트로이트:디트로이트 프랑스:폴리카르 영국:실버스톤 독일:뉘르부르크링 오스트리아:외스터라이히링 네덜란드:잔드보르트 이탈리아:몬차 벨기에:스파_프랑코르샹 유럽:브랜즈해치 남아프리카:카얄라미 호주:애들레이드
1986 브라질:리우데자네이루 스페인:헤레스 산마리노:이몰라 모나코:몬테카를로 벨기에:스파_프랑코르샹 캐나다:몬트리올 디트로이트:디트로이트 프랑스:폴리카르 영국:브랜즈해치 독일:호켄하임 헝가리:헝가로링 오스트리아:외스터라이히링 이탈리아:몬차 포르투갈:에스토릴 멕시코:멕시코시티 호주:애들레이드
1987 브라질:리우데자네이루 산마리노:이몰라 벨기에:스파_프랑코르샹 모나코:몬테카를로 디트로이트:디트로이트 프랑스:폴리카르 영국:실버스톤 독일:호켄하임 헝가리:헝가로링 오스트리아:외스터라이히링 이탈리아:몬차 포르투갈:에스토릴 스페인:헤레스 멕시코:멕시코시티 일본:스즈카 호주:애들레이드
1988 브라질:리우데자네이루 산마리노:이몰라 모나코:몬테카를로 멕시코:멕시코시티 캐나다:몬트리올 디트로이트:디트로이트 프랑스:폴리카르 영국:실버스톤 독일:호켄하임 헝가리:헝가로링 벨기에:스파_프랑코르샹 이탈리아:몬차 포르투갈:에스토릴 스페인:헤레스 일본:스즈카 호주:애들레이드
1989 브라질:리우데자네이루 산마리노:이몰라 모나코:몬테카를로 멕시코:멕시코시티 미국:피닉스 캐나다:몬트리올 프랑스:폴리카르 영국:실버스톤 독일:호켄하임 헝가리:헝가로링 벨기에:스파_프랑코르샹 이탈리아:몬차 포르투갈:에스토릴 스페인:헤레스 일본:스즈카 호주:애들레이드
1990 미국:피닉스 브라질:인테르라고스 산마리노:이몰라 모나코:몬테카를로 캐나다:몬트리올 멕시코:멕시코시티 프랑스:폴리카르 영국:실버스톤 독일:호켄하임 헝가리:헝가로링 벨기에:스파_프랑코르샹 이탈리아:몬차 포르투갈:에스토릴 스페인:헤레스 일본:스즈카 호주:애들레이드
1991 미국:피닉스 브라질:인테르라고스 산마리노:이몰라 모나코:몬테카를로 캐나다:몬트리올 멕시코:멕시코시티 프랑스:마니쿠르 영국:실버스톤 독일:호켄하임 헝가리:헝가로링 벨기에:스파_프랑코르샹 이탈리아:몬차 포르투갈:에스토릴 스페인:바르셀로나 일본:스즈카 호주:애들레이드
1992 남아프리카:카얄라미 멕시코:멕시코시티 브라질:인테르라고스 스페인:바르셀로나 산마리노:이몰라 모나코:몬테카를로 캐나다:몬트리올 프랑스:마니쿠르 영국:실버스톤 독일:호켄하임 헝가리:헝가로링 벨기에:스파_프랑코르샹 이탈리아:몬차 포르투갈:에스토릴 일본:스즈카 호주:애들레이드
1993 남아프리카:카얄라미 브라질:인테르라고스 유럽:도닝턴 산마리노:이몰라 스페인:바르셀로나 모나코:몬테카를로 캐나다:몬트리올 프랑스:마니쿠르 영국:실버스톤 독일:호켄하임 헝가리:헝가로링 벨기에:스파_프랑코르샹 이탈리아:몬차 포르투갈:에스토릴 일본:스즈카 호주:애들레이드
1994 브라질:인테르라고스 퍼시픽:아이다 산마리노:이몰라'''
PT={1984:'9위(13',1985:'4위(38',1986:'4위(55',1987:'3위(57',1988:'챔피언(94',1989:'2위(60',1990:'챔피언(78',1991:'챔피언(96',1992:'4위(50',1993:'2위(73'}
DQ={(1987,15),(1988,0),(1989,14)}
def restore(m,rc,step=24,ys=None):
    # 글자(흰 0번·어두운 테두리) 자리를 같은 칸의 다른 행 무늬로 메움
    x0,y0,x1,y1=rc;wh=m.ix((255,255,255));O=m.O;T=(O==wh);H,W=O.shape
    near=np.zeros_like(T)
    for a in(-1,0,1):
        for b in(-1,0,1): near|=np.roll(np.roll(T,a,0),b,1)
    for y in range(y0,y1):
        for x in range(x0,x1):
            if not near[y,x]: continue
            v=None
            for k in range(1,17):
                for sg in (1,-1):
                    q=y+sg*k*step
                    if ys[0]<=q<ys[1] and not near[q,x]: v=O[q,x];break
                if v is not None: break
            if v is None:
                for k in range(1,60):
                    for q in (x+k,x-k):
                        if x0-6<=q<x1+6 and 0<=q<W and not near[y,q]: v=O[y,q];break
                    if v is not None: break
            m.I[y,x]=v
def record(d,R):
    for l in GP.split('\n'):
        a=l.split();y=int(a[0]);f='RECORD/1994.TIM' if y==1994 else f'RECORD/P{1 if y<1988 else 2 if y<1991 else 3}/{y}.TIM';m=Img(d,f);m.skip=255;dx=-1 if y==1994 else (4 if y==1992 else 0);n=len(a)-1
        W=m.ix((255,255,255));K=m.ix((8,8,8));col=lambda yy,k:W;rng=(72,72+24*n);Y0=79
        def put(t,x,yy,fn=11,x1=None,al='l'):
            r=draw.runs(t);w=draw.width(r,fn)
            if al=='c': x=(x+x1-w)//2
            if al=='r': x=x1-w
            m.stamp(r,x,yy,fn,col,K)
            if x1 and x+w>x1: m.over.append((f,t,x+w-x1))
        restore(m,(20,53,304,70),24,(48,72+24*n))
        for t,x,x1 in (('개최일',20,60),('GP명',96,132),('개최지',173,211),('예선',243,267),('결승',279,303)): put(t,x+dx if x<240 else x+min(dx,0),55,11,(x1+dx) if x<240 else x1+min(dx,0),'c')
        for k,e in enumerate(a[1:]):
            g,c=e.split(':');yy=Y0+24*k;restore(m,(79,yy-2,239,yy+15),24,rng);gx=88+min(dx,0) if y!=1992 or k<6 else 80
            put(g,gx,yy,11,162);put(c.replace('_',' '),167+min(dx,0),yy+1,9,241)
            if (y,k) in DQ: restore(m,(276,yy-2,306,yy+15),24,rng);put('실격',278,yy,11,304,'r')
        if y==1984:
            restore(m,(241,Y0+72-2,306,Y0+72+15),24,rng);put('예선 탈락',243,Y0+72,11,303,'c')
            restore(m,(241,Y0+24*13-2,306,Y0+24*13+15),24,rng);put('미출전',243,Y0+24*13,11,303,'c')
        if y!=1994:
            bot=np.flatnonzero((m.O[455:]==W).sum(1)>3)+455;b0,b1=int(bot.min()),int(bot.max())
            restore(m,(12,b0-2,300,b1+3),999,(0,0));put('F1 세계 선수권 '+PT[y]+'포인트)',16,b0,11,300)
        R.append(m)
    m=Img(d,'RECORD/TOTAL.TIM');W=m.ix((255,255,255));K=m.ix((8,8,8))
    for k,(a,b) in enumerate((('출전 횟수','161회(역대 11위)'),('월드 챔피언 획득 수','3회(역대 3위)'),('우승 횟수','41회(역대 2위)'),('폴 포지션 획득 수','65회(역대 1위)'),('패스티스트 랩 기록 수','19회(역대 8위)'))):
        y=54+28*k;restore(m,(14,y-2,308,y+15),28,(50,190));m.stamp(draw.runs(a),20,y,11,lambda q,_:W,K);r=draw.runs(b);m.stamp(r,300-draw.width(r,11),y,11,lambda q,_:W,K)
    R.append(m)
def shop(d,R):
    m=Img(d,'YAMAHA/SHOP.DT',3)
    for y,t in ((57,'주소'),(177,'영업'),(201,'휴무')):
        q=m.O[y:y+17,14:50];c=[v for v in q.ravel() if m.p[v][0]>200 and m.p[v][2]<120];c=int(np.bincount(c).argmax())
        m.I[y-1:y+18,12:52]=m.O[y-1:y+18,72:112];m.stamp(draw.runs(t),17,y+1,14,lambda a,k,c=c:c,m.ix((8,8,8)))
    R.append(m)
def tiku(d,R):
    import cv2
    from PIL import Image,ImageDraw,ImageFont
    m=Img(d,'YAMAHA/TIKU.DT',0);n=Img(d,'YAMAHA/TIKU.DT',1);q=Img(d,'YAMAHA/TIKU.DT',2)
    A=['홋카이도','토호쿠','도쿄','츄부','칸사이','츄고쿠','시코쿠','큐슈']
    B=['홋카이도|','아오모리 아키타 이와테 미야기|후쿠시마 야마가타','이바라키 토치기 군마 사이타마|치바 도쿄 카나가와 야마나시 나가노 니이가타','시즈오카 아이치 기후|미에 후쿠이 이시카와 토야마','시가 쿄토 나라|오사카 와카야마 효고','히로시마 야마구치 오카야마|돗토리 시마네','카가와 토쿠시마|에히메 코치','후쿠오카 나가사키 쿠마모토|오이타 카고시마 미야자키']
    F=ImageFont.truetype('C:/claude/utils/font/nanum-gothic/'+[x for x in __import__('os').listdir('C:/claude/utils/font/nanum-gothic') if 'ExtraBold' in x or 'Bold' in x][0],19)
    for k in range(8):
        y=24*k;g=[]
        for r in m.O[y:y+24,0:103]:
            e=r[(r>=1)&(r<=10)];g.append(int(np.bincount(e).argmax()) if len(e) else 0)
        lo=[v for v in g if v];
        for i in range(24):
            if not g[i]: g[i]=lo[0] if i<12 else lo[-1]
        m.I[y:y+24,:]=13;im=Image.new('L',(110,24));ImageDraw.Draw(im).text((0,0),A[k],255,font=F);a=np.array(im)>110;yy=np.flatnonzero(a.any(1));a=np.roll(a,3-yy[0],0);xx=np.flatnonzero(a.any(0));a=np.roll(a,1-xx[0],1);w=xx[-1]-xx[0]+1
        r=draw.runs('지구');zx=w+4
        for i,(c,_) in enumerate(r):
            G=draw.glyph(c,11)
            for p,s_ in zip(*np.nonzero(G)): a[p+9,zx+s_]=True
            zx+=12
        if zx>104: m.over.append(('지구',A[k],zx))
        o=cv2.dilate(a.astype('u1'),np.ones((3,3)))>0;o&=~a
        for p,s_ in zip(*np.nonzero(o)): m.I[y+p,s_]=12
        for p,s_ in zip(*np.nonzero(a)): m.I[y+p,s_]=g[p]
        n.I[y:y+24,:]=3;L,Q=B[k].split('|')
        for M,t,x,W,K,lim in ((m,L,105,0,12,255),(n,Q,2,0,2,255)):
            gp=7
            while x+sum(draw.width(draw.runs(w_),9)+gp for w_ in t.split())-gp>lim-1 and gp>4: gp-=1   # 255칸은 안 그려짐
            for w_ in t.split():
                r=draw.runs(w_);M.stamp(r,x,y+4,9,lambda a_,k_,W=W:W,K);x+=draw.width(r,9)+gp
            if x-gp>lim-1: M.over.append((M.f,M.i,t,x-gp-lim))
        # 점포
    for k in range(8):
        y=24*k%80
    for y in range(0,80):pass
    return m,n,q
def all_(d):
    import deco
    R=[];dialogs(d,R);option(d,R);record(d,R);deco.total(R[-1]);shop(d,R);t=tiku(d,R);deco.tiku2(t[2]);R+=t;return R
if __name__=='__main__':
    from PIL import Image
    d=psx.Disc();R=all_(d)
    for m in R:
        for o in m.over: print(o)
        a=np.hstack([m.p[m.O],m.p[m.I]]).astype('u1');Image.fromarray(a).resize((a.shape[1]*3,a.shape[0]*3),0).save('미리보기/'+m.f.replace('/','_')+f'_{m.i}.png')
