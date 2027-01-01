"""Đáp án lõi Phòng Tranh Tối, viết riêng bằng Python. Chạy: python3 make_expected.py > expected.json"""
import json,math,random,pathlib,sys,copy
H=pathlib.Path(__file__).parent;A=json.load(open(H/'tranh.json'));S=(A['image']['crop']['width'],A['image']['crop']['height']);R=random.Random(1565);T=512
def pyr(w,h,t):
    o=[];f=1
    while True:
        a,b=-(-w//f),-(-h//f);o.append(dict(factor=f,w=a,h=b,cols=-(-a//t),rows=-(-b//t)))
        if a<=t and b<=t:return o
        f*=2
def pick(L,s,d):
    g=[i for i,l in enumerate(L) if l['factor']*s*d<=1];return max(g) if g else 0
def tile(S,t,L,l,c,r):
    f=L[l]['factor'];x,y=c*t*f,r*t*f;w,h=min(t*f,S[0]-x),min(t*f,S[1]-y);a,b=-(-w//f),-(-h//f)
    return dict(level=l,col=c,row=r,bytes=a*b*4,url=('full' if (w,h)==tuple(S) else f'{x},{y},{w},{h}')+f'/{a},{b}/0/default.jpg')
def want(S,t,L,l,v,p):
    f=L[l]['factor'];hw,hh=v['w']/2/v['scale'],v['h']/2/v['scale'];o=[]
    for r in range(L[l]['rows']):
        for c in range(L[l]['cols']):
            x0,y0=c*t*f,r*t*f;x1,y1=min(x0+t*f,S[0]),min(y0+t*f,S[1])
            if x1>v['x']-hw and x0<v['x']+hw and y1>v['y']-hh and y0<v['y']+hh:
                o.append((((x0+x1)/2-p['x'])**2+((y0+y1)/2-p['y'])**2,r,c))
    return [tile(S,t,L,l,c,r) for _,r,c in sorted(o)]
def cache(C,B,W,bud):
    have={c['url'] for c in C};keep={x['url'] for x in B+W};load=[];seen=set(have)
    for i,x in enumerate(B+W):
        if x['url'] not in seen:seen.add(x['url']);load.append((x['url'],x['bytes'],i<len(B)))
    tot=sum(c['bytes'] for c in C)+sum(x[1] for x in load);drop=[]
    for c in sorted((c for c in C if c['url'] not in keep),key=lambda c:(c['used'],c['url'])):
        if tot<=bud:break
        drop.append(c['url']);tot-=c['bytes']
    while tot>bud and load and not load[-1][2]:tot-=load.pop()[1]
    return dict(load=[x[0] for x in load],drop=drop,bytes=tot)
def fit(S,a,m):return min((a[0]-2*m)/S[0],(a[1]-2*m)/S[1])
def clamp(v,S,m):
    v=dict(v)
    for k,n,z in(('x','w',S[0]),('y','h',S[1])):
        if z*v['scale']+2*m<=v[n]:v[k]=z/2
        else:
            q=(v[n]/2-m)/v['scale'];v[k]=min(max(v[k],q),z-q)
    return v
def zoom(v,S,k,sx,sy,lo,hi,m):
    s=min(max(v['scale']*k,lo),hi);ix=v['x']+(sx-v['w']/2)/v['scale'];iy=v['y']+(sy-v['h']/2)/v['scale']
    return clamp({**v,'scale':s,'x':ix-(sx-v['w']/2)/s,'y':iy-(sy-v['h']/2)/s},S,m)
def foll(v,S,sx,sy,dt,m):
    v=dict(v)
    for k,n,p in(('x','w',sx),('y','h',sy)):
        e=.2*v[n];u=min(max((e-p)/e,0),1);q=min(max((p-(v[n]-e))/e,0),1);v[k]+=(q*q-u*u)*900*dt/v['scale']
    return clamp(v,S,m)
def watch(P,steps):
    cur=None;since=None;found=[];o=[]
    for t,x,y,s in steps:
        d=lambda p:math.hypot(x-p['x'],y-p['y'])
        if not(cur and d(cur)<=1.25*cur['r']):
            g=sorted((p['r'],i) for i,p in enumerate(P) if d(p)<=p['r']);n=P[g[0][1]] if g else None
            if n is not cur:since=None
            cur=n
        dep='NONE' if not cur else 'GLIMPSE' if s<cur['near'] else 'SEEN';j=None
        if dep!='SEEN':since=None
        else:
            if since is None:since=t
            if t-since>=500 and cur['id'] not in found:found.append(cur['id']);j=cur['id']
        o.append(dict(spot=cur['id'] if cur else None,depth=dep,found=len(found),justFound=j))
    return o,found
OK={f'https://creativecommons.org/publicdomain/{k}/1.0/' for k in('zero','mark')}
def check(a):
    e=[];P=a['spots'];c=a['image']['crop'];ids=[p['id'] for p in P]
    if a.get('rights') not in OK:e.append('RIGHTS')
    if any(not str(a.get(k) or '').strip() for k in('title','artist','year','holder','accession','sourceUrl')):e.append('CREDIT')
    if len(set(ids))<len(ids) or any(not i.strip() for i in ids):e.append('SPOT_ID')
    if any(not(0<=p['x']<=c['width'] and 0<=p['y']<=c['height']) for p in P):e.append('SPOT_OUTSIDE')
    if any(not p['text'].strip() or(p['near']>0 and not p['far'].strip()) for p in P):e.append('SPOT_TEXT')
    return e
L=pyr(*S,T);E={}
E['pyramid']=[dict(size=dict(w=w,h=h),tile=t,levels=pyr(w,h,t)) for w,h,t in((*S,T),(512,512,512),(513,40,512),(1,1,256),(12000,9001,256),(1023,1025,512))]
E['pickLevel']=[dict(scale=s,dpr=d,level=pick(L,s,d)) for s in(.05,.1,.125,.2,.25,.4,.5,.9,1,1.5,3) for d in(1,2,3)]
def rv():
    s=math.exp(R.uniform(math.log(.1),math.log(3)));w,h=R.choice([(1360,690),(820,780),(390,520)])
    return clamp(dict(x=R.randint(0,S[0]),y=R.randint(0,S[1]),scale=round(s,4),w=w,h=h),S,40)
E['allTiles']=sorted(tile(S,T,L,l,c,r)['url'] for l in range(len(L)) for r in range(L[l]['rows']) for c in range(L[l]['cols']))
E['wantedTiles']=[];E['planCache']=[]
base=[tile(S,T,L,len(L)-1,c,r) for r in range(L[-1]['rows']) for c in range(L[-1]['cols'])]
for i in range(60):
    v=rv();l=pick(L,v['scale'],R.choice([1,2,3]));p=dict(x=R.randint(0,S[0]),y=R.randint(0,S[1]));W=want(S,T,L,l,v,p)
    E['wantedTiles'].append(dict(view=v,level=l,light=p,urls=[w['url'] for w in W],bytes=sum(w['bytes'] for w in W)))
    al=[tile(S,T,L,a,c,r) for a in range(len(L)) for r in range(L[a]['rows']) for c in range(L[a]['cols'])]
    C=[dict(url=x['url'],bytes=x['bytes'],used=R.randint(0,9)*100) for x in R.sample(al,R.randint(0,30))];bud=R.choice([4,8,16,32,64])*2**20
    E['planCache'].append(dict(cached=C,view=v,level=l,light=p,budget=bud,plan=cache(C,base,W,bud)))
E['fitScale']=[dict(area=dict(w=w,h=h),margin=m,scale=fit(S,(w,h),m)) for w,h,m in((1360,690,40),(820,780,40),(390,520,16),(1920,900,40))]
E['zoomAt']=[];E['follow']=[]
for i in range(50):
    v=rv();a=dict(view=v,k=round(R.uniform(.4,2.5),3),sx=R.randint(0,v['w']),sy=R.randint(0,v['h']),min=round(fit(S,(v['w'],v['h']),40),6),max=3,margin=40);E['zoomAt'].append({**a,'result':zoom(v,S,a['k'],a['sx'],a['sy'],a['min'],3,40)})
    b=dict(view=v,sx=R.choice([0,20,R.randint(0,v['w']),v['w']-9]),sy=R.choice([-30,8,R.randint(0,v['h']),v['h']+5]),dt=R.choice([.016,.033,.1]),margin=40);E['follow'].append({**b,'result':foll(v,S,b['sx'],b['sy'],b['dt'],40)})
E['watcher']=[]
for k in range(8):
    t=0;st=[];x,y,s=R.randint(0,S[0]),R.randint(0,S[1]),.3
    for leg in range(14):
        p=R.choice(A['spots']);q=R.choice([0,0,.9,1.1,1.24,1.3]);an=R.uniform(0,6.28);tx,ty=p['x']+q*p['r']*math.cos(an),p['y']+q*p['r']*math.sin(an);ts=R.choice([.2,.45,.7,1,1.4])
        for i in range(1,5):t+=R.choice([16,50,120]);st.append([t,round(x+(tx-x)*i/4,2),round(y+(ty-y)*i/4,2),round(s+(ts-s)*i/4,3)])
        x,y,s=tx,ty,ts
        for i in range(R.randint(1,6)):t+=R.choice([50,120,250]);st.append([t,round(x,2),round(y,2),s])
    o,f=watch(A['spots'],st);E['watcher'].append(dict(steps=st,looks=o,found=f))
def mut(f):
    a=copy.deepcopy(A);f(a);return a
M=[('gốc',lambda a:0),('giấy phép BY',lambda a:a.update(rights='https://creativecommons.org/licenses/by/4.0/')),('PDM',lambda a:a.update(rights='https://creativecommons.org/publicdomain/mark/1.0/')),('thiếu giấy phép',lambda a:a.pop('rights')),('địa chỉ giả',lambda a:a.update(rights='https://vidu.test/creativecommons.org/publicdomain/zero/1.0/')),('tác giả trống',lambda a:a.update(artist='  ')),('thiếu nơi giữ',lambda a:a.pop('holder')),('trùng id',lambda a:a['spots'][1].update(id='ngu-trua')),('ra ngoài',lambda a:a['spots'][2].update(x=3773)),('đúng mép',lambda a:a['spots'][2].update(x=3772,y=0)),('thiếu lời xa',lambda a:a['spots'][3].update(far='')),('nhiều lỗi',lambda a:(a.update(rights='',year=''),a['spots'][0].update(text='',y=-1)))]
E['checkArtwork']=[dict(name=n,artwork=mut(f),faults=check(mut(f))) for n,f in M]
json.dump(E,sys.stdout,ensure_ascii=False,separators=(',',':'))
