import re
def sec(t):
    p=[int(x) for x in re.findall(r'\d+',t or '0')]; return sum(v*60**i for i,v in enumerate(reversed(p)))
