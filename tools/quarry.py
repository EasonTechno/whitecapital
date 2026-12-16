"""White Capital / mineral works.

From open-graded feed to protected steel sections. The older district's
foundry supplies the motors, dial faces, boiler fittings, and enamel plaques.
All dimensions are in metres. Y is up, the usual service face looks along Z.
"""
from contextlib import nullcontext
from math import cos, sin, tau, pi, radians, degrees, hypot
from works import (INK, DARK, IRON, STEEL, CAST, ENAMEL, WHITE,
                   _rail, _ladder, _plaque, _wheel, _motor, _skid, _dial)

S = (-1, 1)


def _angles(n, start=0):
    for i in range(n):
        a = start+i*tau/n
        yield a, cos(a), sin(a)


def _bolts(m, x, y, z, radius, count=12, head=.036, tone=DARK):
    for _, u, v in _angles(count, pi/count):
        m.cyl((x+u*radius, y+head*.42, z+v*radius), head, head, tone, n=6)


def _panel(m, x, y, z, w=.55, h=.84, d=.38):
    """Sealed starter panel mounted at lower centre (x,y,z), air intake below gauge."""
    m.box((x, y+h*.5, z), (w, h, d), ENAMEL)
    f = z+d*.5
    m.box((x, y+h*.5, f), (w*.89, h*.91, .038), CAST, .011)
    m.box((x, y+h*.69, f+.021), (w*.78, h*.37, .02), DARK, 0)
    m.box((x-.11*w, y+.69*h, f+.036), (.414*w, .19*h, .019), WHITE, 0)
    for i in range(3):
        m.box((x-w*.239, y+h*(.633+i*.057), f+.051),
              (w*(.082+i*.065), h*.023, .015), IRON, 0)
        m.cyl((x+.25*w, y+h*(.581+i*.107), f+.032), .052*w, .056,
              (CAST, WHITE, STEEL)[i], 'z', 10)
    for i in range(4):
        m.box((x, y+h*(.149+i*.079), f+.024), (w*.619, h*.043, .027), DARK, 0)
    for t in S:
        for s in S:
            m.cyl((x+w*.412*s, y+h*(.5+t*.393), f+.024), .022, .026, IRON, 'z', 6)


def _flange(m, x, y, z, r, sign=1, n=8):
    """Studded axle end on the outside face of a bearing housing."""
    m.cyl((x,y,z), r, .085, CAST, 'z', 20)
    m.cyl((x,y,z+.048*sign), .611*r, .074, IRON, 'z', 20)
    m.cyl((x,y,z+.104*sign), .345*r, .079, ENAMEL, 'z', 6)
    for _, u, v in _angles(n):
        m.cyl((x+.798*r*u, y+.798*r*v, z+.053*sign), .092*r, .041, DARK, 'z', 6)


def _stack(m,x,z,y,h,r):
    m.cyl((x,y+h/2,z),r,h,CAST,'y',24,r*.779)
    for t, k, color in ((.04,1.14,IRON),(.256,1.03,IRON),(.59,.938,IRON),
                        (.83,.868,DARK),(.91,.85,DARK),(.984,.87,DARK)):
        m.cyl((x,y+t*h,z),r*k,(.067 if t>.8 else .022)*h,color,n=24)
    m.cyl((x,y+1.019*h,z),.739*r,.018,INK,n=24)
    m.ring((x,y+1.022*h,z),.828*r,.066*r,WHITE,n=24)


def _gear(m, x, y, z, r, w, teeth, axis='z'):
    """Trapezoidal spaces between straight teeth. Pitch circle lies on radius r."""
    m.cyl((x,y,z),r*.909,w,IRON,axis,32)
    m.cyl((x,y,z),r*.767,w*1.096,CAST,axis,32)
    m.cyl((x,y,z),r*.662,w*1.131,DARK,axis,32)
    m.cyl((x,y,z),r*.242,w*1.391,ENAMEL,axis,16)
    for i,(a,u,v) in enumerate(_angles(teeth)):
        th=r*2.9/teeth
        if axis=='x':
            m.box((x,y+.958*r*u,z+.958*r*v),(w,.148*r,th),STEEL,0,(degrees(a),0,0))
            if i%4==0:
                m.beam((x,y,z),(x,y+.679*r*u,z+.679*r*v),.104*r,CAST,w*1.15)
        else:
            m.box((x+.958*r*u,y+.958*r*v,z),(.148*r,th,w),STEEL,0,(0,0,degrees(a)))
            if i%4==0:
                m.beam((x,y,z),(x+.679*r*u,y+.679*r*v,z),.097*r,CAST,w*1.17)


def _chunks(m,x,y,z,n,k,pitch):
    for i in range(n):
        for j in range(k):
            q = i*5+j*13+i*j
            m.box((x+(i+.5-n/2)*pitch,y,z+(j+.5-k/2)*pitch),
                  (.86*pitch,(.53+.24*cos(q))*pitch,.926*pitch),54+q*13%93,
                  .12*pitch,(q*7,q*52,q*27))


def _pumpbox(m,x,z,r,top):
    """Vertical lubricator drum with a flanged cap and a relief fitting."""
    m.cyl((x,(top+.24)/2,z),r,top-.24,ENAMEL,n=20)
    m.ball((x,top,z),(r,r*.418,r),WHITE,16)
    for yy in (.341,.59*top,top):
        m.cyl((x,yy,z),r*1.064,.067,IRON,n=20)
    m.cyl((x,top+.468*r,z),r*.244,r*.412,IRON,n=10)
    m.cyl((x,top+.676*r,z),r*.371,r*.162,CAST,n=10)
    _dial(m,x,.777*top,z+r*.956,r*.418)


def jawcrusher(m):
    """Ribbed stationary jaw and oscillating pitman between the twin flywheels."""
    _skid(m,0,0,3.443,2.831,.474)
    # Outlet grizzly underneath the two cast cheek plates.
    for j in range(8):
        m.box((.099+(j-3.5)*.096,.658,.427),(.067,.08,2.689),STEEL,0,(6,0,0))
    for s in S:
        m.box((.105+.434*s,.742,.427),(.071,.251,2.686),IRON,.009,(6,0,0))
        z=.896*s
        for x in (-1.313,1.251):
            m.box((x,.576,z),(.614,.197,.458),DARK)
            m.box((x,1.044,z),(.419,.926,.279),CAST)
            for dx in (-.214,.214):
                m.cyl((x+dx,.673,z),.058,.098,ENAMEL,n=6)
        m.box((0,1.622,z),(2.949,1.147,.256),ENAMEL,.055)
        m.box((-.11,2.394,z),(2.735,.727,.267),ENAMEL,.062)
        for i in range(7):
            xx=-1.251+i*.417
            m.box((xx,1.868,z+s*.151),(.095,1.476,.064),CAST,.009)
            for y in (1.174,2.546):
                m.cyl((xx,y,z+s*.192),.046,.047,DARK,'z',6)
        for y in (1.077,2.699):
            m.box((-.109,y,z+s*.151),(2.792,.104,.127),IRON,.012)
        m.cyl((-.694,2.382,z),.485,.513,STEEL,'z',24)
        m.cyl((-.694,2.382,s*1.191),.301,.18,DARK,'z',20)
        m.beam((.99,.716,z),(.372,1.31,z),.197,WHITE)
    # Fixed corrugated face and two spring loaded tension rods.
    m.beam((.385,1.131,0),(1.041,2.931,0),.266,ENAMEL,1.55)
    for i in range(10):
        z=(i-4.5)*.146
        m.beam((.253,1.19,z),(.904,2.96,z),.093,IRON,.073)
    for z in (-.583,.583):
        m.cyl((1.005,1.493,z),.089,1.263,DARK,'x',12)
        for i in range(9):
            m.cyl((.937+.067*i,1.493,z),.177,.039,STEEL,'x',12)
        m.cyl((1.655,1.493,z),.139,.159,IRON,'x',6)
        m.beam((1.293,1.204,z),(1.293,2.655,z),.147,CAST)
        m.beam((1.274,2.58,z),(.913,2.58,z),.126,DARK)
    with m.hinge((-.694,2.382,0),'z',4.118,.948):
        m.beam((-.731,2.628,0),(-.171,1.137,0),.287,CAST,1.475)
        for i in range(11):
            z=(i-5)*.134
            m.beam((-.563,2.686,z),(-.037,1.226,z),.083,IRON,.068)
    with m.spin((-.694,2.382,0),'z',-360/.948):
        m.cyl((-.694,2.382,0),.147,3.478,STEEL,'z')
        for s in S:
            _wheel(m,-.694,2.382,s*1.434,1.064,9)
            m.cyl((-.694,1.733,s*1.518),.161,.124,ENAMEL,'z',16)
    _panel(m,1.319,.479,1.292,.547,.923,.428)
    _pumpbox(m,1.271,-1.46,.319,1.381)
    m.pipe([(1.271,1.049,-1.347),(1.271,1.049,-1.093),(1.271,1.088,-.883)],.055,DARK)
    _plaque(m,.763,1.912,1.083,.749)
    _chunks(m,.148,2.064,0,3,5,.273)
    _chunks(m,.126,2.226,0,2,4,.291)


