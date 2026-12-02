import json,os,sys
from urllib.request import Request,urlopen

E=os.environ["MAKEFUN_ENV_URL"]
FN="abcdefgh"
F0=0x0101010101010101
F7=0x8080808080808080
D=sum(1<<s for s in range(64) if (s+(s>>3))%2==0)
CB=D>>56<<56
CW=D&255
MATE=9000
TOT=int(os.environ.get("TOTNODES","13000000"))

PM=[100+(s>>3)*3-(6 if (s&7)in(0,7) else 0)+(3 if (s&7)in(3,4) else 0) for s in range(64)]
PK=[168-abs(28-(s>>3)*8)//4-abs(28-(s&7)*8)//4 for s in range(64)]

DR=((1,-1),(1,1),(-1,-1),(-1,1))
TQ=[None]*64
TC=[None]*64
AM=[None]*64
for _s in range(64):
	_r=_s>>3;_f=_s&7
	_q=[[],[],[]];_c=[[],[],[]]
	for _dr,_df in DR:
		_r2=_r+_dr;_f2=_f+_df
		if 0<=_r2<8 and 0<=_f2<8:
			_d=_r2*8+_f2
			if _dr>0:_q[0].append((1<<_d,_d))
			else:_q[1].append((1<<_d,_d))
			_q[2].append((1<<_d,_d))
			_r3=_r+2*_dr;_f3=_f+2*_df
			if 0<=_r3<8 and 0<=_f3<8:
				_m=_d;_l=_r3*8+_f3
				_e=(1<<_m,1<<_l,_l)
				if _dr>0:_c[0].append(_e)
				else:_c[1].append(_e)
				_c[2].append(_e)
	AM[_s]=[int(0) for _ in range(3)]
	for _k in range(3):
		for _e in _c[_k]:AM[_s][_k]|=_e[0]
	TQ[_s]=[tuple(_q[0]),tuple(_q[1]),tuple(_q[2])]
	TC[_s]=[tuple(_c[0]),tuple(_c[1]),tuple(_c[2])]

def post(p,b):
	r=Request(E+p,json.dumps(b).encode(),{"content-type":"application/json"})
	return json.load(urlopen(r))

def parse(pos):
	f=pos.split()
	me=mk=op=ok=0
	for i,c in enumerate(f[0]):
		if c==".":continue
		r=i>>2
		b=1<<(r*8+(i&3)*2+(r&1))
		if c=="b":me|=b
		elif c=="B":mk|=b
		elif c=="w":op|=b
		else:ok|=b
	sc=0
	for s in range(64):
		b=1<<s
		if me&b:sc+=PM[s]
		elif mk&b:sc+=PK[s]
		elif op&b:sc-=PM[s^56]
		elif ok&b:sc-=PK[s^56]
	return [me,mk,op,ok,0 if f[1]=="b" else 1,sc]

def msg(m):
	p=m[0]
	return "".join(FN[s&7]+str((s>>3)+1) for s in p)

def tomv(p,s):
	path=[(ord(s[i])-97)+8*(ord(s[i+1])-49) for i in range(0,len(s),2)]
	cm=0
	for i in range(len(path)-1):
		a,b=path[i],path[i+1]
		if abs((a>>3)-(b>>3))==2:cm|=1<<((a+b)//2)
	return (path,cm)

def quiets(mine,king,em,side):
	q=[]
	pl=mine
	while pl:
		b=pl&-pl;pl-=b
		s=b.bit_length()-1
		for tb,ti in TQ[s][2 if king&b else (1 if side else 0)]:
			if tb&em:q.append(([s,ti],0))
	return q

def caps(mine,king,theirs,em,side,cr):
	out=[]
	pl=mine
	while pl:
		b=pl&-pl;pl-=b
		s=b.bit_length()-1
		k=2 if king&b else (1 if side else 0)
		if not (theirs&AM[s][k]):continue
		st=[(b,s,theirs,em,[s],0)]
		while st:
			qb,qi_,qo,qe,path,cm=st.pop()
			t=0
			for mb,lb,li in TC[qi_][k]:
				if qo&mb and qe&lb:
					t=1
					np=path+[li]
					if k<2 and lb&cr:out.append((np,cm|mb))
					else:st.append((lb,li,qo^mb,(qe|qb|mb)&~lb,np,cm|mb))
			if not t and len(path)>1:out.append((path,cm))
	return out

def moves(p):
	me,mk,op,ok,side=p[0],p[1],p[2],p[3],p[4]
	if side:mine,king,theirs,cr=op|ok,ok,me|mk,CW
	else:mine,king,theirs,cr=me|mk,mk,op|ok,CB
	em=D&~(mine|theirs)
	if side:
		if ((mine&(theirs<<9))>>18|(mine&(theirs<<7))>>14)&em:
			c=caps(mine,king,theirs,em,side,cr)
			if c:return c,()
	else:
		if ((mine&(theirs>>9))<<18|(mine&(theirs>>7))<<14)&em:
			c=caps(mine,king,theirs,em,side,cr)
			if c:return c,()
	if ((king&(theirs>>9))<<18|(king&(theirs>>7))<<14|(king&(theirs<<9))>>18|(king&(theirs<<7))>>14)&em:
		c=caps(mine,king,theirs,em,side,cr)
		if c:return c,()
	return (),quiets(mine,king,em,side)

def apply(p,mv):
	me,mk,op,ok,side,sc=p
	path,cm=mv
	x=path[0];z=path[-1]
	a=1<<x;w=1<<z
	if side:
		if op&a:
			op^=a;sc+=PM[x^56]
			if w&CW:ok|=w;sc-=PK[z^56]
			else:op|=w;sc-=PM[z^56]
		else:
			ok^=a;sc+=PK[x^56];ok|=w;sc-=PK[z^56]
		q=cm&me
		while q:
			b=q&-q;q-=b;me^=b;sc-=PM[b.bit_length()-1]
		q=cm&mk
		while q:
			b=q&-q;q-=b;mk^=b;sc-=PK[b.bit_length()-1]
	else:
		if me&a:
			me^=a;sc-=PM[x]
			if w&CB:mk|=w;sc+=PK[z]
			else:me|=w;sc+=PM[z]
		else:
			mk^=a;sc-=PK[x];mk|=w;sc+=PK[z]
		q=cm&op
		while q:
			b=q&-q;q-=b;op^=b;sc+=PM[b.bit_length()-1^56]
		q=cm&ok
		while q:
			b=q&-q;q-=b;ok^=b;sc+=PK[b.bit_length()-1^56]
	return [me,mk,op,ok,1-side,sc]

class Stop(Exception):pass

TT={}
N=0
LIM=0
used=0
K1=[None,None,None]
K2=[None,None,None]
H={}

def ab(p,depth,a,b,nc):
	global N
	N+=1
	if N>LIM:raise Stop
	if nc>=40:return 0
	k=(p[0],p[1],p[2],p[3],p[4])
	t=TT.get(k)
	bm=None
	if t:
		d,f,v,m=t
		if d>=depth:
			if f==0:return v
			if f==1:
				if v>a:a=v
			elif v<b:b=v
			if a>=b:return v
		bm=m
	cap,qui=moves(p)
	lg=cap or qui
	if not lg:return -MATE
	if depth<=0 and not cap:return p[5] if not p[4] else -p[5]
	if cap and len(lg)>1:lg=sorted(lg,key=lambda m:-m[1].bit_count())
	if bm is not None and len(lg)>1:
		for i in range(len(lg)):
			if lg[i]==bm:
				lg[0],lg[i]=lg[i],lg[0];break
	al=a;best=-MATE;b2=None
	for m in lg:
		v=-ab(apply(p,m),depth-1,-b,-a,nc+1 if not m[1] else 0)
		if v>best:
			best=v;b2=m
			if v>a:
				a=v
				if a>=b:break
	TT[k]=(depth,0 if al<best<b else (1 if best>=b else 2),best,b2)
	return best

def think(p,legal,nc,g,pm):
	global LIM,used
	order=[tomv(p,s) for s in legal]
	left=TOT-used
	rem=max(12,(24-g)*26+(26-pm))
	LIM=max(2500,min(90000,left//rem))
	bm=order[0]
	for depth in range(1,40):
		N=0
		a=-MATE-1
		bv=-MATE-1
		nord=[]
		bs=None
		try:
			for m in order:
				v=-ab(apply(p,m),depth-1,-MATE-1,-a,nc+1 if not m[1] else 0)
				nord.append((-v,m))
				if v>bv:bv=v;bs=m
				if v>a:a=v
		except Stop:
			break
		if bs is not None:bm=bs
		nord.sort(key=lambda x:x[0])
		order=[m for _,m in nord]
		if a>MATE-400:break
	used+=N
	return bm

g=post("/game",{})
while g["status"]!="done":
	if g["status"]=="your_move":
		mv=msg(think(parse(g["position"]),g["legal_moves"],g["no_capture_plies"],g["game"],g["plies"]//2))
		g=post("/move",{"game":g["game"],"move":mv})
	else:
		break
