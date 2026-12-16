"""白都 • 水务、玻璃、橡胶、纺织、纸品和印刷.

All positions are in metres from the centre of the common mounting plate.
The clearances of moving equipment refer to the full sweep, not the rest pose.
"""
from math import sin, cos, tau, degrees

from works import _rail, _ladder, _skid, _motor
from advanced import _badge, _cabinet, _fan, _stack, _dial, _vent, _deck

INK, DARK, IRON, STEEL, ZINC, SHELL, WHITE = 24, 49, 78, 137, 184, 227, 250
SIDES = (-1, 1)


def _rays(n, phase=0):
    for i in range(n):
        a = tau*i/n + phase
        yield cos(a), sin(a)


def _nuts(m, x, y, z, radius, count, r=.026, tone=IRON):
    for c, s in _rays(count):
        m.cyl((x+radius*c, y, z+radius*s), r, r*1.25, tone, n=6)


def _face(m, x, y, z, r, d=1, bolts=6, tone=ZINC):
    """Inspection cover on the front or back face of a casting."""
    m.cyl((x, y, z+.022*d), r, .056, DARK, 'z', 20)
    m.cyl((x, y, z+.057*d), r*.84, .018, tone, 'z', 20)
    m.cyl((x, y, z+.079*d), r*.32, .036, IRON, 'z', 16)
    for c, s in _rays(bolts):
        m.cyl((x+.67*r*c, y+.67*r*s, z+.077*d), r*.074, .026, DARK, 'z', 6)


def _roll(m, x, y, z, length, r, shade, speed=0, trim=DARK):
    """X-axis process roll with end bearings. Journal centres at ±(L/2 + .10)."""
    for d in SIDES:
        a = x+d*(length/2+.1)
        m.cyl((a, y, z), min(r*.7, .135), .18, trim, 'x', 14)
        m.cyl((a+.105*d, y, z), min(r*.49, .094), .04, ZINC, 'x', 10)
        m.cyl((a+.14*d, y, z), min(r*.27, .055), .032, IRON, 'x', 6)

    def barrel():
        m.cyl((x, y, z), r, length, shade, 'x', 24)
        for d in SIDES:
            a = x+d*(length*.5-.024)
            m.cyl((a, y, z), r+.007, .045, trim, 'x', 24)
            m.cyl((a-d*.048, y, z), r+.004, .018, ZINC, 'x', 24)
            if speed:
                for c, s in _rays(5):
                    m.cyl((a+.034*d, y+r*.815*c, z+r*.815*s),
                          r*.064, .023, WHITE, 'x', 6)
                # A white witness mark remains readable when the nip hides the roll.
                b = x+d*(length*.5+.262)
                m.cyl((b,y,z),min(.147,r*.71),.028,IRON,'x',16)
                m.cyl((b+.021*d,y,z),min(.039,r*.21),.026,ZINC,'x',6)
                m.box((b+.017*d,y+min(.088,.442*r),z),
                      (.016,min(.081,.369*r),.023),WHITE,0)
                for sign in (-1,1):
                    m.box((a, y+r*sign, z), (.039, .018, r*.36), WHITE, 0)
    if speed:
        with m.spin((x, y, z), 'x', speed):
            barrel()
    else:
        barrel()


def _post(m, x, z, top, w=.16, base=.24):
    """Flanged column with two diagonal anchor studs."""
    m.box((x, (base+top)/2, z), (w, top-base, w), SHELL, .012)
    m.box((x, base+.061, z), (w+.186, .122, w+.174), DARK, .014)
    m.box((x, top-.06, z), (w+.083, .12, w+.074), STEEL, .012)
    for d in SIDES:
        m.cyl((x+d*(w*.5+.045), base+.137, z+d*w*.4), .03, .04, ZINC, n=6)


def _tower(m, x, z, rings, n=28):
    """Continuous turned profile: list of (height, radius, material above)."""
    for (lo, r, tone), (hi, a, _) in zip(rings, rings[1:]):
        m.cyl((x, (hi+lo)*.5, z), r, hi-lo, tone, 'y', n, a)


def _drum_motor(m, x, y, z, r, h):
    """Vertical drive with finned windings, conduit box and bolted foot."""
    m.cyl((x, y+h*.48, z), .94*r, .89*h, IRON)
    for i in range(7):
        m.cyl((x, y+h*(.21+i*.095), z), r, h*.035, ZINC, n=18)
    m.cyl((x, y+h*.1, z), r*1.15, h*.18, DARK)
    m.cyl((x, y+h*.865, z), r, h*.16, SHELL, top=.87*r)
    m.cyl((x, y+h*.98, z), r*.79, h*.04, DARK)
    m.box((x, y+.52*h, z+.97*r), (r, .39*h, r*.44), SHELL)
    _nuts(m, x, y+h*.19, z, r*1.056, 6, .019, ZINC)


def _bed(m, x, y, z, w, h, d, shade=SHELL, panels=3):
    """Sectioned machine bed. Recessed removable access panels on both sides."""
    m.box((x, y, z), (w, h, d), shade, .038)
    for sign in SIDES:
        m.box((x, y+sign*(h/2-.052), z), (w+.058, .105, d+.061), DARK)
        for i in range(panels):
            a = x+((i+.5)/panels-.5)*w
            b = z+sign*d/2
            m.box((a, y, b), (w*.89/panels, h*.61, .027), IRON, .01)
            m.box((a, y, b+sign*.015), (w*.85/panels, h*.55, .025), ZINC, .009)
            m.box((a+w*.27/panels, y+.1*h, b+sign*.037), (.047, h*.18, .022), DARK, 0)
        for j in range(4):
            m.box((x+sign*w/2, y+h*(j-1.5)*.114, z), (.038, .046*h, d*.63), IRON, 0)


def _pivot(m, x, y, z, r, d):
    m.cyl((x, y, z), r, .087, DARK, 'x', 18)
    m.cyl((x+.053*d, y, z), .73*r, .043, SHELL, 'x', 18)
    m.cyl((x+.086*d, y, z), .34*r, .044, IRON, 'x', 6)


def clarifier(m):
    """辐流净水池 — cantilever scraper travels around a circular weir."""
    _tower(m, 0, 0, [(.24, 1.20, DARK), (.42, 1.26, ZINC), (.96, 1.65, SHELL),
                      (1.13, 1.65, DARK), (1.17, 1.64, STEEL), (1.19, 1.51, INK)], 64)
    for i, (c, s) in enumerate(_rays(32)):
        m.beam((1.24*c,.35,1.24*s), (1.64*c,1.08,1.64*s), .086, SHELL)
        m.cyl((1.588*c,1.164,1.588*s), .024, .04, DARK, n=6)
        if i%2 == 0:
            m.box((1.69*c, 1.232, 1.69*s), (.033, .393, .033), IRON, 0)
            m.rod((1.64*c,1.082,1.64*s), (1.69*c,1.082,1.69*s), .028, DARK, 8)
    for r, y, t in [(1.65,1.128,DARK), (1.69,1.406,IRON), (1.69,1.257,STEEL),
                    (1.46,1.199,WHITE), (.55,1.191,ZINC), (1.28,1.189,ZINC)]:
        m.ring((0,y,0), r, .019, t, n=56)
    for i, (c,s) in enumerate(_rays(24)):
        m.rod((1.33*c,1.198,1.33*s), (1.45*c,1.198,1.45*s), .017, WHITE, 6)
        if i%3 == 0:
            m.box((.93*c,1.192,.93*s), (.01,.006,.21), ZINC, 0, (0,-15*i,0))
    m.cyl((0,1.391,0), .36, .41, SHELL, top=.294)
    m.cyl((0,1.626,0), .371, .083, DARK)
    _drum_motor(m, 0, 1.83, 0, .222, .604)
    with m.spin((0,1.62,0), speed=-16):
        m.cyl((0,1.75,0), .329, .166, ZINC)
        m.box((.449,1.628,0), (2.22,.081,.4), DARK)
        for d in SIDES:
            z = d*.161
            for y in (1.44,1.59):
                m.box((.832,y,z), (1.419,.047,.044), SHELL, 0)
            for i in range(9):
                m.beam((.203+.144*i,1.44,z), (.203+.144*(i+1),1.59,z), .024, ZINC)
            _rail(m, (.287,1.67,z), (1.484,1.67,z), .238)
        for i in range(12):
            m.box((.39+.1*i,1.677,0), (.068,.015,.29), ZINC, 0)
        m.box((-.489,1.778,0), (.27,.22,.388), WHITE)
        m.box((1.462,1.509,0), (.169,.125,.35), STEEL)
        for s in SIDES:
            m.beam((1.228,1.441,.149*s), (1.23,1.21,.29*s), .037, DARK)
        m.box((1.23,1.229,0), (.061,.07,.594), SHELL)
    # Inlet headers terminate in the underside of the conical bowl.
    for s in SIDES:
        x, z = 1.477*s, -1.465*s
        m.pipe([(x,.26,z),(x,.88,z),(.99*s,.88,-.876*s)], .107, IRON)
        for y in (.287,.588,.741):
            m.cyl((x,y,z), .149, .054, ZINC)
        m.cyl((x,.98,z), .044, .173, DARK, n=10)
        m.ring((x,1.071,z), .156, .021, SHELL, n=20)
        for c,v in _rays(4):
            m.rod((x,1.071,z), (x+.15*c,1.071,z+.15*v), .017, DARK, 6)
    _cabinet(m, 1.457, 1.439, .61, .893, .48)
    _ladder(m, -.25, 1.758, .24, 1.435)
    for h in (.985,1.094):
        m.box((-.25,h,1.673), (.291,.027,.18), IRON, 0)


