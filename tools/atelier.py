"""白都 · 第二工场 / Machine tools, metrology and railway carriage works.

Each fixture, stock and cutting tool is authored in metres, y up. White enamel
marks the castings, bare steel the movable slides and black the line shafting.
Record actuator groups at their mechanical datum: travel is added at runtime.
"""
from math import tau, sin, cos, degrees, pi, atan2
if __package__:
    from .advanced import _dial, _vent, _badge, _cabinet, _rail, _ladder
else:
    from advanced import _dial, _vent, _badge, _cabinet, _rail, _ladder

INK, COAL, IRON, STEEL, CAST, IVORY, WHITE = 24, 48, 83, 143, 185, 228, 250
S = (-1, 1)


def _circle(n, phase=0):
    for i in range(n):
        angle = tau*i/n + phase
        yield cos(angle), sin(angle)


def _bolts(m, x, y, z, r, count=8, size=.032, tone=COAL, axis='y'):
    for a, b in _circle(count):
        p = {'x':(x, y+r*a, z+r*b), 'y':(x+r*a, y, z+r*b), 'z':(x+r*a, y+r*b, z)}[axis]
        m.cyl(p, size, size, tone, axis, 6)


def _motor(m, x, z, base, r=.218, h=.58):
    """Vertical induction motor with radial fin pack, cable box and fan cowl."""
    m.cyl((x, base+.042, z), r*1.19, .084, INK)
    m.cyl((x, base+h*.49, z), r*.87, h*.87, IRON)
    for a, b in _circle(10):
        m.box((x+r*.9*a, base+h*.48, z+r*.9*b),
              (r*.29, h*.69, r*.151), CAST, 0, (0, -degrees(atan2(b,a)), 0))
    m.cyl((x, base+h*.9, z), r*1.09, h*.19, IVORY)
    m.cyl((x, base+h, z), r*.78, .02, INK)
    for i in range(-2,3):
        m.box((x+i*r*.24, base+h+.015, z), (.017,.018,r*1.37), CAST, 0)
    m.box((x+r*.94, base+h*.57, z), (r*.46, h*.36, r*.79), IVORY)


def _dialwheel(m, x, y, z, r=.17):
    """Handwheel on a shaft coming out of a +Z face."""
    m.cyl((x,y,z+.081), .31*r,.18, IRON,'z',12)
    z += .153
    m.ring((x,y,z), r, r*.114, COAL, 'z', 22)
    for a,b in _circle(3):
        m.beam((x,y,z),(x+r*a,y+r*b,z),r*.18, CAST)
    m.cyl((x,y,z+.038), .20*r,.048, IVORY,'z',6)
    m.cyl((x+r,y,z+.059), .132*r,.12, INK, 'z', 10)
    m.ball((x+r,y,z+.116), r*.185, STEEL, 8)


def _operator(m,x,z,h=1.53):
    """Freestanding pendant with tiny scale readout and a six-key control pad."""
    m.box((x,.304,z),(.445,.128,.38), COAL)
    m.cyl((x,(h+.25)/2,z),.061,h-.25, STEEL,n=12)
    m.cyl((x,.445,z),.098,.18, IVORY,n=12)
    m.box((x,h,z),(.597,.53,.212), WHITE,.052)
    m.box((x,h+.07,z+.105),(.49,.252,.028),INK,.01)
    for j,w in enumerate([.16,.31,.22,.374]):
        m.box((x-.197+w/2,h+.144-j*.046,z+.121),(w,.018,.007),CAST,0)
    for j in range(6):
        m.cyl((x+(j-2.5)*.079,h-.142,z+.127),.029,.051, COAL if j<5 else STEEL,'z',10)
    for i in S:
        m.pipe([(x+.28*i,h-.169,z),(x+.35*i,h-.169,z),
                (x+.35*i,h+.162,z),(x+.28*i,h+.162,z)],.021,IRON,6)
    m.box((x,h,z-.112),(.39,.24,.02),STEEL,0)
    for j in range(5):
        m.box((x,h+(j-2)*.038,z-.128),(.31,.021,.02),COAL,0)


def _tray(m, x, z, width, depth, top=.52, tone=CAST):
    """Fabricated tray with recessed feet and bolted corner ears."""
    m.box((x,(top+.19)/2,z),(width-.07,top-.29,depth-.07),COAL,.046)
    m.box((x,top-.054,z),(width,.108,depth),tone,.029)
    for sx in S:
        for sz in S:
            u,v=x+(width/2-.124)*sx,z+(depth/2-.124)*sz
            m.cyl((u,top+.01,v),.062,.026,IRON,n=12)
            m.cyl((u,top+.033,v),.043,.029,WHITE,n=6)
        m.box((x+sx*(width/2-.022),(top+.24)/2,z),(.021,(top-.24)*.32,depth*.69),INK,0)


def _platen(m,x,y,z,w,d,count=8,thick=.16):
    """T-slot table with grooves in Z. y is top of the deck."""
    m.box((x,y-thick/2,z),(w,thick,d),STEEL,.026)
    m.box((x,y-.037,z),(w-.021,.069,d-.007), COAL,.008)
    for i in range(count):
        u=x+w*((i+.5)/count-.5)
        m.box((u,y-.019,z),(w/count-.037,.038,d-.012),IVORY,.01)
        for s in S:
            m.cyl((u,y+.004,z+s*(d/2-.084)),.021,.012,IRON,n=6)


def _knee(m,x,z,w,d,base,top):
    """Gusseted cast-iron knee with service doors, louvres and clean-out slots."""
    h=top-base
    m.box((x,base+.06,z),(w+.085,.12,d+.08),INK)
    m.box((x,base+h*.52,z),(w,h-.085,d),IVORY,.061)
    m.box((x,top-.052,z),(w+.062,.104,d+.077),STEEL)
    for s in S:
        m.box((x,base+h*.519,z+s*d/2),(w*.81,h*.63,.033),IRON,.008)
        m.box((x,base+h*.519,z+s*(d/2+.024)),(w*.764,h*.584,.029),CAST,.009)
        for j in S:
            for i in S:
                m.cyl((x+w*.34*i,base+h*(.52+j*.25),z+s*(d/2+.046)),.021,.024,COAL,'z',6)
        for j in range(5):
            m.box((x+s*w/2,base+h*(.304+j*.059),z),(.032,.028,d*.6),COAL,0)
    _vent(m,x,base+h*.435,z+d/2+.04,w*.59,h*.23,4)
    _badge(m,x,base+h*.672,z+d/2+.04,min(w*.51,h*.5))


def _ruler(m,x,y,z,w,count=18):
    m.box((x,y,z),(w,.098,.023),IVORY,0)
    for j in range(count+1):
        h=.071 if not j%5 else .037
        m.box((x+w*.962*(j/count-.5),y-.047+h/2,z+.014),(.012,h,.008),INK,0)


def _chuck(m,x,y,z,r=.43):
    """Three-jaw scroll chuck, keyed jaws facing positive X."""
    m.cyl((x,y,z),r,.272,CAST,'x',32)
    for s in S:
        m.cyl((x+s*.097,y,z),r+.009,.029,COAL,'x',32)
    m.cyl((x+.14,y,z),r*.793,.031,IRON,'x',28)
    m.cyl((x+.165,y,z),r*.659,.024,INK,'x',24)
    _bolts(m,x+.143,y,z,r*.893,9,.024,COAL,'x')
    for a,b in _circle(3,.38):
        angle=degrees(atan2(b,a))
        for dx,size,tone in [(0,.645,IVORY),(.065,.456,STEEL)]:
            m.box((x+.194+dx,y+.56*r*a,z+.56*r*b),
                  (.09,size*r,.29*r),tone,.012,(angle,0,0))
        m.cyl((x+.308,y+.66*r*a,z+.66*r*b),.026,.022,INK,'x',6)


def _vise(m,x,y,z,w=.8,d=.59):
    m.box((x,y+.062,z),(w,.124,d),IRON)
    for s in S:
        m.box((x+s*.281*w,y+.184,z),(.18*w,.25,d*.87),IVORY)
        m.box((x+s*.155*w,y+.242,z),(.07*w,.132,d*.89),COAL)
        for i in S:
            m.cyl((x+s*.279*w,y+.316,z+i*.261*d),.024,.023,IRON,n=6)
    m.box((x,y+.236,z),(.25*w,.232,d*.6),CAST)
    m.cyl((x+w*.419,y+.155,z),.057,.266,STEEL,'x',10)
    m.cyl((x+w*.54,y+.155,z),.034,.62,COAL,'z',10)


def _gear(m,x,y,z,r=.6,h=.16,teeth=24):
    m.cyl((x,y,z),r*.937,h,STEEL,n=40)
    m.cyl((x,y+.48*h,z),r*.776,h*.226,INK,n=36)
    for a,b in _circle(teeth):
        angle=-degrees(atan2(b,a))
        m.box((x+r*.956*a,y,z+r*.956*b),(.171*r,h,.99*pi*r/teeth),IVORY,.014,(0,angle,0))
    for a,b in _circle(6):
        m.beam((x,y+.59*h,z),(x+r*.788*a,y+.59*h,z+r*.788*b),.089*r,CAST,h*.32)
    m.cyl((x,y+.522*h,z),r*.32,h*.74,IVORY)
    m.cyl((x,y+.787*h,z),r*.178,h*.322,COAL,n=12)
    _bolts(m,x,y+.54*h,z,r*.863,12,r*.028,COAL)


