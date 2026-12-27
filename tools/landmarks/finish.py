import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from post import *
from concurrent.futures import ProcessPoolExecutor
PL={'library':[('grass',-.10,.10,.01,False),('daisy',.105,.12,.012,True),('aster',-.16,.09,.02,False)],
'well':[('grass',-.27,.12,.01,False),('aster',.27,.13,.015,False),('daisy',-.33,.1,.02,False)],
'viewer':[('grass',.27,.16,.01,False),('daisy',-.27,.13,.02,False)],
'easel':[('grass',-.36,.11,.01,False),('aster',-.25,.1,.02,False)],
'hives':[('daisy',-.60,.26,.02,False),('aster',.0,.24,.03,True),('grass',.66,.27,.02,True)],
'clock':[('aster',-.12,.075,.008,False),('daisy',.12,.08,.008,True)],
'cart':[],'stand':[('grass',-.47,.1,.01,False),('daisy',.45,.1,.012,True)]}
H={'library':440,'well':520,'viewer':400,'easel':440,'hives':330,'clock':760,'cart':400,'stand':640}
IN={'cart':[('grass',-.52,.5,.13),('aster',-.80,.52,.12),('grass',.08,.48,.13),('daisy',-.42,.6,.12),('aster',-.10,.5,.12),('daisy',.22,.5,.12),('leaves',-.62,.3,.05),('leaves',.02,.3,.05)]}
def one(n): process(f"{os.environ.get('OUT','out')}/{n}.raw.png",f"{os.environ.get('OUT','out')}/{n}.webp",H[n],plants=PL[n],grain=.035,gain=1.0,sat=.96,inside=IN.get(n))
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex: list(ex.map(one,sys.argv[1:] or list(H)))