def aerator(m):
    """水轮增氧机 — opposing banks of scoops on a common driven axle."""
    m.box((0,.462,0), (3.42,.444,3.062), ZINC, .042)
    m.box((0,.7,0), (3.22,.037,2.918), IRON)
    for s in SIDES:
        x, z = s*1.66, s*1.472
        m.box((x,.749,0), (.101,.249,3.06), SHELL)
        m.box((0,.749,z), (3.23,.249,.117), SHELL)
        m.box((x,.859,0), (.13,.055,3.083), DARK)
        m.box((0,.859,z), (3.29,.055,.138), DARK)
        for i in range(-3,4):
            m.box((i*.455,.543,z+s*.067), (.074,.55,.063), DARK)
            m.box((x+s*.067,.543,i*.39), (.063,.55,.074), DARK)
        _rail(m, (-1.49,.885,z), (1.49,.885,z), .26)
        # Ripples lead the blades on the surface of the two channels.
        for i in range(9):
            m.box((s*(.894+.07*sin(i)),.719,(-1.221+.292*i)),
                  (.594+(.21*cos(i)),.009,.023), SHELL, 0)
        for j in (-1,1):
            m.beam((1.66*s,.88,j*.55),(1.66*s,1.365,0),.135, SHELL)
        m.cyl((x,1.35,0), .18,.219, DARK, 'x')
        _pivot(m,1.772*s,1.35,0,.139,s)
        m.box((.271*s,1.056,0),(.095,.68,.233),ZINC)
        m.cyl((.271*s,1.35,0),.18,.118, STEEL, 'x')
    with m.spin((0,1.35,0), 'x', -58):
        m.cyl((0,1.35,0), .084,3.64, ZINC, 'x')
        for d in SIDES:
            x = d*.957
            m.cyl((x,1.35,0), .165,1.09,DARK,'x')
            for k in SIDES:
                a = x+.392*k
                m.cyl((a,1.35,0), .231,.056,SHELL,'x')
                m.ring((a,1.35,0), .544,.03,STEEL,'x',24)
            for i,(c,s) in enumerate(_rays(8,.21*d)):
                for k in SIDES:
                    a = x+.392*k
                    m.beam((a,1.35+.171*c,.171*s),(a,1.35+.66*c,.66*s),.058,ZINC)
                rot = (degrees(.21*d)+45*i+14,0,0)
                m.box((x,1.35+.677*c,.677*s), (.988,.059,.234), WHITE, .019, rot)
                m.box((x,1.35+.719*c,.719*s), (.94,.027,.149), DARK, 0, rot)
                for k in (-1,0,1):
                    m.box((x+.31*k,1.35+.738*c,.738*s), (.043,.046,.196), ZINC, 0, rot)
    m.box((0,1.357,0),(.477,.675,.533),SHELL)
    _face(m,0,1.36,.264,.179)
    _drum_motor(m,0,1.677,0,.209,.563)
    m.pipe([(0,1.45,-.24),(0,1.45,-1.239),(0,.698,-1.239)], .053, DARK)
    m.box((0,.97,-1.216),(.445,.484,.402),SHELL)
    _badge(m,0,1.012,-1.014,.343)


def membraneplant(m):
    """膜组净水站 — braced rack with two banks of pressure tubes and a backwash skid."""
    _skid(m, 0, -.533, 3.376, 2.044, .409)
    for d in SIDES:
        x = 1.096*d
        for z in (-1.31, .247):
            _post(m, x, z, 3.71, .118, .409)
        for i in range(5):
            m.box((x,.69+.683*i,-.53), (.128,.099,1.61), DARK)
        m.beam((-x,.65,-1.327), (x,3.524,-1.327), .051, IRON)
        m.box((0,3.66,-.53+d*.779), (2.332,.1,.111), IRON)
        for z in (-.896,-.159):
            p = d*(1.61 if z<-.4 else 1.759)
            m.cyl((p,1.994,z), .072, 2.81, IRON)
            m.pipe([(p,.61,z),(p,.555,z),(d*.488,.555,z)], .079, STEEL)
            for i in range(4):
                y = .978+i*.683
                m.cyl((d*1.349,y,z), .259,.13, DARK, 'x')
                m.cyl((d*1.424,y,z), .214,.045, ZINC, 'x')
                m.cyl(((p+d*1.44)*.5,y,z), .067,abs(p)-1.417,SHELL,'x',12)
                m.cyl((p,y,z), .105,.182,ZINC,n=12)
                m.cyl((x,y,z), .249,.063,STEEL,'x')
            m.cyl((p,3.414,z),.113,.054,WHITE)
    for z in (-.896,-.159):
        for i in range(4):
            y=.978+.683*i
            m.cyl((0,y,z), .237,2.619, WHITE,'x')
            for k in SIDES:
                m.cyl((k*.757,y,z), .241,.047,IRON,'x')
            if z>-.4:
                _badge(m,0,y,z+.234,.45)
    _skid(m,-.778,1.119,1.934,.952,.428)
    _motor(m,-1.168,.73,1.11,.315,.916)
    m.cyl((-.437,.73,1.11),.263,.56,ZINC,'x')
    m.box((-.439,.51,1.11),(.583,.168,.505),DARK)
    m.pipe([(-.44,.876,1.11),(-.44,1.325,1.11),(-1.759,1.325,1.11),
            (-1.759,1.325,-.16)], .07, STEEL)
    m.cyl((-.436,1.115,1.11),.108,.071,DARK)
    _dial(m,-.446,1.392,1.159,.139)
    _cabinet(m,1.298,1.137,.862,1.47,.817)
    _fan(m,1.298,1.71,1.137,.284)
    m.pipe([(-.171,.73,1.11),(.417,.73,1.11),(.417,.73,.062),
            (.417,.553,.062),(.417,.553,-.896)],.073,IRON)
    m.box((0,.538,-.527),(1.15,.189,1.061), ZINC)
    _ladder(m, .86, .333, .409, 3.717)



def crystallizer(m):
    """结晶罐 — jacketed vessel with a six-turn cooling coil and agitation coupling."""
    x, z = -.41, -.23
    _tower(m,x,z, [(.477,.133,DARK),(.86,.142,SHELL),(1.645,.864,WHITE),
                   (3.36,.864,ZINC),(3.436,.85,SHELL),(3.63,.627,WHITE),
                   (3.741,.365,DARK),(3.807,.364,DARK)],40)
    for c,s in _rays(4,tau/8):
        a,b=x+.958*c,z+.958*s
        _post(m,a,b,1.773,.143)
        m.beam((a,.881,b),(x+.565*c,1.319,z+.565*s),.087,STEEL)
    for y,r,h,t in [(.68,.21,.067,IRON),(1.64,.927,.127,DARK),
                    (1.793,.883,.048,ZINC),(3.112,.893,.061,STEEL),
                    (3.326,.929,.132,IRON),(3.733,.418,.056,ZINC)]:
        m.cyl((x,y,z),r,h,t,n=36)
    _nuts(m,x,3.403,z,.89,18,.023,WHITE)
    _nuts(m,x,3.784,z,.395,10,.021,DARK)
    # Helix is a single continuous pipe between the two rear union elbows.
    coil = [(1.245,1.91,-1.216)]
    for i in range(6*20+1):
        angle=i*tau/20
        coil.append((x+.963*sin(angle),1.91+.00893*i,z-.963*cos(angle)))
    coil.append((1.245,2.981,-1.216))
    for p,q in zip(coil,coil[1:]):
        v=tuple((q[i]-p[i])*.032 for i in range(3))
        m.rod(tuple(p[i]-v[i] for i in range(3)),tuple(q[i]+v[i] for i in range(3)),
              .048,STEEL,9)
    for c,s in _rays(6,tau/8):
        m.beam((x+.93*c,1.69,z+.93*s),(x+.93*c,3.315,z+.93*s),.052,IRON)
    # Oil seals and exposed fluted rotating coupling under the motor.
    for d in SIDES:
        m.box((x+.284*d,4.024,z),(.073,.49,.21),SHELL)
    with m.spin((x,3.955,z),speed=77):
        m.cyl((x,4.006,z),.069,.46,IRON)
        for y in (3.919,4.082):
            m.cyl((x,y,z),.155,.056,DARK)
        for c,s in _rays(6):
            m.cyl((x+.121*c,4,z+.121*s),.029,.238,WHITE,n=8)
    m.box((x,4.244,z),(.697,.09,.54),STEEL)
    _drum_motor(m,x,4.273,z,.288,.678)
    # Receiver on the return line and a gallery with an externally mounted gauge.
    m.cyl((1.246,1.907,-1.216),.302,3.331,SHELL)
    m.ball((1.246,3.559,-1.216),(.301,.194,.301),WHITE,16)
    for y in (.314,1.536,2.24,3.431):
        m.cyl((1.246,y,-1.216),.332,.083,IRON)
    _dial(m,1.246,2.732,-.927)
    m.pipe([(1.246,3.692,-1.216),(1.246,3.843,-1.216),
            (x+.556,3.843,-1.216),(x+.556,3.843,z),(x+.556,3.612,z)],.066,DARK)
    _deck(m,x,1.529,z,1.273,16)
    _ladder(m,x,1.138,.24,1.884)
    _cabinet(m,1.29,1.189,.781,1.377,.747)
    m.pipe([(x,.557,z),(x,.557,-1.616),(1.249,.557,-1.616),
            (1.249,.557,-1.456)],.085,IRON)
    m.pipe([(x,.75,z),(1.26,.75,z),(1.26,.75,.949)],.073,STEEL)


