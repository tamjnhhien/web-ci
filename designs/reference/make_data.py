"""Dựng tu-dien.jsonl từ hai bản trích Wiktionary của kaikki.org. Chỉ chạy lại khi muốn cập nhật dữ liệu:
  python3 make_data.py vi.jsonl en.jsonl > tu-dien.jsonl
vi.jsonl: https://kaikki.org/viwiktionary/Tiếng Việt/   en.jsonl: https://kaikki.org/dictionary/Vietnamese/"""
import json,re,collections,sys,unicodedata as U
def sach(s):
    s=re.sub(r'\s+',' ',U.normalize('NFC',s or '').replace('__NOEDITSECTION__','')).strip()
    return re.sub(r'(?<!\.)\.\.(?!\.)','.',re.sub(r'^[\s.,;:]+','',s))
POS={'noun':'danh từ','verb':'động từ','adj':'tính từ','name':'tên riêng','adv':'phó từ','phrase':'cụm từ','proverb':'tục ngữ','intj':'thán từ','pron':'đại từ','conj':'liên từ','prep':'giới từ','num':'số từ','classifier':'loại từ','particle':'trợ từ'}
OK=re.compile(r"^[a-zA-ZÀ-ỹđĐ' ,\-]+$");XAU=re.compile(r'[<>{}\[\]|]|^(Xem|Như) *\.?$')
vi=[json.loads(l) for l in open(sys.argv[1])];W={};dem=collections.Counter()
for d in vi:
    w=sach(d['word']);S=[]
    for s in d['senses']:
        for e in s.get('examples',[]):W.setdefault('\0t',[]).append(e.get('text',''))
        g=sach((s.get('glosses') or [''])[-1]);W.setdefault('\0t',[]).append(g)
        if len(g)<3 or XAU.search(g):continue
        # Chỉ lấy ví dụ ngắn không ghi nguồn sách báo, để không chép văn của người khác.
        v=[sach(e['text']) for e in s.get('examples',[]) if not e.get('ref') and not e.get('raw_tags') and 3<len(e.get('text',''))<=60 and '\n' not in e['text']][:2]
        S.append({'g':g,**({'v':v} if v else {})})
    if d['pos']=='character' or not OK.match(w) or len(w)>40 or not S:continue
    n=sach(' '.join(d.get('etymology_texts') or []))
    e=W.setdefault(w,{'m':[],'n':''});e['m'].append({'p':POS.get(d['pos'],''),'s':S})
    if n and not e['n'] and 'bị thiếu' not in n and len(n)<=200:e['n']=n
chu=W.pop('\0t')
# Độ hay gặp: đếm cụm 1 đến 4 tiếng trong chính văn bản nghĩa và ví dụ của Wiktionary.
co={w.lower() for w in W};T=re.compile(r"[a-zà-ỹđ']+")
for t in chu:
    for doan in re.split(r'[^a-zà-ỹđ\' ]+',U.normalize('NFC',t).lower()):
        x=T.findall(doan)
        for i in range(len(x)):
            for k in range(1,5):
                if i+k<=len(x):
                    q=' '.join(x[i:i+k])
                    if q in co:dem[q]+=1
en={}
for l in open(sys.argv[2]):
    d=json.loads(l);w=U.normalize('NFC',d['word'])
    if w not in W or d['pos'] in('character','romanization'):continue
    o=en.setdefault(w,{})
    if 'ipa' not in o:
        for s in d.get('sounds',[]):
            if s.get('ipa') and (s.get('note')=='Saigon' or 'Saigon' in s.get('tags',[])):o['ipa']=s['ipa'].strip('[]/').replace('͡','');break
    if 'en' not in o:
        for s in d['senses']:
            g=(s.get('glosses') or [''])[-1]
            if 1<len(g)<=60 and ' of ' not in g[:25] and not s.get('tags',[])[:0]:o['en']=sach(g);break
for w in sorted(W):
    e=W[w];x=en.get(w,{})
    print(json.dumps({'w':w,'f':dem[w.lower()],**{k:x[k] for k in('ipa','en') if k in x},'m':e['m'],**({'n':e['n']} if e['n'] else {})},ensure_ascii=False,separators=(',',':')))
