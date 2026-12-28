# topic check for Shorts: python3 tools/yt_shorts.py   (edit I: name -> searches, title must match). Median views, flops included.
from yt_channels import *
from yt_topic_util import sec
NO=r'roblox|minecraft|gta|lego|song|vlog|tutorial|how to (make|fold|draw)|diy|craft'
I2={     # checked Dec 28, 2026 (second round): python3 tools/yt_shorts.py 2
'firework bigger':(['biggest firework ever','firework gets bigger and bigger','what if a firework was as big as','giant firework simulation','world\'s biggest firework comparison'],r'firework'),
'leaf blower / fan':(['giant fan vs car simulation','giant leaf blower','fan gets stronger simulation','world\'s strongest fan vs'],r'fan |blower'),
'vacuum':(['giant vacuum cleaner simulation','vacuum gets stronger','world\'s strongest vacuum vs'],r'vacuum'),
'coke + mentos':(['giant coke and mentos simulation','world\'s biggest coke mentos','coke mentos bigger and bigger'],r'mentos'),
'golf ball faster':(['golf ball at the speed of sound','baseball at speed of light','ball gets faster every hit simulation','golf ball faster and faster'],r'ball'),
'wind vs house':(['wind gets stronger simulation','tornado vs house simulation','wind speed vs house','how strong wind to destroy'],r'wind|tornado|hurricane'),
'catapult/slingshot':(['giant slingshot simulation','slingshot car','catapult bigger and bigger','giant catapult launches car'],r'slingshot|catapult|trebuchet'),
'elevator':(['falling elevator simulation','elevator falls what if','elevator crash simulation'],r'elevator|lift'),
}
I={      # last checked Dec 28, 2026 (crushing and smashing)
'hydraulic press':(['giant hydraulic press simulation','hydraulic press vs car simulation','hydraulic press gets stronger','hydraulic press vs strongest'],r'press|crush'),
'shredder':(['giant shredder simulation','shredder vs car simulation','shredder bigger and bigger','shredder vs everything simulation'],r'shred'),
'giant hammer':(['giant hammer vs car simulation','hammer bigger and bigger simulation','giant hammer smash building simulation','hammer vs simulation'],r'hammer'),
'steamroller':(['steamroller vs car simulation','giant steamroller simulation','giant road roller crush simulation','steamroller vs everything'],r'roller'),
'bigger bullet / cannonball':(['bullet gets bigger simulation','bigger and bigger cannonball simulation','giant bullet vs building','cannonball vs wall simulation'],r'bullet|cannon ?ball'),
'car crusher':(['car crusher simulation','giant crusher vs cars simulation','crushing bigger and bigger things simulation'],r'crush'),
'stomp / giant foot':(['giant foot stomp simulation','giant boot crushes car simulation','giant boot stomp city'],r'foot|boot|stomp'),
'giant fist / punch':(['giant fist vs building simulation','punch stronger and stronger simulation','what if you punched with','punch 1000 mph simulation'],r'punch|fist'),
'baseball bat / golf':(['giant baseball bat hits car simulation','golf ball bigger and bigger','what if a baseball was thrown at','giant golf club hits car'],r'baseball|golf'),
'giant blender':(['giant blender simulation','what if a blender was as big as a house','car in a giant blender','will it blend car simulation'],r'blend(er)? |blender$'),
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
    import sys
    if len(sys.argv)>1: I=I2
    with ThreadPoolExecutor(6) as ex:
        J=[(k,q,n) for k in I for q in I[k][0] for n in P]; R=list(ex.map(lambda j:s((j[1],P[j[2]])),J))
    for k in I:
        for n in P:
            d={}; [d.update(r) for j,r in zip(J,R) if j[0]==k and j[2]==n]; w=sorted([x for x in d.values() if re.search(I[k][1],x[0],re.I) and not re.search(NO,x[0],re.I)],key=lambda x:-x[1]); v=[x[1] for x in w]
            print(f"{k:28s}{n:6s} n {len(v):3d} median {int(st.median(v)) if v else 0:>9,} over100K {sum(a>=1e5 for a in v):3d} |",' ; '.join(f'{int(b):,} {a[:48]}' for a,b in w[:3]))