def centrifuge(m):
    """立式离心机 — slotted basket on an isolated spindle, belt-driven from the rear."""
    x,z = -.245,.223
    m.cyl((x,.383,z),1.315,.286,IRON,n=36,top=1.219)
    _nuts(m,x,.522,z,1.174,18,.039,SHELL)
    m.cyl((x,.809,z),.416,.592,ZINC)
    for c,s in _rays(6,tau/12):
        a,b=x+.899*c,z+.899*s
        m.cyl((a,.804,b),.138,.61,IRON)
        for i in range(6):
            m.cyl((a,.56+.095*i,b),.173,.053,SHELL,n=14)
    for y,r,h,t in [(1.141,1.291,.16,DARK),(1.352,1.251,.281,SHELL),
                    (1.531,1.258,.105,IRON),(2.797,1.242,.121,DARK),
                    (2.943,1.254,.173,ZINC),(3.067,1.268,.093,SHELL)]:
        m.cyl((x,y,z),r,h,t,n=40)
    _nuts(m,x,3.119,z,1.157,20)
    for c,s in _rays(8,tau/16):
        a,b=x+1.185*c,z+1.185*s
        m.beam((a,1.474,b),(a,2.776,b),.103,SHELL)
        for h in (1.611,2.699):
            m.cyl((a,h,b),.095,.071,ZINC,n=8)
    with m.spin((x,2,z),speed=98):
        m.cyl((x,2.149,z),1.036,1.189,IRON,n=40)
        for c,s in _rays(32):
            a,b=x+1.036*c,z+1.036*s
            m.beam((a,1.609,b),(a,2.73,b),.082,ZINC)
        for h in (1.744,2.178,2.583):
            m.cyl((x,h,z),1.102,.047,WHITE,n=40)
        m.cyl((x,3.241,z),.124,.384,STEEL)
        m.cyl((x,3.462,z),.398,.273,SHELL)
        _nuts(m,x,3.613,z,.296,8,.035)
        m.cyl((x,3.648,z),.152,.107,DARK,n=8)
    # The pulleys are equal, so the two belt spans are parallel tangents.
    a,b=1.287,-1.183
    _post(m,a,b,2.441,.314)
    for u,v in ((.887,-.326),(.373,-.819)):
        m.beam((a,1.809,b),(u,1.381,v),.096,ZINC)
    m.box((a,2.396,b),(.775,.105,.74),STEEL)
    _drum_motor(m,a,2.42,b,.381,.91)
    with m.spin((a,3.45,b),speed=98):
        m.cyl((a,3.46,b),.398,.286,ZINC)
        _nuts(m,a,3.615,b,.306,7,.032)
        m.cyl((a,3.63,b),.13,.066,IRON,n=6)
    for d in SIDES:
        u,v=.263*d,.289*d
        m.beam((x+u,3.464,z+v),(a+u,3.464,b+v),.03,DARK,.14)
    for u,v in ((x,z),(a,b)):
        m.cyl((u,3.464,v),.407,.153,DARK,n=32)
    m.pipe([(x-.774,3.087,z),(x-.774,3.613,z),(x-.774,3.613,-1.346),
            (x-.774,.245,-1.346)],.091,STEEL)
    for y in (.338,1.353,2.415,3.283):
        m.cyl((x-.774,y,-1.346),.148,.082,DARK)
    _cabinet(m,1.449,1.278,.62,1.418,.73)
    _dial(m,1.453,1.883,1.218,.193)
    m.cyl((1.453,1.746,1.278),.052,.192,STEEL)
    _face(m,x,1.339,z+1.242,.133)
    _badge(m,x,2.942,z+1.254,.383)


def dryer(m):
    """喷雾干燥塔 — tall spray chamber with a separate cyclone and tangential duct."""
    x,z=-.578,-.182
    _tower(m,x,z,[(.422,.151,IRON),(.954,.157,SHELL),(2.603,.879,WHITE),
                  (4.548,.879,ZINC),(4.817,.749,SHELL),(5.105,.328,IRON),
                  (5.277,.318,DARK)],40)
    _deck(m,x,2.584,z,1.169,16)
    _deck(m,x,4.534,z,1.181,16)
    for c,s in _rays(4,tau/8):
        a,b=x+1.035*c,z+1.035*s
        _post(m,a,b,2.494,.126)
        m.beam((a,2.605,b),(a,4.467,b),.083,IRON)
        m.beam((a,1.744,b),(x+1.184*c,2.499,z+1.184*s),.068,STEEL)
    for c,s in _rays(16):
        m.beam((x+.891*c,2.602,z+.891*s),(x+.891*c,4.44,z+.891*s),.038,ZINC)
        m.beam((x+.742*c,4.819,z+.742*s),(x+.329*c,5.111,z+.329*s),.036,ZINC)
        m.beam((x+.852*c,2.476,z+.852*s),(x+.181*c,.947,z+.181*s),.036,STEEL)
    for y,r,t in [(.521,.204,DARK),(.964,.199,IRON),(2.68,.91,IRON),(3.517,.893,STEEL),
                  (4.341,.91,DARK),(4.829,.769,IRON),(5.132,.39,STEEL)]:
        m.cyl((x,y,z),r,.084,t,n=36)
    _ladder(m,x,1.063,.24,4.951,.303)
    for y in (.617,2.53,4.468):
        m.box((x,y,1.006),(.391,.075,.145),IRON)
    for y in (1.137,1.616):
        m.box((x,y,.551),(.282,.059,1.018),STEEL)
    for d in SIDES:
        m.box((x+d*.151,.256,1.062),(.106,.032,.132),IRON)
    _fan(m,x,5.277,z,.306,183)
    _face(m,x,3.936,z+.861,.267)
    _badge(m,x,3.178,z+.88,.657)
    # Cyclone throat followed by a scroll outlet to the floor-mounted blower.
    a,b=1.246,-.77
    _tower(m,a,b,[(.344,.136,STEEL),(.79,.13,SHELL),(2.682,.443,WHITE),
                  (3.768,.442,IRON),(3.911,.318,DARK),(4.316,.188,IRON)])
    for y,r in ((.683,.197),(2.679,.478),(3.752,.468),(4.283,.233)):
        m.cyl((a,y,b),r,.069,IRON)
    for d in SIDES:
        _post(m,a+.327*d,b+.322,2.622,.09)
        m.beam((a+.327*d,.561,b+.322),(a-.327*d,2.48,b+.322),.044,IRON)
    m.pipe([(x,3.51,-.81),(x,3.51,-1.607),(.933,3.51,-1.607),
            (.933,3.51,b)],.143,ZINC)
    m.pipe([(a,4.251,b),(a,4.251,.545),(a,.95,.545),(a,.95,.984)],.13,STEEL)
    for y in (1.491,2.56,3.763):
        m.cyl((a,y,.545),.179,.103,IRON)
    _skid(m,a,1.156,1.038,1.066,.412)
    m.cyl((a,.862,1.187),.468,.598,SHELL,'z')
    _face(m,a,.859,1.47,.341)
    m.pipe([(a,.47,b),(.617,.47,b),(.617,.47,z),(x,.47,z)],.083,IRON)
    _cabinet(m,-1.261,1.49,.712,1.042,.503)



def mixer(m):
    """双桨搅拌机 — twin pitched paddles with an open charging trough."""
    _skid(m,0,0,3.437,3.274,.404)
    m.box((0,.896,0),(2.849,.169,2.587),DARK)
    m.box((0,1.006,0),(2.716,.065,2.431),STEEL)
    for d in SIDES:
        x,z=1.364*d,1.259*d
        for k in SIDES:
            _post(m,1.176*d,1.028*k,.858,.166,.404)
        m.box((x,1.477,0),(.146,1.122,2.604),ZINC)
        m.box((0,1.349,z),(2.699,.872,.132),SHELL)
        m.box((0,1.815,z),(2.751,.111,.184),DARK)
        m.box((x,2.035,0),(.182,.101,2.647),DARK)
        for i in range(-3,4):
            m.box((i*.401,1.383,z+d*.074),(.054,.772,.073),STEEL)
            for y in (1.088,1.697):
                m.cyl((i*.401,y,z+d*.121),.022,.026,DARK,'z',6)
        for k in SIDES:
            a=.584*k
            m.cyl((1.489*d,1.598,a),.264,.124,DARK,'x')
            _pivot(m,1.587*d,1.598,a,.204,d)
            for c,s in _rays(6):
                m.cyl((1.56*d,1.598+.22*c,a+.22*s),.026,.044,SHELL,'x',6)
    for d in SIDES:
        z=.584*d
        with m.spin((0,1.598,z),'x',-56*d):
            m.cyl((0,1.598,z),.102,2.939,IRON,'x')
            for i in range(8):
                x=-1.079+.308*i
                a=tau*i/7
                c,s=cos(a),sin(a)
                m.cyl((x,1.598,z),.131,.13,ZINC,'x',14)
                for k in SIDES:
                    m.rod((x,1.598,z),(x,1.598+k*.438*c,z+k*.438*s),.047,IRON)
                    m.box((x,1.598+k*.444*c,z+k*.444*s),(.218,.045,.268),
                          WHITE,.012,(degrees(a),0,0))
    for x in (-1.01,1.01):
        m.pipe([(x,1.733,-1.292),(x,2.373,-1.292),(x,2.373,-.727)],.067,IRON)
        m.cyl((x,2.21,-1.299),.093,.072,SHELL)
        m.cyl((x,2.354,-.707),.09,.177,ZINC)
        m.cyl((x,2.249,-.707),.139,.08,DARK,top=.067)
    m.rod((-1.041,2.374,-1.283),(1.041,2.374,-1.283),.069,STEEL)
    _badge(m,.21,1.442,1.328,.312)
    m.box((0,.626,0),(1.83,.438,1.841),STEEL)
    _vent(m,0,.622,.933,1.37,.318)
    for d in SIDES:
        x=d*1.215
        m.box((x,.619,0),(.332,.404,1.431),IRON)
        for i in range(7):
            m.box((x,.624,-.604+.199*i),(.422,.379,.053),ZINC,.009)
        m.pipe([(x,.524,-.677),(x,.524,-1.429),(d*.903,.524,-1.429),
                (d*.903,.524,-.861)],.047,STEEL)


