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
I3={     # third round, Dec 28, 2026: python3 tools/yt_shorts.py 3
'plane made of / heavier plane':(['how many passengers can a plane carry simulation','plane but it gets heavier simulation','what if a plane had','will it fly simulation'],r'plane|fly|jet'),
'paper airplane bigger':(['giant paper airplane simulation','world\'s biggest paper airplane','paper airplane size of a boeing','paper plane bigger and bigger'],r'paper'),
'bridge vs weight':(['how much weight can a bridge hold simulation','bridge vs heavier trucks simulation','bridge collapse simulation heavier and heavier','spaghetti bridge vs car'],r'bridge'),
'balloons lift house':(['how many balloons to lift a house','balloons lift car simulation','helium balloons lift person how many'],r'balloon'),
'jenga':(['giant jenga simulation','jenga tower bigger and bigger','jenga vs wrecking ball','world\'s biggest jenga'],r'jenga'),
'toilet flush':(['giant toilet flush simulation','world\'s biggest toilet','flushing bigger and bigger things','toilet flush car'],r'toilet|flush'),
'boat of / will it float':(['will it float simulation','how many cars can a ship carry before it sinks simulation','boat sinks heavier and heavier simulation','cruise ship with floors'],r'float|sink|boat|ship'),
'swing / merry go round':(['merry go round faster and faster simulation','spinning ride too fast simulation','swing 360 faster simulation','roller coaster too fast simulation'],r'spin|swing|merry|coaster|carousel|ride'),
'airbag / bubble wrap / pillows':(['how much bubble wrap to survive a fall','car bubble wrap crash simulation','jumping off building onto pillows simulation','how many mattresses to stop a car'],r'wrap|pillow|mattress|airbag|cushion'),
}
I4={     # roller coasters, Dec 28, 2026: python3 tools/yt_shorts.py 4
'coaster any simulated':(['roller coaster simulation','impossible roller coaster simulation','crazy roller coaster would you ride','roller coaster simulator crash'],r'coaster'),
'coaster taller / record':(['world\'s tallest roller coaster simulation','roller coaster gets taller and taller','roller coaster from space','skyscraper roller coaster'],r'coaster'),
'coaster loop':(['roller coaster loop bigger and bigger','world\'s biggest loop roller coaster','car loop the loop simulation','giant loop simulation car'],r'loop'),
'coaster faster / g-force':(['roller coaster gets faster and faster','roller coaster at the speed of sound','euthanasia coaster simulation','fastest roller coaster g force'],r'coaster'),
'coaster jump / broken track':(['roller coaster jumps gap','roller coaster missing track simulation','roller coaster jump track','coaster broken track'],r'coaster|track'),
'giant slide would you ride':(['would you ride this water slide','300m water slide skyscraper','impossible water slide simulation','world\'s tallest slide simulation'],r'slide'),
}
I5={     # after #197, Dec 28, 2026: python3 tools/yt_shorts.py 5
'snowball':(['snowball rolling down hill gets bigger simulation','giant snowball vs house simulation','what if a snowball never stopped rolling','giant snowball vs city'],r'snow ?ball|avalanche'),
'hail':(['giant hail simulation','hailstone gets bigger and bigger','what if hail was the size of','giant hail vs car'],r'hail'),
'dominoes':(['domino gets bigger and bigger simulation','giant domino chain simulation','domino knocks down skyscraper','biggest domino simulation'],r'domino'),
'bowling':(['giant bowling ball simulation','bowling ball bigger and bigger','bowling ball vs pins simulation giant','bowling with a wrecking ball'],r'bowling'),
'rolling tyre / wheel':(['giant tire rolling down hill simulation','giant wheel rolls through city simulation','ferris wheel rolling simulation','wheel vs houses simulation'],r'tire|tyre|wheel'),
'treadmill / escalator':(['treadmill faster and faster simulation','escalator too fast simulation','car on treadmill speed','treadmill 1000 mph'],r'treadmill|escalator'),
'pinball / marble':(['giant pinball simulation','marble run giant simulation','giant marble vs','world\'s biggest pinball'],r'pinball|marble'),
'boulder / ball vs stairs':(['giant ball rolling down stairs simulation','car falls down stairs simulation','longest stairs fall simulation','boulder rolling vs car simulation'],r'stair|boulder|ball'),
'truck vs / ramps':(['truck vs giant pothole simulation','cars vs giant pit simulation','cars vs giant bulge simulation','cars vs deep water simulation'],r'cars? |truck'),
'umbrella / parachute':(['jump with umbrella simulation','how big a parachute to land a car','parachute gets bigger simulation','tank parachute simulation'],r'umbrella|parachute'),
'tornado':(['tornado vs simulation','tornado gets stronger simulation','inside a tornado car simulation','tornado size comparison'],r'tornado'),
'tsunami / wave':(['tsunami vs simulation','wave gets bigger simulation','giant wave vs city simulation','tsunami height comparison'],r'tsunami|wave'),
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
    if len(sys.argv)>1: I={'2':I2,'3':I3,'4':I4,'5':I5}[sys.argv[1]]
    with ThreadPoolExecutor(6) as ex:
        J=[(k,q,n) for k in I for q in I[k][0] for n in P]; R=list(ex.map(lambda j:s((j[1],P[j[2]])),J))
    for k in I:
        for n in P:
            d={}; [d.update(r) for j,r in zip(J,R) if j[0]==k and j[2]==n]; w=sorted([x for x in d.values() if re.search(I[k][1],x[0],re.I) and not re.search(NO,x[0],re.I)],key=lambda x:-x[1]); v=[x[1] for x in w]
            print(f"{k:28s}{n:6s} n {len(v):3d} median {int(st.median(v)) if v else 0:>9,} over100K {sum(a>=1e5 for a in v):3d} |",' ; '.join(f'{int(b):,} {a[:48]}' for a,b in w[:3]))