def _rails_x(m,y,z,w,spacing):
    for s in S:
        m.box((0,y,z+s*spacing),(w,.09,.125),COAL)
        m.box((0,y+.046,z+s*spacing),(w,.037,.086),WHITE,.01)
    m.cyl((0,y,z),.043,w,STEEL,'x',12)


def lathe(m):
    """Bed lathe: independent carriage, cross slide and a live centre."""
    for s in S:
        _knee(m,1.189*s,0,.832,1.46,.24,1.288)
    m.box((0,.58,-.514),(2.18,.427,.16),STEEL)
    m.box((0,1.294,0),(3.54,.172,1.59),INK)
    _rails_x(m,1.424,0,3.463,.49)
    for y,r in [(1.17,.042),(1.034,.032)]:
        m.cyl((0,y,.832),r,3.15,STEEL,'x',12)
    for x in (-1.465,1.464):
        m.box((x,1.151,.789),(.169,.27,.195),IRON)
    m.box((-1.223,2.022,0),(.809,1.074,1.183),IVORY,.103)
    m.box((-1.223,2.581,0),(.823,.125,1.177),COAL)
    _vent(m,-1.219,2.307,.588,.612,.255)
    for j in range(3):
        m.cyl((-1.45+.218*j,1.89,.624),.077,.097,COAL,'z',16)
        m.beam((-1.45+.218*j,1.9,.685),(-1.397+.218*j,2.031,.712),.036,STEEL)
    m.cyl((-1.661,2.087,0),.371,.111,IRON,'x',28)
    _bolts(m,-1.72,2.087,0,.303,10,.025,IVORY,'x')
    with m.spin((0,2.087,0),'x',121):
        _chuck(m,-.707,2.087,0)
        m.cyl((.238,2.087,0),.149,1.327,STEEL,'x')
        m.cyl((-.142,2.087,0),.206,.612,CAST,'x')
        for i in range(5):
            m.cyl((-.374+i*.096,2.087,0),.209,.019,IRON,'x')
    m.box((1.263,1.596,0),(.633,.23,1.116),COAL)
    m.box((1.319,1.951,0),(.481,.515,.562),IVORY)
    m.cyl((1.319,2.087,0),.277,.482,IVORY,'x')
    m.cyl((1.081,2.087,0),.121,.27,IRON,'x')
    m.cyl((.938,2.087,0),.009,.14,CAST,'x',16,.113)
    m.cyl((1.641,2.087,0),.046,.208,STEEL,'x')
    m.ring((1.743,2.087,0),.19,.029,COAL,'x',18)
    for a,b in _circle(4):
        m.beam((1.741,2.087,0),(1.741,2.087+.188*a,.188*b),.026,IRON)
    with m.slide((.445,0,0),3.25):
        m.box((.194,1.575,.135),(.69,.185,1.561),CAST)
        m.box((.194,1.299,.923),(.636,.605,.252),IVORY)
        _dialwheel(m,.093,1.302,1.049,.182)
        _ruler(m,.195,1.534,1.059,.549,10)
        m.box((.194,1.719,.471),(.477,.143,.699),IRON)
        m.box((.194,1.92,.451),(.309,.329,.32),CAST)
        m.box((.194,2.062,.287),(.121,.063,.281),INK,0)
        m.box((.194,2.111,.451),(.325,.077,.366),INK)
        for s in S:
            for e in S:
                m.cyl((.194+.112*s,2.156,.451+.098*e),.026,.064,IVORY,n=6)
        m.rod((.194,2.135,.451),(.194,2.326,.713),.034,STEEL)
        m.ball((.194,2.326,.713),.062,COAL,8)
    m.box((0,1.838,-.749),(2.352,.908,.083),CAST)
    m.pipe([(-1.333,2.619,-.349),(-1.333,2.854,-.349),(-.51,3.011,-.256),(-.272,2.93,-.084)],.037,IRON,8)
    m.cyl((-.272,2.883,-.084),.166,.131,WHITE,'y',18,.06)
    _cabinet(m,1.13,-1.247,.855,1.19,.612)
    _operator(m,-1.206,1.414,1.523)
    m.pipe([(1.2,.543,-.947),(1.2,.543,-.74)],.06,INK,8)


def planer(m):
    """Long pass planing table sliding between fluted gantry uprights."""
    _tray(m,0,0,3.474,3.425,.56)
    for s in S:
        x=1.252*s
        m.box((x,1.89,-.27),(.453,2.67,.73),IVORY,.062)
        m.box((x,.788,-.27),(.608,.483,.889),IRON)
        m.box((x,3.054,-.27),(.545,.171,.793),INK)
        for e in S:
            m.box((x+.148*e,1.921,.116),(.04,2.119,.06),STEEL,0)
            m.box((x+e*.236,1.873,-.27),(.025,1.52,.335),CAST,0)
        for i in range(8):
            m.box((x,1.148+.184*i,.109),(.157,.078,.042),IRON,0)
        m.box((s*.5,.691,0),(.22,.26,3.24),IRON)
        m.box((s*.5,.835,0),(.153,.058,3.202),WHITE)
        for i in range(12):
            m.box((s*.793,.609,-1.444+i*.26),(.17,.093,.127),STEEL,0)
    m.cyl((0,.729,0),.081,3.07,INK,'z')
    with m.slide((0,0,.892),3.64):
        _platen(m,0,1.088,-.446,1.515,2.276,8,.228)
        m.box((0,1.217,-.446),(1.035,.261,1.887),CAST)
        for i in range(5):
            m.box(((i-2)*.201,1.35,-.446),(.043,.009,1.862),IRON,0)
        for e in S:
            for s in S:
                m.box((.542*s,1.161,-.446+.711*e),(.244,.143,.184),INK)
                m.cyl((.607*s,1.25,-.446+.711*e),.042,.052,WHITE,n=6)
    m.box((0,3.407,-.27),(3.287,.43,.868),WHITE,.068)
    m.box((0,3.628,-.27),(3.315,.096,.917),IRON)
    _badge(m,0,3.407,.167,.761)
    for s in S:
        _motor(m,1.247*s,-.27,3.673,.218,.428)
        _vent(m,1.088*s,3.404,.166,.598,.21,4)
    m.box((0,2.494,.295),(2.994,.481,.336),CAST)
    m.cyl((0,2.521,.485),.071,3.198,INK,'x')
    _ruler(m,0,2.349,.476,2.877,31)
    for x in (-.405,.405):
        m.box((x,2.331,.532),(.411,.734,.385),WHITE)
        m.box((x,1.875,.548),(.181,.897,.234),IRON)
        m.box((x,1.512,.548),(.233,.206,.26),INK)
        m.box((x,1.382,.543),(.105,.078,.148),STEEL)
        _dialwheel(m,x,2.331,.727,.131)
    _operator(m,1.313,1.21,1.567)
    _cabinet(m,-1.256,-1.277,.743,.998,.616,.56)


def drillpress(m):
    """Radial drilling arm on a split pillar with separate lift and feed motors."""
    _tray(m,0,0,3.446,2.923,.493)
    x,z=-1.026,-.31
    for y,r,h,c in [(.591,.604,.198,IRON),(.755,.48,.22,IVORY),(2.357,.328,3.091,CAST),
                    (2.514,.463,.883,WHITE),(2.077,.489,.104,COAL),(2.957,.49,.099,COAL),
                    (3.914,.396,.217,IVORY),(4.042,.439,.067,IRON)]:
        m.cyl((x,y,z),r,h,c,n=32)
    _bolts(m,x,.698,z,.545,12)
    _motor(m,x,z,4.08,.234,.433)
    m.cyl((x-.473,2.239,z),.069,3.409,INK,n=14)
    for i in range(13):
        m.cyl((x-.473,1.032+i*.076,z),.079,.031,CAST,n=10)
    m.box((x-.32,3.883,z),(.57,.183,.333),IRON)
    m.box((.379,2.571,z),(2.434,.611,.597),IVORY,.052)
    m.box((.827,2.269,z),(1.49,.175,.474),IRON)
    for s in S:
        m.box((.417,2.566+s*.201,.008),(2.302,.078,.093),STEEL)
    _ruler(m,.42,2.551,.031,2.268,24)
    m.cyl((.461,2.697,-.671),.046,2.128,COAL,'x',12)
    m.box((.568,2.583,.304),(.646,.976,.646),WHITE,.092)
    _motor(m,.568,.304,3.067,.231,.571)
    _vent(m,.572,2.891,.625,.388,.181,4)
    m.cyl((.568,2.106,.304),.242,.219,COAL)
    with m.slide((0,-.252,0),2.627):
        m.cyl((.568,2.064,.304),.135,.762,STEEL)
        m.cyl((.568,1.794,.304),.183,.252,IRON,'y',20,.205)
        for i in range(4):
            m.cyl((.568,1.717+.045*i,.304),.203,.022,CAST)
        m.cyl((.568,1.514,.304),.045,.339,INK,n=10)
        for j in range(15):
            m.box((.568,1.384+.018*j,.304),(.108,.022,.038),STEEL,0,(0,25*j,0))
    with m.hinge((.568,2.46,.633),'z',19,2.627):
        m.cyl((.568,2.46,.695),.101,.203,IRON,'z',16)
        for a,b in _circle(3):
            m.rod((.568,2.46,.774),(.568+.405*a,2.46+.405*b,.843),.025,STEEL,8)
            m.ball((.568+.405*a,2.46+.405*b,.843),.066,INK,10)
    _platen(m,.571,.783,.304,1.457,1.389,7,.293)
    _vise(m,.568,.783,.304,.91,.813)
    _cabinet(m,1.103,-1.052,.89,.776,.664,.493)
    _dial(m,x,2.567,.14,.173)
    _badge(m,-.228,2.842,.001,.373)
    m.pipe([(.602,3.22,.201),(.482,3.681,-.158),(-.171,3.817,-.334),(-.794,3.53,-.387)],.036,INK,8)
    m.pipe([(x,2.152,.069),(x,1.996,.538),(-.484,1.692,.692),(.092,1.516,.506),(.288,1.203,.351)],.038,COAL,8)
    _operator(m,-1.205,1.121,1.241)


