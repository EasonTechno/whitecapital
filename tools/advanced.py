"""白都 • precision industries. Coordinates in metres, Y vertical.

Meshes are drawn at rest. Parts inside spin/slide use a local pivot in game.
Each drawing is a function of its builder only; no stochastic detailing.
"""
from math import sin, cos, pi, sqrt

INK, COAL, IRON, STEEL, ZINC, SHELL, WHITE = 25, 48, 83, 139, 185, 230, 251
SIDES = (-1, 1)


def _circle(count, phase=0):
    for i in range(count):
        a = i * 2 * pi / count + phase
        yield cos(a), sin(a)


def _rail(m, a, b, height=.3, bays=3):
    ax, y, az = a
    bx, _, bz = b
    for i in range(bays+1):
        m.box((ax+(bx-ax)*i/bays, y+height/2, az+(bz-az)*i/bays),
              (.033, height, .033), IRON, 0)
    for h in (.45*height, height):
        m.beam((ax, y+h, az), (bx, y+h, bz), .03, COAL)


def _ladder(m, x, z, low, high, width=.32):
    for d in SIDES:
        m.box((x + d*width/2, (high+low)/2, z), (.038, high-low, .045), COAL, 0)
        for y in (low+.06, high-.21):
            m.box((x+d*width/2, y, z-.061), (.038, .038, .14), STEEL, 0)
    n = max(2, round((high-low)/.17))
    for i in range(n):
        m.box((x, low+(i+.5)*(high-low)/n, z), (width, .028, .036), IRON, 0)


def _vent(m, x, y, z, w, h, n=5):
    """Louvred air inlet on +Z."""
    m.box((x, y, z+.01), (w, h, .034), COAL, .01)
    for i in range(n):
        m.box((x, y + .9*h*((i+.5)/n-.5), z+.035),
              (w*.92, h*.4/n, .044), ZINC, 0, (-20, 0, 0))


def _dial(m, x, y, z, radius=.162):
    """Pressure gauge. Back of housing sits against a vertical panel."""
    m.cyl((x, y, z+.048), radius, .116, INK, 'z', 18)
    m.cyl((x, y, z+.112), radius*.82, .021, WHITE, 'z', 18)
    for i in range(9):
        a = (i-1)*pi/6
        r = radius*.728
        m.beam((x+r*cos(a), y+r*sin(a), z+.126),
               (x+r*.736*cos(a), y+r*.736*sin(a), z+.126), .013, IRON)
    m.beam((x, y, z+.128), (x+.351*radius, y+.53*radius, z+.128), .018, COAL)
    m.cyl((x, y, z+.131), radius*.135, .023, INK, 'z', 8)


def _badge(m, x, y, z, width=.445):
    """Three billets and etched serial number on a black enamel plate."""
    m.box((x, y, z+.01), (width, width*.372, .033), INK, .008)
    for i in range(3):
        m.box((x+width*(-.331+i*.106), y, z+.03),
              (width*.053, width*.214, .008), WHITE, 0, (0, 0, -21))
        length = width*(.29+.055*i)
        m.box((x+.005+.5*length, y+width*(i-1)*.081, z+.03),
              (length, width*.026, .008), ZINC, 0)


def _cabinet(m, x, z, w, h, depth, base=.24):
    y, front = base+h/2, z+depth/2
    m.box((x, base+.05, z), (w+.04, .1, depth+.05), COAL)
    m.box((x, y+.04, z), (w, h-.08, depth), SHELL)
    m.box((x, y+.186*h, front), (w*.84, h*.2, .04), COAL, .012)
    m.box((x-w*.16, y+.186*h, front+.025), (w*.39, h*.12, .012), ZINC, 0)
    for d in (0.13, .26):
        m.cyl((x+w*d, y+.186*h, front+.03), min(w, h)*.04, .024,
              WHITE, 'z', 8)
    _vent(m, x, base+h*.36, front, w*.65, h*.23, 4)
    for d in SIDES:
        m.box((x+w*d*.445, y, front+.006), (.016, .61*h, .015), STEEL, 0)
        a = x+w*d*.5
        m.box((a, y+.05, z), (.026, h*.68, depth*.769), ZINC, .01)
        m.box((a+d*.015, y+.18*h, z), (.015, h*.189, depth*.592), INK, 0)
        for i in range(3):
            m.box((a+d*.024, y+(.127+.052*i)*h, z),
                  (.014, h*.018, depth*.535), STEEL, 0)
        for side in SIDES:
            m.box((a+d*.016, y-.189*h, z+side*.31*depth), (.016, .04, .04), IRON, 0)


def _fan(m, x, y, z, r, speed=150):
    """Flush horizontal fan recessed into the roof under two security bars."""
    m.cyl((x, y+.02, z), r, .055, IRON)
    m.cyl((x, y+.05, z), r*.89, .014, INK)
    m.ring((x, y+.106, z), r*.926, .023, STEEL, 'y', 20)
    with m.spin((x, y, z), 'y', speed):
        for c, s in _circle(7):
            m.beam((x+.12*r*c, y+.078, z+.12*r*s),
                   (x+r*(.79*c-.23*s), y+.078, z+r*(.79*s+.23*c)),
                   .18*r, SHELL, .028)
        m.cyl((x, y+.084, z), r*.215, .053, ZINC, n=12)
    for d in SIDES:
        m.box((x+.3*d*r, y+.125, z), (.021, .021, 1.86*r), COAL, 0)


def _deck(m, x, y, z, radius, posts=9):
    """Load-bearing disk with balustrade; center can be occupied by a tower."""
    m.cyl((x, y-.04, z), radius, .081, COAL, n=32)
    m.cyl((x, y+.015, z), radius*.99, .032, ZINC, n=32)
    for c, s in _circle(posts):
        m.box((x+c*(radius-.033), y+.17, z+s*(radius-.033)),
              (.031, .29, .031), COAL, 0)
    for h in (.17, .31):
        m.ring((x, y+h, z), radius-.033, .016, IRON, 'y', 24)


def _stack(m, x, z, bottom, top, radius):
    h = top-bottom
    m.cyl((x, bottom+h/2, z), radius, h, SHELL, n=16, top=.79*radius)
    for f, t, size in ((.035, COAL, .07), (.51, STEEL, .035), (.81, COAL, .08),
                       (.94, COAL, .035), (.99, IRON, .02)):
        m.cyl((x, bottom+h*f, z), (1.07-.21*f)*radius, h*size, t, n=16)
    m.cyl((x, top+.003, z), .7*radius, .008, INK, n=16)