def pulverizer(m):
    """风扫粉磨机 — radial grinding disc, annular classifier and recirculation riser."""
    x,z=-.44,-.021
    _skid(m,x,0,2.493,2.858,.398)
    for d in SIDES:
        a=x+.79*d
        m.box((a,.637,z),(.499,.485,1.731),ZINC)
        for k in SIDES:
            m.beam((a,.525,k*.853),(x+.955*d,1.343,.501*k),.147,DARK)
    m.cyl((x,1.661,z),1.083,1.485,SHELL,'z',40)
    for a in (-.728,-.515,.477,.719):
        m.cyl((x,1.661,a),1.128,.097,IRON,'z',40)
    for c,s in _rays(20):
        m.rod((x+1.081*c,1.661+1.081*s,-.713),(x+1.081*c,1.661+1.081*s,.717),
              .042,STEEL,8)
        for k in SIDES:
            m.cyl((x+1.028*c,1.661+1.028*s,.786*k),.035,.067,ZINC,'z',6)
    _face(m,x,1.661,-.78,.762,-1,12)
    m.cyl((x,1.661,.819),.943,.093,DARK,'z',40)
    # Shadowed rotor chamber, with wear plates behind the grille.
    with m.spin((x,1.661,0),'z',116):
        for i,(c,s) in enumerate(_rays(14)):
            m.beam((x+.246*c,1.661+.246*s,.936),
                   (x+.846*c-.188*s,1.661+.846*s+.188*c,.936),.113,SHELL,.091)
        m.cyl((x,1.661,.946),.284,.157,STEEL,'z')
        _face(m,x,1.661,1.016,.221,1,6)
    m.ring((x,1.661,.932),.937,.087,ZINC,'z',40)
    for r in (.421,.677,.914):
        m.ring((x,1.661,1.112),r,.022,IRON,'z',36)
    for c,s in _rays(5):
        m.rod((x+.933*c,1.661+.933*s,.953),(x+.933*c,1.661+.933*s,1.12),.03,DARK,6)
        m.rod((x+.41*c,1.661+.41*s,1.112),(x+.933*c,1.661+.933*s,1.112),.022,IRON,6)
    # Outlet scroll, separator pot, fines receiver and air return.
    a,b=1.253,-.498
    _tower(m,a,b,[(.24,.443,IRON),(.476,.407,ZINC),(.971,.377,DARK),
                  (1.103,.183,SHELL),(2.435,.447,WHITE),(3.573,.447,DARK),
                  (3.694,.431,STEEL),(3.915,.231,ZINC)])
    for y,r in ((.838,.421),(1.237,.242),(2.421,.482),(3.556,.498)):
        m.cyl((a,y,b),r,.081,IRON)
    _nuts(m,a,3.609,b,.473,12,.022,ZINC)
    m.pipe([(x,2.397,-.342),(x,3.244,-.342),(a,3.244,-.342)],.209,STEEL,16)
    m.cyl((x,2.941,-.342),.277,.073,DARK)
    m.cyl((.379,3.244,-.342),.273,.095,DARK,'x')
    m.pipe([(a,3.817,b),(a,3.817,-1.546),(x,3.817,-1.546),
            (x,1.661,-1.546),(x,1.661,-.782)],.124,ZINC)
    _ladder(m,1.256,.073,.294,3.698,.251)
    for y in (.573,2.788,3.568):
        m.box((a,y,-.086),(.289,.046,.337),DARK)
    _cabinet(m,1.219,1.139,.768,1.313,.82)
    _dial(m,1.216,1.721,1.135,.152)
    m.cyl((1.216,1.586,1.159),.04,.13,IRON)
    _vent(m,x,.649,1.034,.885,.288)
    m.box((x,.612,.627),(1.136,.421,.813),SHELL)


def glassmelt(m):
    """熔玻璃池窑 — arched refractory crown, steel buckstays and reciprocating charger."""
    _bed(m,0,.584,-.34,3.106,.688,2.372,IRON,4)
    cy=1.92
    m.box((0,1.425,-.511),(2.986,1.006,1.816),ZINC)
    for d in SIDES:
        m.box((d*1.068,1.425,.571),(.851,1.006,.348),ZINC)
    m.box((0,1.51,.405),(1.293,.872,.031),INK)
    for i in range(14):
        # Parallel firebrick vault ribs, concentric about the furnace centre.
        a=(i-6.5)*.111
        x,y=1.956*sin(a),.541+1.956*cos(a)
        m.box((x,y,-.337),(.221,.188,2.208),SHELL if i%2 else WHITE,
              .012,(0,0,-degrees(a)))
        for d in SIDES:
            m.box((x,(cy+y)/2,-.337+d*1.037),(.211,max(.09,y-cy),.087),ZINC,.012)
    for j in range(5):
        z=-1.414+j*.536
        for i in range(8):
            a=(i-3.5)*.207
            x,y=2.099*sin(a),.541+2.099*cos(a)
            m.box((x,y,z),(.44,.079,.072),IRON,.012,(0,0,-degrees(a)))
        for d in SIDES:
            m.box((1.548*d,1.408,z),(.116,1.377,.106),DARK)
            m.box((1.549*d,1.619,z),(.179,.195,.161),STEEL)
            for k in (-1,1):
                m.cyl((1.638*d,1.621+k*.044,z),.024,.031,ZINC,'x',6)
    for d in SIDES:
        for i in range(4):
            z=-1.141+i*.535
            m.cyl((1.522*d,1.278,z),.157,.172,IRON,'x')
            m.cyl((1.647*d,1.278,z),.101,.104,ZINC,'x')
            m.pipe([(1.662*d,1.278,z),(1.744*d,1.278,z),(1.744*d,.652,z)],.043,STEEL)
        m.rod((1.746*d,.668,-1.193),(1.746*d,.668,.701),.061,IRON)
        m.box((1.64*d,.669,.636),(.243,.121,.148),ZINC)
        # Independent upstands and banded flues at the cold end.
        x=1.041*d
        m.box((x,2.243,-1.224),(.601,.633,.581),ZINC)
        _stack(m,x,-1.224,2.55,4.313,.227)
        m.cyl((x,2.609,-1.224),.299,.132,DARK)
        _nuts(m,x,2.682,-1.224,.279,8,.024,SHELL)
        _face(m,x,1.519,.758,.237)
        _face(m,x,1.484,-1.424,.223,-1)
        m.box((x,1.279,1.075),(.119,.694,.573),STEEL)
        m.box((x,.869,1.181),(.314,1.258,.28),SHELL)
    m.box((0,1.768,.618),(1.522,.29,.416),DARK)
    m.box((0,1.605,.603),(1.24,.065,.432),INK)
    for d in SIDES:
        m.box((d*.676,1.485,.871),(.079,.918,.118),SHELL)
        m.box((d*.555,1.052,1.203),(.113,.116,1.28),IRON)
    m.box((0,.95,1.143),(2.206,.152,1.124),ZINC)
    with m.slide((0,0,.367),2.54):
        m.box((0,1.143,1.012),(.92,.088,.886),IRON)
        m.box((0,1.274,1.388),(.94,.293,.133),SHELL)
        for i in range(5):
            for j in range(3):
                m.box(((i-2)*.17,1.236,.851+.135*j),(.138,.108,.122),
                      WHITE if (i+j)%3 else ZINC)
        _badge(m,0,1.282,1.453,.422)
    _badge(m,0,2.068,.75,.573)



def floatbath(m):
    """浮法玻璃线 — a segmented tin bath under a ventilated annealing canopy."""
    _bed(m,0,.653,-.452,2.894,.826,2.37,SHELL,4)
    # Central bath and the water-cooled sidewalls.
    m.box((0,1.083,-.447),(2.922,.086,2.408),IRON)
    m.box((0,1.134,-.488),(2.407,.031,2.285),STEEL)
    for d in SIDES:
        x=1.285*d
        m.box((x,1.278,-.451),(.226,.358,2.349),SHELL)
        m.box((x,1.455,-.451),(.266,.086,2.383),DARK)
        m.box((x,1.002,1.224),(.183,.204,1.227),DARK)
        _post(m,x,1.62,.925,.141)
        m.pipe([(x,.608,-1.688),(x+.299*d,.608,-1.688),
                (x+.299*d,.608,1.031),(x+.299*d,1.372,1.031),
                (x+.299*d,1.372,-1.419),(x,1.372,-1.419)],.064,STEEL)
        for j in range(4):
            b=-1.385+.523*j
            m.cyl((d*1.483,1.361,b),.095,.283,IRON,'x')
            m.cyl((d*1.593,1.367,b),.108,.121,ZINC,'z')
            m.cyl((d*1.584,.608,b),.085,.08,IRON,'z')
            m.box((x,1.759,b),(.119,.637,.135),IRON)
            m.beam((x,1.742,b),(.894*d,2.036,b),.074,DARK)
    for i in range(3):
        z=-1.146+i*.519
        m.box((0,2.114,z),(2.864,.284,.49),SHELL)
        for d in SIDES:
            _pivot(m,d*1.424,2.112,z,.106,d)
            m.box((d*.798,2.311,z),(.723,.121,.374),STEEL)
            for j in range(5):
                m.box((d*.798+.131*(j-2),2.369,z),(.073,.022,.283),DARK,0)
        m.box((0,2.387,z),(.612,.283,.49),ZINC)
    for x in (-.663,.663):
        m.box((x,2.274,-1.531),(.939,.464,.424),DARK)
        _stack(m,x,-1.531,2.482,3.456,.173)
    for i in range(4):
        _roll(m,0,1.032,.778+.301*i,2.393,.121,ZINC,85 if i==3 else 0)
    # The newly formed ribbon has a white edge, broad glint and smaller reflection.
    m.box((0,1.173,-.087),(2.029,.047,3.132),WHITE,.009)
    m.box((0,1.196,-.087),(1.977,.009,3.088),ZINC,0)
    for i in range(2):
        m.box((-.343+i*.242,1.202,.705),(.183-i*.119,.006,1.317),WHITE,0,(0,27,0))
    _badge(m,0,2.113,.139,.548)
    m.box((0,1.53,-1.591),(2.52,.897,.218),IRON)
    for j in range(6):
        m.box((0,1.26+j*.109,-1.714),(2.273,.037,.052),ZINC,0)
    _vent(m,0,1.537,-1.393,1.841,.362,4)