def broach(m):
    """Through-bore pull broach with progressively taller teeth and oil recovery."""
    _knee(m,0,.397,3.391,1.38,.24,1.296)
    m.box((0,1.356,.397),(3.547,.133,1.481),COAL)
    _rails_x(m,1.472,.397,3.433,.55)
    # The pull cylinder retracts to the left of the fixed bore fixture.
    m.box((-1.09,1.618,.397),(1.222,.196,.962),CAST)
    for x in (-1.577,-.589):
        m.box((x,1.822,.397),(.161,.583,.74),WHITE)
        m.cyl((x,2.063,.397),.372,.183,WHITE,'x',28)
        for s in S:
            m.cyl((x,1.889,.397+s*.314),.046,.26,INK,n=6)
    m.cyl((-1.084,2.063,.397),.272,1.038,IRON,'x')
    for j in range(8):
        m.cyl((-1.464+.109*j,2.063,.397),.288,.044,CAST,'x')
    for a,b in _circle(6):
        m.cyl((-1.08,2.063+.324*a,.397+.324*b),.027,1.258,INK,'x',8)
    m.box((.635,1.77,.397),(.223,.469,1.062),IVORY)
    m.cyl((.635,2.063,.397),.487,.259,WHITE,'x',32)
    m.cyl((.775,2.063,.397),.388,.133,IRON,'x',32)
    m.cyl((.872,2.063,.397),.279,.105,CAST,'x',24)
    m.cyl((.928,2.063,.397),.205,.012,INK,'x',24)
    _bolts(m,.77,2.063,.397,.442,12,.029,COAL,'x')
    with m.slide((-.414,0,0),3.3):
        m.cyl((-.143,2.063,.397),.111,1.849,CAST,'x')
        m.cyl((.302,2.063,.397),.178,.214,COAL,'x')
        for j in range(19):
            m.cyl((.44+j*.069,2.063,.397),.185-j*.004,.067,IRON,'x',14,.074)
        m.cyl((1.728,2.063,.397),.075,.15,STEEL,'x',14)
    # Return tank with two oil pumps and flanged pressure hoses.
    _cabinet(m,-.614,-.989,2.04,1.19,.984)
    for x in (-1.139,-.041):
        _motor(m,x,-.967,1.431,.24,.681)
        m.pipe([(x,1.56,-.935),(x,1.536,-.317),(x,2.064,-.287),(-1.1+x*.304,2.064,.178)],.055,INK,8)
        m.cyl((x,1.536,-.569),.086,.083,CAST,'z',10)
    _dial(m,-.616,1.212,-.495,.171)
    _operator(m,1.263,1.461,1.399)
    _badge(m,1.289,1.351,1.134,.42)
    _tray(m,1.159,-.955,1.223,1.008,.458)
    for j in range(5):
        m.cyl((.684+j*.239,.749,-.955),.291,.197,CAST,'x')
        m.cyl((.684+j*.239,.749,-.955),.144,.203,COAL,'x')
    _ruler(m,-.673,1.366,1.145,1.828,18)
    _dialwheel(m,1.157,.896,1.11,.235)


def hobber(m):
    """Pinion blank indexed against an exposed fluted hob and live centre."""
    _tray(m,0,0,3.42,3.4,.663)
    x,z=.189,.548
    for y,r,h,c in [(.787,.958,.248,IRON),(1.084,.839,.36,IVORY),
                    (1.291,.942,.097,INK),(1.406,.923,.138,STEEL)]:
        m.cyl((x,y,z),r,h,c,n=36)
    _bolts(m,x,.916,z,.899,18)
    with m.spin((x,0,z),'y',12):
        _gear(m,x,1.676,z,.867,.391,30)
        m.cyl((x,2.166,z),.119,.504,STEEL)
        m.cyl((x,2.121,z),.161,.127,INK,n=8)
    # Travelling cutter head with angled facets packed on an X arbor.
    m.box((-.359,1.191,-.997),(2.494,1.05,1.08),IVORY,.075)
    m.box((-.359,1.733,-.961),(2.52,.107,1.104),INK)
    for u in (-.839,1.096):
        m.box((u,1.494,-.56),(.308,1.62,.514),WHITE,.071)
        m.cyl((u,1.877,-.56),.273,.389,CAST,'x')
    with m.spin((0,1.877,-.56),'x',-136):
        m.cyl((.117,1.877,-.56),.101,2.316,STEEL,'x')
        for i in range(11):
            xx=-.45+i*.115
            m.cyl((xx,1.877,-.56),.207,.106,COAL,'x',12)
            for a,b in _circle(6,i*.23):
                m.box((xx,1.877+.218*a,-.56+.218*b),
                      (.073,.079,.122),CAST,0,(degrees(atan2(b,a)),0,0))
    _motor(m,-1.232,-1.033,1.788,.255,.687)
    m.box((-1.246,1.684,.551),(.405,2.041,.553),IVORY)
    m.box((-1.246,.867,.551),(.555,.383,.78),IRON)
    for s in S:
        m.box((-1.246+.125*s,1.886,.845),(.045,1.465,.048),COAL,0)
    m.box((-.6,2.693,.548),(1.916,.338,.481),WHITE,.055)
    m.box((-.6,2.889,.548),(1.906,.083,.511),COAL)
    m.cyl((x,2.556,z),.251,.408,IVORY)
    m.cyl((x,2.376,z),.169,.147,IRON)
    _dialwheel(m,-1.222,1.925,.841,.19)
    _badge(m,-.561,2.689,.789,.658)
    _vent(m,.083,1.314,-.461,.717,.382,5)
    _operator(m,1.462,1.197,1.318)
    m.pipe([(1.119,1.596,-.545),(1.438,1.596,-.544),(1.438,2.446,-.544),
            (.773,2.545,-.404),(.449,2.291,-.293)],.037,IRON,8)


def grinder(m):
    """Abrasive wheel with a segmented hood over a traversing magnetic chuck."""
    _knee(m,0,.508,2.787,1.789,.24,1.184)
    m.box((-.373,1.788,-.911),(.988,3.096,.927),IVORY,.115)
    m.box((-.373,.557,-.911),(1.315,.634,1.202),IRON)
    m.box((-.373,3.371,-.911),(1.052,.16,.974),COAL)
    _motor(m,-.373,-.911,3.446,.269,.398)
    for s in S:
        m.box((-.373+s*.281,2.312,-.421),(.104,1.898,.091),IRON)
    _rails_x(m,1.228,.622,2.862,.548)
    with m.slide((1.124,0,0),3.11):
        _platen(m,-.562,1.504,.622,2.422,1.202,12,.211)
        m.box((-.562,1.584,.622),(2.023,.164,.811),COAL)
        for i in range(15):
            m.box((-1.535+i*.139,1.682,.622),(.115,.041,.81),STEEL,0)
        m.box((-.562,1.743,.622),(1.814,.082,.489),IVORY,.017)
    x,y,z=-.106,2.49,.61
    m.box((-.245,2.485,-.171),(1.017,.947,.691),WHITE,.1)
    m.cyl((x,y,.203),.353,.651,IRON,'z')
    with m.spin((x,y,z),'z',-118):
        m.cyl((x,y,z),.702,.354,CAST,'z',48)
        m.cyl((x,y,z+.184),.441,.052,IVORY,'z',32)
        m.cyl((x,y,z+.224),.284,.081,IRON,'z',24)
        m.cyl((x,y,z+.288),.138,.092,COAL,'z',6)
        _bolts(m,x,y,z+.264,.208,8,.034,WHITE,'z')
        for a,b in _circle(8):
            m.box((x+.366*a,y+.366*b,z+.215),(.118,.038,.016),COAL,0,(0,0,degrees(atan2(b,a))))
    for j in range(13):
        a=(j-6)*pi/13
        m.box((x+.821*sin(a),y+.821*cos(a),z),(.222,.168,.515),IVORY,.025,(0,0,-degrees(a)))
        m.box((x+.821*sin(a),y+.821*cos(a),z+.267),(.218,.085,.03),IRON,.009,(0,0,-degrees(a)))
    m.pipe([(-.634,2.573,-.026),(-1.07,2.611,.298),(-1.09,2.183,.598),(-.73,1.955,.617)],.042,COAL,8)
    _cabinet(m,1.127,-.868,1.019,1.619,.859)
    _dial(m,1.13,1.611,-.436,.135)
    _dialwheel(m,-.982,.892,1.404,.221)
    _dialwheel(m,1.008,.89,1.404,.174)
    _ruler(m,0,1.121,1.438,1.438,20)
    m.pipe([(1.019,1.64,-.801),(1.019,2.119,-.801),(-.327,2.119,-.801)],.061,IRON,8)