def _transformer(m, x, y, z, w, h, d):
    m.box((x, y+h/2, z), (w, h, d), STEEL)
    for side in SIDES:
        m.box((x, y+h/2+side*(h/2-.04), z), (w+.09, .08, d+.1), COAL)
        for i in range(8):
            m.box((x+w*(i-3.5)/8, y+h/2, z+side*(d/2+.028)),
                  (w*.052, h-.22, .131), ZINC, 0)
    for side in SIDES:
        px = x+side*w*.278
        m.cyl((px, y+h+.16, z), .066, .32, INK, n=10)
        for dy in (.06, .12, .18, .24):
            m.cyl((px, y+h+dy, z), .106, .038, WHITE, n=10, top=.078)


def refinery(m):
    """Fractionator with reflux drum, overhead crossover and distillate receiver."""
    for x, r, h, decks in [(-.84, .59, 4.46, (1.83, 3.31)), (1, .44, 3, (2.12,))]:
        z = -.63
        m.cyl((x, .4, z), r+.15, .32, COAL, top=r+.09)
        m.cyl((x, .755, z), r+.04, .4, IRON)
        m.cyl((x, (h+.96)/2, z), r, h-.98, SHELL, n=32)
        m.ball((x, h-.012, z), (r, .6*r, r), WHITE, n=20)
        for y, t, height in [(.92, INK, .14), (1.18, STEEL, .047),
                             (h-.53, INK, .21), (h-.23, STEEL, .055),
                             (h-.034, COAL, .063)]:
            m.cyl((x, y, z), r+.022, height, t)
        for y in decks:
            _deck(m, x, y, z, r+.28)
            for c, s in _circle(8):
                m.beam((x+r*.95*c, y-.32, z+r*.95*s),
                       (x+(r+.22)*c, y-.068, z+(r+.22)*s), .046, IRON)
        _ladder(m, x, z+r+.35, .24, decks[-1]+.4, .26)
        for c, s in _circle(12):
            m.cyl((x+(r+.068)*c, .559, z+(r+.068)*s), .027, .051, STEEL, n=6)
        _dial(m, x, 1.431, z+r-.012, .156)
        # External downcomer and flanged side branch.
        m.pipe([(x, h-.295, z-r+.022), (x, h-.295, z-r-.399),
                (x, .728, z-r-.399), (x, .728, z-r)], .073, IRON)
        for h0 in (.982, h-.616):
            m.cyl((x, h0, z-r-.399), .106, .062, WHITE, n=12)
        # External liquid-level gauge and isolating cocks.
        for y in (1.09, h-.14):
            m.cyl((x+r+.046, y, z), .076, .17, COAL, 'x', 12)
        m.rod((x+r+.125, 1.09, z), (x+r+.125, h-.14, z), .038, STEEL)
        m.cyl((x, h+.57*r, z), .166, .19, COAL, n=16)
        m.cyl((x, h+.69*r, z), .209, .061, STEEL, n=16)
    m.pipe([(-.84, 4.86, -.63), (-.84, 5.2, -.63), (1, 5.2, -.63),
            (1, 3.29, -.63)], .103, ZINC)
    for x in (-.58, .16, .82):
        m.cyl((x, 5.2, -.63), .143, .067, COAL, 'x', 12)
    for y in (3.6, 4.55):
        m.cyl((1, y, -.63), .141, .058, IRON, n=12)
    _stack(m, .12, -1.58, .24, 3.85, .19)
    # Ribbed horizontal heat exchanger on saddles.
    for x in (-1.32, -.02):
        m.box((x, .52, 1.12), (.198, .56, .74), COAL)
    m.cyl((-.67, .975, 1.12), .43, 1.84, ZINC, 'x')
    for i in range(11):
        m.cyl((-1.37+i*.14, .975, 1.12), .453, .044, SHELL, 'x', 20)
    for d in SIDES:
        x = -.67+d*.897
        m.cyl((x, .975, 1.12), .491, .082, COAL, 'x', 20)
        m.ball((x+.04*d, .975, 1.12), (.186, .41, .41), WHITE)
    m.pipe([(-1.4, 2.66, -.63), (-1.69, 2.66, -.63), (-1.69, 1.67, -.63),
            (-1.69, 1.67, 1.12), (-1.23, 1.67, 1.12), (-1.23, 1.35, 1.12)], .081, IRON)
    m.pipe([(1, 1.44, -.24), (1, 1.44, .55), (.17, 1.44, .55),
            (.17, .962, .55), (.17, .962, .76)], .084, WHITE)
    _cabinet(m, 1.12, 1.14, 1.21, .95, .99)
    _fan(m, 1.12, 1.19, 1.14, .39)