def fiberdraw(m):
    """玻纤抽丝塔 — elevated melter, platinum bushing, guide comb and take-up spool."""
    _skid(m,0,-.117,3.417,2.841,.423)
    for d in SIDES:
        x=1.302*d
        for s in SIDES:
            z=.826*s-.169
            _post(m,x,z,4.338,.148,.423)
            for h in (1.283,2.611,3.923):
                m.box((x,h,z),(.217,.223,.188),IRON)
                for j in SIDES:
                    m.cyl((x+.12*d,h+.052*j,z),.023,.032,SHELL,'x',6)
        for j in range(3):
            h=.423+j*1.163
            for k in SIDES:
                m.beam((x,h,-.17+k*.812),(x,h+1.168,-.17-k*.812),.055,STEEL)
            m.box((x,h+1.16,-.17),(.152,.118,1.732),IRON)
        m.box((x,4.318,-.163),(.614,.137,2.096),STEEL)
        _rail(m,(x+.269*d,4.385,-1.149),(x+.269*d,4.385,.827))
        m.box((0,4.157,-.161+.805*d),(2.734,.185,.202),SHELL)
        m.box((0,2.679,-.161+.805*d),(2.682,.112,.123),IRON)
        m.beam((x,3.534,-.957),(.796*d,4.164,-.957),.105,ZINC)
    # Bushing under the heated hopper. Each strand lands on the guide.
    m.box((0,4.315,-.163),(2.156,.477,1.328),ZINC)
    m.box((0,4.581,-.163),(2.19,.149,1.4),DARK)
    m.cyl((0,4.981,-.163),.522,.711,SHELL,n=24,top=.737)
    m.cyl((0,5.342,-.163),.764,.083,IRON,n=24)
    m.cyl((0,5.387,-.163),.68,.016,DARK,n=24)
    for c,s in _rays(12):
        m.beam((.531*c,4.612,-.163+.531*s),(.747*c,5.321,-.163+.747*s),.041,STEEL)
    m.box((0,3.995,-.125),(1.766,.203,.761),IRON)
    m.box((0,3.849,-.125),(1.632,.118,.242),SHELL)
    for i in range(23):
        x=(i-11)*.067
        m.cyl((x,3.757,-.125),.024,.089,DARK,n=6,top=.033)
        m.rod((x,3.717,-.125),(.153*x,2.2,.039),.009,WHITE,6)
    _roll(m,0,2.19,-.099,2.465,.135,DARK)
    _roll(m,0,1.155,.172,2.41,.408,SHELL,89,IRON)
    for d in SIDES:
        m.cyl((d*.966,1.155,.172),.537,.061,DARK,'x')
        m.box((1.304*d,1.187,.148),(.151,1.54,.45),ZINC)
        m.box((1.304*d,2.197,-.109),(.177,1.024,.258),SHELL)
        m.beam((d*1.293,.479,.888),(d*1.293,1.264,.164),.091,IRON)
        m.rod((d*.117,2.2,.038),(d*.173,1.426,.496),.013,SHELL,8)
    for j in range(15):
        m.cyl(((j-7)*.119,1.155,.172),.416,.015,ZINC,'x',24)
    _ladder(m,1.313,.959,.438,4.667)
    _badge(m,0,4.31,.503,.576)
    _cabinet(m,-1.114,1.312,.894,1.298,.668)
    m.pipe([(-1.202,1.49,1.162),(-1.528,1.49,1.162),
            (-1.528,1.49,.562),(-1.353,1.49,.562)],.041,DARK)


def kneader(m):
    """密炼机 — charging throat, floating ram and external flywheel on the drive side."""
    _bed(m,0,.561,-.085,2.862,.642,2.934,IRON,4)
    m.box((0,1.34,-.16),(1.562,.953,1.812),DARK)
    for d in SIDES:
        x=.974*d
        m.cyl((x,1.473,-.174),.732,.457,SHELL,'x',32)
        m.box((x,1.266,-.175),(.458,.678,1.511),SHELL)
        m.box((x,.931,-.174),(.607,.167,1.822),STEEL)
        m.box((x,1.962,-.175),(.512,.298,1.532),ZINC)
        for s in SIDES:
            z=-.17+.513*s
            m.cyl((x,2.949,z),.078,1.845,STEEL)
            m.cyl((x,2.193,z),.145,.231,IRON)
            m.cyl((x,3.792,z),.145,.214,IRON)
            m.cyl((x,4.017,z),.116,.144,STEEL,n=8)
            m.cyl((x,4.089,z),.073,.042,INK,n=6)
        m.cyl((1.257*d,1.464,-.174),.431,.155,IRON,'x')
        for c,s in _rays(10):
            m.cyl((1.356*d,1.464+.366*c,-.174+.366*s),.033,.061,ZINC,'x',6)
        _pivot(m,1.356*d,1.464,-.174,.234,d)
        m.box((x,3.893,-.17),(.561,.184,1.593),SHELL)
        m.pipe([(x,2.189,-.687),(x,2.189,-1.472),(x,3.897,-1.472),
                (x,3.897,-.848)],.059,DARK)
        for y in (2.607,3.465):
            m.cyl((x,y,-1.472),.082,.068,ZINC)
    m.box((0,3.928,-.17),(1.792,.281,1.436),ZINC)
    m.cyl((0,4.384,-.17),.392,.928,SHELL)
    for y in (3.861,4.127,4.759):
        m.cyl((0,y,-.17),.46,.105,IRON)
    _nuts(m,0,4.817,-.17,.432,12,.023,WHITE)
    with m.slide((0,-.676,0),2.99):
        m.cyl((0,3.811,-.17),.187,1.604,STEEL)
        m.cyl((0,3.227,-.17),.251,.147,DARK)
        m.box((0,3.058,-.17),(1.406,.287,1.105),SHELL)
        m.box((0,2.846,-.17),(1.283,.152,1.021),DARK)
        for d in SIDES:
            m.box((.966*d,3.066,-.17),(.569,.234,1.335),ZINC)
            for k in SIDES:
                m.cyl((.974*d,3.073,-.17+.513*k),.151,.312,IRON)
        _badge(m,0,3.054,.381,.554)
    # Top of the chamber is left dark to read as an open mouth.
    for d in SIDES:
        m.box((0,1.983,-.17+.724*d),(1.59,.459,.139),ZINC)
        m.box((0,2.202,-.17+.724*d),(1.631,.071,.189),IRON)
    m.box((0,1.433,.816),(1.346,.805,.171),SHELL)
    for i in range(8):
        m.box(((i-3.5)*.145,1.33,.911),(.085,.259,.04),IRON,.012)
    _dial(m,0,1.656,.911,.139)
    with m.spin((0,1.464,-.174),'x',-54):
        m.cyl((1.574,1.464,-.174),.129,.468,STEEL,'x')
        for a in (1.504,1.679):
            m.ring((a,1.464,-.174),.738,.075,DARK,'x')
        for c,s in _rays(10):
            m.beam((1.59,1.464,-.174),(1.59,1.464+.731*c,-.174+.731*s),.085,SHELL)
            m.cyl((1.59,1.464+.723*c,-.174+.723*s),.064,.247,STEEL,'x',10)
        _pivot(m,1.71,1.464,-.174,.194,1)
    # Cooling ribs, deck drains and high-pressure lines at the charging mouth.
    for d in SIDES:
        for i in range(7):
            z=-.837+.221*i
            m.box((.973*d,1.976,z),(.558,.189,.067),SHELL,.014)
        m.pipe([(d*.372,4.472,-.168),(d*.644,4.472,-.168),
                (d*.644,4.472,-1.139),(d*.644,3.947,-1.139),
                (d*.644,3.947,-.812)],.037,IRON)
        for i in range(8):
            m.box((d*(.079+.145*i),.891,1.18),(.063,.02,.245),INK,0)
        for z in (-.821,.482):
            m.cyl((d*1.169,1.032,z),.056,.07,DARK,n=6)
        m.box((d*.932,1.401,.612),(.341,.574,.076),STEEL)
        _face(m,d*.932,1.466,.647,.149,1,5)
    _face(m,0,1.352,-1.079,.282,-1,8)



def calendar(m):
    """橡胶压延机 — three-roll calender with a continuous black web."""
    _bed(m,0,.557,-.214,3.335,.634,2.611,SHELL,5)
    for d in SIDES:
        x=1.281*d
        for s in SIDES:
            z=-.225+.752*s
            _post(m,x,z,3.79,.246,.866)
            m.box((x,2.283,z),(.317,2.524,.084),ZINC)
            for y in (1.203,2.124,3.044):
                m.box((x,y,z),(.365,.235,.367),IRON)
                for k in SIDES:
                    m.cyl((1.48*d,y+.057*k,z),.029,.054,SHELL,'x',6)
        for y,z in ((1.385,-.174),(2.206,-.174),(3.024,-.174)):
            m.box((x,y,z),(.257,.545,1.499),STEEL)
            m.cyl((x,y,z),.342,.318,DARK,'x')
            for a in SIDES:
                m.box((x+.171*d,y+.207*a,z),(.075,.044,.435),SHELL,0)
        m.box((x,3.641,-.217),(.564,.326,1.93),IRON)
        m.box((x,3.816,-.217),(.575,.066,1.968),SHELL)
        m.cyl((x,3.931,-.177),.183,.196,DARK)
        m.cyl((x,4.081,-.177),.068,.164,STEEL)
        m.ring((x,4.127,-.177),.287,.031,DARK,n=24)
        for c,s in _rays(5):
            m.rod((x,4.127,-.177),(x+.287*c,4.127,-.177+.287*s),.022,STEEL,8)
        m.pipe([(x,3.564,-1.154),(x,3.564,-1.478),
                (x,.904,-1.478)],.057,DARK)
        for i in range(4):
            m.cyl((x,1.124+i*.706,-1.478),.088,.071,ZINC)
        m.beam((x,1.467,.526),(x,1.086,1.408),.211,SHELL)
        m.beam((x,.781,.71),(x,1.086,1.408),.137,STEEL)
        m.box((x,1.084,1.428),(.238,.401,.343),ZINC)
    for i in range(3):
        y=1.385+i*.819
        _roll(m,0,y,-.174,2.374,.39,WHITE if i%2==0 else STEEL,43*(-1)**i)
    _roll(m,0,1.088,1.415,2.374,.284,DARK,-59)
    # Rubber passes through the lower nip, over the draw roll to the winding drum.
    m.box((0,1.794,.068),(1.786,.028,.584),INK,0)
    m.box((0,1.5825,.9335),(1.786,.028,1.249),INK,0,(19.799,0,0))
    m.box((0,2.611,-.927),(1.796,.033,1.557),INK,0)
    _roll(m,0,2.429,-1.515,2.364,.164,SHELL,-99)
    m.box((0,3.646,-.217),(2.237,.206,.531),SHELL)
    _badge(m,0,3.651,.048,.653)