def boringmill(m):
    """Vertical boring mill with four-jaw faceplate, tall quill and side ram."""
    _tray(m,0,0,3.46,3.441,.559)
    x,z=.106,.255
    m.cyl((x,.801,z),1.303,.496,IVORY,n=40,top=1.168)
    m.cyl((x,1.053,z),1.253,.112,IRON,n=40)
    with m.spin((x,0,z),'y',34):
        m.cyl((x,1.183,z),1.222,.154,CAST,n=44)
        _bolts(m,x,1.267,z,1.127,28,.027)
        for a,b in _circle(4):
            px,pz=x+.952*a,z+.952*b
            m.box((px,1.385,pz),(.251,.247,.268),INK)
            m.box((px,1.529,pz),(.221,.049,.231),IVORY)
            m.cyl((px,1.569,pz),.056,.06,IRON,n=6)
        m.cyl((x,1.583,z),.832,.658,STEEL,n=40)
        m.cyl((x,1.924,z),.859,.096,IVORY,n=40)
        m.cyl((x,1.977,z),.636,.02,INK,n=40)
        _bolts(m,x,1.981,z,.753,16,.031)
        for i in range(4):
            m.cyl((x,1.365+i*.124,z),.84,.03,COAL,n=40)
    m.box((-.392,2.111,-1.245),(1.342,3.102,.739),IVORY,.095)
    m.box((-.392,3.716,-.59),(1.462,.475,2.252),WHITE,.084)
    m.box((-.392,3.989,-.59),(1.479,.101,2.287),COAL)
    _motor(m,-.819,-1.115,4.038,.253,.621)
    for s in S:
        m.box((-.392+.445*s,2.407,-.861),(.105,2.058,.125),IRON)
    m.cyl((x,3.787,z),.389,1.073,IVORY,n=28)
    m.cyl((x,4.331,z),.371,.11,IRON)
    _bolts(m,x,4.393,z,.288,10)
    with m.slide((0,-.39,0),4.1):
        m.cyl((x,3.313,z),.206,1.44,STEEL)
        m.cyl((x,2.627,z),.268,.144,INK)
        m.box((x+.217,2.486,z),(.647,.177,.264),CAST)
        m.box((x+.489,2.314,z),(.117,.229,.154),COAL)
    _knee(m,-1.402,.272,.406,.879,.559,2.74)
    m.box((-1.214,2.179,.29),(.688,.67,.941),WHITE)
    _dialwheel(m,-1.239,2.226,.755,.191)
    _vent(m,-.582,3.72,.54,.814,.249,5)
    _cabinet(m,1.089,-1.173,.92,1.884,.751,.559)
    _operator(m,1.305,1.358,1.679)
    m.pipe([(1.091,2.414,-1.117),(1.095,3.217,-1.117),(.188,3.217,-1.117)],.085,IRON,10)
    _badge(m,-.652,3.485,.539,.443)
    for s in S:
        m.box((-.392+s*.736,3.69,-.614),(.047,.154,1.419),IRON)
        for j in range(5):
            m.cyl((-.392+s*.769,3.69,-1.173+j*.285),.028,.027,WHITE,'x',6)



def slotter(m):
    """Vertical keyseater. The thin tool passes into a bored ring on a swivel saddle."""
    _tray(m,0,0,3.216,3.468,.599)
    m.box((-.263,1.985,-.869),(1.522,2.786,1.186),IVORY,.136)
    for s in S:
        m.beam((-.263+s*.628,.712,-.073),(-.263+s*.628,2.118,-.584),.202,CAST,.201)
        m.box((-.263+s*.691,3.167,-.355),(.177,.675,1.735),IRON)
    m.box((-.263,3.509,-.431),(1.501,.675,2.003),WHITE,.093)
    m.box((-.263,3.871,-.431),(1.52,.115,2.039),COAL)
    _motor(m,-.526,-.972,3.923,.338,.523)
    _badge(m,.066,2.495,-.27,.364)
    # Exposed drive belt, two pulley flanges and a full-height rack scale.
    m.cyl((.725,3.371,-.932),.086,.576,IRON,'x',12)
    m.cyl((.936,3.371,-.932),.172,.122,COAL,'x',24)
    m.cyl((1.003,3.371,-.932),.128,.033,WHITE,'x',20)
    _bolts(m,1.021,3.371,-.932,.091,6,.019,COAL,'x')
    for sign in S:
        m.beam((.926,2.646,-.932+.672*sign),(.926,3.455,-.932+.145*sign),.051,INK,.088)
        m.box((-.263+sign*.662,2.035,-.258),(.098,1.57,.062),STEEL)
        for j in range(13):
            m.box((-.263+sign*.662,1.354+j*.111,-.221),(.066 if j%4==0 else .04,.022,.013),INK,0)
    m.pipe([(-.65,2.279,-.294),(-.652,2.247,.181),(-.82,2.476,.943),
            (-.787,2.087,1.204),(-.565,1.728,1.102)],.034,IRON,8)
    _ruler(m,0,.519,1.747,1.286,14)
    for i in range(8):
        m.box((.496,3.436,-.986+i*.133),(.033,.375,.059),IRON,0)
    m.cyl((.857,2.23,-.932),.168,1.065,STEEL,'x')
    with m.spin((.949,2.23,-.932),'x',-119):
        m.ring((.926,2.23,-.932),.687,.109,COAL,'x',36)
        m.ring((1.014,2.23,-.932),.691,.057,WHITE,'x',36)
        for a,b in _circle(9):
            m.beam((.923,2.23,-.932),(.923,2.23+.665*a,-.932+.665*b),.07,CAST,.11)
        m.cyl((.933,2.23,-.932),.218,.33,IVORY,'x')
        _bolts(m,1.105,2.23,-.932,.165,6,.024,INK,'x')
    m.box((-.263,3.269,.562),(.924,1.219,.466),CAST,.052)
    for s in S:
        x=-.263+s*.325
        m.box((x,3.268,.836),(.188,1.131,.218),WHITE)
        for j in range(6):
            m.cyl((x,2.814+.184*j,.954),.033,.036,IRON,'z',6)
    with m.slide((0,-.59,0),3.025):
        m.box((-.263,3.227,.825),(.449,2.305,.28),IRON)
        m.box((-.263,4.419,.825),(.508,.116,.326),WHITE)
        m.box((-.263,2.237,.836),(.467,.28,.361),COAL)
        m.cyl((-.263,2.195,1.038),.056,.061,WHITE,'z',6)
        m.box((-.267,1.877,.849),(.078,.488,.099),STEEL,0)
    m.box((-.263,.708,.803),(1.834,.227,1.528),COAL)
    m.cyl((-.263,.945,.803),.757,.255,IVORY,n=36)
    m.cyl((-.263,1.119,.803),.698,.112,IRON,n=32)
    for a,b in _circle(8):
        m.beam((-.263+.32*a,1.18,.803+.32*b),(-.263+.676*a,1.18,.803+.676*b),.048,INK)
    _bolts(m,-.263,1.084,.803,.727,18,.025)
    m.cyl((-.263,1.316,.803),.416,.279,CAST)
    m.cyl((-.263,1.459,.803),.251,.012,INK)
    for s in S:
        m.box((-.263+.501*s,1.293,.803),(.173,.235,.352),WHITE)
        m.cyl((-.263+.501*s,1.417,.803),.056,.064,INK,n=6)
    _dialwheel(m,-.263,.932,1.548,.154)
    _cabinet(m,1.024,.864,.821,1.094,1.086,.599)
    _dial(m,1.024,1.465,1.408,.129)
    _vent(m,-.263,2.423,-.274,.791,.502,7)


def threader(m):
    """Opposed thread rolling dies, central billet and recirculating roller feed."""
    _knee(m,0,0,3.239,2.473,.24,1.042)
    _rails_x(m,1.088,0,3.205,.916)
    for s in S:
        x=.59*s
        m.box((x,1.238,0),(1.101,.206,2.188),STEEL)
        m.cyl((x,1.389,0),.535,.136,INK)
        _bolts(m,x,1.469,0,.482,12,.029,WHITE)
        m.box((1.334*s,1.927,-.264),(.412,1.547,1.122),IVORY,.066)
        m.box((1.04*s,2.726,-.039),(1.029,.222,.603),IVORY,.047)
        m.cyl((x,2.686,0),.304,.34,IVORY)
        _motor(m,x,0,2.856,.217,.482)
        with m.spin((x,0,0),'y',71):
            m.cyl((x,2,0),.203,1.151,CAST)
            m.cyl((x,2,0),.419,.887,IRON)
            for j in range(13):
                m.cyl((x,1.612+.064*j,0),.456,.035,IVORY if j%3==0 else CAST,(.035,1,.024),24,.442)
            for y in (1.531,2.47):
                m.cyl((x,y,0),.462,.076,COAL)
                for a,b in _circle(8):
                    m.cyl((x+.45*a,y,.451*b),.021,.04,WHITE,(a,0,b),8)
        _vent(m,s*1.326,2.119,.302,.276,.5,6)
        m.pipe([(s*1.326,2.494,-.682),(s*1.326,2.807,-.991),
                (s*.619,2.807,-.991),(s*.619,2.915,-.205)],.041,COAL,8)
    with m.spin((0,0,0),'y',-191):
        m.cyl((0,2.101,0),.127,1.572,WHITE,n=16)
        for i in range(10):
            m.cyl((0,2.411+i*.044,0),.141,.025,IRON,(.08,1,.1),14)
    for s in S:
        m.box((s*.172,1.45,.716),(.128,.172,1.018),IVORY)
    for j in range(7):
        m.cyl((0,1.421,.352+j*.129),.057,.362,IRON,'x',10)
    _ruler(m,0,1.022,1.291,2.568,24)
    for x in (-1.177,1.177):
        _dialwheel(m,x,.669,1.278,.209)
    _operator(m,.658,1.581,1.559)