def chemical(m):
    """Spherical pressure vessel with two recirculation reactors and a mixer."""
    x, y, z, r = -.63, 1.93, 0, 1.076
    m.ball((x, y, z), r, WHITE, n=32)
    for dy in (-.79, -.41, 0, .41, .79):
        m.ring((x, y+dy, z), sqrt(r*r-dy*dy), .022 if dy else .05,
               ZINC if dy else COAL)
    feet = [(x+.93*c, z+.93*s) for c, s in _circle(8, pi/8)]
    for i, (a, b) in enumerate(feet):
        c, d = feet[(i+1)%8]
        m.box((a, .315, b), (.233, .15, .233), COAL)
        m.box((a, .99, b), (.122, 1.25, .122), IRON)
        m.beam((a, .44, b), (c, 1.45, d), .045, IRON)
        m.beam((a, 1.45, b), (c, .44, d), .04, STEEL)
    m.cyl((x, 2.98, z), .43, .16, COAL)
    _deck(m, x, 3.072, z, .72, 8)
    m.cyl((x, 3.18, z), .244, .159, SHELL)
    m.cyl((x, 3.288, z), .276, .072, INK)
    m.ring((x, 3.55, z), .29, .038, IRON)
    m.cyl((x, 3.437, z), .054, .262, STEEL, n=12)
    with m.spin((x, 3.55, z), 'y', 73):
        for c, s in _circle(5):
            m.beam((x, 3.55, z), (x+.29*c, 3.55, z+.29*s), .03, COAL)
    _ladder(m, x, 1.235, .24, 3.298)
    m.box((x, 3.07, .934), (.45, .067, .61), IRON)
    # Hot-side indicator faces the service aisle.
    _dial(m, x-.471, y+.218, .914, .166)
    for d in SIDES:
        a, b, top = 1.12, d*.86, 1.82 if d>0 else 2.45
        m.cyl((a, .44, b), .62, .4, IRON)
        m.cyl((a, (top+.6)/2, b), .545, top-.6, SHELL)
        m.ball((a, top, b), (.545, .277, .545), WHITE, n=16)
        for h, t, sz in [(.64, COAL, .1), (.874, ZINC, .054),
                         (top-.23, COAL, .098), (top, STEEL, .047)]:
            m.cyl((a, h, b), .57, sz, t)
        for c, s in _circle(10):
            m.box((a+.537*c, top+.035, b+.537*s), (.045, .07, .046), COAL, 0)
        for c, s in _circle(12):
            m.cyl((a+.569*c, .646, b+.569*s), .027, .041, STEEL, n=6)
        m.box((a+.542, (top+.596)/2, b), (.049, top-.799, .153), INK, 0)
        for i in range(7):
            m.box((a+.572, .957+(top-1.366)*i/6, b),
                  (.016, .025, .105 if i%3==0 else .057), WHITE, 0)
        m.cyl((a, top+.254, b), .188, .107, COAL, n=16)
        if d<0:
            _stack(m, a, b, top+.3, 3.04, .112)
        else:
            m.cyl((a, top+.357, b), .158, .113, STEEL, n=16)
            m.cyl((a, top+.51, b), .176, .199, COAL, n=16)
            with m.spin((a, top+.51, b), 'y', -95):
                for c, s in _circle(9):
                    m.box((a+.169*c, top+.51, b+.169*s), (.043, .18, .05), ZINC, 0)
        m.pipe([(a, top-.46, b+d*.5), (a, top-.46, b+d*.806),
                (.029, top-.46, b+d*.806), (.029, 2.285, b+d*.806),
                (.029, 2.285, .711*d)], .083, STEEL)
        for ax in (.27, .84):
            m.cyl((ax, top-.46, b+d*.806), .111, .067, COAL, 'x', 12)
    m.pipe([(1.612, .83, -.86), (1.755, .83, -.86), (1.755, .83, .86),
            (1.612, .83, .86)], .071, IRON)
    _badge(m, 1.12, 1.163, 1.395)


def kiln(m):
    """Rotating refractory-lined drum on paired trunnion rollers."""
    y, z = 1.718, .294
    m.box((0, .38, z), (3.57, .28, 1.996), IRON)
    for x in (-.83, .83):
        m.box((x, .611, z), (.48, .18, 1.88), ZINC)
        for side in SIDES:
            pz = z+side*.557
            m.box((x, .779, pz), (.477, .2, .42), COAL)
            m.cyl((x, .941, pz), .196, .417, STEEL, 'x', 16)
            for d in SIDES:
                px = x+d*.226
                m.box((px, .856, pz), (.088, .31, .27), SHELL)
                m.cyl((px+d*.05, .94, pz), .074, .043, IRON, 'x', 10)
    with m.spin((0, y, z), 'x', -28):
        m.cyl((0, y, z), .69, 2.893, SHELL, 'x', 36)
        for x in (-.83, .83):
            m.cyl((x, y, z), .762, .287, IRON, 'x', 32)
            m.cyl((x, y, z), .78, .173, STEEL, 'x', 32)
        for x in (-1.23, -.443, .443, 1.23):
            m.cyl((x, y, z), .711, .053, COAL, 'x', 32)
        for c, s in _circle(12):
            for x in (-.42, .42):
                m.box((x, y+.69*c, z+.69*s), (.47, .034, .034), ZINC, 0)
        m.cyl((0, y, z), .76, .262, COAL, 'x', 32)
        for i, (c, s) in enumerate(_circle(32)):
            m.box((0, y+c*.773, z+s*.773), (.217, .076, .081), STEEL, 0, (i*11.25, 0, 0))
    for d in SIDES:
        x = d*1.534
        m.box((x, 1.053, z), (.25, 1.068, 1.149), COAL)
        m.cyl((x, y, z), .767, .221, IRON, 'x', 28)
        m.cyl((x+.154*d, y, z), .723, .121, WHITE, 'x', 28, .679)
        m.cyl((x+.218*d, y, z), .45, .082, INK, 'x')
        m.cyl((x+.267*d, y, z), .392, .03, STEEL, 'x')
        m.cyl((x+.29*d, y, z), .267, .02, COAL, 'x')
        for c, s in _circle(12):
            m.cyl((x+d*.221, y+.574*c, z+.574*s), .039, .051, IRON, 'x', 6)
    m.box((-.224, .926, -1.235), (3.029, 1.372, .988), STEEL)
    m.box((-.224, 1.628, -1.235), (3.115, .079, 1.026), COAL)
    _stack(m, -1.35, -1.25, 1.664, 3.98, .354)
    for i in range(4):
        x = -.774+i*.312
        m.pipe([(x, 1.64, -1.366), (x, 2.602, -1.366), (x, 2.602, -.806),
                (x, 1.66, -.806)], .113, WHITE)
        for y0 in (1.8, 2.306):
            m.cyl((x, y0, -.806), .136, .066, COAL, n=12)
    _fan(m, .784, 1.66, -1.24, .424)
    _rail(m, (-1.58, .46, 1.69), (1.58, .46, 1.69), .325, 6)
    m.box((0, .364, 1.526), (3.293, .243, .511), ZINC)
    _cabinet(m, -.976, 1.397, .737, .798, .471, .486)


