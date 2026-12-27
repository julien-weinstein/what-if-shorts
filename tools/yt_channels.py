import subprocess,re,json,sys,statistics as st,urllib.parse
from concurrent.futures import ThreadPoolExecutor
def g(u): return subprocess.run(['curl','-sL','-m','25','-A','Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36','-H','Cookie: CONSENT=YES+1',u],capture_output=True,text=True).stdout
def walk(o,k):
    if isinstance(o,dict):
        if k in o: yield o[k]
        for x in o.values(): yield from walk(x,k)
    elif isinstance(o,list):
        for x in o: yield from walk(x,k)

def num(s):
    m=re.search(r'([\d.,]+)\s*([KMB])?',s or ''); return float(m[1].replace(',',''))*{'K':1e3,'M':1e6,'B':1e9}.get(m[2] or '',1) if m else 0
def page(u): m=re.search(r'ytInitialData\s*=\s*(\{.*?\});</script>',g(u),re.S); return json.loads(m[1]) if m else {}
def find(t):
    for v in walk(page('https://www.youtube.com/results?hl=en&gl=US&search_query='+urllib.parse.quote(t)),'videoRenderer'):
        if ''.join(r['text'] for r in v['title']['runs'])[:30].lower()==t[:30].lower():
            r=v['ownerText']['runs'][0]; return t,r['text'],r['navigationEndpoint']['browseEndpoint']['canonicalBaseUrl'].strip('/')
    return t,None,None
def chan(h):
    d=page(f'https://www.youtube.com/{h}/videos?hl=en&gl=US'); subs=re.search(r'[\d.,]+[KMB]? subscribers',json.dumps(d)); o=[]
    for v in walk(d,'lockupViewModel'):
        m=v.get('metadata',{}).get('lockupMetadataViewModel',{}); T=[x['text']['content'] for r in walk(m,'metadataRows') for q in r for x in q.get('metadataParts',[]) if 'text' in x]; b=[x.get('text') for x in walk(v.get('contentImage',{}),'thumbnailBadgeViewModel') if x.get('text')]
        vw=[x for x in T if 'view' in x] or [x for x in T if re.fullmatch(r'[\d.,]+[KMB]?',x.strip())]; ago=[x for x in T if 'ago' in x]; o.append((num(vw[0]) if vw else 0,m.get('title',{}).get('content',''),ago[0] if ago else '',b[0] if b else ''))
    return h,subs[0] if subs else '?',o
if __name__=='__main__':
    T=[l.strip() for l in sys.stdin if l.strip()]
    with ThreadPoolExecutor(8) as ex:
        F=list(ex.map(find,[t for t in T if t[0]!='@'])); [print(f[2] or 'NOT FOUND','<-',f[0]) for f in F]
        H=list(dict.fromkeys([t for t in T if t[0]=='@']+[f[2] for f in F if f[2]]))
        for h,s,o in ex.map(chan,H):
            print('##',h,s,'| latest',len(o),'median',int(st.median([x[0] for x in o])) if o else '-')
            for x in o[:9]: print('    ',f'{int(x[0]):,}',x[1][:78],'|',x[2],x[3])