def springcoil(m):
    """Coiling head, relief roller, live helical stock and a spool of wire."""
    _knee(m,-.382,-.465,2.16,1.679,.24,1.256)
    x,y,z=-.387,2.272,.289
    m.box((x,2.143,-.428),(1.826,1.838,1.294),IVORY,.188)
    m.cyl((x,y,z),1.109,.317,INK,'z',44)
    m.cyl((x,y,.483),1.041,.115,WHITE,'z',44)
    m.cyl((x,y,.546),.862,.082,STEEL,'z',38)
    _bolts(m,x,y,.553,.966,20,.032,INK,'z')
    for j,(a,b) in enumerate(_circle(6,pi/6)):
        u,v=x+.659*a,y+.659*b
        m.box((u,v,.62),(.574,.263,.142),IRON,.028,(0,0,degrees(atan2(b,a))))
        m.box((x+.5*a,y+.5*b,.719),(.421,.154,.097),IVORY,.018,(0,0,degrees(atan2(b,a))))
        m.cyl((x+.342*a,y+.342*b,.798),.098,.115,COAL,'z',14)
        m.cyl((x+.342*a,y+.342*b,.862),.051,.032,CAST,'z',6)
        for k in S:
            m.cyl((x+.812*a+k*.061*b,y+.812*b-k*.061*a,.701),.022,.034,WHITE,'z',6)
    m.cyl((x,y,.631),.256,.168,COAL,'z')
    with m.spin((x,y,0),'z',-93):
        m.cyl((x,y,.785),.116,.228,IVORY,'z',16)
        pts=[(x+.21*cos(tau*j/15),y+.21*sin(tau*j/15),.753+j*.008) for j in range(121)]
        for a,b in zip(pts,pts[1:]):
            m.rod(a,b,.036,STEEL,8)
        m.rod(pts[-1],(x+.365,y,1.744),.036,STEEL,8)
    _tray(m,1.243,-.432,1.186,1.42,.78)
    m.cyl((1.245,1.307,-.44),.092,1.055,IRON)
    with m.spin((1.245,0,-.44),'y',45):
        m.cyl((1.245,1.399,-.44),.403,.969,IRON)
        for j in range(13):
            m.cyl((1.245,.959+j*.069,-.44),.432,.046,STEEL,n=24)
        for h in (.911,1.867):
            m.cyl((1.245,h,-.44),.557,.092,IVORY,n=28)
        _bolts(m,1.245,1.925,-.44,.449,8,.03)
        m.cyl((1.245,1.969,-.44),.166,.115,COAL,n=8)
    m.pipe([(1.647,1.593,-.44),(1.574,2.072,.547),(.639,2.274,.55)],.026,COAL,8)
    _operator(m,1.061,1.096,1.354)
    _badge(m,-.399,3.207,.542,.349)


def turret(m):
    """Rotary punch turret with twelve sizes of tooling and roller-ball feed table."""
    _tray(m,0,0,3.48,3.391,.508)
    for s in S:
        m.box((s*1.407,1.001,.765),(.24,.998,.973),IRON)
        m.box((s*1.407,.606,.765),(.479,.208,1.116),COAL)
    m.box((0,1.325,-1.059),(2.732,1.627,.979),IVORY,.091)
    m.box((0,1.538,.317),(3.358,.2,2.464),CAST)
    for i in range(12):
        for j in range(5):
            m.cyl((-1.478+i*.269,1.659,.512+j*.213),.037,.054,INK,n=8)
    m.box((0,1.713,.388),(2.113,.044,1.239),WHITE,.014)
    _ruler(m,0,1.558,1.562,2.984,29)
    x,z=-.246,-.213
    with m.spin((x,0,z),'y',27):
        m.cyl((x,1.978,z),1.128,.221,COAL,n=40)
        m.cyl((x,2.097,z),1.088,.11,IVORY,n=40)
        m.cyl((x,2.182,z),.524,.095,IRON,n=32)
        _bolts(m,x,2.246,z,.401,12,.034,WHITE)
        for i,(a,b) in enumerate(_circle(12)):
            xx,zz=x+.844*a,z+.844*b
            m.cyl((xx,2.194,zz),.168,.137,INK,n=12)
            m.cyl((xx,2.31,zz),.069+.019*(i%5),.166,CAST,n=12)
            m.cyl((xx,1.832,zz),.05+.021*(i%5),.104,STEEL,n=12)
    m.box((x,2.546,-1.296),(1.216,1.017,.64),IVORY,.07)
    m.box((x,3.109,-.231),(.831,.453,2.683),WHITE,.09)
    m.box((x,3.344,-.231),(.862,.115,2.703),IRON)
    _motor(m,x,-1.076,3.396,.276,.466)
    m.cyl((x,2.564,z),.239,.731,STEEL)
    m.cyl((x,3.54,.63),.287,.304,COAL)
    m.cyl((x,3.716,.63),.309,.067,IVORY)
    with m.slide((0,-.245,0),1.11):
        m.cyl((x,2.966,.63),.152,.594,STEEL)
        m.cyl((x,2.685,.63),.192,.086,INK)
    _badge(m,x,3.079,1.112,.491)
    _cabinet(m,1.204,-.94,.888,2.31,1.116,.508)
    _operator(m,1.25,1.443,2.114)


def shear(m):
    """Raked guillotine shear, telescopic cylinders and a stock roller apron."""
    _tray(m,0,0,3.547,3.35,.488)
    m.box((0,.87,-.357),(3.119,.766,1.92),IVORY)
    m.box((0,1.29,-.357),(3.182,.122,1.956),IRON)
    for s in S:
        x=s*1.483
        m.box((x,1.771,-.282),(.363,2.56,1.124),IVORY,.061)
        m.box((x,3.027,-.282),(.425,.162,1.275),COAL)
        m.box((x,2.177,.316),(.18,1.314,.116),IRON)
        m.box((x,.607,.894),(.238,.254,1.172),IRON)
        m.beam((x,.585,.55),(x,1.241,1.548),.112,COAL)
        m.box((x,1.276,1.052),(.161,.146,1.146),CAST)
        for j in range(7):
            m.cyl((x,1.564+j*.188,.388),.036,.037,CAST,'z',6)
    for j in range(6):
        m.cyl((0,1.26,.595+j*.176),.078,2.878,STEEL,'x',12)
    m.box((0,1.363,.498),(2.22,.036,1.813),WHITE,.01)
    m.box((0,2.915,-.296),(3.124,.601,.983),CAST,.06)
    _badge(m,0,2.922,.191,.743)
    for s in S:
        x=s*.977
        m.cyl((x,3.49,-.192),.255,.649,IVORY)
        m.cyl((x,3.841,-.192),.29,.083,COAL)
        _bolts(m,x,3.899,-.192,.216,8,.027,IVORY)
        m.pipe([(x,3.862,-.192),(x,3.995,-.192),(x,3.995,-.769),(x,1.258,-.984)],.045,IRON,8)
        _vent(m,x,2.914,.206,.761,.313,4)
    with m.slide((0,-.495,0),2.38):
        for s in S:
            m.cyl((s*.977,2.589,-.192),.114,1.207,STEEL)
        m.box((0,2.028,-.196),(2.857,.447,.369),IRON)
        m.box((0,1.85,-.117),(2.844,.235,.093),CAST,.013,(0,0,3.7))
        for j in range(13):
            m.cyl((-1.211+j*.202,2.105,.002),.034,.048,IVORY,'z',6)
    m.box((0,1.741,.348),(3.177,.123,.183),IVORY)
    for j in range(17):
        x=-1.345+.168*j
        m.box((x,1.592,.351),(.064,.305,.118),COAL)
        m.cyl((x,1.751,.446),.021,.027,INK,'z',6)
    _ruler(m,0,1.281,1.611,2.973,30)
    m.box((0,1.266,1.576),(3.119,.13,.067),IRON)
    _cabinet(m,-1.133,-1.178,.773,1.237,.483,1.358)
    _operator(m,1.279,1.348,2.289)
    for s in S:
        for j in range(6):
            m.box((s*1.669,2.296+.081*j,-.3),(.033,.031,.823),IRON,0)