def wire(m):
    """Payoff spool and animated capstan train with a taut drawing line."""
    y, z = 1.596, -.553
    m.box((0, .337, z), (3.59, .194, 2.129), IRON)
    for d in SIDES:
        x = 1.313*d
        for s in SIDES:
            m.box((x, .532, z+s*.794), (.407, .219, .46), COAL)
            m.beam((x, .58, z+s*.794), (x, y, z), .24, SHELL)
            m.beam((x+.134*d, .58, z+s*.794), (x+.134*d, y, z), .073, STEEL)
        m.box((x, 1.383, z), (.437, .593, .622), COAL)
        m.cyl((x, y, z), .298, .444, SHELL, 'x')
        m.cyl((x+d*.24, y, z), .213, .111, IRON, 'x')
        m.cyl((x+d*.307, y, z), .129, .045, ZINC, 'x', 8)
    m.cyl((0, y, z), .131, 2.75, IRON, 'x')
    with m.spin((0, y, z), 'x', 38):
        m.cyl((0, y, z), .725, 1.803, COAL, 'x', 32)
        for i in range(20):
            m.cyl((-.84+i*.088, y, z), .758, .061, STEEL if i%5 else ZINC, 'x', 32)
        for d in SIDES:
            x = .951*d
            m.cyl((x, y, z), .979, .135, SHELL, 'x', 36)
            m.cyl((x+.073*d, y, z), .825, .026, INK, 'x', 32)
            m.ring((x+.073*d, y, z), .938, .032, COAL, 'x')
            for c, s in _circle(9):
                m.beam((x+.092*d, y+.169*c, z+.169*s),
                       (x+.092*d, y+.86*c, z+.86*s), .086, WHITE)
                m.cyl((x+.113*d, y+.733*c, z+.733*s), .04, .053, IRON, 'x', 8)
            m.cyl((x+.084*d, y, z), .213, .097, ZINC, 'x', 12)
    # Drawer, capstans and guide dies.
    m.box((0, .623, 1.087), (3.495, .765, 1.242), SHELL)
    m.box((0, 1.019, 1.087), (3.565, .092, 1.266), COAL)
    for x in (-1.163, 0, 1.163):
        _vent(m, x, .604, 1.712, .747, .382, 5)
    for side in SIDES:
        for i in range(6):
            m.box((1.75*side, .541+i*.054, 1.086), (.026, .03, .687), IRON, 0)
        for i in range(4):
            m.box((1.395*side, .42+i*.122, 1.722), (.046, .026, .032), STEEL, 0)
    _dial(m, -.577, .631, 1.705, .151)
    _badge(m, .577, .631, 1.705, .332)
    for i in range(4):
        x, s = -1.218+i*.812, (-1)**i
        pz = 1.115+.138*s
        m.cyl((x, 1.143, pz), .379, .151, STEEL)
        m.cyl((x, 1.391, pz), .295, .358, COAL)
        for j in range(3):
            m.cyl((x, 1.259+j*.08, pz), .316, .024, ZINC, n=20)
        m.cyl((x, 1.578, pz), .355, .068, WHITE)
        m.cyl((x, 1.62, pz), .132, .066, IRON, n=8)
        if i in (1, 2):
            _capstan_bolts(m, x, pz)
        else:
            with m.spin((x, 1.579, pz), 'y', 130*s):
                _capstan_bolts(m, x, pz)
        if i<3:
            m.rod((x+.15, 1.373, pz-.245*s), (x+.662, 1.373, pz-.031*s), .024, WHITE)
    m.pipe([(-.771, 2.349, z), (-.771, 2.349, .512), (-.771, 1.379, .512),
            (-1.487, 1.379, .512), (-1.487, 1.379, 1.19)], .025, ZINC)
    m.box((-.771, 1.713, .531), (.112, 1.313, .124), IRON)
    m.cyl((-.771, 2.352, .511), .098, .161, COAL, 'x', 14)
    _rail(m, (-1.612, .43, -1.572), (1.612, .43, -1.572), .332, 5)


def _capstan_bolts(m, x, pz):
    for c, s0 in _circle(4):
        m.box((x+c*.246, 1.615, pz+s0*.246), (.062, .022, .062), COAL, 0)


def assembler(m):
    """Pick-and-place manipulator on linear ways, gripper aligned to two jigs."""
    m.box((0, .371, -.038), (3.634, .262, 3.484), COAL)
    # Linear carriage with leadscrew, bearing blocks and limit switches.
    for z in (-1.401, -.707):
        m.box((0, .547, z), (3.239, .091, .228), IRON)
        m.cyl((0, .629, z), .077, 3.281, WHITE, 'x', 12)
        for x in (-1.587, 1.587):
            m.box((x, .658, z), (.157, .294, .269), STEEL)
    m.cyl((0, .631, -1.049), .091, 3.258, IRON, 'x', 16)
    for i in range(22):
        m.cyl((-1.393+.13*i, .631, -1.049), .112, .046, ZINC, 'x', 10)
    with m.slide((1.54, 0, 0), 4.72):
        x = -.77
        m.box((x, .782, -1.05), (1.203, .23, 1.011), ZINC)
        m.cyl((x, .978, -1.038), .501, .179, INK)
        m.cyl((x, 1.172, -1.038), .446, .214, WHITE, top=.318)
        m.cyl((x, 1.302, -1.038), .365, .085, IRON)
        # Servo housings, paired flanges and cable loops.
        joints = [(1.554, -1.037, .37), (3.273, -.364, .341), (2.558, .883, .254)]
        for y, z, r in joints:
            m.cyl((x, y, z), r, .661, SHELL, 'x')
            for d in SIDES:
                m.cyl((x+d*.338, y, z), r*.85, .083, COAL, 'x', 20)
                m.cyl((x+d*.388, y, z), r*.563, .049, ZINC, 'x', 20)
                m.cyl((x+d*.42, y, z), r*.236, .047, IRON, 'x', 8)
                for c, s in _circle(6):
                    m.cyl((x+d*.384, y+r*.714*c, z+r*.714*s), .019, .034,
                          WHITE, 'x', 6)
        for (y0, z0, _), (y1, z1, _) in zip(joints, joints[1:]):
            m.beam((x, y0, z0), (x, y1, z1), .458, WHITE)
            for d in SIDES:
                m.beam((x+d*.234, y0, z0), (x+d*.234, y1, z1), .112, COAL, .056)
        for d in SIDES:
            a = x+.137*d
            m.pipe([(a, 1.31, -1.256), (a, 1.57, -1.52), (a, 2.045, -1.507),
                    (a, 3.146, -1.083), (a, 3.523, -.744), (a, 3.52, -.483)],
                   .044, COAL)
            m.pipe([(a, 3.509, -.266), (a, 3.617, -.055), (a, 3.552, .267),
                    (a, 2.973, 1.062), (a, 2.664, 1.062)], .036, IRON)
        m.cyl((x, 2.268, .876), .204, .32, IRON)
        m.cyl((x, 2.048, .876), .247, .158, WHITE)
        m.box((x, 1.89, .876), (.622, .183, .295), COAL)
        for d in SIDES:
            m.box((x+.262*d, 1.651, .876), (.083, .362, .188), STEEL)
            m.box((x+.204*d, 1.492, .876), (.155, .093, .188), IRON)
    for x in (-.77, .77):
        m.box((x, .667, .876), (1.31, .328, 1.434), ZINC)
        for d in SIDES:
            for s in SIDES:
                m.cyl((x+d*.579, .849, .876+s*.641), .042, .057, COAL, n=6)
        m.cyl((x, .874, .876), .585, .111, COAL)
        m.cyl((x, .959, .876), .532, .073, STEEL)
        m.cyl((x, 1.088, .876), .28, .201, WHITE, n=12)
        m.cyl((x, 1.209, .876), .169, .067, COAL, n=8)
        for c, s in _circle(6):
            m.box((x+.415*c, 1.051, .876+.415*s), (.165, .137, .175), IRON, .012)
        _vent(m, x, .657, 1.596, .852, .182, 3)
    for d in SIDES:
        _rail(m, (1.721*d, .501, -.377), (1.721*d, .501, 1.572), .51, 4)
        for i in range(8):
            m.box((d*1.503, .51, .257+.171*i), (.177, .022, .069), SHELL, 0, (0, 29, 0))
    _badge(m, 0, .379, 1.704, .551)