def vulcanizer(m):
    """硫化机 — split tire mould, lifting steam platen and a suspended crosshead."""
    _skid(m,0,-.137,3.514,3.165,.478)
    z=-.126
    m.cyl((0,.721,z),1.057,.486,STEEL,n=36)
    for h,r,t in ((.555,1.136,IRON),(.921,1.133,DARK),(1.139,1.149,STEEL)):
        m.cyl((0,h,z),r,.148,t,n=40)
    m.cyl((0,1.051,z),1.081,.197,SHELL,n=40)
    _nuts(m,0,1.187,z,1.11,20,.033,SHELL)
    m.cyl((0,1.217,z),.968,.045,INK,n=40)
    m.ring((0,1.311,z),.723,.173,DARK,n=40)
    m.cyl((0,1.26,z),.438,.143,WHITE)
    m.cyl((0,1.353,z),.313,.089,STEEL)
    for i,(c,s) in enumerate(_rays(24)):
        m.rod((.825*c,1.434,z+.825*s),(.895*c,1.322,z+.895*s),.025,INK,6)
    for d in SIDES:
        x=1.395*d
        m.cyl((x,2.025,z),.112,3.096,ZINC)
        for y in (.646,3.406):
            m.cyl((x,y,z),.211,.309,DARK)
            m.cyl((x,y,z),.221,.112,SHELL)
        m.box((x,3.692,z),(.571,.329,.865),SHELL)
        m.cyl((x,3.946,z),.156,.221,IRON,n=8)
        m.cyl((x,4.065,z),.113,.046,ZINC,n=8)
        m.pipe([(1.032*d,.771,z),(x,.771,z),(x,.771,-1.262),
                (x,3.671,-1.262),(x,3.671,z-.349)],.062,STEEL)
        for y in (.997,2.195,3.453):
            m.cyl((x,y,-1.262),.104,.087,DARK)
        for h in (.999,3.309):
            m.box((x,h,-.695),(.093,.078,1.196),SHELL)
    m.box((0,3.722,z),(2.523,.443,.817),SHELL)
    for i in range(9):
        m.box(((i-4)*.208,3.714,z-.429),(.102,.333,.077),STEEL)
    _badge(m,0,3.721,.29,.781)
    m.cyl((0,4.229,z),.453,.988,STEEL)
    for y in (3.988,4.628):
        m.cyl((0,y,z),.516,.14,DARK)
    _nuts(m,0,4.706,z,.479,12,.026,ZINC)
    _dial(m,0,4.322,.321,.207)
    for d in SIDES:
        for j in range(7):
            angle=tau*(j-3)/21
            x,z0=d*1.058*cos(angle),z+1.058*sin(angle)
            m.cyl((x,.737,z0),.049,.297,IRON,n=8)
            m.cyl((x,.704,z0),.072,.079,SHELL,n=8)
    m.ring((0,.687,z),1.115,.033,STEEL,n=40)
    _face(m,0,.735,.947,.132)
    with m.slide((0,-.614,0),3.48):
        m.cyl((0,3.519,z),.221,1.713,ZINC)
        m.box((0,2.757,z),(2.864,.313,.654),SHELL)
        for d in SIDES:
            m.cyl((d*1.395,2.757,z),.18,.464,IRON)
        m.cyl((0,2.512,z),.534,.208,IRON)
        m.cyl((0,2.286,z),1.109,.304,SHELL,n=40,top=.931)
        m.cyl((0,2.164,z),1.166,.098,DARK,n=40)
        m.cyl((0,2.086,z),1.161,.085,ZINC,n=40)
        m.cyl((0,2.032,z),.512,.099,STEEL,n=32)
        _nuts(m,0,2.223,z,1.119,18,.024,WHITE)
        for c,s in _rays(16):
            m.beam((c*.416,2.632,z+s*.416),(c*.929,2.429,z+s*.929),.066,ZINC)
    _cabinet(m,1.296,1.086,.664,.891,.53,.478)
    m.pipe([(-1.395,3.655,-1.268),(-.125,3.655,-1.268),
            (-.125,4.33,-1.268),(-.125,4.33,z-.389)],.079,IRON)


def injection(m):
    """注塑机 — horizontal injection barrel and traversing platen on four tie bars."""
    _bed(m,0,.678,-.086,3.478,.876,2.792,SHELL,5)
    for d in SIDES:
        z=d*.597-.195
        m.box((-.018,1.168,z),(3.369,.122,.146),STEEL)
        for y in (1.435,2.274):
            m.cyl((-.698,y,z),.053,2.228,ZINC,'x',12)
            for x in (-1.757,.351):
                m.cyl((x,y,z),.092,.122,DARK,'x',6)
            m.cyl((-.013,y,z),.097,.205,IRON,'x',12)
    # Fixed die, rear crosshead, ram.
    for x in (-1.544,.189):
        m.box((x,1.866,-.195),(.245,1.372,1.491),ZINC)
        m.box((x,1.306,-.195),(.319,.179,1.618),DARK)
        m.box((x,2.513,-.195),(.351,.115,1.628),SHELL)
        for i in range(5):
            m.box((x,1.576+i*.168,.56),(.121,.093,.031),IRON,.007)
    m.box((-.083,1.855,-.195),(.301,.748,1.006),DARK)
    m.box((-.249,1.855,-.195),(.064,.721,.922),SHELL)
    _pivot(m,-1.679,1.855,-.195,.324,-1)
    m.cyl((-1.295,1.855,-.195),.261,.319,IRON,'x')
    with m.slide((.414,0,0),2.51):
        m.cyl((-1.213,1.855,-.195),.137,.816,ZINC,'x')
        m.box((-.883,1.86,-.195),(.203,1.218,1.44),SHELL)
        m.box((-.764,1.855,-.195),(.135,.804,1.02),IRON)
        m.box((-.734,1.855,-.195),(.062,.671,.868),ZINC)
        for d in SIDES:
            m.box((-.878,1.242,d*.597-.195),(.353,.143,.247),DARK)
            for y in (1.435,2.274):
                m.cyl((-.879,y,d*.597-.195),.106,.276,STEEL,'x')
    m.cyl((1.008,1.855,-.195),.201,1.467,DARK,'x')
    for i in range(6):
        x=.514+i*.13
        m.cyl((x,1.855,-.195),.251,.107,SHELL,'x')
        m.box((x,2.114,-.195),(.079,.137,.154),STEEL,.009)
        m.pipe([(x,2.127,-.144),(x,2.127,.269),(x,1.316,.269)],.019,IRON,6)
    m.box((.874,1.225,.267),(.905,.218,.176),IRON)
    m.box((1.464,1.588,-.195),(.493,.915,.958),ZINC)
    m.box((1.465,2.081,-.195),(.598,.138,1.019),STEEL)
    _pivot(m,1.715,1.855,-.195,.318,1)
    _vent(m,1.466,1.647,.286,.326,.46)
    _tower(m,1.287,-.195,[(2.109,.14,DARK),(2.398,.14,SHELL),
                           (3.048,.525,WHITE),(3.426,.525,IRON),(3.515,.552,INK)])
    m.cyl((1.287,3.523,-.195),.491,.022,INK,n=28)
    _nuts(m,1.287,3.546,-.195,.301,14,.052,SHELL)
    _badge(m,1.287,3.234,.329,.329)
    _cabinet(m,1.146,.968,.751,1.062,.539,1.118)
    _motor(m,1.026,1.418,-1.274,.268,1.12)
    m.box((1.033,1.156,-1.278),(1.28,.138,.49),DARK)
    m.pipe([(.467,1.428,-1.274),(-1.598,1.428,-1.274),
            (-1.598,1.858,-1.274),(-1.598,1.858,-.851)],.067,IRON)
    for i in range(4):
        m.cyl((-.025-.454*i,1.421,-1.274),.102,.094,ZINC,'x')
    m.box((-.581,1.134,.592),(.944,.048,1.182),DARK)
    for d in SIDES:
        m.box((-.581+.447*d,1.175,.676),(.056,.086,.98),STEEL)
    for j in range(7):
        m.cyl((-.581,1.168,.453+j*.101),.035,.852,ZINC,'x',12)
    for c,s in _rays(12):
        m.rod((1.287+.159*c,2.404,-.195+.159*s),
              (1.287+.533*c,3.049,-.195+.533*s),.014,STEEL,6)
    _dial(m,-1.542,2.781,-.173,.172)
    m.cyl((-1.542,2.625,-.129),.044,.173,DARK,n=12)



def _flask(m,x,y,z,h=.728,tone=SHELL):
    """Turned bottle, including the dark thread between collar and lip."""
    for a,b,r,t,k in [(0,.12,.133,.152,tone),(.12,.61,.152,.152,tone),
                      (.61,.79,.152,.071,tone),(.79,.94,.071,.071,STEEL),
                      (.94,1,.098,.098,tone)]:
        m.cyl((x,y+h*(a+b)/2,z),r,h*(b-a),k,n=14,top=t)