def wheelform(m):
    """Dished wheel spun on a broad mandrel under two opposing profiling rollers."""
    _tray(m,0,0,3.32,3.427,.622)
    x,z=0,.12
    for y,r,h,c in [(.736,1.296,.23,IRON),(.977,1.15,.287,IVORY),(1.161,1.294,.128,COAL)]:
        m.cyl((x,y,z),r,h,c,n=44)
    _bolts(m,x,.864,z,1.219,22,.036)
    with m.spin((x,0,z),'y',62):
        m.cyl((x,1.304,z),1.13,.175,CAST,n=40)
        m.cyl((x,1.578,z),1.1,.502,IVORY,'y',44,1.057)
        for j in range(5):
            m.cyl((x,1.405+.086*j,z),1.115-.005*j,.048,STEEL,n=44)
        m.cyl((x,1.873,z),1.167,.121,IRON,n=44)
        m.cyl((x,1.943,z),1.041,.039,INK,n=44)
        m.ring((x,1.962,z),1.102,.066,IVORY,'y',48)
        for a,b in _circle(10):
            m.beam((0,2.002,z),(.994*a,1.98,z+.994*b),.149,CAST,.106)
            m.cyl((.891*a,2.044,z+.891*b),.036,.027,COAL,n=8)
        m.cyl((0,2.042,z),.356,.184,WHITE)
        _bolts(m,0,2.14,z,.281,8)
    for s in S:
        x=1.418*s
        m.box((x,1.287,-.786),(.436,1.332,.693),WHITE,.062)
        m.box((x,1.787,-.322),(.433,.281,1.232),STEEL)
        m.box((x,2.182,-.857),(.41,.702,.514),IVORY)
        _motor(m,x,-.854,2.531,.19,.477)
        m.pipe([(x,2.365,-.729),(x,2.365,.123),(x,1.881,.123)],.05,COAL,8)
        with m.spin((x,0,.12),'y',-135):
            m.cyl((x,1.509,.12),.215,.366,IRON)
            m.cyl((x,1.58,.12),.287,.134,WHITE,n=24,top=.24)
            m.cyl((x,1.38,.12),.292,.136,CAST,n=24,top=.262)
            for a,b in _circle(6):
                m.cyl((x+.21*a,1.492,.12+.21*b),.022,.043,IVORY,(a,0,b),8)
    m.box((0,2.021,-1.364),(.764,2.798,.497),IVORY)
    m.box((0,3.361,-.602),(.823,.422,2.036),WHITE)
    m.box((0,3.594,-.602),(.856,.076,2.075),COAL)
    m.cyl((0,3.799,z),.291,.39,CAST)
    m.cyl((0,4.03,z),.318,.09,INK)
    m.cyl((0,2.744,z),.147,1.031,IRON)
    m.cyl((0,2.187,z),.218,.124,STEEL)
    _dial(m,0,3.369,.416,.158)
    _bolts(m,0,4.081,z,.238,10,.025,CAST)
    for s in S:
        _vent(m,1.418*s,1.231,-.437,.255,.322,5)
        m.cyl((s*1.418,2.365,-.612),.093,.054,IRON,'z',12)

    _operator(m,-1.131,1.197,1.509)
    _cabinet(m,1.149,1.218,.785,.887,.644,.622)


def stampline(m):
    """Four-column deep-draw hydraulic press with die shoes and a floating blank holder."""
    _knee(m,0,0,2.91,2.406,.24,.91)
    m.box((0,1.016,0),(3.162,.218,2.671),IRON,.056)
    for x in (-1.251,1.251):
        for z in (-1.013,1.013):
            m.cyl((x,2.581,z),.121,3.151,CAST)
            for y,h,r,c in [(1.224,.197,.236,IVORY),(1.376,.063,.173,COAL),
                            (3.643,.155,.211,IRON),(4.149,.25,.194,COAL),(4.318,.096,.137,CAST)]:
                m.cyl((x,y,z),r,h,c,n=8 if y>4 else 20)
            _bolts(m,x,1.329,z,.19,6,.024)
    m.cyl((0,1.239,0),.906,.216,CAST,n=36)
    m.cyl((0,1.444,0),.728,.211,INK,n=36)
    m.cyl((0,1.572,0),.801,.057,WHITE,n=36)
    m.cyl((0,1.607,0),.509,.015,IRON,n=32)
    _bolts(m,0,1.361,0,.827,16)
    m.box((0,3.861,0),(3.146,.461,2.624),IVORY,.099)
    m.cyl((0,4.194,0),.884,.226,INK,n=32)
    m.cyl((0,4.579,0),.659,.638,IVORY,n=28)
    m.cyl((0,4.926,0),.734,.106,STEEL,n=28)
    _bolts(m,0,4.33,0,.784,14,.038,WHITE)
    _bolts(m,0,4.993,0,.618,14,.042,INK)
    with m.slide((0,-.875,0),3.67):
        m.cyl((0,3.755,0),.388,1.961,CAST)
        m.box((0,3.091,0),(2.932,.348,2.417),STEEL)
        for x in (-1.251,1.251):
            for z in (-1.013,1.013):
                m.cyl((x,3.087,z),.185,.484,COAL)
                m.cyl((x,3.317,z),.194,.075,WHITE)
        m.cyl((0,2.846,0),.751,.186,IVORY)
        m.cyl((0,2.61,0),.482,.374,IRON,n=28,top=.563)
        for s in S:
            m.box((.858*s,3.087,1.228),(.454,.195,.05),INK)
            for j in range(3):
                m.box((.858*s+(j-1)*.126,3.086,1.258),(.056,.166,.015),WHITE,0,(0,0,-25))
    for s in S:
        _vent(m,s*.956,3.866,1.309,.682,.29)
        _motor(m,s*1.137,0,4.088,.221,.561)
        m.pipe([(s*1.137,4.405,.178),(s*1.137,4.44,.796),
                (s*.341,4.44,.796),(s*.341,4.44,.405)],.061,IRON,8)
    _dial(m,0,3.863,1.313,.17)
    _operator(m,1.287,1.565,1.622)
    _badge(m,-.972,1.027,1.33,.415)


def _joint(m,x,y,z,r,d):
    """Enamel actuator and split bearing covers."""
    m.cyl((x,y,z),r,d,IVORY,'z',28)
    for sign in S:
        m.cyl((x,y,z+sign*d/2),r*.785,.081,IRON,'z')
        m.cyl((x,y,z+sign*(d/2+.044)),r*.448,.059,WHITE,'z',16)
        _bolts(m,x,y,z+sign*(d/2+.044),r*.618,8,.022,CAST,'z')


def welder(m):
    """Articulated seam welding arm; conduit and wrist follow the upper pivot."""
    x,z=-.936,-.367
    m.cyl((x,.373,z),.787,.266,IRON)
    m.cyl((x,.674,z),.645,.38,IVORY,'y',32,.476)
    _bolts(m,x,.522,z,.708,16)
    m.cyl((x,.944,z),.562,.201,COAL)
    m.cyl((x,1.127,z),.542,.19,IVORY)
    for sign in S:
        m.box((x,1.38,z+sign*.329),(.568,.519,.186),WHITE,.048)
    _joint(m,x,1.687,z,.441,.967)
    elbow=(-1.258,3.184,z)
    m.beam((x,1.701,z),elbow,.438,WHITE,.519)
    m.beam((x+.237,1.722,z),(-1.004,3.141,z),.08,COAL,.281)
    m.pipe([(x-.213,1.71,z),(-1.548,2.17,z),(-1.587,2.772,z),elbow],.069,INK,10)
    _joint(m,*elbow,.367,.657)
    with m.hinge(elbow,'y',13,3.9):
        m.beam(elbow,(.583,2.648,z),.426,IVORY,.405)
        m.beam((-1.033,2.922,z),(.496,2.482,z),.101,COAL,.291)
        _joint(m,.579,2.642,z,.289,.495)
        m.beam((.579,2.642,z),(.905,2.098,.147),.245,STEEL)
        m.cyl((.904,2.07,.156),.185,.349,WHITE)
        m.cyl((.904,1.832,.156),.146,.206,IRON,'y',16,.171)
        m.cyl((.904,1.603,.156),.069,.267,CAST,'y',16,.128)
        m.cyl((.904,1.413,.156),.033,.132,INK,n=8)
        m.pipe([(-1.233,3.313,z),(-.868,3.797,z),(-.297,3.861,z),
                (.469,3.491,z),(.891,2.958,z),(.917,2.16,.154)],.052,COAL,10)
        for i in range(4):
            m.cyl((.905,1.999+i*.054,.157),.193,.021,IRON,n=12)
    _knee(m,.928,.122,1.414,1.775,.24,1.056)
    _platen(m,.928,1.216,.122,1.649,1.996,9)
    for s in S:
        m.box((.904+.244*s,1.282,.157),(.479,.132,1.559),STEEL)
        for e in S:
            m.box((.904+.492*s,1.345,.157+.581*e),(.235,.122,.171),COAL)
            m.cyl((.904+.547*s,1.449,.157+.581*e),.047,.119,WHITE,n=6)
    _operator(m,-.941,1.116,1.393)
    _cabinet(m,.862,-1.242,1.461,.927,.73)
    m.pipe([(.277,.747,-1.186),(-.861,.736,-1.2),(x,.731,z-.384)],.071,COAL,10)