def circuit(m):
    """Open lithography stage with a ruled wafer and suspended projection lens."""
    m.box((0, .342, 0), (3.542, .204, 3.501), INK)
    m.box((0, .742, 0), (3.472, .627, 3.448), SHELL, .085)
    m.box((0, 1.074, 0), (3.483, .096, 3.461), IRON)
    for x in (-1.143, 0, 1.143):
        _vent(m, x, .725, 1.724, .771, .291, 4)
        for z in (-1.26, 1.26):
            m.box((x, 1.14, z), (.993, .038, .729), ZINC, .012)
    for side in SIDES:
        for z in (-1.19, -.428, .334, 1.096):
            m.box((1.736*side, .749, z), (.041, .511, .693), ZINC)
            m.box((1.769*side, .854, z), (.027, .099, .29), COAL, 0)
    z = .507
    m.cyl((0, 1.166, z), .994, .124, INK, n=36)
    m.cyl((0, 1.261, z), .934, .087, STEEL, n=36)
    with m.spin((0, 1.31, z), 'y', 17):
        m.cyl((0, 1.33, z), .847, .063, INK, n=40)
        m.ring((0, 1.367, z), .831, .017, WHITE, 'y', 36)
        for i in range(-5, 6):
            t = .147*i
            width = 2*sqrt(.83**2-t*t)
            tone = SHELL if i%3==0 else STEEL
            m.box((t, 1.366, z), (.014, .007, width), tone, 0)
            m.box((0, 1.367, z+t), (width, .008, .014), tone, 0)
        for i, j in ((-3, -1), (-2, -1), (1, 3), (2, 3), (3, 1), (3, -2), (-1, -4)):
            m.box(((i+.5)*.147, 1.37, z+(j+.5)*.147), (.118, .012, .118), ZINC, 0)
    # Granite posts and optical bridge.
    for x in (-1.259, 1.259):
        m.box((x, 1.224, -.179), (.629, .21, 1.141), COAL)
        m.box((x, 2.343, -.179), (.484, 2.073, .862), SHELL)
        m.box((x, 2.339, .263), (.316, 1.968, .058), COAL)
        for i in range(9):
            m.box((x-.073, 1.53+i*.19, .299), (.17 if i%4==0 else .091, .024, .016), ZINC, 0)
        m.box((x, 3.363, -.157), (.556, .22, .907), IRON)
        _cabinet(m, x, -1.164, .772, 1.597, .881, 1.123)
        m.pipe([(x, 2.721, -1.129), (x, 3.897, -1.129),
                (x, 3.897, -.031), (x, 3.632, -.031)], .092, STEEL)
        for n in (-1, 1):
            m.box((x+.172*n, 1.314, 1.096), (.268, .379, .647), COAL)
            for i in range(4):
                m.box((x+.172*n, 1.23+i*.078, 1.108), (.29, .032, .676), SHELL, 0)
    m.box((0, 3.596, .121), (3.273, .326, 1.301), WHITE, .061)
    m.box((0, 3.793, .121), (3.276, .102, 1.306), COAL)
    for x in (-.983, .983):
        _vent(m, x, 3.589, .774, .705, .185, 3)
        for d in SIDES:
            m.box((x+.311*d, 3.855, .346), (.067, .034, .604), ZINC, 0)
        for j in range(5):
            m.box((x, 3.851, .159+.094*j), (.477, .029, .042), STEEL, 0)
    m.cyl((0, 3.986, z), .527, .356, SHELL)
    m.cyl((0, 4.191, z), .408, .084, COAL)
    m.cyl((0, 4.244, z), .292, .046, ZINC)
    m.cyl((0, 3.169, z), .451, .755, IRON)
    with m.slide((0, -.444, 0), 3.26):
        m.cyl((0, 2.757, z), .517, .708, SHELL)
        for h in (2.491, 2.614, 3.022):
            m.cyl((0, h, z), .54, .065, INK)
        m.cyl((0, 2.284, z), .31, .245, STEEL, top=.48)
        m.cyl((0, 2.094, z), .334, .153, COAL)
        m.cyl((0, 1.991, z), .242, .067, WHITE)


def lab(m):
    """Rotating observatory dome with a two-stage refractor and auxiliary mast."""
    x, z = -.125, -.115
    m.cyl((x, .448, z), 1.478, .416, IRON, n=40, top=1.373)
    m.cyl((x, 1.012, z), 1.312, .748, WHITE, n=40)
    m.cyl((x, 1.528, z), 1.345, .301, INK, n=40)
    m.cyl((x, 1.727, z), 1.363, .101, SHELL, n=40)
    for c, s in _circle(24):
        m.box((x+1.337*c, 1.528, z+1.337*s), (.059, .306, .059), ZINC, 0)
        m.box((x+1.306*c, 1.009, z+1.306*s), (.058, .743, .056), STEEL, 0)
    _deck(m, x, 1.858, z, 1.579, 18)
    m.cyl((x, 2.049, z), 1.224, .343, COAL, n=40)
    for i in range(32):
        a = i*2*pi/32
        m.box((x+1.231*cos(a), 2.061, z+1.231*sin(a)), (.052, .228, .056), STEEL, 0)
    with m.spin((x, 2.231, z), 'y', 8):
        y, r = 2.306, 1.258
        m.ball((x, y, z), r, SHELL, n=32)
        m.cyl((x, y, z), 1.291, .186, WHITE, n=40)
        m.ring((x, y+.056, z), 1.292, .031, IRON)
        for dx in (-.91, -.449, .449, .91):
            # Segment the meridians above the bearing, leaving the barrel clear.
            rad = sqrt(r*r-dx*dx)
            for i in range(13):
                a, b = pi*i/13, pi*(i+1)/13
                m.rod((x+dx, y+rad*sin(a), z+rad*cos(a)),
                      (x+dx, y+rad*sin(b), z+rad*cos(b)),
                      .053 if abs(dx)<.5 else .026, COAL if abs(dx)<.5 else ZINC, 7)
        axis = (0, .8, .6)
        for distance, rad, length, tone in [(1.225, .417, .268, COAL),
                                              (1.558, .326, .41, WHITE),
                                              (1.785, .362, .064, INK),
                                              (1.953, .27, .291, ZINC),
                                              (2.137, .408, .193, SHELL),
                                              (2.256, .429, .092, COAL),
                                              (2.312, .352, .042, STEEL),
                                              (2.34, .287, .018, INK)]:
            m.cyl((x, y+distance*.8, z+distance*.6), rad, length, tone, axis, 24)
        for d in SIDES:
            m.rod((x+.369*d, y+.964, z+.723), (x+.369*d, y+1.668, z+1.251), .041, IRON)
    _cabinet(m, 1.328, .927, .748, .851, .822)
    _fan(m, 1.328, 1.091, .927, .302, 125)
    m.box((x, .842, 1.304), (.749, 1.204, .351), STEEL)
    m.box((x, .744, 1.497), (.562, 1.008, .058), COAL)
    m.box((x, .765, 1.529), (.418, .839, .038), ZINC)
    m.box((x, 1.451, 1.481), (.896, .101, .614), WHITE)
    m.box((x, .954, 1.553), (.277, .132, .027), INK, .009)
    a, b = 1.514, -1.504
    m.cyl((a, .823, b), .268, 1.166, STEEL, n=12, top=.174)
    m.cyl((a, 2.624, b), .058, 2.568, COAL, n=10)
    for i in range(4):
        m.box((a, 2.348+i*.334, b), (.642-.112*i, .043, .057), IRON, 0)
    m.ball((a, 3.921, b), .093, WHITE)


