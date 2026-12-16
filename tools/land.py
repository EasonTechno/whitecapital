"""Track furniture, vehicle, terrain and drawing-table model."""
from math import sin, cos, tau
from random import Random
NAMES=['foundation','railx','railz','switch','freight','ore','pool','bollard','cursor','invalid','pylon','monument']

def create(m,k):
    if k=='foundation':
        m.box((0,-.94,0),(20.05,.32,12.16),40,.115)
        m.box((0,-.52,0),(20.48,.64,12.48),72,.115)
        m.box((0,-.22,0),(20.66,.29,12.66),237,.105)
        m.box((0,-.065,0),(20.52,.13,12.52),151,.035)
        for x in range(-2,3):
            m.box((x*4,-.51,6.257),(3.94,.44,.03),31,.012)
            for z in [-1,1]:
                m.box((x*4,-.002,6.13*z),(3.98,.015,.19),238,.002)
                for i in range(21):
                    m.box((x*4+(i-10)*.18,.015,6.1*z),(.028,.013,.14 if i%5==0 else .068),49,0)
            for dx in [-1.81,1.81]:
                m.cyl((x*4+dx,-.5,6.28),.105,.055,191,'z',8)
                m.cyl((x*4+dx,-.5,6.315),.048,.03,65,'z',6)
            if x==-1:
                for i in range(3):m.box((-5.28+i*.24,-.5,6.28),(.11,.26,.03),239,0,(0,0,-22))
                for i in range(17):m.box((-4.35+i*.13,-.5,6.28),(.04+i%3*.018,.26,.03),236,0)
            else:
                for i in range(-10,11):m.box((x*4+i*.145,-.51,6.28),(.055,.28,.037),109,0,(0,0,-22))
        for i in range(-1,2):
            m.box((10.24,-.49,i*4),(.05,.45,3.95),209)
            for j in range(-7,8):
                m.box((10.27,-.49,i*4+j*.18),(.04,.29,.095),47,0)
        for x in (-9.1,9.1):
            for z in (-5,5):
                m.cyl((x,-1.18,z),.72,.38,58)
                m.cyl((x,-1.245,z),.74,.076,189)
                m.cyl((x,-1.432,z),.55,.20,29)
    elif k in ('railx','railz','switch'):
        m.box((0,.036,0),(3.99,.074,3.99),155,.025)
        for i in (-1,1):
            for j in (-1,1):
                m.box((i*1.54,.082,j*1.54),(.87,.034,.87),207,.006)
                for s in range(4):m.box((i*1.54,.11,j*1.54+s*.11-.165),(.55,.03,.04),69,0)
        for z in (True,False):
            if (z and k=='railx') or (not z and k=='railz'):continue
            def tie(x,y,q,w,h,d,t):
                if z:m.box((q,y,x),(d,h,w),t,0)
                else:m.box((x,y,q),(w,h,d),t,0)
            tie(0,.08,0,4,.038,1.89,71)
            for i in range(10):
                tie(i*.4-1.8,.128,0,.16,.087,1.63,138)
                for s in (-1,1):
                    tie(i*.4-1.8,.188,s*.54,.12,.063,.28,41)
            for s in (-1,1):
                tie(0,.226,s*.54,4,.129,.087,26)
                tie(0,.3,s*.54,4,.055,.127,213)
                tie(0,.13,s*1.02,4,.14,.076,42)
    elif k=='freight':
        m.box((0,.34,0),(1.28,.19,1.98),37)
        for i in (-1,1):
            for j in (-1,1):
                m.cyl((i*.54,.192,j*.69),.19,.19,40,'x',12)
                m.cyl((i*.65,.192,j*.69),.11,.044,203,'x',12)
        m.box((0,.62,0),(1.32,.52,1.86),237,.08)
        m.box((0,.958,-.49),(1.22,.49,.78),29,.072)
        m.box((0,1.235,-.49),(1.38,.102,.89),221,.047)
        for i in range(5):m.box((0,.902,.14+i*.156),(1.02,.056,.071),57)
        for s in (-1,1):
            for j in range(4):m.box((s*.666,.549,-.33+j*.19),(.018,.26,.09),43,0,(-27,0,0))
            m.cyl((s*.45,.644,-.937),.102,.06,246,'z',12)
    elif k=='ore':
        rng=Random(7)
        for i in range(45):
            a=rng.random()*tau
            r=rng.random()**.64*1.32
            t=rng.choice([47,74,122,163,222])
            s=rng.uniform(.22,.55)*(1.35-r*.5)
            m.box((r*cos(a),.18*s,r*sin(a)),(s,s*1.8,s*1.35),t,.042,(rng.randrange(-36,35),rng.randrange(180),rng.randrange(-40,40)))
    elif k=='pool':
        for i in range(5):
            m.cyl((0,.016+i*.019,0),1.53-i*.207,.03,119-i*12,n=42)
            m.ring((0,.031+i*.019,0),1.51-i*.207,.018,199,n=42)
        m.rod((.96,0,.85),(.96,1.41,.85),.035,39)
        m.box((.96,1.27,.85),(.54,.31,.085),227)
        m.box((.96,1.27,.91),(.46,.21,.069),56)
    elif k=='bollard':
        m.cyl((0,.06,0),.14,.12,38)
        for i in range(7):m.cyl((0,.20+i*.13,0),.079,.13,40 if i%2==0 else 224,n=10)
    elif k in ('cursor','invalid'):
        for x in (-1,1):
            for z in (-1,1):
                for h,t,w in [(.31,245,.175),(.345,20,.099)]:
                    m.box((x*1.6,h,z*1.97),(.84,.03,w),t,0)
                    m.box((x*1.97,h,z*1.6),(w,.03,.84),t,0)
        if k=='invalid':
            for a in (-45,45):m.box((0,.36,0),(.18,.07,4),34,0,(0,a,0))
    elif k=='pylon':
        for i in (-1,1):
            for j in (-1,1):
                m.beam((.7*i,0,.7*j),(.18*i,4.2,.18*j),.087,87)
                for k in range(6):
                    a,b=.7-.086*k,.7-.086*(k+1)
                    m.beam((a*i,.7*k,a*j),(b*i,.7*(k+1),-b*j),.05,113)
        for y in [3.4,4.2]:
            m.box((0,y,0),(3.75,.116,.22),74)
            for i in (-1,1):
                m.beam((0,y-.52,0),(1.57*i,y,0),.072,95)
                for j in range(4):m.cyl((1.53*i,y-.083*j,0),.131,.06,62)
    elif k=='monument':
        for j in range(10):
            m.cyl((0,.23+j*.38,0),1.75-j*.098,.36,236,n=32,top=1.68-j*.098)
            m.cyl((0,.44+j*.38,0),1.74-j*.098,.09,66,n=32)
        m.cyl((0,6,0),.62,5,218,top=.24)
        for i in range(12):
            a=i*tau/12
            m.rod((cos(a)*1.62,.48,sin(a)*1.62),(cos(a)*.29,8.3,sin(a)*.29),.058,52)
        with m.spin((0,8,0),'y',28):
            for y in [6.3,7.2,8.1]:m.ring((0,y,0),1.54,.087,38,(.44,1,0))
        m.rod((0,8,0),(0,9.77,0),.093,35)
