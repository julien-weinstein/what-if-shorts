# test pictures of one landing: bash gpu/jsheet.sh STAGE f,f,f PCT SPP CAM [CAM..]   -> out/jj/STAGE.jpg
cd /home/user/what-if-shorts; s=$1; rm -rf out/jj/t_$s; timeout ${LIM:-280} /home/user/blender-env/bin/python gpu/jview.py $s out/jj/t_$s "${@:2}" > out/jj/v_$s.log 2>&1; grep -a "Error\|drawn" out/jj/v_$s.log | tail -3
python3 -c "
from PIL import Image; import glob,sys
L=[Image.open(f) for f in sorted(glob.glob('out/jj/t_$s/*.jpg'))]; n=$(($#-4)); w,h=L[0].size; S=Image.new('RGB',(n*w,-(-len(L)//n)*h)); [S.paste(i,((k%n)*w,(k//n)*h)) for k,i in enumerate(L)]; S.thumbnail((1900,1900)); S.save('out/jj/$s.jpg')"