def motor(m):
    """Axial assembly line: open stator, field coils and turning shaft."""
    y, z = 1.826, -.17
    m.box((0, .401, z), (2.952, .322, 2.607), COAL)
    for x in (-.838, .838):
        m.box((x, .627, z), (.618, .166, 2.349), ZINC)
        for d in SIDES:
            m.box((x, .988, z+d*.726), (.435, .606, .375), IRON)
            for s in SIDES:
                m.cyl((x+.245*s, .739, z+d*.726), .065, .067, COAL, n=6)
    m.cyl((0, y, z), 1.12, 1.859, SHELL, 'z', 36)
    for i in range(9):
        m.cyl((0, y, z-.693+i*.172), 1.177, .068, ZINC, 'z', 32)
    for side in SIDES:
        face = z+.937*side
        for dz, r, h, t in [(0, 1.241, .165, COAL), (.102, 1.173, .103, WHITE),
                            (.176, 1.032, .06, IRON), (.218, .902, .068, INK)]:
            m.cyl((0, y, face+side*dz), r, h, t, 'z', 36)
        for c, s in _circle(16):
            m.cyl((1.104*c, y+1.104*s, face+.168*side), .049, .043, COAL, 'z', 6)
    face = z+1.208
    for i, (c, s) in enumerate(_circle(12)):
        # Individual enamelled windings on iron teeth.
        a = (0, 0, i*30)
        m.box((.745*c, y+.745*s, face), (.346, .224, .179), STEEL, .024, a)
        for d in range(5):
            r = .653+.047*d
            m.box((r*c, y+r*s, face+.037), (.033, .259, .208), WHITE, .009, a)
        m.box((.579*c, y+.579*s, face), (.054, .253, .163), ZINC, .012, a)
    with m.spin((0, y, z), 'z', 89):
        m.cyl((0, y, face), .492, .219, STEEL, 'z', 32)
        for c, s in _circle(10):
            m.beam((.19*c, y+.19*s, face+.131), (.441*c, y+.441*s, face+.131), .068, INK)
        m.cyl((0, y, face+.162), .291, .142, SHELL, 'z')
        m.cyl((0, y, face+.443), .177, .462, IRON, 'z', 20)
        m.box((0, y+.172, face+.472), (.09, .059, .366), ZINC, .009)
        m.cyl((0, y, face+.68), .082, .027, INK, 'z', 12)
    m.box((0, y+1.211, z), (.943, .291, .931), COAL)
    m.box((0, y+1.392, z), (1.016, .117, .987), WHITE)
    for x in (-.342, .342):
        for dz in (-.322, .322):
            m.cyl((x, y+1.461, z+dz), .049, .056, IRON, n=6)
    for dz in (-.239, 0, .239):
        m.pipe([(.46, y+1.218, z+dz), (1.114, y+1.218, z+dz),
                (1.556, y+.778, z+dz), (1.556, 1.51, z+dz)], .062, IRON)
    _cabinet(m, 1.542, z, .583, 1.296, 1.603)
    _cabinet(m, -1.542, z, .583, 1.296, 1.603)