def vibrascreen(m):
    """Triple-deck inclined screen with suspended side rails and a pair of eccentric drives."""
    _skid(m,0,0,3.464,2.857,.448)
    # Spring pedestals stepped to maintain a uniform stroke.
    for x in (-1.164,1.207):
        h=1.032-.163*x
        for z in (-1.097,1.097):
            m.box((x,.442+h*.295,z),(.479,.59*h,.451),ENAMEL)
            for y in (.488,.442+.59*h):
                m.box((x,y,z),(.59,.09,.54),IRON,.011)
            for j in range(5):
                m.ring((x,.526+.59*h+j*.074,z),.168,.034,STEEL,n=14)
            m.cyl((x,.725+.59*h,z),.087,.465,DARK,n=10)
    for z in (-1.1,1.1):
        m.beam((-1.18,.656,z),(1.18,.656,z),.123,CAST)
        m.beam((-1.18,1.144,z),(.23,.646,z),.085,IRON)
    with m.slide((.064,.079,0),.346):
        for s in S:
            z=s*1.101
            m.box((0,1.738,z),(3.279,1.007,.133),ENAMEL,.034,(0,0,-9.26))
            for i in range(8):
                x=-1.354+i*.397
                m.box((x,1.747-.163*x,z+s*.075),(.047,.97,.039),CAST,0,(0,0,-9.26))
                for j in S:
                    m.cyl((x+.069*j,1.745-.163*x+.389*j,z+s*.113),.036,.043,DARK,'z',6)
            for x in (-1.19,1.175):
                m.box((x,1.232-.163*x,z),(.561,.125,.399),IRON,.013,(0,0,-9.26))
            m.cyl((0,1.726,z+s*.102),.381,.219,IRON,'z',24)
            m.cyl((0,1.726,z+s*.242),.272,.141,WHITE,'z',20)
        for k in range(3):
            y=1.34+k*.401
            m.box((.019,y,0),(3.39,.065,2.097),DARK,.01,(0,0,-9.26))
            for j in range(12):
                x=-1.49+j*.274
                m.box((x,y+.058-.163*x,0),(.027,.057,2.093),STEEL,0,(0,0,-9.26))
            for j in range(9+k*3):
                m.box((0,y+.062,-.979+j*1.958/(8+k*3)),(3.393,.032,.026),CAST,0,(0,0,-9.26))
            for s in S:
                m.box((0,y+.023,s*1.196),(3.416,.081,.071),DARK,0,(0,0,-9.26))
        for i in range(7):
            xx=-1.324+.383*i
            for j in range(4):
                p=.261-.022*i
                m.box((xx,2.244-.163*xx,(j-1.5)*.421+.157*sin(3*i+j)),
                      (p,p*.719,p),84+(11*i+21*j)%91,.026,(17*j,23*i,17*i))
    with m.spin((.032,1.766,0),'z',360/.692):
        m.cyl((.032,1.766,0),.126,3.154,STEEL,'z')
        for s in S:
            m.cyl((.032,1.766,s*1.56),.272,.159,DARK,'z')
            m.cyl((.032,1.577,s*1.647),.162,.115,CAST,'z',18)
            m.cyl((.032,1.766,s*1.671),.064,.12,WHITE,'z',6)
    _panel(m,-1.203,.24,1.611,.614,.822,.329)
    m.pipe([(-1.201,.873,1.519),(-1.201,.874,1.266),(-.551,.677,1.113)],.043,IRON)


def conebreaker(m):
    """Gyrating mantle above a ring of spring-clamped concaves."""
    x,z=-.255,-.192
    _skid(m,x,z,2.836,2.816,.465)
    for y,h,r,r2,c in ((.773,.624,1.155,.971,STEEL),(1.426,.737,.968,1.128,ENAMEL),
                       (1.967,.384,1.145,.913,WHITE),(2.31,.313,.916,.839,STEEL),
                       (2.612,.387,.807,1.136,ENAMEL)):
        m.cyl((x,y,z),r,h,c,'y',36,r2)
    for y,r in ((.559,1.208),(.944,1.295),(1.786,1.341),(2.156,.997),(2.37,.921),(2.801,1.19)):
        m.cyl((x,y,z),r,.122,DARK,n=36)
        m.ring((x,y+.047,z),r,.023,CAST,n=36)
    _bolts(m,x,1.844,z,1.233,16,.059)
    for _,u,v in _angles(16,pi/16):
        px,pz=x+1.199*u,z+1.199*v
        m.cyl((px,1.392,pz),.076,.965,DARK,n=10)
        for j in range(7):
            m.cyl((px,1.057+j*.096,pz),.139,.063,CAST,n=12)
        m.cyl((px,1.703,pz),.157,.086,ENAMEL,n=12)
        m.beam((x+.953*u,2.157,z+.953*v),(x+1.183*u,1.845,z+1.183*v),.091,IRON)
    m.cyl((x,2.872,z),1.094,.043,INK,n=36)
    for a,u,v in _angles(24):
        m.box((x+1.011*u,2.92,z+1.011*v),(.179,.212,.133),CAST,.016,
              (0,-degrees(a),0))
    with m.spin((x,0,z),'y',-91):
        m.cyl((x+.095,3.205,z),.777,.665,WHITE,'y',32,.315)
        m.cyl((x+.095,3.55,z),.322,.11,IRON,n=24)
        m.cyl((x+.095,3.649,z),.204,.139,CAST,n=6)
        for a,u,v in _angles(9):
            m.beam((x+.095+.76*u,2.907,z+.76*v),(x+.095+.325*u,3.519,z+.325*v),.043,STEEL)
    _skid(m,1.399,z,.869,2.121,.512)
    _motor(m,1.462,.842,.046,.324,.679)
    m.cyl((1.098,.842,.046),.146,.443,DARK,'x',12)
    _pumpbox(m,1.432,-1.251,.32,1.512)
    m.pipe([(1.432,.756,-1.123),(1.432,.756,-.593),(1.432,.825,-.593),(1.432,.825,-.206)],.071,IRON)
    _panel(m,1.189,.24,1.438,.727,.958,.57)


def ballmill(m):
    """Trunnion mill. The cut steel pinion meshes with a segmented girth gear."""
    y,z=1.842,-.14
    _skid(m,0,z,3.568,2.653,.472)
    for s in S:
        x=s*1.484
        m.box((x,.987,z),(.513,1.034,.947),CAST,.054)
        for t in S:
            m.beam((x,.552,z+t*.865),(x,1.657,z+t*.314),.156,ENAMEL,.34)
            m.box((x,.588,z+t*.812),(.479,.211,.411),IRON)
        m.box((x,1.509,z),(.579,.166,1.189),IRON)
        m.cyl((x,y,z),.435,.477,ENAMEL,'x',24)
        m.box((x,y,z),(.529,.11,1.148),DARK)
        for zz in (z-.485,z+.485):
            for xx in (x-.138,x+.138):
                m.cyl((xx,y+.086,zz),.053,.219,CAST,n=6)
        m.cyl((x+s*.25,y,z),.304,.137,DARK,'x',24)
        m.cyl((x+s*.331,y,z),.218,.076,STEEL,'x',16)
    with m.spin((0,y,z),'x',26):
        m.cyl((0,y,z),.224,3.592,IRON,'x')
        m.cyl((0,y,z),.946,1.843,WHITE,'x',32)
        for s in S:
            m.cyl((s*1.046,y,z),.94,.261,CAST,(s,0,0),32,.275)
            m.cyl((s*.89,y,z),.989,.093,IRON,'x',32)
            for yy in (.803,.644):
                m.cyl((s*yy,y,z),.964,.047,STEEL,'x',32)
        for i,(a,u,v) in enumerate(_angles(18)):
            for s in S:
                m.cyl((.949*s,y+.866*u,z+.866*v),.042,.084,DARK,'x',6)
                m.cyl((.752*s,y+.942*u,z+.942*v),.043,.076,IRON,(0,u,v),6)
            if i%3==0:
                m.box((.208,y+.949*u,z+.949*v),(.798,.034,.061),CAST,0,(degrees(a),0,0))
        m.box((.141,y,z+.957),(.626,.426,.095),DARK)
        m.box((.141,y,z+1.008),(.555,.336,.049),ENAMEL)
        _plaque(m,.141,y,z+1.031,.45)
        _gear(m,-.421,y,z,1.155,.201,44,'x')
    with m.spin((0,.932,1.015),'x',-26*44/12):
        _gear(m,-.421,.932,1.015,.315,.241,12,'x')
        m.cyl((-.266,.932,1.015),.094,1.263,STEEL,'x',16)
    for xx in (-.766,-.049):
        m.box((xx,.691,1.015),(.213,.456,.304),CAST)
        m.cyl((xx,.932,1.015),.151,.202,IRON,'x',16)
    m.box((.817,.516,1.216),(1.483,.177,.945),DARK)
    _motor(m,.781,.952,1.323,.344,1.113)
    m.box((.206,.929,1.143),(.264,.591,.748),ENAMEL)
    _panel(m,-1.347,.24,1.455,.583,1.078,.442)


def classifier(m):
    """Inclined screw. The flights and return shaft revolve about the inclined centreline."""
    slope=radians(20)
    c,s=cos(slope),sin(slope)
    axis=(c,s,0)
    def point(u,v=0,w=0):
        return (u*c-v*s,1.629+u*s+v*c,w-.218)
    _skid(m,0,-.156,3.346,2.431,.44)
    for xx in (-1.129,1.255):
        h=.899+xx*s/c
        for zz in (-.956,.523):
            m.box((xx,(h+.451)/2,zz),(.168,h-.44,.163),IRON,.009)
            m.box((xx,.501,zz),(.344,.136,.36),CAST)
            m.beam((xx,.489,zz),(xx*.521,.91+(xx*.521)*s/c,zz),.076,STEEL)
        m.box((xx,h,-.218),(.197,.133,1.92),DARK,.009,(0,0,20))
    for t in S:
        m.box(point(0,-.206,.816*t),(3.469,.938,.102),ENAMEL,.024,(0,0,20))
        for j in range(8):
            u=-1.531+j*.429
            m.box(point(u,-.216,.887*t),(.059,.87,.061),STEEL,0,(0,0,20))
            for v in (-.53,.11):
                m.cyl(point(u,v,.929*t),.039,.044,IRON,'z',6)
        m.box(point(0,.248,.819*t),(3.487,.093,.172),IRON,.01,(0,0,20))
    m.box(point(0,-.643),(3.413,.152,1.607),STEEL,.02,(0,0,20))
    m.box(point(0,-.412),(3.311,.301,1.538),DARK,.011,(0,0,20))
    for t in S:
        m.box(point(1.588*t,-.077),(.178,1.222,1.707),CAST,.024,(0,0,20))
        m.cyl(point(1.675*t),.327,.175,IRON,axis,24)
        m.cyl(point(1.765*t),.228,.113,ENAMEL,axis,24)
    with m.spin(point(0),axis,-77):
        m.cyl(point(0),.141,3.702,STEEL,axis,20)
        # Each swept facet spans one eighteenth of a turn.
        for i in range(90):
            a=i*tau/18
            u=1.445-i*.032
            v,w=cos(a),sin(a)
            m.box(point(u,.385*v,.385*w),(.056,.546,.233),WHITE,0,(degrees(a),0,20))
    m.box((1.328,.943,1.129),(.642,1.398,.992),IRON)
    m.box((1.328,1.643,1.129),(.741,.161,1.17),CAST)
    _motor(m,1.338,2.016,1.133,.291,.91)
    m.box((1.681,2.105,.533),(.323,.607,1.236),ENAMEL)
    _flange(m,1.681,2.112,1.156,.184)
    _panel(m,.568,.24,1.212,.682,1.397,.667)
    _rail(m,(-1.408,.429,.974),(.141,.429,.974))
    m.box((-.659,.395,1.234),(1.683,.308,.596),CAST)
    for i in range(11):
        m.box((-1.374+.143*i,.559,1.234),(.086,.027,.506),IRON,0)


