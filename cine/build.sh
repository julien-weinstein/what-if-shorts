#!/bin/bash
# splits "float a = 1, b = a;" into separate declarations (ISPC scopes the whole list at once), compiles, links
cd "$(dirname "$0")"; mkdir -p build
command -v ispc >/dev/null || apt-get install -y ispc >/dev/null 2>&1
python3 - <<'P'
import re
s=open('cine.ispc').read(); out=[]; i=0
pat=re.compile(r'(?<![\w<])((?:const )?(?:uniform )?(?:const )?(?:float<4>|float|vec3|int|bool)) (?=\w+ *=)')
while True:
    m=pat.search(s,i)
    if not m: out.append(s[i:]); break
    out.append(s[i:m.start()]); j=m.end(); d=0; parts=[]; st=j; ok=True
    # inside parentheses of a for(...) or a parameter list? leave alone
    pre=s[max(0,m.start()-5):m.start()]
    if pre.rstrip().endswith('('): out.append(s[m.start():m.end()]); i=m.end(); continue
    while True:
        c=s[j]
        if c in '([{': d+=1
        elif c in ')]}': d-=1
        elif c==',' and d==0: parts.append(s[st:j]); st=j+1
        elif c==';' and d==0: parts.append(s[st:j]); break
        j+=1
    out.append(' '.join(f'{m.group(1)} {p.strip()};' for p in parts)); i=j+1
open('build/cine_x.ispc','w').write(''.join(out))
P
ispc build/cine_x.ispc -O3 --math-lib=fast --opt=fast-math --target=${T:-avx512skx-x16} --pic -o build/cine.o 2> build/err.txt; grep -E "Error" -A4 build/err.txt | head -${N:-40}
gcc -shared -o build/n.so build/cine.o -lm && mv build/n.so build/cine.so && ls -la build/cine.so