def robohand(m):
    """A three-link parallel picker hanging from the moving bridge over twin bins."""
    for x in (-1.443,1.443):
        for z in (-1.242,1.242):
            m.box((x,.342,z),(.439,.204,.432),COAL)
            m.box((x,1.921,z),(.149,3.118,.144),IRON)
            for s in S:
                m.box((x+.078*s,1.936,z),(.027,3.067,.186),IVORY,0)
            m.beam((x,2.923,z),(x*.633,3.483,z),.081,STEEL)
            m.beam((x,2.923,z),(x,3.483,z*.59),.081,STEEL)
            m.box((x,3.344,z),(.276,.259,.27),COAL)
        m.box((x,3.504,0),(.197,.18,2.753),WHITE)
    for z in (-1.242,1.242):
        m.box((0,3.504,z),(3.348,.192,.21),WHITE)
        m.box((0,3.612,z),(3.241,.041,.106),INK,0)
    _ruler(m,0,3.506,1.357,2.852,21)
    with m.slide((1.058,0,0),3.27):
        x=-.529
        for z in (-1.242,1.242):
            m.box((x,3.71,z),(.844,.145,.259),COAL)
        m.box((x,3.744,0),(.682,.154,2.511),IVORY)
        m.cyl((x,3.511,0),.589,.332,STEEL)
        m.cyl((x,3.331,0),.621,.091,COAL)
        _motor(m,x,0,3.831,.268,.524)
        for a,b in _circle(3,.32):
            axis=(-b,0,a)
            elbow=(x+.913*a,2.743,.913*b)
            m.cyl((x+.423*a,3.279,.423*b),.196,.526,WHITE,axis,16)
            m.beam((x+.423*a,3.229,.423*b),elbow,.157,IVORY,.137)
            m.cyl(elbow,.101,.359,INK,axis,14)
            for sign in S:
                u,v=-sign*.139*b,sign*.139*a
                p1=(elbow[0]+u,2.743,elbow[2]+v)
                p2=(x+.234*a+u,1.788,.234*b+v)
                m.rod(p1,p2,.035,IRON,8)
                for p in (p1,p2):
                    m.ball(p,.071,CAST,8)
        m.cyl((x,1.785,0),.32,.136,IVORY)
        m.cyl((x,1.662,0),.132,.175,COAL)
        m.cyl((x,1.564,0),.185,.071,CAST,n=12)
        for s in S:
            m.box((x+.177*s,1.445,0),(.048,.246,.245),IRON)
        m.box((x,1.409,0),(.302,.234,.311),WHITE)
    _knee(m,0,-.142,1.952,1.658,.24,.871)
    for s in S:
        x=.518*s
        m.box((x,.901,-.028),(.877,.089,2.702),IRON)
        for e in S:
            m.box((x+e*.426,.996,-.028),(.065,.183,2.694),CAST)
        for i in range(16):
            m.cyl((x,.994,-1.257+.162*i),.074,.811,IVORY,'x',10)
        for i in (-1,1):
            m.box((x,1.18,i*.798),(.353,.227,.376),STEEL)
    _cabinet(m,-.97,-1.194,.56,1.267,.612)
    _operator(m,1.115,1.549,1.592)


def balancer(m):
    """Twin-pedestal balancing stand; the correction weights turn with the rotor."""
    _tray(m,0,0,3.524,2.472,.583)
    _rails_x(m,.639,0,3.416,.693)
    y=1.968
    for x in (-1.103,1.103):
        m.box((x,.786,0),(.516,.181,1.764),COAL)
        for s in S:
            m.beam((x,.858,.681*s),(x,1.719,.181*s),.174,IVORY,.199)
            m.box((x,.997,.599*s),(.377,.127,.254),IRON)
            m.cyl((x,1.677,.241*s),.239,.258,STEEL,'x')
            m.cyl((x,1.677,.241*s),.168,.304,COAL,'x')
            m.cyl((x,1.677,.241*s),.072,.362,IVORY,'x',8)
        m.box((x,1.44,0),(.297,.219,.847),IVORY)
        m.box((x,1.223,0),(.189,.176,.618),COAL)
    with m.spin((0,y,0),'x',138):
        m.cyl((0,y,0),.141,3.312,STEEL,'x')
        for x in (-.652,.652):
            m.cyl((x,y,0),.651,.193,IRON,'x',32)
            m.cyl((x,y,0),.471,.22,IVORY,'x',32)
            m.cyl((x,y,0),.252,.291,COAL,'x')
            m.cyl((x,y+.548,0),.067,.257,WHITE,'x',8)
            for s in S:
                _bolts(m,x+.118*s,y,0,.381,12,.032,INK,'x')
        m.cyl((0,y,0),.291,1.139,COAL,'x')
        for i,(a,b) in enumerate(_circle(16)):
            m.box((0,y+.609*a,.609*b),(1.096,.631,.091),CAST if i%2 else IVORY,.021,
                  (degrees(atan2(b,a))+25,0,0))
        for x in (-.439,.439):
            m.ring((x,y,0),.891,.044,COAL,'x',44)
        for s in S:
            m.cyl((1.477*s,y,0),.216,.152,IRON,'x')
    _cabinet(m,.019,-1.408,2.682,.976,.495)
    m.box((.019,1.884,-1.405),(.184,1.429,.159),IRON)
    m.box((.019,2.966,-1.405),(1.583,.822,.288),WHITE,.067)
    for x in (-.378,.419):
        _dial(m,x,2.966,-1.257,.311)
    _ruler(m,0,.531,1.249,2.706,27)
    _operator(m,-1.208,1.458,1.183)
    _badge(m,0,.406,1.211,.381)


def cmm(m):
    """Air-bearing inspection bridge over black granite and a grooved gauge block."""
    for x in S:
        for z in S:
            m.cyl((x*1.222,.533,z*1.117),.208,.586,IRON)
            for j in range(5):
                m.cyl((x*1.222,.415+.072*j,z*1.117),.239,.038,CAST,n=16)
    m.box((0,1.035,0),(3.171,.473,2.893),INK,.082)
    m.box((0,1.274,0),(3.166,.084,2.89),IRON)
    for x in S:
        m.box((x*1.372,1.352,0),(.279,.085,2.869),IVORY)
        m.box((x*1.372,1.401,0),(.083,.024,2.869),STEEL,0)
    for i in range(-3,4):
        for j in range(-4,5):
            m.cyl((i*.332,1.319,j*.287),.022,.013,CAST,n=8)
    with m.slide((0,0,1.572),4.4):
        z=-.786
        for x in S:
            m.box((x*1.372,1.536,z),(.364,.239,.884),COAL)
            m.box((x*1.372,2.353,z),(.269,1.545,.411),IVORY,.052)
            m.box((x*1.372,2.32,z+.207),(.062,1.211,.019),IRON,0)
            m.box((x*1.372,3.016,z),(.353,.224,.542),CAST)
        m.box((0,3.241,z),(3.231,.39,.511),WHITE,.06)
        m.box((0,3.303,z+.255),(2.85,.116,.067),INK)
        _ruler(m,0,3.16,z+.268,2.887,34)
        m.box((.033,3.242,z),(.476,.641,.793),CAST)
        m.box((.033,3.247,z+.365),(.199,1.789,.193),IRON)
        m.box((.033,4.157,z+.365),(.256,.075,.246),IVORY)
        m.cyl((.033,2.321,z+.365),.178,.246,WHITE)
        m.cyl((.033,2.148,z+.365),.125,.125,INK)
        m.cyl((.033,1.918,z+.365),.014,.347,CAST,n=8)
        m.ball((.033,1.73,z+.365),.042,INK,10)
        for i in S:
            m.cyl((.033+.129*i,2.163,z+.365),.069,.045,STEEL,'x',12)
    m.box((.033,1.407,.351),(1.197,.18,1.879),WHITE)
    for j in range(8):
        m.box((.033,1.57,-.441+j*.222),(.964,.151,.118),CAST)
    for x in S:
        for z in S:
            m.cyl((.033+x*.561,1.516,.351+z*.871),.033,.062,IRON,n=6)
    _badge(m,0,1.046,1.453,.617)
    _operator(m,1.156,1.534,1.805)
    _cabinet(m,-.586,-1.518,.969,.593,.612)
    # Calibrated reference spheres on stems of graduated height.
    m.box((-.683,1.357,-.985),(.811,.084,.323),IVORY)
    for j in range(4):
        x=-.977+.194*j
        h=.108+.039*j
        m.cyl((x,1.431,-.985),.067,.065,IRON,n=12)
        m.cyl((x,1.452+h*.5,-.985),.022,h,CAST,n=8)
        m.ball((x,1.45+h,-.985),.064,WHITE,10)
    _vent(m,-.995,1.069,1.449,.632,.248,5)


def cranebay(m):
    """Twin truss bridge with reeved travelling trolley, lift spreader and crate."""
    for x in (-1.48,1.48):
        for z in (-1.337,1.337):
            m.box((x,.358,z),(.513,.236,.548),IRON)
            for dx in S:
                for dz in S:
                    m.cyl((x+.191*dx,.491,z+.193*dz),.032,.062,INK,n=6)
            m.box((x,2.092,z),(.146,3.282,.194),CAST)
            for s in S:
                m.box((x+s*.082,2.092,z),(.066,3.287,.291),IVORY,.013)
            m.box((x,3.532,z),(.338,.251,.417),COAL)
            m.beam((x,2.719,z),(x,3.729,z*.442),.097,IRON)
        m.box((x,3.741,0),(.297,.212,3.136),INK)
        m.box((x,3.872,0),(.128,.066,3.111),STEEL)
        for y in (.711,2.146,3.328):
            m.beam((x,y,-1.336),(x,y,1.336),.069,COAL)
        for y in (.71,2.061):
            for s in S:
                m.beam((x+s*.041,y,1.323*s),(x+s*.041,y+1.291,-1.323*s),.047,STEEL)
        m.box((x,4.04,0),(.416,.198,1.599),WHITE)
        for s in S:
            m.cyl((x,3.973,s*.551),.114,.261,COAL,'x',12)
    for s in S:
        z=.488*s
        for y in (4.14,4.69):
            m.box((0,y,z),(3.416,.118,.199),IVORY)
        for i in range(12):
            x=-1.526+i*.255
            y0,y1=(4.149,4.673) if i%2 else (4.673,4.149)
            m.beam((x,y0,z),(x+.256,y1,z),.065,IRON,.084)
            m.box((x,y0,z+.051*s),(.124,.14,.035),STEEL,0)
            m.cyl((x,y0,z+.078*s),.022,.029,COAL,'z',6)
        m.box((0,4.776,z),(3.319,.057,.086),COAL,0)
    _rail(m,(-1.549,4.143,.764),(1.549,4.143,.764),.314,8)
    m.box((0,4.093,.687),(3.332,.119,.321),IRON)
    _ladder(m,-1.471,1.581,.241,3.862,.239)
    with m.slide((1.379,0,0),5.16):
        x=-.6895
        m.box((x,4.858,0),(.868,.157,1.312),IRON)
        m.cyl((x,5.113,0),.23,.619,COAL,'x')
        for s in S:
            m.box((x+.331*s,5,0),(.112,.326,.618),IVORY)
            m.cyl((x+.336*s,5.116,0),.27,.14,IVORY,'x')
            m.cyl((x+.337*s,5.119,0),.138,.219,IRON,'x')
            for e in S:
                m.rod((x+.199*s,4.823,e*.236),(x+s*.176,2.63,e*.173),.022,INK,8)
        for i in range(9):
            m.cyl((x+(i-4)*.059,5.112,0),.239,.026,CAST,'x',20)
        m.box((x,2.566,0),(.497,.359,.434),WHITE)
        for i in (-1,0,1):
            m.box((x+.124*i,2.565,.229),(.055,.275,.019),INK,0,(0,0,-22))
        for s in S:
            for e in S:
                m.rod((x+.124*s,2.48,.151*e),(x+.488*s,1.862,.421*e),.026,COAL,8)
        m.box((x,1.38,0),(1.114,.912,.946),CAST)
        for s in S:
            m.box((x+.419*s,1.403,0),(.072,.983,1.013),INK)
            m.box((x,1.397,.49*s),(1.079,.786,.023),IVORY)
            for i in range(5):
                m.box((x+(i-2)*.136,1.408,.515*s),(.052,.713,.038),STEEL,0)
        _badge(m,x,1.369,.527,.583)
    _cabinet(m,.874,-1.152,.782,1.032,.751)
    _operator(m,1.357,1.49,1.279)