def magnet(m):
    """Magnetic head drum. Splitter lip divides the forward and return fractions."""
    _skid(m,0,0,3.512,3.107,.469)
    # Twin concentrate drawers with rolled edges and lift handles.
    for xx in (.159,1.184):
        m.box((xx,.794,.227),(.962,.659,2.427),STEEL)
        m.box((xx,1.139,.227),(1.007,.117,2.524),ENAMEL)
        m.box((xx,1.195,.227),(.871,.039,2.342),INK)
        for zz in (-1.006,1.457):
            m.box((xx,.784,zz),(.826,.469,.07),ENAMEL)
            m.box((xx,.904,zz),(.367,.059,.166),DARK)
            for dx in (-.332,.332):
                m.cyl((xx+dx,.784,zz),.042,.133,IRON,'z',6)
    m.box((.66,1.323,.053),(.067,.492,2.221),CAST,.009,(0,0,13))
    for s in S:
        z=s*1.166
        for xx in (.586,-1.315):
            m.box((xx,1.374,z),(.246,1.82,.227),IRON)
            m.box((xx,.541,z),(.446,.159,.383),CAST)
        m.box((-.266,2.34,z),(2.631,.249,.271),ENAMEL)
        m.beam((-1.315,1.062,z),(.572,2.296,z),.116,STEEL)
        m.box((.599,2.551,z),(.761,.591,.318),ENAMEL)
        _flange(m,.599,2.613,z+s*.152,.316,s)
        m.box((-1.287,2.893,z),(.333,1.213,.247),CAST)
        _flange(m,-1.315,3.192,z+s*.141,.197,s,6)
    # Segmented field shoes on a stationary arc under the rotating skin.
    with m.spin((.599,2.613,0),'z',-72):
        m.cyl((.599,2.613,0),.829,1.929,ENAMEL,'z',32)
        for j in range(14):
            m.cyl((.599,2.613,(j-6.5)*.127),.834,.034,STEEL,'z',32)
        for s in S:
            m.cyl((.599,2.613,s*.913),.864,.109,DARK,'z',32)
            m.cyl((.599,2.613,s*.979),.616,.061,STEEL,'z',24)
            for _,u,v in _angles(16):
                m.cyl((.599+.74*u,2.613+.74*v,s*.976),.037,.044,WHITE,'z',6)
        for a,u,v in _angles(9):
            m.box((.599+.84*u,2.613+.84*v,0),(.046,.064,1.744),IRON,0,(0,0,degrees(a)))
    m.cyl((-1.315,3.192,0),.248,2.236,DARK,'z',20)
    m.box((-.487,3.447,0),(1.735,.074,1.834),IRON,.01)
    _chunks(m,-.586,3.524,0,5,6,.253)
    for z in (-.928,.928):
        m.box((-.591,3.518,z),(1.972,.271,.086),ENAMEL)
        m.beam((-1.293,3.514,z),(-1.293,3.192,z),.092,STEEL)
    # Dynamo, driven support and insulator feed-throughs.
    _motor(m,-.971,.841,-.152,.368,1.232)
    for zz in (-.677,.628):
        m.pipe([(-.839,.799,-.168),(-.839,.799,zz),(-.839,2.48,zz),(-.225,2.48,zz)],.063,DARK)
        for j in range(5):
            m.cyl((-.839,1.384+j*.102,zz),.129,.064,ENAMEL,'y',12,.088)
    _panel(m,-.798,.24,1.628,.713,1.261,.392)


def flotation(m):
    """Two froth cells. Vertical impellers aerate the slurry under a shared skimmer."""
    _skid(m,0,.149,3.486,2.693,.413)
    for s in S:
        xx=.801*s
        m.box((xx,.985,.018),(1.539,1.142,1.972),ENAMEL,.059)
        m.box((xx,1.56,.018),(1.612,.109,2.017),DARK)
        m.box((xx,1.621,.018),(1.49,.033,1.846),IRON,.014)
        for zz in (-.93,.979):
            for j in range(5):
                m.box((xx+(j-2)*.314,.976,zz),(.07,1.086,.147),STEEL,.008)
        for k in range(5):
            m.box((s*1.586,.987,-.746+.379*k),(.069,1.088,.069),CAST,.009)
        # Bubbles accumulate on the overflow side. Dense foam at the lip.
        for i in range(6):
            for j in range(4):
                r=.074+((i*5+3*j)%11)*.005
                m.ball((xx+(i-2.5)*.223,1.641,.317+.159*j+.03*sin(i*j)),(r,r*.836,r),
                       (WHITE,STEEL,CAST)[(i+2*j)%3],8)
        for side in S:
            x=xx+.586*side
            m.box((x,2.039,-.278),(.089,.901,.131),DARK)
            m.box((x,1.696,-.278),(.194,.286,.251),CAST)
        m.box((xx,2.458,-.278),(1.355,.143,.599),IRON)
        m.cyl((xx,2.895,-.278),.321,.771,ENAMEL,n=20)
        m.cyl((xx,3.289,-.278),.345,.113,DARK,n=20)
        m.cyl((xx,3.364,-.278),.295,.089,CAST,n=20)
        for a,u,v in _angles(12):
            m.box((xx+.331*u,2.912,-.278+.331*v),(.053,.559,.036),STEEL,0,(0,-degrees(a),0))
        with m.spin((xx,0,-.278),'y',137*s):
            m.cyl((xx,2.016,-.278),.089,.844,STEEL,n=16)
            for a,u,v in _angles(5):
                m.box((xx+.267*u,1.683,-.278+.267*v),(.433,.132,.068),CAST,.009,(0,-degrees(a)-22,0))
        m.box((s*1.554,1.318,1.278),(.176,1.693,.236),ENAMEL)
        m.beam((s*1.554,1.353,1.293),(s*1.554,.584,.797),.107,IRON)
        _flange(m,s*1.572,1.926,1.371,.194,1,6)
    m.box((0,1.271,1.345),(3.157,.391,.561),CAST)
    m.box((0,1.482,1.343),(2.907,.047,.453),INK)
    with m.spin((0,1.936,1.295),'x',39):
        m.cyl((0,1.936,1.295),.076,3.39,DARK,'x',14)
        for a,u,v in _angles(4):
            m.box((0,1.936+.289*u,1.295+.289*v),(2.889,.144,.058),ENAMEL,.009,(degrees(a),0,0))
            for xx in (-1.29,0,1.29):
                m.beam((xx,1.936,1.295),(xx,1.936+.252*u,1.295+.252*v),.053,IRON)
    # Air rail on the far side of the cells.
    m.cyl((0,.998,-1.352),.168,3.194,DARK,'x',16)
    for xx in (-1.257,-.351,.351,1.257):
        m.cyl((xx,.998,-1.352),.215,.084,CAST,'x',14)
        m.pipe([(xx,.998,-1.352),(xx,1.809,-1.352),(xx,1.809,-.669),(xx,1.553,-.669)],.061,STEEL)
        m.cyl((xx,1.433,-1.352),.108,.186,DARK,n=12)
    _plaque(m,0,1.276,1.626,.739)
    for xx in (-.801,.801):
        _dial(m,xx,1.275,1.625,.145)
        m.pipe([(xx,.671,-.915),(xx,.671,-1.351),(xx,.91,-1.351)],.062,CAST)


def thickener(m):
    """Slow rake under a fixed lattice bridge, centre feed well and peripheral launder."""
    m.cyl((0,.398,0),.833,.314,IRON,n=32)
    m.cyl((0,.818,0),.796,.632,CAST,'y',40,1.667)
    m.cyl((0,1.349,0),1.674,.467,ENAMEL,n=40)
    m.cyl((0,1.564,0),1.728,.137,DARK,n=40)
    m.cyl((0,1.633,0),1.585,.063,STEEL,n=40)
    m.ring((0,1.655,0),1.517,.043,ENAMEL,n=40)
    m.ring((0,1.672,0),1.707,.032,CAST,n=40)
    for i,(a,u,v) in enumerate(_angles(24,pi/24)):
        m.box((1.671*u,1.336,1.671*v),(.083,.359,.054),STEEL,0,(0,-degrees(a),0))
        if i%2==0:
            m.box((1.471*u,.679,1.471*v),(.149,.877,.156),IRON,.012,(0,-degrees(a),0))
            m.box((1.471*u,.305,1.471*v),(.299,.129,.319),CAST,.012,(0,-degrees(a),0))
            m.beam((1.471*u,.334,1.471*v),(1.013*u,.705,1.013*v),.078,CAST)
        m.cyl((1.624*u,1.639,1.624*v),.027,.063,WHITE,n=6)
    # Two tapered rake arms. The blades are canted towards the centre.
    with m.spin((0,0,0),'y',13):
        m.cyl((0,1.984,0),.113,.736,STEEL)
        m.cyl((0,1.749,0),.331,.184,ENAMEL)
        for s in S:
            m.beam((0,1.81,0),(s*1.38,1.81,0),.093,IRON)
            m.beam((0,2.023,0),(s*1.303,1.815,0),.056,STEEL)
            for i in range(6):
                m.box((s*(.369+.182*i),1.727,0),(.044,.143,.393),DARK,0,(0,33,0))
    # Truss bridge spans the open tank clear of the revolving skimmers.
    for s in S:
        m.box((s*1.626,1.893,0),(.218,.51,.619),CAST)
        z=s*.237
        for y in (2.114,2.473):
            m.box((0,y,z),(3.621,.068,.07),IRON,0)
        for j in range(15):
            m.beam((-1.763+j*.233,2.127+.333*(j%2),z),
                   (-1.53+j*.233,2.46-.333*(j%2),z),.044,ENAMEL)
        _rail(m,(-1.744,2.479,z),(1.744,2.479,z),.274)
    m.box((0,2.252,0),(3.609,.109,.407),CAST)
    m.box((0,2.484,0),(.844,.393,.807),IRON)
    m.cyl((0,2.719,0),.436,.164,WHITE,n=24)
    _bolts(m,0,2.801,0,.367,10)
    m.cyl((0,3.116,0),.283,.658,ENAMEL,n=24)
    for i in range(6):
        m.cyl((0,2.903+.081*i,0),.309,.035,STEEL,n=24)
    m.ball((0,3.45,0),(.292,.144,.292),DARK,18)
    _ladder(m,1.724,.479,.24,2.781)
    _bolts(m,0,1.833,0,.272,10,.025)
    m.box((1.648,2.108,.357),(.477,.099,.31),STEEL,.009)
    m.pipe([(0,.461,-.741),(0,.461,-1.753),(0,2.193,-1.753),
            (0,2.193,-.515),(0,2.046,-.515)],.098,IRON)
    for yy in (.662,1.193,1.967):
        m.cyl((0,yy,-1.753),.136,.071,CAST,n=12)
    _panel(m,-1.114,.24,1.425,.593,.961,.46)