def turbine(m):
    """Three-blade wind turbine on a four-legged offshore jacket."""
    # Tower taper, service flange and inspection landing.
    for dx in SIDES:
        for dz in SIDES:
            x, z = .81*dx, .81*dz
            m.cyl((x, .356, z), .227, .232, COAL, n=14)
            m.cyl((x, .498, z), .201, .087, SHELL, n=14)
            m.rod((x, .516, z), (.339*dx, 1.612, .339*dz), .087, IRON)
            m.rod((x, .516, z), (-.339*dx, 1.612, .339*dz), .034, STEEL)
            m.rod((x, .516, z), (.339*dx, 1.612, -.339*dz), .033, STEEL)
    _deck(m, 0, 1.667, 0, .887, 11)
    _ladder(m, 0, .914, .24, 1.989, .296)
    m.cyl((0, 1.798, 0), .521, .206, COAL)
    m.cyl((0, 3.091, 0), .379, 2.406, WHITE, n=32, top=.197)
    for c, s in _circle(14):
        m.cyl((.455*c, 1.913, .455*s), .029, .046, ZINC, n=6)
    for h, r, t, height in ((2.068, .381, INK, .117), (2.479, .342, ZINC, .038),
                            (3.425, .272, ZINC, .039), (4.045, .239, IRON, .099),
                            (4.151, .283, COAL, .125)):
        m.cyl((0, h, 0), r, height, t)
    # Nacelle faces the prevailing wind, midway between the two map axes.
    a, y = sqrt(.5), 4.534
    axis = (a, 0, a)
    def hub(h):
        return (h*a, y, h*a)
    m.box(hub(-.417), (1.339, .713, .727), SHELL, .125, (0, -45, 0))
    m.box(hub(-.954), (.338, .721, .741), IRON, .068, (0, -45, 0))
    for i in range(5):
        m.box((-.399+i*.069, y+.357, -.399+i*.069), (.04, .046, .519), COAL, 0,
              (0, -45, 0))
    m.cyl((-.678, 5.029, -.678), .041, .376, STEEL, n=10)
    m.ball((-.678, 5.227, -.678), .061, WHITE)
    for dist, r, length, tone in ((.232, .341, .104, INK), (.32, .253, .096, STEEL),
                                  (.398, .22, .092, IRON)):
        m.cyl(hub(dist), r, length, tone, axis)
    pivot = hub(.497)
    with m.spin(pivot, axis, 41):
        m.ball(pivot, .295, SHELL, n=20)
        m.cyl(hub(.762), .222, .222, WHITE, axis, 20, .039)
        # The blade root is a cylindrical pitch bearing. Tip bands mark sweep.
        for blade in range(3):
            angle = 13+120*blade
            c, s = cos(angle*pi/180), sin(angle*pi/180)
            def at(r, skew=0):
                u = r*s-skew*c
                return (pivot[0]+a*u, y+r*c+skew*s, pivot[2]-a*u)
            m.rod(at(.216), at(.571), .107, SHELL, 14)
            m.rod(at(.265), at(.339), .128, COAL, 14)
            for low, high, width, skew, t in [
                    (.469, .769, .296, .03, WHITE), (.765, 1.148, .266, .021, WHITE),
                    (1.144, 1.486, .209, .004, SHELL), (1.482, 1.713, .165, -.016, WHITE),
                    (1.709, 1.804, .139, -.032, INK), (1.8, 1.917, .122, -.043, WHITE),
                    (1.913, 2.029, .101, -.052, INK)]:
                m.box(at((low+high)/2, skew), (.089, high-low+.017, width),
                      t, .01, (-angle, -45, 0))
    _transformer(m, -1.215, .24, 1.404, .986, .712, .479)
    _transformer(m, 1.282, .24, -1.265, .813, .951, .68)
    m.pipe([(-.94, 1.23, 1.404), (-.94, 1.397, 1.404), (-.546, 1.397, 1.404),
            (-.546, .316, 1.404), (-.546, .316, .41)], .038, COAL)
    m.pipe([(1.512, 1.479, -1.265), (1.512, 1.752, -1.265), (1.512, 1.752, -.577),
            (1.512, .385, -.577), (.851, .385, -.577), (.851, .24, -.577)], .04, COAL)
    _cabinet(m, 1.241, 1.395, .928, .851, .562)


def shipyard(m):
    """Lattice crane and assembly ribs for a segmented civic spire."""
    m.box((0, .36, 0), (3.552, .24, 3.631), INK)
    # Drydock on multiple bed beams.
    for i in range(11):
        m.box((0, .503, -.1+(i-5)*.283), (3.281, .084, .176), STEEL, 0)
    for side in SIDES:
        m.box((1.358*side, .572, 0), (.401, .192, 3.392), SHELL)
        _rail(m, (1.555*side, .665, -.512), (1.555*side, .665, 1.571), .316, 4)
    # Tower crane with sway braces and a narrow machinery house.
    x, z = -1.231, -1.189
    for dx in SIDES:
        for dz in SIDES:
            a, b = x+.241*dx, z+.241*dz
            m.box((a, 3.089, b), (.104, 5.13, .104), IRON, .014)
            m.box((a, .751, b), (.185, .497, .185), COAL)
    for i in range(10):
        h = .856+i*.478
        m.box((x, h, z), (.583, .071, .594), ZINC, 0)
        for d in SIDES:
            a, b = .241*d, .241*(-1)**i
            m.beam((x+a, h, z+b), (x+a, h+.478, z-b), .059, SHELL)
            m.beam((x+b, h, z+a), (x-b, h+.478, z+a), .058, SHELL)
    m.box((x, 5.626, z), (.938, .219, .887), COAL)
    m.cyl((x, 5.791, z), .394, .166, STEEL)
    m.box((x, 5.947, z+.31), (.826, .353, .533), WHITE)
    m.box((x, 5.985, z+.584), (.698, .167, .047), INK, .011)
    m.box((x, 6.011, z-.328), (.622, .447, .488), IRON)
    for dz in SIDES:
        b = z+.194*dz
        for h in (6.149, 6.463):
            m.box((0, h, b), (3.531, .067, .069), COAL, 0)
        for i in range(10):
            a = -1.726+i*.344
            m.beam((a, 6.306+.157*(-1)**i, b),
                   (a+.344, 6.306-.157*(-1)**i, b), .049, WHITE)
        m.beam((x, 6.931, b), (1.447, 6.446, b), .031, IRON)
        m.beam((x, 6.935, b), (x, 6.432, b), .081, STEEL)
    for a in (-1.727, -.872, .013, .837, 1.726):
        m.box((a, 6.452, z), (.073, .079, .415), ZINC, 0)
    with m.slide((1.282, 0, 0), 6.2):
        a = .097
        m.box((a, 6.11, z), (.425, .157, .547), IRON)
        for d in SIDES:
            m.cyl((a, 6.114, z+.264*d), .124, .071, WHITE, 'z', 14)
            m.rod((a+d*.133, 6.057, z), (a+d*.107, 3.87, z), .014, COAL, 6)
        m.box((a, 3.815, z), (.324, .192, .261), IRON)
        m.rod((a, 3.724, z), (a, 3.541, z), .039, COAL)
        m.ring((a, 3.494, z), .099, .026, IRON, 'z', 12)
    # Prefabricated shell segments and glazed service core.
    x, z = .087, .357
    for y, bottom, top, height, t in [
            (.732, 1.013, .895, .386, IRON), (1.056, .864, .808, .294, WHITE),
            (1.382, .775, .687, .398, INK), (1.662, .778, .711, .211, SHELL),
            (2.164, .658, .569, .802, WHITE), (2.705, .608, .608, .313, COAL),
            (2.937, .676, .598, .183, SHELL), (3.572, .546, .431, 1.162, IRON),
            (4.211, .543, .543, .18, SHELL), (4.399, .446, .422, .198, COAL),
            (4.887, .439, .141, .818, WHITE), (5.38, .159, .078, .182, IRON),
            (5.686, .055, .018, .52, COAL)]:
        m.cyl((x, y, z), bottom, height, t, n=16, top=top)
    for c, s in _circle(12):
        for ya, yb, ra, rb, w, t in [
                (.571, 1.706, 1.119, .705, .106, SHELL),
                (1.772, 2.557, .654, .567, .042, STEEL),
                (3.025, 4.143, .552, .444, .062, WHITE)]:
            m.beam((x+c*ra, ya, z+s*ra), (x+c*rb, yb, z+s*rb), w, t)
        m.box((x+.598*c, 2.721, z+.598*s), (.048, .313, .048), ZINC, 0)
    _deck(m, x, 1.74, z, 1.012, 12)
    _deck(m, x, 3.047, z, .806, 10)
    _ladder(m, x, 1.44, .543, 2.078)
    _cabinet(m, 1.112, -1.241, 1.067, 1.106, .707, .664)


