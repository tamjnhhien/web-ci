"""Đáp án lõi Từ Điển Một Hơi: duyệt thẳng bằng Python, không có chỉ mục nào. python3 make_expected.py > expected.json"""
import json,random,re,pathlib,sys,unicodedata as U
H=pathlib.Path(__file__).parent;R=random.Random(1651)
T={'\u0300':1,'\u0309':2,'\u0303':3,'\u0301':4,'\u0323':5};M={'\u0302':0,'\u0306':0,'\u031b':0}
def key(s):
    s=re.sub(r'\s+',' ',U.normalize('NFD',s).lower().replace('-',' ')).strip();f=[];h=[];t=[0]
    for c in U.normalize('NFD',s):
        if c in T:t[-1]=T[c]
        elif c in M:
            if h:h[-1]=U.normalize('NFC',h[-1]+c)
        elif U.combining(c):pass
        else:
            f.append('d' if c=='đ' else c);h.append(c)
            if c==' ':t.append(0)
    return ''.join(f),h,t
W=[json.loads(l) for l in open(H/'tu-dien.jsonl')]
K=[key(w['w']) for w in W]
def hop(q,w):
    return w[0].startswith(q[0]) and all(a==b or(a==c and a!='đ') for a,b,c in zip(q[1],w[1],w[0])) and all(a==0 or a==b for a,b in zip(q[2],w[2]))
def lev(a,b,m):
    if abs(len(a)-len(b))>m:return m+1
    p=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        r=[i]
        for j,y in enumerate(b,1):r.append(min(p[j]+1,r[-1]+1,p[j-1]+(x!=y)))
        p=r
        if min(p)>m:return m+1
    return p[-1]
def search(s,lim):
    q=key(s)
    if not q[0] or lim<=0:return []
    o=[[],[],[],[]];dung=set()
    for i,k in enumerate(K):
        if not k[0].startswith(q[0]):continue
        if k==q:g=0
        elif not hop(q,k):continue
        else:g=1 if k[0]==q[0] else 2
        o[g].append((0,-W[i]['f'],len(W[i]['w']),i));dung.add(i)
    if len(dung)<lim:
        L=len(q[0]);m=0 if L<3 else 1 if L<6 else 2
        for i,k in enumerate(K):
            if i in dung:continue
            d=lev(q[0],k[0],m)
            if d<=m:o[3].append((d,-W[i]['f'],len(W[i]['w']),i))
    return [[x[3],g,x[0]] for g in range(4) for x in sorted(o[g])][:lim]
def sai(w):
    w=list(w)
    for _ in range(R.choice([1,1,2])):
        i=R.randrange(len(w));z=R.choice('xoat');a=R.choice('xoat')
        if z=='x' and len(w)>2:del w[i]
        elif z=='o':w.insert(i,R.choice('abcdeghiklmnopqrstuvxy'))
        elif z=='a':w[i]=R.choice('aeiouyhngtcm')
        elif i+1<len(w):w[i],w[i+1]=w[i+1],w[i]
    return ''.join(w)
bo=lambda s:key(s)[0]
E={}
E['keyOf']=[{'text':s,'key':dict(zip(('fold','hats','tones'),(k[0],''.join(k[1]),k[2])))} for s in ['Quốc','hoà','hòa','thuỷ','thủy','THỦY','Đà Lạt','  xe   đạp ','nước\tmắm','ư','đ','D','','   ','vắc-xin','Pa-ri','piñata','naïve','Ắ Ẵ Ợ','ngoằn ngoèo','x\u0300\u0301','123 năm','tiếng Việt 🇻🇳','İ','\u0301a'] for s in (s,U.normalize('NFD',s)) for k in [key(s)]]
Q=['h','ho','hoc','học','hóc','hocs','quoc','quôc','quốc','quoc gia','Đà','da','đa','da lat','hoà','hòa','thuỷ','nuoc mam','nước mắm','nuocmam','nuowc mam','xe dap','xe đạp','xe đap','may tinh','máy tih','thuong','thương','thường','THƯƠNG','nghiêng','ngieng','truong','trừong','a','ư','đ','x','zzz','zzzzzz','q','qu','kh','khong','không','phở','fở','bún bò','banh mi','vắc-xin','vac xin','-',"'",'.','123','🙂','ă','â','ngoằn ngoèo','ngoan ngoeo','chia để trị','a'*300,'con con con con con con con con']
P=[w['w'] for w in W if w['f']>3];
for w in R.sample(P,70):Q+=[w[:R.randint(1,len(w))],bo(w)]
for w in R.sample([p for p in P if len(p)>4],60):Q+=[sai(bo(w)),sai(w)]
E['search']=[]
for q in dict.fromkeys(Q):
    lim=R.choice([10,10,10,1,40]);E['search'].append({'query':q,'limit':lim,'hits':search(q,lim)})
E['search']+=[{'query':'học','limit':0,'hits':[]},{'query':'học','limit':-3,'hits':[]},{'query':U.normalize('NFD','đường phố'),'limit':10,'hits':search('đường phố',10)}]
json.dump({'size':len(W),'note':'hits: [id, nhóm (0 EXACT, 1 BARE, 2 PREFIX, 3 NEAR), distance]',**E},sys.stdout,ensure_ascii=False,separators=(',',':'))
