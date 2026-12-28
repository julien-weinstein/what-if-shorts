# quick check of an exact angle: python3 tools/yt_quick.py long|shorts 'title must match' 'search 1' 'search 2' ..   medians last month / this year / all time, flops included
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); A = sys.argv; sys.argv = ['x', 'TRAIN']
import re, statistics as st; from concurrent.futures import ThreadPoolExecutor
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'yt_topic.py')).read().split("I={'TRAIN'")[0]; exec(src); import yt_shorts as Y
kind, rx, Q = A[1], A[2], A[3:]; NO = r'roblox|minecraft|gta|lego|song|toy|review|news|lyric'
P = {'month': 'EgYIBBABGAM%3D', 'year': 'EgYIBRABGAM%3D', 'all': 'EgQQARgD'} if kind == 'long' else Y.P; J = [(q, n) for q in Q for n in P]
with ThreadPoolExecutor(6) as ex: R = list(ex.map(lambda j: s((j[0], P[j[1]])) if kind == 'long' else [(k, *v, '', '', '') for k, v in Y.s((j[0], P[j[1]])).items()], J))
for n in P:
    d = {x[0]: x for j, r in zip(J, R) if j[1] == n for x in r if re.search(rx, x[1], re.I) and not re.search(NO, x[1], re.I) and (kind != 'long' or sec(x[4]) >= 180)}; v = sorted(d.values(), key=lambda x: -x[2])
    print(f'{n:6s} n {len(v)} median {int(st.median([x[2] for x in v])) if v else 0:,}'); [print(f'     {int(x[2]):>10,} {x[1][:75]} | {x[3]}') for x in v[:8]]
