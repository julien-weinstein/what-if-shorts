cd /home/user/what-if-shorts; rm -rf out/jj/orb; timeout 110 /home/user/blender-env/bin/python gpu/jorbit.py out/jj/orb "$@" > out/jj/orb.log 2>&1; grep -a "^[A-Za-z]*Error\|drawn" out/jj/orb.log | tail -4; python3 -c "
from PIL import Image; import glob
L=sorted(glob.glob('out/jj/orb/*.jpg')); S=Image.new('RGB',(1266,356*((len(L)+1)//2))); [S.paste(Image.open(f).resize((633,356)),((i%2)*633,i//2*356)) for i,f in enumerate(L)]; S.save('out/jj/orbs.jpg')"