def filterpress(m):
    """Plate pack on side rails. A long stroke head closes against the feed manifold."""
    _skid(m,0,-.146,3.577,2.171,.471)
    for s in S:
        x=1.536*s
        for t in S:
            z=t*.84-.124
            m.box((x,1.419,z),(.282,1.896,.316),CAST)
            m.box((x,.559,z),(.451,.177,.437),IRON)
            m.cyl((0,1.53,z),.081,3.516,STEEL,'x',12)
            m.box((0,1.438,z),(3.528,.111,.112),DARK,.01)
            m.cyl((x,1.533,z),.173,.438,DARK,'x',6)
        m.box((x,1.564,-.124),(.207,1.836,1.84),ENAMEL,.043)
        m.box((x,2.447,-.124),(.31,.156,2.039),IRON)
    # Alternating gaskets, handles, and drain nozzles along the lower edge.
    for j in range(13):
        x=-1.314+j*.141
        m.box((x,1.578,-.124),(.127,1.562,1.405),WHITE if j%2 else CAST,.024)
        m.box((x+.066,1.578,-.124),(.02,1.503,1.329),DARK,0)
        m.box((x,2.321,-.124),(.074,.167,.422),IRON,.008)
        for t in S:
            m.box((x,1.661,t*.91-.124),(.079,.098,.443),IRON,.009)
            m.cyl((x,1.674,t*.989-.124),.051,.153,CAST,n=8)
            m.cyl((x,.983,t*.781-.124),.044,.198,DARK,'z',10)
        m.cyl((x,.901,.738),.039,.16,STEEL,n=10)
    with m.slide((-.336,0,0),2.916):
        m.box((1.057,1.577,-.124),(.211,1.791,1.562),DARK)
        m.cyl((1.452,1.579,-.124),.231,.661,CAST,'x',24)
        for zz in (-.698,.449):
            m.box((1.175,1.573,zz),(.066,1.579,.103),STEEL)
            m.box((1.066,1.632,zz),(.252,.253,.269),ENAMEL)
    m.cyl((1.523,1.58,-.124),.411,.531,IRON,'x',24)
    m.cyl((1.769,1.58,-.124),.445,.115,ENAMEL,'x')
    for _,u,v in _angles(12):
        m.cyl((1.843,1.58+.371*u,-.124+.371*v),.044,.056,DARK,'x',6)
    for z in (.72,-.939):
        m.box((-.358,.58,z),(2.164,.224,.314),ENAMEL)
        m.box((-.358,.703,z),(2.031,.043,.228),DARK)
    _pumpbox(m,1.124,1.39,.371,1.498)
    m.pipe([(1.124,.698,1.338),(1.124,.698,.672),(.638,.584,.672)],.076,IRON)
    _panel(m,-1.253,.24,1.357,.746,1.321,.466)
    m.cyl((-1.671,1.569,-.127),.267,.267,IRON,'x',20)
    _dial(m,1.529,2.147,.796,.136)
    m.pipe([(-1.769,1.569,-.127),(-1.769,1.569,-1.249),(-1.769,.567,-1.249),
            (.924,.567,-1.249),(.924,.567,-.934)],.082,STEEL)


def pelletizer(m):
    """Inclined agglomeration pan. Radial rolls pass under two stationary scrapers."""
    _skid(m,-.148,-.246,2.65,2.788,.466)
    pivot=(-.148,2.053,.094)
    axis=(0,.731354,.681998)
    def point(u,v,w=0):
        return (pivot[0]+u,pivot[1]+.681998*v+.731354*w,pivot[2]-.731354*v+.681998*w)
    for s in S:
        xx=pivot[0]+.785*s
        m.beam((xx,.494,-1.223),(xx,1.911,-.663),.212,ENAMEL)
        m.beam((xx,.494,.643),(xx,1.911,-.663),.177,CAST)
        m.box((xx,.568,-.269),(.366,.194,2.242),DARK)
        m.cyl((xx,1.89,-.681),.231,.387,IRON,'x',14)
        m.cyl((xx,1.89,-.681),.127,.429,WHITE,'x',6)
    m.box((-.148,1.813,-.669),(1.593,.365,.366),CAST)
    m.cyl(point(0,0,-.626),.418,.818,STEEL,axis,24)
    m.cyl(point(0,0,-.473),.597,.112,DARK,axis,24)
    _motor(m,-.149,.875,-1.214,.398,1.153)
    m.cyl(point(0,0,-1.159),.163,.871,IRON,axis,16)
    with m.spin(pivot,axis,22):
        m.cyl(point(0,0,-.177),1.411,.305,ENAMEL,axis,40)
        m.cyl(point(0,0,.012),1.419,.132,DARK,axis,40)
        m.cyl(point(0,0,.083),1.319,.043,STEEL,axis,40)
        m.ring(point(0,0,.151),1.406,.093,CAST,axis,40)
        m.ring(point(0,0,.227),1.425,.051,WHITE,axis,40)
        for a,u,v in _angles(20):
            m.cyl(point(1.394*u,1.394*v,-.121),.032,.411,IRON,axis,8)
            m.beam(point(.478*u,.478*v,-.366),point(1.288*u,1.288*v,-.366),.078,IRON)
        m.cyl(point(0,0,.131),.227,.102,WHITE,axis,16)
        for j in range(5):
            for i in range(23):
                a=j*.081+i*.244
                r=.418+.184*j+.033*sin(8*i+j)
                m.ball(point(r*cos(a),r*sin(a),.139),.056+.006*j,
                       (INK,DARK,IRON,CAST)[(i+3*j)%4],8)
    # Raised rim beam and combs. Ends sit on a pair of pylons.
    for s in S:
        xx=pivot[0]+s*1.578
        m.box((xx,1.461,-.246),(.136,2.434,.187),CAST)
        m.box((xx,.322,-.246),(.325,.164,.43),IRON)
        m.beam((xx,2.61,-.246),point(s*1.054,.566,.516),.154,DARK)
        m.beam(point(s*1.034,.566,.521),point(s*.422,-.352,.299),.085,ENAMEL)
        m.beam(point(s*.425,-.352,.299),point(s*.907,-.613,.299),.107,DARK)
    m.beam(point(-1.084,.566,.521),point(1.084,.566,.521),.133,ENAMEL)
    _pumpbox(m,1.276,-1.242,.386,1.807)
    for h in (2.262,2.682):
        m.cyl((1.276,h,-1.242),.11,.064,CAST,n=12)
    m.pipe([(1.276,1.936,-1.242),(1.276,2.848,-1.242),
            (1.276,2.848,-.036),point(.528,.566,.521)],.071,IRON)


def sinterbelt(m):
    """Chain grate over vacuum boxes, refractory hood, and a gas uptake stack."""
    _skid(m,-.443,0,2.458,3.427,.451)
    x=-.423
    for s in S:
        xx=x+s*.867
        for j in range(4):
            z=-1.257+j*.84
            m.box((xx,.98,z),(.161,1.053,.161),STEEL)
            m.box((xx,.54,z),(.277,.183,.269),DARK)
            m.box((xx,1.505,z),(.277,.179,.268),WHITE)
        m.box((xx,1.587,0),(.158,.181,3.357),IRON)
        m.box((xx,1.723,0),(.19,.101,3.483),CAST)
    for j in range(4):
        z=-1.112+j*.742
        m.cyl((x,.892,z),.233,.655,STEEL,'y',8,.525)
        m.box((x,1.234,z),(1.327,.263,.674),CAST)
        m.cyl((.175,.864,z),.137,1.198,DARK,'x',12)
        m.cyl((.582,.864,z),.186,.09,CAST,'x',12)
    m.cyl((.82,.864,0),.248,2.846,STEEL,'z',20)
    for z in (-1.021,1.021):
        m.cyl((.82,.864,z),.286,.104,DARK,'z',16)
        m.box((.82,.462,z),(.378,.437,.218),IRON)
    # Traveling strand and visible end sprockets.
    for z in (-1.434,1.434):
        with m.spin((x,1.449,z),'x',74):
            m.cyl((x,1.449,z),.243,1.562,DARK,'x',18)
            for t in S:
                _gear(m,x+.802*t,1.449,z,.239,.162,12,'x')
    with m.slide((0,0,.137),1.43):
        for i in range(19):
            z=-1.413+.15*i
            m.box((x,1.686,z),(1.568,.078,.132),IRON,.009)
            for s in S:
                m.box((x+s*.698,1.751,z),(.092,.157,.126),ENAMEL,.008)
        _chunks(m,x,1.778,.97,6,4,.203)
    # Burners set in a ceramic barrel vault.
    m.box((x,2.265,-.448),(1.827,.999,1.864),ENAMEL,.081)
    for t in S:
        z=-.448+t*.927
        m.box((x,2.108,z),(1.366,.59,.094),INK)
        for j in range(5):
            m.box((x+(j-2)*.248,2.234,z+t*.053),(.139,.078,.026),CAST,0)
    for i in range(5):
        z=-1.249+.397*i
        m.box((x,2.781,z),(1.899,.086,.086),DARK,.011)
        for t in S:
            m.box((x+t*.936,2.254,z),(.091,1.087,.089),IRON,.011)
            m.cyl((x+t*.386,2.898,z),.129,.294,CAST,n=14)
            m.cyl((x+t*.386,3.034,z),.157,.068,DARK,n=14)
    for t in S:
        m.cyl((x+t*.386,3.101,-.45),.106,1.981,STEEL,'z',14)
    _skid(m,1.326,-1.213,.998,1.207,.601)
    _stack(m,1.326,-1.213,.601,3.889,.411)
    m.pipe([(.82,.864,-1.253),(.82,.864,-1.543),(1.326,.864,-1.543),
            (1.326,.864,-1.279)],.139,IRON)
    m.pipe([(x-.386,3.102,.479),(x-.386,3.102,.705),(1.326,3.102,.705),
            (1.326,3.102,-1.09)],.101,IRON)
    _ladder(m,1.326,-.707,.612,3.317)
    _panel(m,1.343,.24,1.321,.612,1.399,.691)


