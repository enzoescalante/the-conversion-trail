# Sizes and file names: every picture at the size the trail draws it, and at twice that for large or dense screens.
import os
from PIL import Image
O=os.environ.get('OUT','out'); D=os.environ['TRAIL_ART']
def put(i,k,q,q2):
    i.save(D+'2x/'+k+'.webp',quality=q2,method=6); h=i.resize((round(i.width/2),round(i.height/2)),Image.LANCZOS); h.save(D+k+'.webp',quality=q,method=6); print(k,h.size,os.path.getsize(D+k+'.webp')//1024,os.path.getsize(D+'2x/'+k+'.webp')//1024)
for s,k in(('far','sky-am'),('far2','sky-pm')):
    for n,p in((1,'a'),(2,'b')): put(Image.open(O+'/'+s+p+'.png').convert('RGB'),k+str(n),90,86)
for n in range(10):
    i=Image.open(O+'/tree%d@2.png'%n)
    if n<5: i.save(D+'2x/tree%d.webp'%n,quality=80,method=6); print('tree',n,os.path.getsize(D+'2x/tree%d.webp'%n)//1024)
    else: put(i,'tree%d'%n,82,80)
