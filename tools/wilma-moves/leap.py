# Off the ground and back: standing to the leaping picture. Every leg is a chain of its own.
from guide import *
L=at('leap',dict(t0=(258,350),t1=(195,335),t2=(170,280),t3=(218,234),rump=(250,375),back=(330,345),withers=(425,330),belly=(400,455),cb=(462,302),cf=(552,365),eye=(570,252),nose=(640,265),jaw=(622,335),top=(560,218),ear=(500,250),
 h1=(270,400),h2=(172,440),h3=(112,492), k1=(290,440),k2=(200,478),k3=(142,526), f1=(490,415),f2=(590,425),f3=(676,444), e1=(530,400),e2=(610,392),e3=(676,408)))
A=dict(STAND,**at('stand',dict(h1=(235,370),h2=(182,435),h3=(190,520), k1=(290,390),k2=(245,445),k3=(278,512), f1=(460,390),f2=(462,455),f3=(472,520), e1=(512,390),e2=(512,455),e3=(540,516))))
H=['cb','cf','eye','nose','jaw','top','ear']
G=[('chain',['t0','t1','t2','t3']),('rig',H),('lin',['rump','back','withers','belly']),('chain',['h1','h2','h3']),('chain',['k1','k2','k3']),('chain',['f1','f2','f3']),('chain',['e1','e2','e3'])]
