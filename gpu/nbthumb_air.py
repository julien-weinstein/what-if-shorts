import sys; sys.path[:0]=['gpu','blender']; import nbair as A, numpy as np, cv2
P='out/nb/'
for n,t,c in (('ua',19.,((-24,-36,13),(-9,5,5),50)),('ub',30.,((-30,-44,15),(-13,7,6.5),50))):
    L,_,_=A.render(1,t,c,1920,1080,sun=(.78,.14,.46)); im=A.film(L); im=np.asarray(im); im=(np.clip(im,0,1)*255).astype('u1') if im.dtype!='u1' else im; cv2.imwrite(P+n+'.png',im[...,::-1])