def blowmold(m):
    """吹塑机 — split mould under a blowing lance with an indexed transfer wheel."""
    _bed(m,0,.598,-.536,3.375,.716,2.054,STEEL,4)
    z=-.547
    for d in SIDES:
        x=1.347*d
        _post(m,x,z,3.312,.22,.932)
        m.box((x,1.667,z),(.44,1.251,1.177),ZINC)
        m.box((x,2.296,z),(.508,.143,1.28),IRON)
        for s in SIDES:
            m.cyl((x,2.787,z+.39*s),.057,.954,STEEL)
            m.cyl((x,2.387,z+.39*s),.096,.187,DARK)
        m.cyl((x,1.715,z),.347,.853,IRON,'x')
        _pivot(m,1.767*d,1.715,z,.226,d)
        for c,s in _rays(8):
            m.cyl((1.786*d,1.715+.295*c,z+.295*s),.03,.056,SHELL,'x',6)
        m.pipe([(x,1.705,z-.583),(x,1.705,-1.572),
                (x,3.267,-1.572),(x,3.267,z-.277)],.068,IRON)
        _dial(m,x,1.741,z+.602,.195)
        with m.slide((-.367*d,0,0),2.95):
            m.cyl((d*1.012,1.715,z),.126,.89,ZINC,'x')
            m.box((.674*d,1.728,z),(.306,1.119,1.054),SHELL)
            m.box((.462*d,1.721,z),(.122,.904,.931),IRON)
            for i in range(6):
                m.box((.659*d,1.416+.126*i,z+.524),(.246,.046,.029),DARK,0)
            for k in SIDES:
                m.box((.61*d,1.148,z+.369*k),(.341,.113,.186),STEEL)
    for k in SIDES:
        m.box((0,1.028,z+.369*k),(2.61,.14,.138),IRON)
    m.box((0,3.311,z),(3.085,.306,1.054),SHELL)
    m.box((0,3.499,z),(3.139,.11,1.113),DARK)
    _drum_motor(m,0,3.545,z,.309,.754)
    _badge(m,0,3.33,z+.534,.569)
    for x in (-.781,.781):
        m.cyl((x,3.666,z),.106,.249,IRON)
        m.pipe([(x,3.721,z),(x,3.857,z),(.186*x,3.857,z)],.057,STEEL)
    m.cyl((0,2.956,z),.221,.534,ZINC)
    m.cyl((0,2.687,z),.278,.093,DARK)
    with m.slide((0,.377,0),2.95):
        m.cyl((0,2.456,z),.067,.996,IRON)
        m.cyl((0,2.091,z),.155,.238,SHELL)
        m.cyl((0,1.981,z),.184,.064,DARK)
    m.cyl((0,1.104,z),.283,.316,STEEL)
    _flask(m,0,1.262,z,.71)
    # Transfer star on a short reduction gearbox.
    m.cyl((0,.417,1.067),.467,.354,DARK)
    m.cyl((0,.692,1.067),.278,.219,ZINC)
    with m.spin((0,.898,1.067),speed=-23):
        m.cyl((0,.829,1.067),.771,.107,IRON,n=32)
        m.cyl((0,.928,1.067),.377,.105,SHELL)
        _nuts(m,0,.982,1.067,.281,8,.026,IRON)
        for i,(c,s) in enumerate(_rays(8)):
            a,b=.583*c,1.067+.583*s
            m.cyl((a,.896,b),.181,.056,ZINC,n=16)
            _flask(m,a,.925,b,.709,WHITE if i%2 else ZINC)
    _cabinet(m,1.319,1.029,.729,1.167,.949)


def loom(m):
    """织机 — Jacquard harness and reed with a flying shuttle and fabric beam."""
    for d in SIDES:
        x=1.352*d
        _skid(m,x,0,.612,3.384,.413)
        for z,h in [(-1.342,1.603),(-.589,3.481),(.318,2.314),(1.269,1.346)]:
            _post(m,x,z,h,.177,.413)
            m.box((x,h-.209,z),(.264,.353,.317),IRON)
        m.box((x,.753,0),(.122,.132,2.773),DARK)
        m.beam((x,1.416,-1.342),(x,2.737,-.591),.122,SHELL)
        m.beam((x,1.104,1.269),(x,2.129,.318),.126,SHELL)
        m.beam((x,2.188,.318),(x,3.371,-.589),.121,ZINC)
        for i in range(4):
            m.cyl((x+.153*d,1.436+i*.299,-.589),.055,.166,STEEL,'x',8)
        m.cyl((x,1.968,.275),.224,.417,IRON,'x')
        with m.spin((x,1.968,.275),'x',-68*d):
            for c,s in _rays(8):
                m.beam((x+.299*d,1.968,.275),
                       (x+.299*d,1.968+.456*c,.275+.456*s),.055,SHELL)
            m.ring((x+.299*d,1.968,.275),.449,.059,DARK,'x')
            _pivot(m,x+.331*d,1.968,.275,.116,d)
    _roll(m,0,1.384,-1.342,2.5,.359,ZINC)
    _roll(m,0,1.112,1.269,2.5,.351,WHITE,22)
    _roll(m,0,1.838,.74,2.501,.117,DARK)
    for d in SIDES:
        m.box((1.341*d,1.836,.713),(.165,.195,.34),DARK)
    m.box((0,3.481,-.576),(3.053,.339,.683),SHELL)
    m.box((0,3.656,-.576),(3.119,.111,.737),IRON)
    m.box((0,3.238,-.576),(2.569,.172,.493),STEEL)
    _badge(m,0,3.456,-.234,.616)
    for d in SIDES:
        _vent(m,.886*d,3.457,-.231,.696,.199,3)
    # Alternating warp ends enter the upper and lower sheds before the fell.
    for i in range(28):
        x=(i-13.5)*.078
        y=1.947+.188*(-1)**i
        m.rod((x,1.717,-1.342),(x,y,-.432),.018,WHITE if i%2 else ZINC,6)
        m.rod((x,y,-.432),(x,1.962,.614),.017,SHELL if i%2 else STEEL,6)
        m.rod((x,y,-.432),(x*.954,3.155,-.576),.011,DARK,6)
    for d in SIDES:
        m.box((0,1.944+.233*d,-.432),(2.634,.069,.062),ZINC)
    with m.slide((0,0,.181),.863):
        for y in (1.718,2.274):
            m.box((0,y,.035),(2.732,.066,.09),IRON)
        for i in range(18):
            m.box(((i-8.5)*.134,1.99,.035),(.021,.489,.026),STEEL,0)
    with m.slide((1.763,0,0),1.726):
        m.box((-.881,2.087,.478),(.455,.089,.122),DARK)
        m.cyl((-.881,2.133,.478),.054,.206,WHITE,'x',12)
    m.box((0,1.976,.678),(2.226,.047,.322),WHITE)
    m.beam((0,1.942,.791),(0,1.358,1.522),2.198,SHELL,.041)
    for k in (-1,1):
        for j in range(2):
            x=k*(.917+j*.094)
            m.beam((x,1.963,.805),(x,1.379,1.538),.045,DARK,.016)


def braider(m):
    """编织机 — maypole carriers draw filaments to a suspended braiding die."""
    z=.173
    m.cyl((0,.478,z),1.066,.476,IRON,n=40,top=.896)
    m.cyl((0,.692,z),1.354,.154,SHELL,n=40)
    m.cyl((0,.812,z),1.409,.122,DARK,n=40)
    _nuts(m,0,.886,z,1.37,24,.026,ZINC)
    m.ring((0,.892,z),1.292,.021,SHELL,n=40)
    with m.spin((0,1,z),speed=25):
        m.cyl((0,.929,z),1.245,.111,ZINC,n=40)
        for r in (.631,.879,1.164):
            m.ring((0,.993,z),r,.017,IRON,n=36)
        for i,(c,s) in enumerate(_rays(14)):
            r=.817 if i%2 else 1.022
            x,b=r*c,z+r*s
            m.cyl((x,1.039,b),.162,.108,STEEL,n=12)
            m.cyl((x,1.412,b),.104,.521,DARK if i%2 else WHITE,n=16)
            for y in (1.147,1.665):
                m.cyl((x,y,b),.145,.058,IRON,n=16)
            for y in (1.211,1.606):
                m.cyl((x,y,b),.109,.032,ZINC,n=16)
            m.cyl((x,1.724,b),.046,.135,SHELL,n=8)
            m.rod((x,1.789,b),(.037*c,3.031,z+.037*s),.012,IRON if i%2 else WHITE,6)
            m.cyl((1.178*c,.998,z+1.178*s),.049,.041,DARK,n=8)
        m.cyl((0,1.094,z),.347,.233,IRON)
        _nuts(m,0,1.209,z,.271,8,.037,WHITE)
    for d in SIDES:
        x=.758*d
        _post(m,x,-1.481,4.408,.169)
        for k in range(4):
            m.box((x,.749+.839*k,-1.481),(.265,.179,.292),STEEL)
            m.cyl((x,.749+.839*k,-1.645),.043,.066,DARK,'z',6)
        m.box((x,3.151,-.662),(.137,.148,1.824),SHELL)
        m.beam((x,2.305,-1.481),(x,3.117,-.142),.095,IRON)
        m.beam((x,4.073,-1.481),(x,3.251,.143),.093,STEEL)
        m.box((x,4.219,-.872),(.154,.227,1.428),SHELL)
        m.beam((x,3.295,-1.481),(x,4.215,-.31),.091,DARK)
    m.box((0,3.159,.145),(1.751,.178,.254),DARK)
    m.cyl((0,3.141,z),.237,.282,SHELL,top=.147)
    m.cyl((0,3.303,z),.159,.106,IRON)
    m.rod((0,3.318,z),(0,4.186,.138),.036,ZINC)
    _roll(m,0,4.213,-.259,1.287,.395,SHELL,38,IRON)
    for d in SIDES:
        m.cyl((.539*d,4.213,-.259),.492,.067,DARK,'x')
        m.beam((.758*d,.794,-1.481),(-.758*d,1.683,-1.481),.059,STEEL)
    for j in range(11):
        m.cyl((.086*(j-5),4.213,-.259),.411,.033,ZINC,'x',20)
    _face(m,0,.491,z+.981,.182)



