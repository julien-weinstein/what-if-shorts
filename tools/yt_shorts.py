# topic check for Shorts: python3 tools/yt_shorts.py   (edit I: name -> searches, title must match). Median views, flops included.
from yt_channels import *
from yt_topic_util import sec
NO=r'roblox|minecraft|gta|lego|song|vlog|tutorial|how to (make|fold|draw)|diy|craft'
I={
'giant paper plane':(['giant paper airplane simulation','what if a paper airplane was as big as a','world biggest paper airplane will it fly','paper airplane bigger and bigger'],r'paper (air)?plane'),
'umbrella as parachute':(['umbrella as parachute','jumping off building with umbrella','how big an umbrella to survive falling','what if you jumped out of a plane with an umbrella'],r'umbrella'),
'skipping bigger stones':(['skipping a giant rock across water','what if you skipped a car across a lake','stone skipping simulation','skipping bigger and bigger stones'],r'skip'),
'slingshot':(['giant slingshot simulation','what if a slingshot kept getting bigger','giant slingshot launches car','slingshot into space'],r'sling ?shot'),
'jenga tower':(['giant jenga simulation','what if jenga was as tall as a building','jenga tower world tallest','giant jenga tower falls'],r'jenga'),
'too many balloons':(['how many balloons to lift a house','how many balloons to lift a car','balloons lift elephant simulation','what if you tied balloons to a'],r'balloon'),
'shopping cart':(['shopping cart rocket engine','what if a shopping cart went 1000 mph','shopping cart vs jet engine','rocket shopping cart'],r'shopping (cart|trolley)'),
'treadmill faster':(['what if a treadmill kept getting faster','treadmill 1000 mph','car on giant treadmill simulation','fastest treadmill simulation'],r'treadmill'),
'wrecking ball':(['giant wrecking ball simulation','wrecking ball bigger and bigger','wrecking ball vs building simulation','biggest wrecking ball'],r'wrecking ball'),
'seesaw launch':(['giant seesaw launch simulation','elephant on seesaw launch','car dropped on seesaw','seesaw bigger and bigger'],r'see-?saw|teeter'),
'spiral slide / tallest slide':(['world tallest slide simulation','what if a slide was as tall as a skyscraper','slide from space','giant slide simulation'],r'slide'),
'escalator / elevator':(['what if an escalator kept getting faster','fastest elevator simulation','elevator falling simulation','escalator 1000 mph'],r'escalator|elevator'),
'bowling':(['giant bowling ball simulation','bowling ball 1000 mph','what if a bowling ball was as big as a house','bowling skyscrapers'],r'bowling'),
'office chair / swing':(['what if a swing went all the way around','giant swing simulation','swing 360 simulation','world tallest swing physics'],r'swing'),
}
P={'month':'EgYIBBABGAE%3D','all':'EgQQARgB'}
def s(a):
    q,sp=a; d=page('https://www.youtube.com/results?hl=en&gl=US&search_query='+urllib.parse.quote(q)+'&sp='+sp); o={}
    for v in walk(d,'videoRenderer'):
        o[v['videoId']]=(''.join(x['text'] for x in v['title']['runs']),num(v.get('viewCountText',{}).get('simpleText','')))
    for v in walk(d,'shortsLockupViewModel'):
        m=v.get('overlayMetadata',{}); o[v.get('entityId')]=(m.get('primaryText',{}).get('content',''),num(m.get('secondaryText',{}).get('content','')))
    return o
if __name__=='__main__':
    with ThreadPoolExecutor(6) as ex:
        J=[(k,q,n) for k in I for q in I[k][0] for n in P]; R=list(ex.map(lambda j:s((j[1],P[j[2]])),J))
    for k in I:
        for n in P:
            d={}; [d.update(r) for j,r in zip(J,R) if j[0]==k and j[2]==n]; w=sorted([x for x in d.values() if re.search(I[k][1],x[0],re.I) and not re.search(NO,x[0],re.I)],key=lambda x:-x[1]); v=[x[1] for x in w]
            print(f"{k:28s}{n:6s} n {len(v):3d} median {int(st.median(v)) if v else 0:>9,} over100K {sum(a>=1e5 for a in v):3d} |",' ; '.join(f'{int(b):,} {a[:48]}' for a,b in w[:3]))