def cokeoven(m):
    """Five narrow coking chambers, rising door, gas collecting main and refractory checker."""
    _skid(m,0,0,3.589,3.181,.527)
    m.box((0,1.838,-.317),(3.309,2.677,1.841),IRON)
    m.box((0,.709,-.297),(3.461,.372,2.02),CAST)
    for i in range(5):
        x=(i-2)*.645
        m.box((x,1.839,.621),(.544,2.264,.129),INK)
        for j in range(9):
            m.box((x,.987+j*.197,.693),(.385,.079,.03),WHITE,0)
        with m.slide((0,1.452,0),4.275) if i==2 else nullcontext():
            m.box((x,1.885,.786),(.469,2.107,.15),CAST,.019)
            m.box((x,1.868,.869),(.327,1.924,.065),DARK,.013)
            for yy in (1.084,1.572,2.173,2.684):
                m.box((x,yy,.919),(.402,.085,.078),ENAMEL,.007)
            m.cyl((x,1.898,.945),.104,.128,STEEL,'z',12)
        m.cyl((x,3.289,.144),.209,.269,ENAMEL,n=18)
        m.cyl((x,3.452,.144),.238,.076,DARK,n=18)
        m.cyl((x,3.527,.144),.117,.106,CAST,n=8)
        m.pipe([(x,3.132,-.639),(x,3.967,-.639),(x,3.967,-1.118),
                (x,3.718,-1.118)],.124,CAST)
        for yy in (3.277,3.693):
            m.cyl((x,yy,-.639),.172,.084,DARK,n=12)
    for i in range(6):
        x=(i-2.5)*.645
        for z in (-1.247,.816):
            m.box((x,1.958,z),(.111,2.799,.209),ENAMEL)
            m.box((x,.768,z),(.196,.259,.306),DARK)
        m.box((x,3.218,-.193),(.139,.143,2.319),CAST)
    for s in S:
        for j in range(10):
            m.box((1.661*s,.999+j*.215,-.297),(.107,.187,1.794),CAST if j%2 else STEEL,.012)
        for z in (-.944,.239):
            m.box((1.738*s,2.01,z),(.089,2.411,.091),DARK,.008)
    for yy in (1.168,1.891,2.614):
        m.box((0,yy,-1.238),(3.412,.078,.16),STEEL,.008)
    m.cyl((0,3.659,-1.131),.18,3.474,IRON,'x',24)
    m.box((0,3.18,-1.433),(3.527,.116,.518),ENAMEL)
    _rail(m,(-1.671,3.234,-1.641),(1.671,3.234,-1.641))
    # Lifting frame and sheave over the active centre door.
    for s in S:
        m.box((.325*s,3.957,.812),(.092,1.453,.143),IRON)
        m.beam((s*.325,4.577,.81),(s*.325,3.215,-.12),.068,CAST)
    m.box((0,4.685,.812),(.873,.137,.204),CAST)
    with m.hinge((0,4.456,.948),'z',-159,4.275):
        _wheel(m,0,4.456,.948,.251,7)
    m.rod((.241,4.444,.948),(.241,2.867,.948),.026,DARK)
    for j in range(4):
        m.box((0,.611,1.154+j*.197),(3.415,.176,.171),STEEL,.013)
    _rail(m,(-1.592,.683,1.803),(1.591,.683,1.803))
    _ladder(m,1.561,1.002,.681,3.435)


def arcsteel(m):
    """Three carbon electrodes on insulated lift arms above a tilting arc furnace."""
    x,z=-.136,.288
    _skid(m,x,z,3.133,2.681,.463)
    m.cyl((x,.727,z),.89,.542,DARK,n=32)
    m.cyl((x,1.217,z),.91,.478,STEEL,'y',32,1.212)
    m.cyl((x,1.963,z),1.199,1.033,ENAMEL,n=32)
    m.cyl((x,2.597,z),1.254,.316,CAST,'y',32,.941)
    m.cyl((x,2.761,z),.962,.097,IRON,n=32)
    m.cyl((x,2.834,z),.809,.096,DARK,n=32)
    for y,r in ((1.426,1.229),(1.879,1.234),(2.416,1.287),(2.77,.966)):
        m.cyl((x,y,z),r,.074,IRON,n=32)
    _bolts(m,x,2.813,z,.91,16,.035,WHITE)
    for a,u,v in _angles(24,pi/24):
        m.box((x+1.208*u,1.921,z+1.208*v),(.083,.932,.083),CAST,.008,(0,-degrees(a),0))
    for t in S:
        xx=x+1.322*t
        m.box((xx,1.013,z),(.341,1.084,.621),IRON)
        m.cyl((xx,1.583,z),.332,.402,ENAMEL,'x')
        m.cyl((xx+.206*t,1.583,z),.239,.092,STEEL,'x',16)
        m.cyl((xx+.269*t,1.583,z),.117,.111,DARK,'x',6)
        m.box((xx,.621,z),(.473,.206,.939),ENAMEL)
    # Slag door with refractory jambs.
    m.box((x,1.803,1.488),(.946,.746,.23),IRON)
    m.box((x,1.791,1.609),(.709,.479,.051),INK)
    for i in range(6):
        m.box((x-.258+i*.102,1.793,1.641),(.059,.287,.034),WHITE,0)
    m.box((x,1.517,1.695),(.825,.083,.377),CAST,.011)
    # Lift columns return to a common transformer at the rear.
    m.box((x,1.063,-1.408),(2.449,1.636,.727),CAST)
    for t in S:
        xx=x+1.104*t
        for i in range(8):
            m.box((xx,.518+.159*i,-1.415),(.668,.078,.814),IRON,.01)
    with m.slide((0,.354,0),4.16):
        for i in range(3):
            xx=x+(i-1)*.509
            zz=.53 if i!=1 else -.174
            y=4.034+i*.247
            m.cyl((xx,(y+2.116)/2,zz),.163,y-1.746,DARK,n=20)
            m.cyl((xx,y+.208,zz),.176,.116,STEEL,n=18)
            m.cyl((xx,2.825,-1.412),.118,2*(y-2.825),STEEL,n=14)
            m.box((xx,y,(zz-1.39)/2),(.304,.286,zz+1.487),ENAMEL)
            m.box((xx,y+.141,(zz-1.391)/2),(.176,.082,zz+1.441),IRON,.009)
            m.cyl((xx,y,zz),.246,.329,CAST,n=20)
            m.cyl((xx,y,zz),.257,.084,IRON,n=20)
            for j in range(5):
                m.cyl((xx,y-.269-.082*j,-1.412),.193,.046,WHITE,n=14)
    for i in range(3):
        xx=x+(i-1)*.509
        zz=.53 if i!=1 else -.174
        m.cyl((xx,2.913,zz),.233,.128,CAST,n=16)
        m.cyl((xx,2.972,zz),.212,.097,IRON,n=16)
        m.cyl((xx,2.409,-1.412),.169,1.108,DARK,n=16)
        for j in range(5):
            m.cyl((xx,2.066+j*.143,-1.412),.197,.058,CAST,n=12)
    # Moving cables enter porcelain strain-relief bushings behind each electrode.
    for i in range(3):
        xx=x+.509*(i-1)
        zz=.53 if i!=1 else -.174
        y=4.034+i*.247
        with m.slide((0,.354,0),4.16):
            m.pipe([(xx,y,-1.412),(xx,y,-1.721),(xx,y-.472,-1.721),
                    (xx,y-.738,-1.626)],.057,DARK)
            for side in S:
                m.rod((xx+side*.081,y+.192,-1.422),(xx+side*.081,y+.192,zz),.029,CAST)
                for j in range(4):
                    m.box((xx+side*.081,y+.186,-1.354+j*(zz+1.347)/4),(.066,.081,.054),DARK,0)
            m.cyl((xx,y-.873,-1.626),.073,.36,STEEL,n=12)
        m.cyl((xx,(1.884+y-.563)/2,-1.626),.089,y-.563-1.884,IRON,n=12)
        for j in range(5):
            m.cyl((xx,2.079+j*.111,-1.626),.12,.049,WHITE,n=12)
    _ladder(m,-1.558,-.814,.24,2.747)
    m.box((-1.558,2.428,-1.011),(.526,.121,.552),IRON)
    for xx in (-1.749,-1.364):
        m.beam((xx,2.417,-.836),(xx,1.697,-1.436),.071,CAST)
    # Water-cooled fume duct.
    m.pipe([(x+.721,2.595,-.162),(x+.916,3.153,-.162),
            (1.528,3.153,-.162),(1.528,3.153,-.956),(1.528,.374,-.956)],.183,IRON,16)
    for yy in (.582,1.271,2.621):
        m.cyl((1.528,yy,-.956),.236,.1,CAST,n=20)
    m.box((1.528,.378,-.956),(.599,.275,.637),STEEL)