def papermill(m):
    """造纸机 — a forming wire, suction tables, heated drums and a finished white reel."""
    _bed(m,0,.555,-.241,3.032,.63,2.627,ZINC,4)
    # Stock chest with exposed feed channel, slice lip and underdrain.
    m.box((0,1.181,-1.333),(2.515,.642,.701),SHELL)
    m.box((0,1.514,-1.333),(2.345,.041,.565),IRON)
    for i in range(10):
        m.box(((i-4.5)*.218,1.544,-1.316),(.074,.038,.539),STEEL,0)
    m.box((0,1.392,-.926),(2.157,.093,.179),DARK)
    m.box((0,1.206,-.576),(2.138,.061,.881),STEEL)
    m.box((0,1.249,-.562),(1.953,.028,.848),SHELL,.009)
    for i in range(7):
        m.cyl((0,1.083,-.893+i*.126),.058,2.513,IRON,'x',12)
    for d in SIDES:
        x=1.203*d
        m.box((x,1.056,-.734),(.152,.383,1.419),ZINC)
        m.box((x,1.387,-.878),(.277,.487,.186),IRON)
        m.cyl((x,1.698,-.878),.044,.172,STEEL)
        m.cyl((x,1.77,-.878),.124,.046,DARK)
        m.pipe([(x+.044*d,1.287,-1.387),(1.607*d,1.287,-1.387),
                (1.607*d,.671,-1.387),(1.607*d,.671,.437),(1.463*d,.671,.437)],.093,STEEL)
        for j in range(6):
            z=-1.278+.314*j
            m.cyl((1.607*d,.671,z),.123,.064,DARK,'z',12)
        m.box((x,1.869,.366),(.244,1.997,.964),SHELL)
        m.box((x,2.846,.366),(.361,.168,1.046),DARK)
        m.box((x,2.959,.366),(.245,.074,.946),ZINC)
        for y,z in ((1.625,.194),(2.362,.539),(1.053,1.396)):
            m.cyl((x,y,z),.244,.327,IRON,'x')
            for c,s in _rays(6):
                m.cyl((x+.178*d,y+.194*c,z+.194*s),.022,.046,WHITE,'x',6)
        m.beam((x,1.413,.52),(x,1.043,1.359),.184,ZINC)
        _post(m,x,1.396,1.081,.155)
    _roll(m,0,1.631,.194,2.219,.394,STEEL,-47)
    _roll(m,0,2.362,.539,2.219,.387,WHITE,48)
    _roll(m,0,1.053,1.396,2.219,.459,WHITE,39,STEEL)
    # Sheet passes up the near side of the second cylinder over a doctor bar.
    m.box((0,2.111,.985),(1.977,.099,.111),DARK)
    m.beam((0,2.422,.926),(0,1.363,1.717),1.954,WHITE,.039)
    for d in SIDES:
        m.beam((1.203*d,2.14,.714),(.944*d,2.117,.985),.058,STEEL)
    m.box((0,2.869,.382),(2.305,.191,.277),SHELL)
    _badge(m,0,2.865,.525,.579)
    _dial(m,1.226,2.41,.843,.161)


def printer(m):
    """印刷机 — moving printed sheet below offset cylinders and twin fountain rolls."""
    _bed(m,0,.614,-.394,3.279,.748,2.399,SHELL,4)
    # Cast A-frames enclose the impression, blanket and plate cylinders.
    for d in SIDES:
        x=1.196*d
        for k in SIDES:
            m.beam((x,.971,-.374+.761*k),(x,3.43,-.371+.384*k),.288,SHELL,.199)
            m.box((x,1.062,-.374+.741*k),(.344,.174,.473),IRON)
        for i,(y,z) in enumerate(((1.383,-.421),(2.114,-.421),(2.801,-.669))):
            m.box((x,y,z),(.214,.429,1.408-i*.117),ZINC)
            m.cyl((x,y,z),.264,.344,DARK,'x')
            for c,s in _rays(8):
                m.cyl((1.389*d,y+.219*c,z+.219*s),.021,.039,WHITE,'x',6)
        m.box((x,3.361,-.449),(.307,.207,1.305),DARK)
        m.box((x,3.222,-.527),(.26,.241,1.414),STEEL)
        m.box((x,1.59,.999),(.164,.189,1.532),DARK)
        _post(m,x,1.554,1.539,.148)
        m.beam((x,.782,.571),(x,1.552,1.276),.118,STEEL)
        for i in range(5):
            m.cyl((1.292*d,1.593,.534+.255*i),.042,.057,SHELL,'x',6)
        m.pipe([(x,2.801,-1.077),(x,2.801,-1.444),
                (x,1.065,-1.444)],.047,DARK)
    _roll(m,0,1.383,-.421,2.203,.351,ZINC,43)
    _roll(m,0,2.114,-.421,2.203,.357,DARK,-43)
    _roll(m,0,2.801,-.669,2.203,.363,SHELL,43)
    _roll(m,0,3.192,-.301,2.203,.162,INK)
    _roll(m,0,3.221,-1.023,2.203,.173,IRON)
    m.box((0,3.456,-.691),(2.674,.142,.484),SHELL)
    m.box((0,3.532,-.691),(2.114,.021,.266),INK,0)
    _badge(m,0,3.446,-.447,.363)
    m.box((0,1.646,.903),(2.304,.14,1.824),STEEL)
    for i in range(6):
        m.cyl((0,1.694,.333+.26*i),.052,2.226,IRON,'x',12)
    # Cut sheet. Border, two columns and the factory's three-billet monogram.
    with m.slide((0,0,.404),1.996):
        m.box((0,1.755,.604),(1.924,.024,1.567),WHITE,.008)
        for d in SIDES:
            m.box((.884*d,1.772,.621),(.023,.008,1.321),INK,0)
            m.box((0,1.772,.621+.671*d),(1.789,.008,.023),INK,0)
        for j in range(3):
            m.box((-.641+j*.184,1.772,.403),(.107,.009,.548),INK,0,(0,18,0))
        for j in range(5):
            m.box((.381,1.772,.153+j*.118),(.751-.072*(j%3),.009,.034),DARK,0)
        for d in SIDES:
            for j in range(4):
                m.box((d*.416,1.772,.849+.092*j),(.751-.046*(j%2),.009,.023),IRON,0)
    m.box((0,1.549,-1.206),(2.143,.369,.576),WHITE)
    for j in range(6):
        m.box((0,1.413+.056*j,-1.501),(2.101,.014,.016),STEEL,0)
    m.box((0,1.282,-1.09),(2.477,.2,.835),ZINC)


def _carton(m,x,y,z,open_top):
    """Single-wall folding carton, open flaps at the entrance and tape at the exit."""
    m.box((x,y+.017,z),(.831,.034,.812),ZINC,0)
    for d in SIDES:
        m.box((x+.401*d,y+.311,z),(.039,.619,.817),SHELL,.009)
        m.box((x,y+.311,z+.389*d),(.785,.616,.037),WHITE,.008)
        if open_top:
            m.box((x+.452*d,y+.817,z),(.026,.416,.793),SHELL,0,(0,0,-14*d))
            m.box((x,y+.735,z+.429*d),(.781,.249,.026),ZINC,0,(19*d,0,0))
        else:
            m.box((x+.204*d,y+.628,z),(.396,.026,.786),WHITE,0)
            m.box((x,y+.542,z+.414*d),(.131,.184,.013),IRON,0)
        for j in range(6):
            m.box((x+.425*d,y+.212,z+.089+j*.035),
                  (.01,.193,.01+.007*(j%3)),IRON,0)
    if not open_top:
        m.box((x,y+.647,z),(.127,.014,.844),IRON,0)
    _badge(m,x-.161,y+.287,z+.411,.373)


def packer(m):
    """纸箱包装机 — tapered flap guides and a pneumatically lowered tape head."""
    for d in SIDES:
        x=.847*d
        m.box((x,.931,0),(.158,.246,3.541),SHELL)
        m.box((x,.807,0),(.187,.088,3.579),IRON)
        for z in (-1.482,1.482):
            _post(m,x,z,.807,.148)
            m.beam((x,.341,z),(x,.793,z*.552),.078,STEEL)
        for i in range(13):
            m.cyl((x+.095*d,.934,-1.536+.256*i),.043,.054,DARK,'x',6)
        x=1.214*d
        _post(m,x,0,3.182,.225)
        m.box((x,1.062,0),(.531,.254,.688),STEEL)
        m.box((x,2.009,0),(.328,1.611,.514),SHELL)
        m.box((x+.174*d,2.029,0),(.036,1.371,.309),DARK,0)
        for i in range(11):
            m.box((x+.195*d,1.441+.119*i,0),(.014,.019,.24 if i%5==0 else .133),ZINC,0)
        # Folding shoes run in from the sides, clear of the carton.
        m.beam((d*.634,2.126,-1.039),(d*.352,1.833,-.428),.063,STEEL)
        m.beam((d*.352,1.833,-.428),(d*.304,1.746,.436),.062,STEEL)
        for z in (-.966,.537):
            m.beam((.818*d,1.043,z),(.818*d,1.533,z),.066,IRON)
            m.beam((.818*d,1.533,z),(.53*d,1.533,z),.062,IRON)
        m.box((d*.521,1.406,-.103),(.067,.315,2.359),ZINC)
        m.beam((x,2.681,0),(d*.65,2.139,-1.007),.069,DARK)
        m.beam((x,2.581,0),(d*.311,1.745,.404),.067,DARK)
    for i in range(13):
        m.cyl((0,.939,-1.536+.256*i),.108,1.597,ZINC if i%2 else STEEL,'x',14)
    m.box((0,3.124,0),(2.861,.358,.588),SHELL)
    m.box((0,3.326,0),(2.921,.088,.627),DARK)
    _badge(m,0,3.123,.298,.707)
    for d in SIDES:
        m.cyl((.848*d,3.148,0),.129,.954,IRON)
        m.cyl((.848*d,3.623,0),.155,.08,SHELL)
        m.cyl((.848*d,3.671,0),.072,.062,IRON,n=8)
    _carton(m,0,1.053,-1.16,True)
    _carton(m,0,1.053,0,False)
    _carton(m,0,1.053,1.206,False)
    with m.slide((0,-.305,0),2.154):
        for d in SIDES:
            m.cyl((.848*d,2.922,0),.067,1.054,ZINC)
        m.box((0,2.419,0),(1.994,.176,.463),STEEL)
        m.box((0,2.272,0),(.584,.321,.478),SHELL)
        m.cyl((0,2.124,0),.115,.221,IRON,'x')
        m.box((0,2.423,.503),(.13,.126,.63),DARK)
        m.cyl((0,2.417,.756),.32,.177,WHITE,'x',32)
        for d in SIDES:
            _pivot(m,.109*d,2.416,.756,.171,d)
        m.box((0,2.075,.342),(.117,.023,.621),IRON,0,(-9.45,0,0))
    _cabinet(m,1.443,-1.167,.727,1.339,.695)
