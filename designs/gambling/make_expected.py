"""Đáp án lõi Nhà Cái Luôn Thắng. Python tự dựng lại bộ sinh số của R (Mersenne-Twister, sample kiểu Rejection), không gọi R.
python3 make_expected.py > expected.json    (cần numpy)"""
import json,sys,hashlib,numpy as np
class R:
    def __init__(s,seed):
        x=seed&0xffffffff
        for _ in range(50):x=(69069*x+1)&0xffffffff
        k=[]
        for _ in range(625):x=(69069*x+1)&0xffffffff;k.append(x)
        s.g=np.random.MT19937();s.g.state={'bit_generator':'MT19937','state':{'key':np.array(k[1:],dtype=np.uint32),'pos':624}};s.b=np.empty(0,np.int64)
    def o37(s,n):
        while len(s.b)<n:
            u=s.g.random_raw(max(4096,2*n)).astype(np.float64)*2.3283064365386963e-10
            v=(np.floor(u*65536).astype(np.int64))&63;s.b=np.concatenate([s.b,v[v<37]+1])
        o,s.b=s.b[:n],s.b[n:];return o
def q(x,p):n=len(x);return int(np.sort(x)[max(int(np.ceil(n*p-1e-9)),1)-1])
def sim(P):
    r=R(P['seed']);n=P['players'];b=np.full(n,P['start'],np.int64);bet=np.full(n,P['base'],np.int64);bust=np.zeros(n,np.int64);W=T=0;M=[b.copy()];N=[]
    def dem(d):N.append(dict(night=d,alive=int((bust==0).sum()),ahead=int((b>P['start']).sum()),mean=float(b.sum()/n),p10=q(b,.1),p50=q(b,.5),p90=q(b,.9),max=int(b.max()),wagered=int(W),take=int(T)))
    dem(0);k=0
    for d in range(1,P['nights']+1):
        for _ in range(P['spins']):
            k+=1;x=r.o37(n);a=bust==0;w=x<=18
            if P['strategy']=='FLAT':bet[:]=P['base']
            c=np.where(a,bet,0);W+=c.sum();y=np.where(w,c,-c);T-=y.sum();b=b+y
            nx=np.where(w,P['base'],2*bet);nx=np.where((nx>P['tableMax'])|(nx>b),P['base'],nx);bet=np.where(a,nx,bet)
            bust[a&(b<P['base'])]=k
        M.append(b.copy());dem(d)
    return dict(nights=N,bankroll=np.concatenate(M),bust=bust)
def exact(P):
    m=P['start']//P['base'];K=m+P['nights']*P['spins'];v=np.zeros(K+2);v[m]=1;u=np.arange(K+2);o=[dict(alive=1.0,mean=float(P['start']))]
    for d in range(P['nights']):
        for _ in range(P['spins']):
            z=np.zeros_like(v);z[0]=v[0];z[2:]+=v[1:-1]*18/37;z[:-1]+=np.concatenate([[0],v[1:-1]])*0;z[0:-1]+=np.r_[v[1:]]*19/37;v=z
        o.append(dict(alive=float(v[1:].sum()),mean=float((v*u).sum()*P['base'])))
    return o
B=dict(seed=37,players=10000,nights=40,spins=50,start=100,base=5,tableMax=100,strategy='FLAT')
nho=[dict(B,seed=s,players=p,nights=d,spins=k,start=st,base=ba,tableMax=tm,strategy=z) for s,p,d,k,st,ba,tm,z in[(1,12,3,20,100,5,100,'FLAT'),(1,12,3,20,100,5,100,'MARTINGALE'),(2027,30,4,25,103,10,80,'MARTINGALE'),(2027,30,4,25,103,10,80,'FLAT'),(0,1,2,10,5,5,5,'FLAT'),(7,5,1,1,50,50,50,'MARTINGALE'),(123456789,40,6,40,100,1,64,'MARTINGALE'),(99,20,5,60,40,5,40,'MARTINGALE')]]
E={'edge':-1/37,'small':[],'big':[],'exact':[]}
for P in nho:
    s=sim(P);E['small'].append(dict(params=P,nights=s['nights'],bankroll=s['bankroll'].tolist(),bustSpin=s['bust'].tolist()))
for z in('FLAT','MARTINGALE'):
    P=dict(B,strategy=z);s=sim(P);h=lambda a:hashlib.sha256(a.astype('<u2').tobytes()).hexdigest()
    E['big'].append(dict(params=P,nights=s['nights'],bankrollSha256=h(s['bankroll']),bustSpinSha256=h(s['bust'])))
for P in(B,dict(B,start=20,nights=6,spins=30),dict(B,start=5,nights=3,spins=10)):E['exact'].append(dict(params=P,nights=exact(P)))
json.dump(E,sys.stdout,ensure_ascii=False,separators=(',',':'))