def ladle(m):
    """Open refractory ladle. A swing mast sets a submerged argon lance above the melt."""
    x,z=-.387,.155
    _skid(m,x,z,2.674,2.717,.434)
    for side in S:
        zz=z+side*1.169
        m.box((x,1.079,zz),(.623,1.288,.267),STEEL)
        for s in S:
            m.beam((x+.712*s,.507,zz),(x+.238*s,1.716,zz),.143,CAST)
            m.box((x+.706*s,.509,zz),(.391,.154,.341),DARK)
        m.cyl((x,1.674,zz),.345,.259,ENAMEL,'z',20)
        _flange(m,x,1.674,zz+.153*side,.249,side)
    m.cyl((x,1.619,z),.839,2.076,ENAMEL,'y',36,1.167)
    m.cyl((x,1.682,z),.163,2.655,IRON,'z')
    for yy,r in ((.609,.919),(.881,.939),(1.538,1.045),(1.791,1.079),(2.506,1.191)):
        m.cyl((x,yy,z),r,.09,DARK,n=36)
        m.ring((x,yy+.047,z),r,.019,CAST,n=32)
    for a,u,v in _angles(12,pi/12):
        m.beam((x+.896*u,.86,z+.896*v),(x+1.166*u,2.566,z+1.166*v),.061,STEEL)
        m.box((x+1.101*u,2.69,z+1.101*v),(.174,.217,.536),CAST,.012,(0,-degrees(a),0))
    m.cyl((x,2.683,z),1.009,.07,INK,n=36)
    m.cyl((x,2.711,z),.944,.039,WHITE,n=36)
    with m.spin((x,0,z),'y',24):
        for i,(a,u,v) in enumerate(_angles(23)):
            r=.359+(i*11%29)*.018
            m.ball((x+r*u,2.726,z+r*v),(.079,.047,.067),CAST if i%2 else STEEL,8)
    _bolts(m,x,2.789,z,1.116,12,.032)
    # A rear inspection bridge also carries the paired refractory-gas bottles.
    m.box((-.048,2.475,-1.425),(3.397,.133,.488),IRON)
    for xx in (-1.572,.311):
        m.box((xx,1.385,-1.425),(.148,2.278,.116),ENAMEL)
        m.box((xx,.325,-1.425),(.338,.169,.311),DARK)
        m.beam((xx,1.729,-1.425),(xx+.387,2.429,-1.425),.074,CAST)
    _rail(m,(-1.662,2.538,-1.654),(1.524,2.538,-1.654))
    _ladder(m,-1.461,-1.702,.24,2.927)
    _dial(m,x,.954,1.457,.174)
    # Lance mast, clamp, insulated line, supply pair.
    mx,mz=1.166,-.973
    m.cyl((mx,.49,mz),.512,.489,DARK)
    m.cyl((mx,.742,mz),.528,.117,CAST)
    _bolts(m,mx,.795,mz,.443,12)
    m.cyl((mx,2.579,mz),.192,3.579,ENAMEL)
    for yy in (1.049,2.704,3.684,4.349):
        m.cyl((mx,yy,mz),.244,.176,IRON,n=18)
    with m.hinge((mx,0,mz),'y',9,5.7):
        m.cyl((mx,4.026,mz),.309,.414,STEEL,n=20)
        m.beam((mx,4.026,mz),(x,4.026,z),.236,WHITE)
        m.beam((mx,3.413,mz),(.336,4.026,-.369),.121,IRON)
        m.cyl((x,4.003,z),.201,.438,DARK,n=18)
        m.cyl((x,3.493,z),.079,1.723,STEEL,n=12)
        for yy in (3.023,3.721,4.26):
            m.cyl((x,yy,z),.128,.103,INK,n=12)
        m.pipe([(x,4.277,z),(x,4.525,z),(.661,4.525,-.603),(mx,4.525,mz),
                (mx,4.353,mz)],.06,IRON)
    for zz in (.204,1.038):
        _pumpbox(m,1.344,zz,.324,1.887)
        m.cyl((1.344,1.348,zz),.345,.117,IRON,n=16)
    m.pipe([(1.344,2.119,1.038),(1.344,2.358,1.038),(1.344,2.358,-.972),(mx,2.358,mz)],.062,IRON)
    m.cyl((1.344,2.218,.204),.068,.307,IRON,n=10)


def caster(m):
    """Continuous strand caster, curved three-roll apron and horizontal run-out."""
    # Receiving tundish, mould and cross-braced casting tower.
    _skid(m,0,-1.083,2.703,1.471,.459)
    for s in S:
        x=s*1.043
        for t in S:
            z=-1.051+.479*t
            m.box((x,2.221,z),(.148,3.55,.158),ENAMEL)
            m.box((x,.607,z),(.363,.302,.372),IRON)
            m.box((x,3.656,z),(.218,.192,.236),CAST)
        for j in range(4):
            y=.672+.765*j
            m.beam((x,y,-1.52),(x,y+.765,-.573),.061,IRON)
            m.beam((x,y,-.573),(x,y+.765,-1.52),.061,STEEL)
            m.box((x,y,-1.049),(.184,.109,1.156),DARK)
    m.box((0,3.845,-1.034),(2.731,.194,1.595),DARK)
    m.box((0,4.217,-1.034),(1.913,.62,1.069),CAST,.061)
    m.box((0,4.532,-1.034),(2.039,.158,1.244),ENAMEL)
    m.box((0,4.609,-1.034),(1.822,.061,1.036),INK)
    m.box((0,4.652,-1.034),(1.633,.034,.843),WHITE,.013)
    for i in range(7):
        m.box((-.852+.284*i,4.223,-.503),(.066,.466,.061),IRON,0)
    m.cyl((0,3.498,-1.059),.13,.514,STEEL,n=16)
    m.box((0,3.166,-1.059),(1.456,.394,.847),ENAMEL)
    m.box((0,2.972,-1.059),(1.526,.117,.921),DARK)
    _plaque(m,0,3.188,-.636,.794)
    _ladder(m,1.257,-.237,.24,4.199,.241)
    _rail(m,(-1.259,3.939,-.321),(.877,3.939,-.321))
    # A ninety degree arc tangent to both the mould and discharge table.
    m.box((0,2.676,-1.058),(.874,.695,.151),WHITE)
    for i in range(13):
        a=pi*(i+.5)/26
        y,z=2.328-1.369*sin(a),.311-1.369*cos(a)
        m.box((0,y,z),(.874,.183,.151),WHITE,.006,(-degrees(a),0,0))
    for i in range(9):
        a=pi*i/16
        for t in S:
            r=1.369+t*.236
            yy,zz=2.328-r*sin(a),.311-r*cos(a)
            m.cyl((0,yy,zz),.151,1.223,IRON if i%2 else STEEL,'x',16)
            for s in S:
                m.cyl((s*.713,yy,zz),.094,.284,ENAMEL,'x',12)
                m.cyl((s*.872,yy,zz),.049,.058,INK,'x',6)
        for s in S:
            x=.752*s
            m.box((x,2.328-1.369*sin(a),.311-1.369*cos(a)),(.142,.195,.697),CAST,.017,(-degrees(a),0,0))
    for s in S:
        for k in range(8):
            a,b=k*pi/16,(k+1)*pi/16
            m.beam((s*.765,2.328-1.369*sin(a),.311-1.369*cos(a)),
                   (s*.765,2.328-1.369*sin(b),.311-1.369*cos(b)),.128,DARK)
        m.box((s*.718,.514,.966),(.167,.537,1.673),STEEL)
        m.box((s*.718,.783,.966),(.201,.141,1.697),DARK)
    for i in range(6):
        m.cyl((0,.786,.572+.233*i),.104,1.344,CAST,'x',16)
    with m.slide((0,0,.398),1.76):
        m.box((0,.966,.696),(.864,.146,1.602),WHITE)
        for i in range(4):
            m.box((0,1.044,.458+.316*i),(.857,.018,.037),CAST,0)


def forgehamm(m):
    """Steam hammer. The top gland takes the full stroke of the crosshead and die."""
    _skid(m,0,-.133,3.319,2.369,.442)
    # Cast arch with progressively narrowing chords.
    for s in S:
        m.box((s*1.22,.644,-.148),(.662,.396,1.665),IRON)
        for t in S:
            z=-.162+.439*t
            m.beam((1.304*s,.762,z),(.842*s,3.751,z),.266,ENAMEL,.203)
            m.beam((.821*s,.761,z),(.821*s,3.751,z),.166,CAST,.179)
            m.beam((1.302*s,.755,z+.097*t),(.842*s,3.75,z+.097*t),.074,WHITE)
            for i in range(5):
                y=.933+i*.549
                m.beam((.819*s,y,z),(s*(1.285-.084*i),y,z),.138,STEEL)
                m.cyl((s*(1.285-.084*i),y,z+.169*t),.054,.064,DARK,'z',6)
            m.cyl((1.351*s,.857,z),.101,.149,CAST,n=6)
        m.box((s*.766,2.167,-.142),(.128,2.841,.767),IRON)
        m.box((s*.702,2.162,-.142),(.048,2.837,.367),STEEL,.008)
        m.box((s*.954,3.643,-.142),(.479,.388,1.295),DARK)
    m.box((0,3.743,-.142),(2.309,.594,1.291),ENAMEL,.056)
    for y in (3.473,4.028):
        m.box((0,y,-.142),(2.452,.096,1.438),CAST)
    _plaque(m,0,3.749,.504,.954)
    # Pressure vessel and ring of studs.
    m.cyl((0,4.742,-.14),.548,1.402,ENAMEL,n=32)
    for yy in (4.146,4.516,5.231,5.416):
        m.cyl((0,yy,-.14),.604,.108,DARK,n=28)
    _bolts(m,0,5.478,-.14,.501,14,.046,STEEL)
    m.ball((0,5.462,-.14),(.452,.186,.452),CAST,24)
    m.cyl((0,5.722,-.14),.112,.199,IRON,n=16)
    m.cyl((0,3.339,-.14),.398,.286,IRON)
    # Anvil, protruding billet and the single-acting drop.
    for y,w,h,d,tone in ((.651,1.279,.416,1.141,DARK),(.958,1.078,.213,.934,STEEL),
                         (1.109,.862,.098,.77,INK)):
        m.box((0,y,-.14),(w,h,d),tone)
    m.box((0,1.246,.341),(.43,.177,2.28),WHITE,.036)
    for i in range(5):
        m.box((0,1.251,.586+.173*i),(.438,.183,.039),CAST,.012)
    with m.slide((0,-.954,0),1.409):
        m.cyl((0,3.533,-.14),.204,1.688,STEEL)
        m.box((0,2.637,-.14),(1.339,.416,.815),IRON)
        m.box((0,2.367,-.14),(.796,.149,.657),DARK)
        for s in S:
            m.box((s*.594,2.638,-.14),(.148,.53,.856),CAST)
            for t in S:
                m.cyl((s*.494,2.636,-.14+.416*t),.065,.066,WHITE,'z',6)
    # Paired tie studs brace the cylinder. A service platform spans the inlet.
    for a,u,v in _angles(10):
        m.cyl((.571*u,4.833,-.14+.571*v),.028,1.212,CAST,n=8)
        for yy in (4.231,5.327):
            m.cyl((.571*u,yy,-.14+.571*v),.046,.08,IRON,n=6)
    m.box((0,3.558,-1.142),(2.397,.115,.691),IRON)
    for xx in (-.941,.941):
        m.beam((xx,2.869,-.64),(xx,3.561,-1.384),.086,STEEL)
    _rail(m,(-.927,3.613,-1.433),(.972,3.613,-1.433))
    _ladder(m,-.593,-1.494,.241,3.911)
    for j in range(6):
        m.box((.011,3.625,-1.016-j*.061),(1.171,.027,.032),CAST,0)
    # Lubricators, exhaust valve and feedback linkage.
    m.pipe([(.521,5.039,-.14),(.961,5.039,-.14),(.961,4.095,-.14)],.093,IRON)
    _dial(m,.961,4.677,-.041,.188)
    m.box((.961,4.672,-.131),(.372,.39,.161),CAST)
    m.pipe([(-.502,4.783,-.141),(-1.148,4.783,-.141),(-1.148,4.783,-1.468),
            (-1.148,.751,-1.468)],.114,STEEL)
    for j in range(6):
        m.cyl((-1.148,.942+.659*j,-1.468),.164,.089,DARK,n=14)
    m.box((-1.148,.571,-1.468),(.616,.658,.564),IRON)
    _pumpbox(m,1.213,-1.453,.383,1.686)
    m.pipe([(1.213,1.364,-1.399),(1.213,1.364,-.61),(.893,1.364,-.61)],.051,DARK)
    for t in S:
        m.box((t*.466,.614,1.219),(.118,.744,.754),CAST)
    for j in range(5):
        m.cyl((0,1.078,.83+j*.182),.082,1.103,IRON,'x',12)