def bogie(m):
    """Wheelset press: a pair of rail wheels under opposing axial rams."""
    _tray(m,0,0,3.589,3.111,.55)
    y=1.802
    for s in S:
        m.box((0,.647,s*.927),(3.373,.199,.294),IRON)
        m.cyl((0,.786,s*.927),.089,3.23,CAST,'x')
        m.box((1.454*s,1.491,0),(.487,1.832,2.309),IVORY,.079)
        m.cyl((1.454*s,y,0),.596,.561,WHITE,'x',30)
        m.cyl((1.706*s,y,0),.441,.182,IRON,'x',30)
        m.cyl((1.8*s,y,0),.281,.047,CAST,'x',24)
        _bolts(m,1.804*s,y,0,.374,12,.033,WHITE,'x')
        _vent(m,1.454*s,1.171,1.151,.313,.412,6)
        _dial(m,1.454*s,2.052,1.153,.14)
        m.cyl((1.002*s,y,0),.224,.444,STEEL,'x')
        m.cyl((.838*s,y,0),.369,.135,INK,'x')
        m.box((.461*s,.754,0),(.413,.408,1.081),IRON)
        m.box((.461*s,.906,0),(.438,.089,1.173),COAL)
        for e in S:
            m.cyl((.442*s,.913,.454*e),.082,.467,CAST,'x',12)
    # The pullback movement of both collars is symmetric about the axle midpoint.
    m.cyl((0,y,0),.117,2.26,COAL,'x')
    for s in S:
        with m.slide((-.142*s,0,0),3.1):
            x=.668*s
            m.cyl((x,y,0),.873,.247,STEEL,'x',36)
            m.cyl((x-.091*s,y,0),.927,.084,COAL,'x',36)
            m.cyl((x,y,0),.722,.281,IRON,'x',32)
            m.cyl((x,y,0),.553,.296,IVORY,'x',32)
            m.cyl((x,y,0),.237,.371,INK,'x',20)
            m.cyl((x+.134*s,y,0),.301,.125,CAST,'x')
            for e in S:
                _bolts(m,x+e*.152,y,0,.421,10,.036,COAL,'x')
            for a,b in _circle(8):
                m.cyl((x,y+.601*a,.601*b),.081,.291,INK,'x',12)
            m.cyl((x+.324*s,y,0),.185,.273,CAST,'x')
    for z in (-.963,.963):
        m.cyl((0,2.286,z),.062,3.484,IRON,'x',12)
        for s in S:
            m.cyl((1.731*s,2.286,z),.105,.097,COAL,'x',6)
    _cabinet(m,-.526,-1.321,1.129,1.009,.48,.55)
    _motor(m,-.526,-1.321,1.559,.193,.438)
    _operator(m,-.508,1.49,1.336)
    _ruler(m,0,.501,1.557,2.55,27)


def locomotive(m):
    """Cab assembly line. A raised electric locomotive shell descends onto two trucks."""
    for i in range(11):
        m.box((0,.296,-1.52+.304*i),(1.563,.112,.148),STEEL,.014)
    for s in S:
        x=.461*s
        m.box((x,.393,0),(.129,.087,3.546),COAL,.015)
        m.box((x,.459,0),(.093,.057,3.546),IVORY,.011)
        for j in range(11):
            m.box((x+.098*s,.378,-1.52+.304*j),(.081,.064,.081),INK,0)
        for e in S:
            z=.985*e
            m.box((x,.746,z),(.197,.224,.97),COAL)
            for i in S:
                dz=z+.296*i
                m.cyl((x,.673,dz),.186,.172,IRON,'x',24)
                m.cyl((x+.091*s,.673,dz),.147,.069,CAST,'x',20)
                m.cyl((x+.142*s,.673,dz),.071,.069,COAL,'x',8)
                for j in range(3):
                    m.cyl((x+.105*s,.716+j*.061,z+.104*i),.057,.035,IVORY,n=8)
            m.box((x,.921,z),(.334,.186,1.024),IRON)
            m.box((s*1.198,.405,z),(.59,.324,.646),INK)
            m.box((s*1.198,1.106,z),(.372,1.281,.515),IVORY)
            m.box((s*1.198,1.754,z),(.464,.115,.55),COAL)
            m.box((s*.994,1.163,z),(.092,.924,.212),IRON)
            for i in range(6):
                m.box((s*1.39,.813+i*.106,z),(.023,.034,.33),STEEL,0)
    m.box((0,.927,0),(1.314,.208,3.236),COAL)
    m.box((0,.711,0),(.977,.348,.859),IRON)
    with m.slide((0,-.456,0),4.46):
        m.box((0,1.559,0),(1.546,.123,3.363),COAL,.039)
        m.box((0,1.923,0),(1.492,.674,3.341),WHITE,.111)
        m.box((0,2.326,0),(1.394,.449,3.254),IVORY,.108)
        m.box((0,2.59,0),(1.45,.166,3.244),IRON,.08)
        for s in S:
            # Front and rear cab glazing, paired headlights and coupler beam.
            m.box((0,2.303,s*1.626),(1.274,.409,.097),INK,.045)
            for e in S:
                m.box((e*.298,2.301,s*1.689),(.531,.294,.039),IRON,.009)
                m.rod((e*.517,2.157,s*1.719),(e*.158,2.322,s*1.719),.015,STEEL,6)
                m.cyl((.478*e,1.853,1.673*s),.113,.09,COAL,'z',14)
                m.cyl((.478*e,1.853,1.722*s),.071,.024,WHITE,'z',12)
                m.cyl((.498*e,1.552,1.75*s),.079,.196,STEEL,'z',10)
            m.box((0,1.632,1.763*s),(.23,.135,.198),IRON)
            m.box((0,1.99,1.673*s),(1.38,.057,.021),INK,0)
            m.box((.749*s,1.982,0),(.028,.079,3.146),INK,0)
            for e in S:
                m.box((.706*s,2.31,1.304*e),(.051,.315,.43),COAL)
                m.box((.761*s,2.071,.915*e),(.065,.827,.312),STEEL)
                m.box((.798*s,2.297,.915*e),(.019,.26,.207),COAL,0)
                m.box((.799*s,1.853,.915*e),(.021,.033,.146),IVORY,0)
            m.box((.712*s,2.302,0),(.052,.329,1.382),COAL)
            for j in range(11):
                m.box((.744*s,2.302,.123*(j-5)),(.03,.275,.044),CAST,0)
            for j in range(5):
                m.box((.758*s,1.677+.059*j,0),(.026,.022,1.364),STEEL,0)
            for e in S:
                m.box((s*.911,1.571,e*.985),(.51,.157,.307),COAL)
                m.box((s*1.197,1.867,e*.985),(.162,.831,.182),CAST)
        _badge(m,0,1.817,1.676,.412)
        # Insulators, roof boxes, articulated collector and carbon strip.
        m.box((0,2.738,0),(.874,.179,1.39),CAST)
        for s in S:
            m.cyl((0,2.713,1.054*s),.298,.109,INK,n=20)
            for j in range(-3,4):
                m.box((j*.067,2.774,1.054*s),(.032,.027,.417),IVORY,0)
            for e in S:
                for j in range(4):
                    m.cyl((.293*s,2.837+.044*j,e*.476),.074,.034,WHITE,n=10)
        for s in S:
            x=.238*s
            m.box((x,3.021,0),(.084,.065,1.099),COAL,0)
            for e in S:
                m.beam((x,3.031,.138*e),(x,3.315,.608*e),.052,IRON)
                m.beam((x,3.315,.608*e),(x,3.661,.105*e),.051,INK)
                m.cyl((x,3.315,.608*e),.049,.116,CAST,'x',10)
            m.box((0,3.686,.105*s),(1.104,.063,.079),COAL)
    _operator(m,-1.359,.058,1.326)