def recycler(m):
    """Twin-shaft shredder with open feed hopper and side-mounted dust extractor."""
    m.box((0, .346, 0), (3.51, .212, 3.395), COAL)
    for x in (-1.273, 1.273):
        for z in (-.671, .97):
            m.box((x, .56, z), (.415, .229, .429), ZINC)
            m.box((x, .994, z), (.276, .815, .263), IRON)
            m.beam((x, .682, z), (x*.512, 1.393, z), .109, STEEL)
    # Discharge tray, feed chute and inspection access.
    m.box((0, .549, .404), (1.952, .191, 2.615), IRON)
    for i in range(11):
        m.cyl((0, .726, -.63+i*.221), .099, 1.858, ZINC, 'x', 10)
    for d in SIDES:
        m.box((d*.964, .758, .431), (.071, .31, 2.582), SHELL)
        for i in range(3):
            m.box((.469*d, .902, .11+i*.593), (.672, .162, .363), STEEL)
            for side in SIDES:
                m.box((.469*d+.184*side, .986, .11+i*.593), (.049, .031, .379), COAL, 0)
    m.box((0, 1.398, .123), (2.979, .375, 2.096), SHELL)
    m.box((0, 1.601, .123), (2.782, .064, 2.017), INK)
    for d in SIDES:
        # Sloping steel sidewall stiffened by exterior ribs and a rolled lip.
        m.box((0, 1.847, .123+d*.967), (2.508, .738, .182), COAL)
        m.box((0, 2.493, .123+d*1.092), (2.539, .658, .13), SHELL, .014, (22*d, 0, 0))
        m.box((0, 2.809, .123+d*1.216), (2.811, .125, .162), INK)
        for i in range(6):
            x = -.99+.396*i
            m.beam((x, 2.161, .123+d*1.025), (x, 2.754, .123+d*1.272), .063, STEEL)
            m.cyl((x, 1.866, .123+d*1.072), .04, .057, ZINC, 'z', 6)
        m.box((1.273*d, 2.18, .123), (.234, 1.245, 2.449), SHELL)
        m.box((1.308*d, 2.803, .123), (.235, .133, 2.568), COAL)
        for j in range(10):
            m.box((1.395*d, 2.535, .123+(j-4.5)*.207), (.041, .169, .093), COAL, 0, (26, 0, 0))
        for dz in SIDES:
            m.box((1.395*d, 1.966, .123+dz*1.02), (.074, .718, .081), STEEL, 0)
        y, z = 1.981, .123+d*.398
        with m.spin((0, y, z), 'x', -76*d):
            m.cyl((0, y, z), .231, 2.553, IRON, 'x')
            for i in range(7):
                x = -.963+i*.294+.074*d
                m.cyl((x, y, z), .39, .137, STEEL, 'x', 12)
                for c, s in _circle(5, pi*i/9):
                    m.beam((x, y+.28*c, z+.28*s), (x, y+.459*c, z+.459*s), .122, WHITE)
        for side in SIDES:
            m.cyl((1.439*side, y, z), .358, .179, COAL, 'x', 18)
            m.cyl((1.547*side, y, z), .264, .086, ZINC, 'x', 16)
            m.cyl((1.604*side, y, z), .151, .092, IRON, 'x', 8)
    m.box((-.594, .931, -1.383), (2.273, .968, .632), STEEL)
    _stack(m, -1.41, -1.42, 1.409, 2.7, .266)
    _fan(m, .145, 1.415, -1.379, .277)
    _cabinet(m, 1.242, -1.381, .763, .932, .551, .451)
    _rail(m, (-1.602, .449, 1.592), (-1.602, .449, -.621), .473, 4)


def battery(m):
    """Grid buffer with three banks of cells, common bus and forced air cooling."""
    # Battery cabinets are intentionally open-fronted to expose the cell packs.
    for i in range(3):
        x = (i-1)*1.162
        h = 2.615 if i==1 else 2.298
        z = -.651
        m.box((x, .341, z), (1.109, .202, 1.803), COAL)
        m.box((x, h/2+.422, z), (1.081, h, 1.679), SHELL, .073)
        m.box((x, h/2+.422, z+.826), (.946, h-.224, .099), INK)
        for j in range(6):
            y = .583+(j+.5)*(h-.321)/6
            m.box((x, y, z+.929), (.858, .262, .205), STEEL)
            m.box((x, y, z+1.032), (.766, .211, .058), WHITE)
            for side in SIDES:
                m.box((x+side*.299, y, z+1.068), (.109, .075, .038), COAL, 0)
            m.box((x, y, z+1.064), (.217, .029, .016), IRON, 0)
        m.box((x, h+.447, z), (1.141, .132, 1.764), COAL)
        m.box((x, h+.554, z), (1.069, .101, 1.651), ZINC)
        _fan(m, x, h+.604, z+.284, .434, 126+i*23)
        for side in SIDES:
            a = x+.261*side
            m.cyl((a, h+.767, z-.452), .085, .33, IRON, n=12)
            for j in range(4):
                m.cyl((a, h+.676+j*.058, z-.452), .121, .033, WHITE, n=12)
            m.rod((a, h+.916, z-.452), (a, 3.88, z-.452), .049, COAL)
    for j in range(2):
        m.rod((j*1.162-.901, 3.88, -1.103), (j*1.162-.261, 3.88, -1.103), .068, STEEL)
    for side in SIDES:
        x = side*1.701
        for j in range(9):
            m.box((x, 1.586, -.005-.157*j), (.082, 1.703, .059), STEEL, 0)
        _transformer(m, 1.024*side, .24, 1.147, 1.019, 1.068, .78)
        for d in SIDES:
            a = side*1.024+d*.285
            m.pipe([(a, 1.61, 1.147), (a, 1.77, 1.147), (a, 1.77, .621),
                    (a, .352, .621), (a, .352, .205)], .047, COAL)
    _cabinet(m, 0, 1.236, .77, 1.508, .846)
    for d in SIDES:
        m.pipe([(1.423*d, 3.88, -1.103), (1.423*d, 3.88, -1.669),
                (1.423*d, .24, -1.669)], .056, IRON)