def extruder(m):
    """Horizontal direct extrusion press with billet loader and a multibore die."""
    _skid(m,0,-.146,3.617,2.368,.486)
    y,z=1.693,-.219
    # Tie bars run the full length behind and in front of the container.
    for xx in (-1.399,.825):
        m.box((xx,1.491,z),(.317,1.996,2.025),ENAMEL,.037)
        m.box((xx,.623,z),(.543,.231,2.307),IRON)
        m.box((xx,2.476,z),(.389,.108,2.125),CAST)
    for side in S:
        m.box((-.304,.842,z+.808*side),(2.403,.167,.244),STEEL)
        for t in S:
            yy,zz=y+.592*t,z+.784*side
            m.cyl((-.282,yy,zz),.079,2.899,STEEL,'x',14)
            for x in (-1.619,1.06):
                m.cyl((x,yy,zz),.142,.163,DARK,'x',6)
                m.cyl((x,yy,zz),.084,.201,CAST,'x',12)
    m.cyl((-.917,y,z),.52,.92,CAST,'x',28)
    for j in range(7):
        m.cyl((-1.178+.114*j,y,z),.552,.04,IRON,'x',24)
    with m.slide((.367,0,0),2.923):
        m.cyl((-.553,y,z),.292,.983,STEEL,'x',24)
        m.box((-.159,y,z),(.259,1.32,1.741),IRON)
        for t in S:
            for side in S:
                m.cyl((-.143,y+.592*t,z+.784*side),.142,.351,CAST,'x',14)
        m.cyl((.191,y,z),.191,.611,WHITE,'x',16)
    m.cyl((.554,y,z),.476,.573,DARK,'x',24)
    for j in range(6):
        m.cyl((.301+.062*j,y,z),.518,.03,ENAMEL,'x',24)
    m.cyl((1.101,y,z),.422,.303,CAST,'x',24)
    m.cyl((1.262,y,z),.393,.094,IRON,'x',24)
    for _,u,v in _angles(12):
        m.cyl((1.337,y+.341*u,z+.341*v),.039,.071,ENAMEL,'x',6)
    for _,u,v in _angles(5):
        m.cyl((1.573,y+.172*u,z+.172*v),.052,.591,WHITE,'x',10)
    # Fluid circuit on top of the fixed head.
    for xx in (-1.45,-.96):
        m.cyl((xx,2.803,-.285),.209,.745,ENAMEL,n=18)
        for yy in (2.524,3.134):
            m.cyl((xx,yy,-.285),.234,.093,IRON,n=16)
        m.box((xx,2.384,-.285),(.319,.301,.352),STEEL)
        _dial(m,xx,2.844,-.085,.134)
    m.pipe([(-1.45,3.161,-.285),(-1.45,3.42,-.285),(-.96,3.42,-.285),(-.96,3.161,-.285)],.058,IRON)
    m.box((-.286,.914,1.365),(2.922,.542,.814),CAST)
    for xx in (-1.57,.989):
        m.box((xx,.479,1.365),(.291,.478,.616),IRON)
        m.box((xx,1.227,1.365),(.129,.186,.811),DARK)
    for zz in (1.121,1.359,1.598):
        m.cyl((-.302,1.368,zz),.102,2.513,ENAMEL,'x',16)
    for i in range(12):
        m.box((-1.546+i*.228,.93,1.778),(.119,.273,.028),IRON,0)
    _panel(m,1.518,.24,1.251,.587,1.45,.842)
    _motor(m,-.082,.81,-1.476,.313,1.409)
    m.box((-.082,.396,-1.476),(1.432,.304,.573),IRON)
    # Dished guide table below the outgoing sections.
    for t in S:
        m.box((1.492,.924,z+.544*t),(.654,.894,.176),STEEL)
        m.box((1.488,1.362,z+.544*t),(.766,.126,.179),DARK)
        for j in range(5):
            m.cyl((1.212+.147*j,1.361,z+.633*t),.041,.081,CAST,'z',6)
        m.box((1.472,.573,z+.544*t),(.706,.166,.288),DARK)
    for j in range(5):
        m.cyl((1.212+.147*j,1.356,z),.066,1.043,CAST,'z',12)
    for xx in (-1.399,.825):
        for side in S:
            m.box((xx,1.833,z+1.027*side),(.231,.837,.072),CAST,.009)
            for i in range(5):
                m.cyl((xx,1.512+i*.162,z+1.083*side),.042,.059,IRON,'z',6)
    m.box((1.181,.617,-1.468),(.771,.744,.544),ENAMEL)
    for j in range(6):
        m.box((1.181,.477+.063*j,-1.747),(.552,.031,.026),IRON,0)
    m.cyl((.721,.808,-1.47),.124,.287,DARK,'x',16)
    for k in range(4):
        xx=.876+k*.152
        m.pipe([(xx,.987,-1.46),(xx,1.377,-1.46),(.889,1.377+.121*k,-1.221)],.041,IRON)
        m.cyl((xx,1.074,-1.46),.071,.084,STEEL,n=10)


def railbend(m):
    """Three vertical bending rolls. The leading screw sets the centre head."""
    _skid(m,0,0,3.377,3.209,.483)
    m.box((0,.924,0),(3.177,.887,2.891),CAST,.067)
    m.box((0,1.369,0),(3.313,.149,3.019),DARK)
    m.box((0,1.469,0),(3.199,.111,2.948),ENAMEL)
    for s in S:
        m.box((s*1.527,1.538,0),(.098,.047,2.601),IRON,.008)
        for j in range(8):
            m.cyl((s*1.529,1.577,-1.15+j*.328),.034,.051,CAST,n=6)
        m.box((s*.872,.927,1.457),(1.128,.628,.057),ENAMEL,.011)
        for j in range(6):
            m.box((s*.872,.748+j*.071,1.494),(.886,.034,.026),IRON,0)
        m.box((s*1.602,.873,0),(.055,.449,2.272),STEEL)
        for j in range(10):
            m.box((s*1.638,.873,-.99+j*.22),(.064,.341,.064),DARK,.009)
    # Die stacks and their indexed cap screws.
    for xx,zz,dirn in ((-1.044,-.391,-1),(1.044,-.391,-1),(0,.755,1)):
        m.cyl((xx,1.602,zz),.534,.151,DARK,n=28)
        with m.spin((xx,1.931,zz),'y',66*dirn):
            m.cyl((xx,2.012,zz),.379,.827,STEEL,n=24)
            for yy in (1.713,2.252):
                m.cyl((xx,yy,zz),.503,.128,IRON,n=28)
                m.cyl((xx,yy+.047,zz),.512,.051,ENAMEL,n=28)
            m.cyl((xx,2.436,zz),.329,.091,ENAMEL,n=20)
            m.cyl((xx,2.531,zz),.17,.127,DARK,n=6)
            _bolts(m,xx,2.483,zz,.251,8,.033)
            m.box((xx+.332,2.373,zz),(.193,.117,.053),DARK,.009)
    # Web and flanges of a rolled section tangent to all three rolls.
    for j in range(26):
        a=(j-12.5)*.067
        xx=2.33*sin(a)
        zz=.296-2.33*(1-cos(a))
        m.box((xx,1.984,zz),(.172,.412,.056),CAST,0,(0,degrees(a),0))
        for yy in (1.813,2.158):
            m.box((xx,yy,zz),(.173,.049,.138),WHITE,.006,(0,degrees(a),0))
    _plaque(m,0,.941,1.448,.529)
    m.box((0,1.563,-1.079),(.825,.144,.714),STEEL)
    m.box((0,1.827,-1.127),(.545,.417,.341),IRON)
    m.cyl((0,1.896,-1.283),.084,.876,STEEL,'z')
    with m.spin((0,1.896,-1.618),'z',-11):
        _wheel(m,0,1.896,-1.618,.361,6)
    _dial(m,0,1.826,-.948,.141)
    for i in range(15):
        m.box((-.994+i*.142,.882,-1.458),(.084,.391,.041),IRON,.008)


