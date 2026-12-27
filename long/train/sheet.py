# python3 sheet.py DIR OUT [cols] [width]: contact sheet
import sys,glob; from PIL import Image
F=sorted(f for f in glob.glob(sys.argv[1]+'/*.jpg') if 'tmp' not in f); c=int(sys.argv[3]) if len(sys.argv)>3 else 2; w=int(sys.argv[4]) if len(sys.argv)>4 else 768; h=w*9//16
M=Image.new('RGB',(w*c,h*-(-len(F)//c)))
for i,f in enumerate(F): M.paste(Image.open(f).resize((w,h)),(i%c*w,i//c*h))
M.save(sys.argv[2],quality=88)
