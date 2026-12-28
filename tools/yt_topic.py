# topic check before pitching: python3 tools/yt_topic.py TRAIN  (add ideas to I: searches, title must match, title must not match)
import sys
# every long video (>4 min) of one idea, flops included, with channel sizes: medians per idea
from yt_channels import *
def sec(t): 
    p=[int(x) for x in re.findall(r'\d+',t or '0')]; return sum(v*60**i for i,v in enumerate(reversed(p)))
def s(a):
    q,sp=a; o=[]
    for v in walk(page('https://www.youtube.com/results?hl=en&gl=US&search_query='+urllib.parse.quote(q)+'&sp='+sp),'videoRenderer'):
        r=(v.get('ownerText',{}).get('runs') or [{}])[0]; o.append((v['videoId'],''.join(x['text'] for x in v['title']['runs']),num(v.get('viewCountText',{}).get('simpleText','')),v.get('publishedTimeText',{}).get('simpleText',''),v.get('lengthText',{}).get('simpleText',''),r.get('navigationEndpoint',{}).get('browseEndpoint',{}).get('canonicalBaseUrl','').strip('/')))
    return o
def subs(h):
    m=re.search(r'([\d.,]+[KMB]?) subscribers',g(f'https://www.youtube.com/{h}?hl=en&gl=US')); return h,num(m[1]) if m else None
I={'TRAIN':(['can you stop a train with','what would it take to stop a runaway train','what if a train couldn\'t stop','how many cars does it take to stop a train','stop the train physics simulation','what could stop a train','train vs everything simulation'],r"(stop|vs|surviv|block|break).*\btrain\b|\btrain\b.*(stop|vs|surviv|block|break)",r'gta|roblox|spider|minecraft|lego|song|kids|subway surf|vlog|strike|metro line'),
'WIND':(['what if the wind kept getting stronger','wind gets stronger every second','what if the wind got faster and couldn\'t stop','what if wind never stopped getting faster','wind speed vs house'],r"wind\b.*(stronger|faster|doubl|never stop|couldn.t stop|house)",r'roblox|say windy|turbine')}
I.update({
 'PRESS':(['what if a hydraulic press kept getting stronger','giant hydraulic press vs','world\'s strongest hydraulic press vs','hydraulic press vs car simulation','how much force to crush everything','hydraulic press crushing bigger and bigger things','what if you crushed the earth hydraulic press'],r"(hydraulic press|crush)",r'candy|soap|asmr music|minecraft|roblox|saga'),
 'WRECK':(['giant wrecking ball vs building simulation','wrecking ball vs skyscraper','what if a wrecking ball kept getting bigger','bigger and bigger wrecking ball','world\'s biggest wrecking ball'],r"wrecking ball",r'miley|cyrus|cover|lyric|roblox'),
 'SHRED':(['giant shredder vs car simulation','what if a shredder kept getting bigger','world\'s biggest shredder vs','shredder vs everything','giant shredder shredding bigger and bigger things'],r"shred",r'guitar|cheese|tmnt|ninja|abs|workout|roblox'),
 'COMPRESS':(['what if you compressed the earth into a black hole','how small can you crush a car','what if you squeezed everything into a black hole','crushing objects until they become a black hole','pressure comparison crush','what if pressure kept increasing'],r"(compress|squeez|crush|pressure).*",r'blood|cooker|washer|song|roblox'),
 'DEEP':(['things sinking to the bottom of the ocean crushed','submarine implosion simulation','what gets crushed at the bottom of mariana trench','implosion depth comparison','how deep can things go before they get crushed'],r"(implo|crush|mariana)",r'roblox|minecraft'),
 'HAMMER':(['giant hammer vs building simulation','what if a hammer kept getting bigger','giant hammer smash car simulation','world\'s biggest hammer vs'],r"hammer",r'warhammer|thor|roblox|m\.?c\.? hammer|music|official|diamond|forging|lyric'),
 'BULLET':(['what if a bullet kept getting bigger','bigger and bigger bullet vs','bullet size comparison vs wall simulation','cannonball vs simulation bigger and bigger','railgun vs tank simulation'],r"(bullet|cannonball|railgun|projectile)",r'train|journal|roblox|for my|music|lyric|song|butterfly|official|live|rap|reload'),
 'WIND2':(['what if the wind kept getting stronger','tornado vs house simulation','wind speed vs building simulation','how much wind to destroy a skyscraper','wind speed comparison simulation'],r"(wind|tornado).*(stronger|faster|vs|speed|destroy|surviv|compar)",r'roblox|say windy|turbine|pc fan')})
I.update({      # Dec 28, 2026, after #9
 'FASTBALL':(['what if you threw a baseball at the speed of light','what if a golf ball kept getting faster','what if a baseball kept doubling its speed','fastest object vs wall simulation','what if a train hit a wall at the speed of light','speed of light impact simulation'],r"(baseball|golf ball|speed of light|mach|faster|hypersonic).*",r'warp|star trek|roblox|song|lyric|pitching tips|swing|explained relativity|podcast|highlights'),
 'FIREWORK':(['biggest firework ever','what if a firework kept getting bigger','world\'s largest firework shell','what if a firework was the size of','firework size comparison'],r"firework",r'song|lyric|katy|roblox|drawing|store|haul|live'),
 'FIRE':(['what if fire kept getting hotter','what if a fire kept getting hotter and couldn\'t stop','heat vs everything simulation','temperature comparison melting','what if the temperature doubled every second'],r"(hott|heat|temperature|melt|fire )",r'song|lyric|roblox|recipe|cooker|pokemon|wings|podcast'),
 'VOLCANO':(['what if a volcano erupted under a city simulation','volcano gets bigger comparison eruption','volcanic eruption size comparison'],r"volcan|erupt",r'song|roblox|minecraft|live'),
 'BOMB':(['explosion size comparison','explosion comparison 3d','bigger and bigger explosions simulation','what if dynamite kept getting bigger'],r"explo|dynamite|tnt",r'minecraft|roblox|song|lyric')})
SH=len(sys.argv)>2      # any second word: count Shorts (under 65 s) instead of long videos
k=sys.argv[1]; Q,r,no=I[k]; P={'last month':'EgYIBBABGAM%3D','this year':'EgYIBRABGAM%3D','all time':'EgQQARgD'}
with ThreadPoolExecutor(4) as ex:
    J=[(q,sp) for q in Q for sp in P.values()]; R=dict(zip(J,ex.map(s,J)))
    print('##',k,'SHORTS' if SH else 'LONG'); keep={}
    for n,sp in P.items():
        d={x[0]:x for q in Q for x in R[(q,sp)] if re.search(r,x[1],re.I) and not re.search(no,x[1],re.I) and ((0<sec(x[4])<=65) if SH else sec(x[4])>=240)}; keep.update(d); v=[x[2] for x in d.values()]
        print(f'  {n}: videos {len(v)} median {int(st.median(v)) if v else 0:,} | over 10K {sum(a>=1e4 for a in v)} | under 1K {sum(a<1e3 for a in v)}')
    w=sorted(keep.values(),key=lambda x:-x[2]); S=dict(ex.map(subs,{x[5] for x in w[:22] if x[5]}))
    for x in w[:22]: print('    ',f'{int(x[2]):>10,}',x[1][:70],'|',x[3],x[4],'|',x[5],S.get(x[5]))
    print('  what-if style titles:'); [print('    ',f'{int(x[2]):>10,}',x[1][:75],'|',x[3]) for x in w if re.search('what (if|would|could)',x[1],re.I)][:12]