def galvanizer(m):
    """Paired dip tanks and overhead rocking rack, with hanging structural angles."""
    _skid(m,0,0,3.595,3.159,.429)
    for t in S:
        z=t*.742
        m.box((0,.953,z),(2.693,1.079,1.303),CAST,.048)
        m.box((0,1.493,z),(2.792,.113,1.384),DARK)
        m.box((0,1.552,z),(2.639,.043,1.209),WHITE if t==1 else STEEL)
        for i in range(7):
            xx=-1.173+.391*i
            m.box((xx,.988,z+t*.659),(.083,.94,.071),ENAMEL,.009)
            for j in S:
                m.cyl((xx,.987+.324*j,z+t*.707),.028,.047,IRON,'z',6)
        for s in S:
            m.box((s*1.364,.871,z),(.096,.684,1.015),STEEL)
            m.box((s*1.342,1.553,z),(.086,.051,1.28),CAST)
            m.box((0,1.552,z+s*.637),(2.731,.063,.083),CAST)
        for i in range(7):
            m.box((1.043-i*.342,1.578,z+.217*sin(i)),(.128,.014,.031),CAST,0,(0,11*i,0))
    # Uprights, chain drive sprockets and crosshead.
    for s in S:
        xx=s*1.547
        m.box((xx,2.192,.084),(.185,3.559,.286),ENAMEL)
        m.box((xx,2.192,.247),(.082,3.304,.049),STEEL,0)
        for t in S:
            m.beam((xx,.569,t*1.21),(xx,2.955,.101),.111,IRON)
            m.box((xx,.558,t*1.21),(.296,.267,.413),CAST)
            m.box((xx,2.246,.084+t*.187),(.108,.527,.071),DARK)
        m.box((xx,3.937,.109),(.424,.276,.497),IRON)
        m.box((xx,3.815,.633),(.241,.146,1.326),STEEL)
        m.beam((xx,3.113,.12),(xx,3.759,1.133),.078,CAST)
    for yy in (3.834,4.266):
        m.box((0,yy,.728),(3.252,.095,.205),DARK)
    for i in range(14):
        m.beam((-1.559+i*.223,3.869+(i%2)*.371,.728),
               (-1.336+i*.223,4.24-(i%2)*.371,.728),.062,ENAMEL)
    _motor(m,0,4.556,.73,.236,1.151)
    m.box((0,4.306,.73),(1.176,.079,.373),STEEL)
    for s in S:
        x=s*.957
        m.cyl((x,4.463,.73),.091,.816,STEEL,'x',14)
        m.box((s*1.322,4.388,.73),(.181,.305,.248),CAST)
        with m.hinge((x,4.463,.73),'x',123,5.166):
            m.cyl((x,4.463,.73),.179,.372,IRON,'x',16)
            for j in range(6):
                m.cyl((x-.15+j*.059,4.463,.73),.187,.029,CAST,'x',16)
        m.cyl((x,3.918,.929),.022,1.122,DARK,n=8)
    with m.slide((0,-.818,0),5.166):
        m.box((0,3.348,.813),(2.266,.145,.331),IRON)
        for s in S:
            m.cyl((s*.957,3.753,.929),.016,.85,STEEL,n=6)
        for i in range(9):
            xx=-.963+.237*i
            m.cyl((xx,3.159,.784),.034,.265,DARK,n=8)
            m.box((xx,2.411,.784),(.123,1.336,.061),ENAMEL,.008)
            m.box((xx+.051,2.417,.734),(.036,1.338,.132),STEEL,0)
    # Rear extraction slots and a reflux return.
    for xx in (-.953,0,.953):
        m.box((xx,1.097,-1.457),(.622,.523,.169),IRON)
        for j in range(4):
            m.box((xx,.971+.081*j,-1.55),(.514,.038,.035),CAST,0)
    m.pipe([(-1.231,1.038,-1.269),(-1.231,1.038,-1.739),
            (1.23,1.038,-1.739),(1.23,1.038,-1.269)],.074,STEEL)
    _dial(m,0,.917,1.447,.204)
    for xx in (-1.024,1.024):
        m.box((xx,1.357,1.489),(.541,.168,.117),IRON,.009)
        _plaque(m,xx,1.356,1.547,.417)
        for i in range(3):
            m.cyl((xx,.684+.138*i,-1.724),.11,.073,CAST,n=10)


def cutbench(m):
    """Travelling cut-off bridge over an independent roller bed and pneumatic vice."""
    _skid(m,0,0,3.274,3.292,.469)
    # Roller bed and alternating fixed and adjustable fences.
    for s in S:
        x=.826*s
        for zz in (-1.399,.911):
            m.box((x,.716,zz),(.191,.523,.214),IRON)
            m.box((x,.528,zz),(.323,.117,.32),CAST)
        m.box((x,.994,0),(.13,.139,3.456),IRON)
        for j in range(13):
            m.cyl((x,.994,-1.557+.259*j),.061,.21,CAST,'x',8)
    for i in range(13):
        m.cyl((0,.994,-1.557+.259*i),.105,1.538,STEEL,'x',14)
    for s in S:
        z=-.631 if s==-1 else 1.141
        m.box((0,1.267,z),(.392,.335,1.746 if s==-1 else 1.333),CAST,.012)
        m.box((0,1.267,.238 if s==-1 else .467),(.309,.249,.036),DARK,.006)
        for t in S:
            m.box((.287*t,1.299,z),(.168,.434,.544),IRON)
            m.cyl((t*.557,1.289,z),.079,.396,STEEL,'x',16)
            m.box((t*.703,1.195,z),(.187,.529,.396),ENAMEL)
    # Gantry legs, screw and twin guide bars.
    for s in S:
        x=s*1.267
        m.box((x,1.857,.262),(.362,2.763,.521),ENAMEL,.038)
        for z in (-.297,.876):
            m.beam((x,.574,z),(x,1.596,.262),.181,CAST)
            m.box((x,.557,z),(.45,.179,.462),IRON)
        m.box((x,1.919,.533),(.167,2.022,.043),STEEL,0)
        for i in range(9):
            m.cyl((x,1.066+.206*i,.562),.039,.056,DARK,'z',6)
        m.box((x,3.121,.334),(.476,.407,.791),IRON)
    m.box((0,3.289,.157),(3.064,.382,.529),CAST)
    for yy in (2.883,3.278):
        m.cyl((0,yy,.557),.074,2.637,STEEL,'x',14)
    m.cyl((0,3.091,.544),.073,2.913,DARK,'x',14)
    _motor(m,0,3.753,.133,.272,1.152)
    _plaque(m,0,3.294,.422,.797)
    # Traverse is separate from blade rotation. Blade remains in the cut plane.
    with m.slide((.574,0,0),3.9):
        m.box((-.286,3.066,.631),(.581,.662,.398),ENAMEL)
        for yy in (2.884,3.278):
            m.cyl((-.286,yy,.572),.126,.731,IRON,'x',12)
        m.box((-.286,2.646,.637),(.208,.783,.156),STEEL)
        _dial(m,-.286,3.104,.842,.168)
    x,y,z=0,1.961,.369
    m.box((0,2.392,.649),(.848,.317,.387),IRON)
    m.cyl((x,y,.672),.294,.522,CAST,'z',24)
    m.box((0,2.21,.69),(.365,.366,.239),STEEL)
    with m.spin((x,y,z),'z',-169):
        m.cyl((x,y,z),.827,.08,CAST,'z',48)
        for a,u,v in _angles(42):
            m.box((.841*u,y+.841*v,z),(.109,.068,.084),IRON,0,(0,0,degrees(a)+33))
        for _,u,v in _angles(12):
            m.cyl((.64*u,y+.64*v,z),.034,.083,IRON,'z',8)
        m.ring((x,y,z+.046),.727,.011,WHITE,'z',48)
    _flange(m,x,y,.94,.217)
    _panel(m,1.303,.24,1.291,.593,1.419,.503)


def shotblast(m):
    """Pass-through wheelblast cabinet with cup elevator, recovery cyclone and tumble table."""
    _skid(m,-.269,0,2.68,2.738,.488)
    # The portal is built as two piers and a lintel so the rollers run through it.
    for s in S:
        x=-.267+s*.94
        m.box((x,1.632,.058),(.548,2.291,1.788),ENAMEL,.051)
        m.box((x,1.649,.951),(.427,2.073,.074),CAST,.011)
        for j in range(8):
            m.cyl((x, .882+.229*j,1.008),.033,.059,IRON,'z',6)
        for j in range(4):
            m.box((x+s*.276,1.56,-.58+.419*j),(.037,1.936,.067),STEEL,0)
        m.box((x,.687,.057),(.61,.357,1.896),IRON)
    m.box((-.267,2.526,.06),(2.276,.601,1.718),ENAMEL)
    m.box((-.267,2.854,.06),(2.488,.201,1.972),DARK)
    m.box((-.267,1.582,-.829),(1.52,1.444,.068),INK)
    for i in range(13):
        m.box((-1.037+.128*i,1.997,.749),(.118,.639,.054),DARK if i%2 else IRON,0)
    _plaque(m,-.267,2.554,.921,.773)
    for s in S:
        m.box((-.267+s*.726,.839,0),(.14,.207,3.556),IRON)
        for z in (-1.463,1.463):
            m.box((-.267+s*.726,.55,z),(.155,.62,.157),STEEL)
    for i in range(14):
        m.cyl((-.267,.861,-1.598+.246*i),.102,1.398,STEEL,'x',12)
    with m.slide((0,0,.809),2.91):
        m.box((-.267,1.127,.383),(.859,.347,1.086),CAST)
        for j in range(4):
            m.box((-.594+.218*j,1.138,.934),(.128,.209,.047),IRON,.008)
    # High-speed throwing wheels on the front in a double scroll casing.
    for s in S:
        x=-.267+.921*s
        m.cyl((x,1.938,1.067),.462,.367,IRON,'z',28)
        m.cyl((x,1.938,1.277),.412,.12,CAST,'z',28)
        m.cyl((x,1.938,1.351),.354,.072,DARK,'z',28)
        with m.spin((x,1.938,1.411),'z',s*223):
            for a,u,v in _angles(9):
                m.box((x+.202*u,1.938+.202*v,1.404),(.267,.049,.063),ENAMEL,0,(0,0,24+degrees(a)))
            m.cyl((x,1.938,1.417),.081,.126,STEEL,'z',6)
        m.ring((x,1.938,1.463),.362,.031,IRON,'z',24)
        m.pipe([(x,2.239,1.081),(x,3.073,1.081),(x,3.073,.212),(-.267,3.073,.212)],.078,STEEL)
    # Tall bucket elevator. Visible buckets rising through a cutaway in the casing.
    ex=1.396
    m.box((ex,2.233,-.154),(.648,3.986,.511),CAST)
    m.box((ex,2.23,.106),(.467,3.843,.084),INK)
    for side in S:
        m.box((ex+side*.269,2.227,.166),(.063,3.924,.137),ENAMEL)
    with m.slide((0,.253,0),1.37):
        for i in range(13):
            m.box((ex,.487+.247*i,.164),(.364,.097,.178),STEEL,.01,(-20,0,0))
    for yy in (.597,4.037):
        m.cyl((ex,yy,-.009),.326,.61,IRON,'z',20)
        _flange(m,ex,yy,.289,.217)
    m.beam((ex,4.052,-.157),(-.267,3.634,-.157),.312,ENAMEL)
    m.cyl((-.267,3.308,-.157),.196,.731,IRON,'y',24,.549)
    m.cyl((-.267,3.684,-.157),.566,.073,CAST,n=24)
    m.cyl((-.267,3.736,-.157),.469,.041,DARK,n=24)
    _ladder(m,1.531,-.523,.24,4.242)
    _pumpbox(m,1.353,1.124,.392,1.204)
    _dial(m,-1.246,1.129,.987,.138)
    _motor(m,-.398,1.803,-1.192,.325,1.38)
    m.box((-.398,1.389,-1.097),(1.388,.223,.651),IRON)
    m.pipe([(1.353,1.461,1.124),(1.353,1.571,1.124),(1.353,1.571,.213)],.048,DARK)
