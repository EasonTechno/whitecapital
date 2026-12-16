"""白都 · precision engineering, metrology and upper-air observatories.

Every article is drawn in its operating orientation with Y as the vertical.
The tools share catalogue items (housings, isolation mounts, reels, gauges).
All lengths are metres in miniature world space.
"""
from math import sin, cos, pi, sqrt, radians, degrees, atan2
from advanced import (
    INK, COAL, IRON, STEEL, ZINC, SHELL, WHITE, SIDES,
    _badge, _cabinet, _circle, _deck, _dial, _fan, _ladder, _rail, _vent,
)


def _bolt_circle(m, x, y, z, radius, number, axis='y', tone=IRON, size=.03):
    for c, s in _circle(number):
        if axis == 'x':
            p = (x, y+c*radius, z+s*radius)
        elif axis == 'z':
            p = (x+c*radius, y+s*radius, z)
        else:
            p = (x+c*radius, y, z+s*radius)
        m.cyl(p, size, size*1.6, tone, axis, 6)


def _bench(m, x, z, w, d, height):
    """Isolation pads, load frame and granite top. Height includes the base."""
    for sx in SIDES:
        for sz in SIDES:
            a, b = x+sx*(w/2-.239), z+sz*(d/2-.216)
            m.cyl((a, .305, b), .159, .13, INK, n=12)
            m.cyl((a, .391, b), .126, .081, STEEL, n=12)
            m.box((a, height+.009, b), (.082, .026, .082), SHELL, .008)
    m.box((x, .453, z), (w-.148, .094, d-.154), IRON)
    m.box((x, (height+.316)/2, z), (w-.178, height-.626, d-.191), SHELL, .053)
    m.box((x, height-.117, z), (w, .121, d), INK, .041)
    m.box((x, height-.031, z), (w-.085, .064, d-.082), STEEL)
    h = height-.699
    for side in SIDES:
        a, b = x+side*(w/2-.087), z+side*(d/2-.095)
        m.box((a, .52+h/2, z), (.036, h*.808, d*.694), IRON, .009)
        for i in range(8):
            m.box((a+side*.025, .52+h/2, z+d*.081*(i-3.5)),
                  (.03, h*.65, d*.044), ZINC, 0)
        for k in SIDES:
            m.box((x+k*.328*w, .52+h/2, b), (.029, h*.939, .027), IRON, 0)
        if h>.18:
            m.box((x, .52+h/2, b), (.512*w, h*.726, .028), ZINC, 0)
    if h>.189:
        _badge(m, x, .52+h/2, z+d*.5-.077, min(.562, h*1.62))


def _analyzer(m, x, z, base, height, width=1.217):
    """Oscilloscope on a tilting pedestal, trace and divisions in glass."""
    y = base+height
    m.cyl((x, base+.06, z), .192, .12, INK, n=12)
    m.cyl((x, base+height*.5, z), .076, height, STEEL, n=12)
    m.cyl((x, y, z), .146, .426, IRON, 'x', 12)
    m.box((x, y, z+.212), (width, .755, .293), SHELL, .069)
    m.box((x, y, z+.359), (width*.925, .669, .053), INK)
    m.box((x-.083*width, y, z+.39), (.673*width, .526, .015), COAL, 0)
    for i in range(9):
        m.box((x+width*(-.387+i*.075), y-.166, z+.401), (.01, .052, .012), STEEL, 0)
    pts = [(x+width*(-.396+i*.026), y+.017+.126*sin(i*.532), z+.405) for i in range(25)]
    for a, b in zip(pts, pts[1:]):
        m.beam(a, b, .018, WHITE)
    for i in range(3):
        m.cyl((x+.355*width, y-.183+i*.183, z+.401), .061, .054, ZINC, 'z', 10)
    for d in SIDES:
        m.box((x+d*.5*width, y, z+.22), (.035, .425, .107), IRON, .01)


def _railpair(m, x, y, z, length, spacing, axis='x'):
    """Tempered round linear ways with oil seals and four clamping blocks."""
    for d in SIDES:
        if axis=='x':
            c = (x, y, z+d*spacing*.5)
            along = (1, 0)
        else:
            c = (x+d*spacing*.5, y, z)
            along = (0, 1)
        m.cyl(c, .072, length, SHELL, axis, 12)
        for s in SIDES:
            a = c[0]+s*(length*.5-.109)*along[0]
            b = c[2]+s*(length*.5-.109)*along[1]
            m.box((a, y-.051, b), (.221, .306, .221), IRON)
            m.cyl((a, y+.098, b), .042, .057, WHITE, n=6)
            m.cyl((a-s*.122*along[0], y, b-s*.122*along[1]),
                  .102, .04, INK, axis, 12)


def _turntable(m, x, z, base, r):
    m.cyl((x, base+.093, z), r, .186, COAL, n=28, top=.901*r)
    m.cyl((x, base+.205, z), r*.86, .063, SHELL, n=28)
    m.cyl((x, base+.272, z), r*.76, .08, IRON, n=28)
    for i, (c, s) in enumerate(_circle(32)):
        m.box((x+c*r*.906, base+.178, z+s*r*.906),
              (.032, .095 if i%4==0 else .038, .035), ZINC, 0)
    m.cyl((x, base+.351, z), r*.921, .106, INK, n=28)
    m.cyl((x, base+.424, z), r*.896, .052, ZINC, n=28)


def _reel(m, x, y, z, r, depth, tone=SHELL, rim=INK):
    """Recessed carriage reel on the Z axis; printed radial index line."""
    m.cyl((x, y, z), r*.863, depth, STEEL, 'z', 24)
    for side in SIDES:
        m.cyl((x, y, z+side*depth*.5), r, .061, rim, 'z', 24)
    b = z+depth*.5
    m.cyl((x, y, b+.036), r*.909, .023, tone, 'z', 24)
    m.cyl((x, y, b+.054), r*.332, .069, IRON, 'z', 16)
    m.cyl((x, y, b+.107), r*.179, .067, ZINC, 'z', 8)
    for c, s in _circle(6):
        m.cyl((x+.635*r*c, y+.635*r*s, b+.056), r*.153, .022, rim, 'z', 10)
    m.box((x, y+.492*r, b+.061), (.038, .423*r, .021), rim, 0)


def _board(m, x, y, z, w, d):
    """Test substrate, leads, controller, passives and edge fingers."""
    m.box((x, y+.026, z), (w, .052, d), COAL, .012)
    m.box((x, y+.089, z), (w*.35, .092, d*.372), INK, .01)
    m.box((x, y+.137, z), (w*.279, .022, d*.256), STEEL, 0)
    for s in SIDES:
        for i in range(7):
            m.box((x+(i-3)*w*.042, y+.066, z+d*.227*s), (w*.016, .031, d*.11), WHITE, 0)
            m.box((x+w*.218*s, y+.066, z+(i-3)*d*.045), (w*.102, .031, d*.017), WHITE, 0)
        for i in range(3):
            m.box((x+w*.366*s, y+.089, z+(i-1)*d*.188), (w*.132, .083, d*.102), ZINC, .013)
    for i in range(12):
        m.box((x+w*.057*(i-5.5), y+.059, z+.43*d), (.027*w, .017, .132*d), STEEL, 0)


def dynbench(m):
    """Two dynamometer heads on a common datum, open rubber coupling at centre."""
    y, z = 1.827, .419
    _bench(m, 0, z, 3.615, 2.167, .95)
    for d in SIDES:
        x, r = d*1.03, .641 if d==1 else .738
        for a in SIDES:
            m.box((x, 1.034, z+a*.443), (1.256, .166, .302), COAL)
            m.box((x, 1.214, z+a*.443), (.825, .232, .197), STEEL)
            for s in SIDES:
                m.cyl((x+.522*s, 1.14, z+a*.443), .052, .062, ZINC, n=6)
        m.cyl((x, y, z), r*.924, 1.089, STEEL, 'x')
        if d<0:
            for i in range(10):
                m.cyl((x+(i-4.5)*.087, y, z), r, .047, SHELL, 'x')
        else:
            for c, s in _circle(18):
                m.box((x, y+c*r*.948, z+s*r*.948), (.887, .065, .075), SHELL, 0)
        for a in SIDES:
            m.cyl((x+.503*a, y, z), r, .103, COAL, 'x')
            m.cyl((x+.593*a, y, z), r*.903, .114, SHELL, 'x')
            m.cyl((x+.663*a, y, z), r*.521, .078, IRON, 'x')
            _bolt_circle(m, x+.653*a, y, z, r*.726, 10, 'x', COAL)
        m.box((x, y+r+.069, z), (.584, .257, .497), IRON)
        m.box((x, y+r+.216, z), (.614, .064, .528), WHITE)
        m.pipe([(x, y+r+.074, z-.198), (x, y+r+.074, -.381),
                (x, 2.181, -.983), (x, 1.019, -.983)], .052, COAL)
    with m.spin((0, y, z), 'x', 124):
        m.cyl((0, y, z), .157, .817, ZINC, 'x', 16)
        m.cyl((0, y, z), .276, .247, INK, 'x', 16)
        for s in SIDES:
            m.cyl((s*.171, y, z), .309, .112, SHELL, 'x', 20)
            _bolt_circle(m, s*.236, y, z, .244, 8, 'x', INK)
        for c, s in _circle(6):
            m.box((0, y+.28*c, z+.28*s), (.227, .059, .054), STEEL, .009)
    for d in SIDES:
        _cabinet(m, d*1.012, -1.179, 1.163, 1.33, .962)
        m.cyl((d*1.03, 1.637, -.983), .123, .173, IRON, n=12)
        m.cyl((d*1.03, 1.738, -.983), .091, .066, ZINC, n=8)
    _analyzer(m, 0, -1.42, .24, 2.993, 1.533)
    _rail(m, (-1.576, .94, 1.363), (1.576, .94, 1.363), .384, 6)


def transformer(m):
    """Vertical winding arbor with a traversing wire guide and supply bobbin."""
    x, z = -.57, -.033
    _turntable(m, x, z, .24, 1.173)
    with m.spin((x, .71, z), 'y', -39):
        m.cyl((x, .774, z), 1.029, .169, SHELL, n=32)
        m.cyl((x, 1.784, z), .841, 1.89, IRON, n=32)
        for i in range(24):
            m.cyl((x, .897+i*.078, z), .866, .049, STEEL if i%6 else WHITE, n=32)
        m.cyl((x, 2.782, z), 1.019, .142, WHITE, n=32)
        m.cyl((x, 2.87, z), .74, .061, COAL)
        m.cyl((x, 2.973, z), .379, .165, ZINC, n=12)
        m.cyl((x, 3.134, z), .194, .171, IRON, n=8)
        for c, s in _circle(8):
            m.beam((x+.354*c, 2.907, z+.354*s), (x+.915*c, 2.907, z+.915*s), .091, SHELL)
            m.box((x+.868*c, 1.781, z+.868*s), (.068, 1.914, .073), COAL, .012)
            m.cyl((x+.887*c, 2.971, z+.887*s), .061, .128, INK, n=8)
        _bolt_circle(m, x, 3.067, z, .305, 8, 'y', IRON)
    # The draw point follows the pitch screw. Fixed feed eye below the traveller.
    a, b = 1.154, -.865
    _turntable(m, a, b, .24, .551)
    with m.spin((a, .72, b), 'y', 96):
        m.cyl((a, 1.302, b), .423, 1.226, STEEL)
        for i in range(13):
            m.cyl((a, .811+i*.083, b), .446, .047, ZINC)
        for h in (.764, 1.864):
            m.cyl((a, h, b), .543, .084, COAL)
        m.cyl((a, 1.954, b), .301, .08, WHITE, n=12)
        _bolt_circle(m, a, 1.993, b, .207, 6, 'y', COAL)
    m.box((1.084, .431, .148), (1.031, .382, .706), IRON)
    for px in (.751, 1.42):
        m.cyl((px, 1.809, .18), .077, 2.468, ZINC, n=14)
    m.box((1.084, 3.073, .171), (.992, .225, .453), SHELL)
    m.cyl((1.08, 1.781, .184), .098, 2.43, IRON, n=12)
    for i in range(18):
        m.cyl((1.08, .774+i*.115, .184), .121, .052, STEEL, n=12)
    with m.slide((0, 1.476, 0), 4.7):
        m.box((1.071, 1.093, .175), (.956, .316, .395), COAL)
        m.box((.951, 1.087, .458), (1.247, .119, .24), SHELL)
        for px in (.443, .891, 1.371):
            m.cyl((px, 1.181, .522), .095, .127, INK, n=12)
        m.rod((.428, 1.201, .611), (-.002, 1.201, .611), .018, WHITE)
    _cabinet(m, 1.141, 1.211, 1.101, .987, .822)
    _dial(m, 1.073, .421, .493, .145)
    for px in (.766, 1.39):
        m.cyl((px, 1.277, 1.187), .136, .115, COAL, n=14)
        m.cyl((px, 1.347, 1.187), .093, .071, STEEL, n=10)
    m.box((1.526, 1.951, .166), (.081, 2.087, .187), IRON, .009)
    for i in range(14):
        m.box((1.571, .991+i*.145, .166), (.017, .026, .145 if i%4==0 else .073), ZINC, 0)
    _rail(m, (-1.654, .24, -1.492), (.502, .24, -1.492), .429, 5)


def porcelain(m):
    """Rotating porcelain blank with individually profiled rain sheds."""
    x, z = -.458, .01
    _turntable(m, x, z, .24, 1.267)
    m.cyl((x, .796, z), .707, .212, IRON)
    with m.spin((x, .931, z), 'y', 42):
        m.cyl((x, .935, z), .654, .115, WHITE)
        _bolt_circle(m, x, 1.002, z, .545, 12)
        m.cyl((x, 2.369, z), .334, 2.874, ZINC)
        for i in range(8):
            y = 1.148+i*.316
            r = .842 if i%2==0 else .706
            m.cyl((x, y-.041, z), .489, .082, IRON, n=28, top=r)
            m.cyl((x, y+.018, z), r, .055, WHITE, n=28)
            m.cyl((x, y+.123, z), r, .164, WHITE, n=28, top=.354)
        m.cyl((x, 3.713, z), .431, .214, COAL)
        for c, s in _circle(6):
            m.box((x+.435*c, 3.713, z+.435*s), (.092, .158, .093), STEEL)
    m.cyl((x, 3.851, z), .243, .118, STEEL)
    m.cyl((x, 4.062, z), .159, .327, INK)
    # Crosshead carries the spring-loaded centre.
    m.box((x, 4.348, -.548), (.721, .354, 1.997), SHELL, .063)
    m.cyl((x, 4.607, z), .251, .192, COAL)
    m.cyl((x, 4.741, z), .154, .107, ZINC, n=8)
    _badge(m, x, 4.351, .446)
    for dx in SIDES:
        a = x+dx*.256
        m.cyl((a, 2.259, -1.412), .094, 3.934, STEEL, n=14)
        m.cyl((a, .387, -1.412), .163, .294, COAL, n=14)
        m.cyl((a, 4.094, -1.412), .151, .175, IRON, n=14)
    m.box((1.269, .412, .152), (.707, .344, 1.553), COAL)
    for b in (-.396, .702):
        m.cyl((1.261, 2.191, b), .079, 3.298, STEEL, n=12)
        m.cyl((1.261, .672, b), .123, .219, ZINC, n=12)
    m.box((1.264, 3.866, .156), (.573, .233, 1.466), IRON)
    m.cyl((1.261, 2.143, .155), .119, 3.166, ZINC, n=14)
    for i in range(21):
        m.cyl((1.261, .779+i*.139, .155), .14, .047, COAL, n=12)
    with m.slide((0, 2.174, 0), 5.3):
        m.box((1.221, 1.167, .149), (.609, .455, 1.354), WHITE)
        m.box((.687, 1.149, .013), (.547, .195, .298), IRON)
        m.cyl((.534, 1.138, .01), .139, .289, ZINC, n=14)
        for b in (-.354, .465):
            _bolt_circle(m, 1.222, 1.395, b, .153, 6, size=.035)
    _cabinet(m, 1.137, -1.189, 1.203, 1.413, .727)
    _cabinet(m, 1.148, 1.355, .918, .839, .673)
    _fan(m, 1.161, 1.651, -1.187, .286)
    _rail(m, (-1.403, .24, 1.464), (.431, .24, 1.464), .454, 5)
    # Porcelain slip drips into a perforated annular sump.
    for c, s in _circle(24):
        m.box((x+.871*c, .696, z+.871*s), (.103, .019, .083), COAL, 0)
    _bolt_circle(m, x, 4.697, z, .207, 8, size=.027)
    m.pipe([(.698, 1.613, -1.198), (.698, 2.297, -1.198),
            (.131, 2.297, -1.198), (.131, .24, -1.198)], .051, STEEL)


def capacitor(m):
    """Twin dielectric film payoffs feeding a compact take-up mandrel."""
    _bench(m, 0, -.15, 3.571, 2.012, .957)
    m.box((0, 2.174, -.613), (3.317, 2.511, .471), SHELL, .133)
    m.box((0, 2.227, -.372), (3.127, 2.272, .059), STEEL)
    for d in SIDES:
        m.box((d*1.649, 2.167, -.612), (.088, 1.984, .28), COAL)
        for j in range(9):
            m.box((d*1.693, 1.374+j*.19, -.611), (.034, .07, .245), ZINC, 0)
        m.cyl((d*.834, 2.707, -.893), .371, .434, IRON, 'z')
        m.cyl((d*.834, 2.707, -1.312), .269, .491, STEEL, 'z', 16)
        for j in range(5):
            m.cyl((d*.834, 2.707, -1.112-j*.106), .311, .089,
                  COAL if j==4 else ZINC, 'z', 16)
    for x, y, r, speed in [(-.837, 2.7, .709, 43), (.837, 2.7, .709, -43),
                             (0, 1.526, .425, 92)]:
        m.cyl((x, y, -.27), r*.759, .208, COAL, 'z')
        m.cyl((x, y, .081), r*.256, .627, ZINC, 'z')
        with m.spin((x, y, .296), 'z', speed):
            _reel(m, x, y, .296, r, .681, WHITE if x else COAL, INK if x else SHELL)
    for side in SIDES:
        for px, py in [(1.318, 1.792), (.765, 1.434), (.443, 1.964)]:
            x = side*px
            m.cyl((x, py, .148), .104, 1.018, SHELL, 'z', 14)
            m.cyl((x, py, .678), .129, .054, COAL, 'z', 14)
            m.cyl((x, py, .724), .062, .056, STEEL, 'z', 8)
        for ax, ay, bx, by in [(1.438, 2.897, 1.413, 1.765),
                               (1.413, 1.765, .801, 1.338),
                               (.691, 1.376, .348, 1.893)]:
            m.beam((ax*side, ay, .299), (bx*side, by, .299), .03, WHITE, .427)
    _cabinet(m, .932, 1.336, 1.203, .673, .765)
    # Finished cans arranged on a delivery tray.
    m.box((-.837, .319, 1.331), (1.643, .158, .791), IRON)
    for i in range(5):
        x = -1.443+.299*i
        m.cyl((x, .633, 1.307), .136, .475, SHELL, n=12)
        m.cyl((x, .843, 1.307), .141, .064, COAL, n=12)
        for d in SIDES:
            m.cyl((x+d*.066, .931, 1.307), .019, .145, ZINC, n=6)
    _badge(m, 0, 3.191, -.34, .511)
    _dial(m, 0, 2.164, -.344, .164)
    for side in SIDES:
        m.box((side*1.198, 1.029, .121), (.639, .149, .807), INK)
        for j in range(6):
            m.box((side*1.198, 1.109, -.151+j*.115), (.51, .018, .059),
                  ZINC, 0)
        for j in range(5):
            m.cyl((side*1.578, 1.251+j*.481, -.384), .035, .059, IRON, 'z', 6)


def spotweld(m):
    """Deep-throat press with opposed tips and twin flexible current shunts."""
    _bench(m, 0, -.621, 2.369, 2.069, .994)
    m.box((0, 2.385, -1.086), (1.411, 2.932, 1.103), SHELL, .115)
    m.box((0, 3.835, -.213), (1.359, .654, 2.786), WHITE, .102)
    m.box((0, 3.447, -.183), (1.109, .156, 2.432), COAL)
    _badge(m, 0, 3.821, 1.177, .83)
    for d in SIDES:
        m.box((d*.713, 2.275, -1.068), (.045, 2.095, .818), IRON)
        for i in range(12):
            m.box((d*.746, 1.498+i*.137, -1.07), (.051, .066, .71), ZINC, 0)
        m.beam((d*.521, 2.38, -.794), (d*.521, 3.648, .486), .191, STEEL)
        m.pipe([(d*.652, 2.096, -1.025), (d*1.028, 2.096, -1.025),
                (d*1.111, 2.56, -.018), (d*.922, 3.201, .712),
                (d*.279, 3.201, .712)], .112, INK)
        for b in (-1.192, -.693, -.208, .277, .762):
            m.cyl((d*.686, 3.86, b), .06, .082, IRON, 'x', 6)
    for h, r, length, tone in [
            (4.224, .436, .152, COAL), (4.468, .314, .359, SHELL),
            (4.691, .367, .107, STEEL), (4.781, .141, .11, IRON),
            (3.252, .402, .296, ZINC), (3.024, .324, .214, IRON)]:
        m.cyl((0, h, .723), r, length, tone)
    _bolt_circle(m, 0, 4.303, .723, .376, 10)
    with m.slide((0, -.429, 0), 1.92):
        m.cyl((0, 2.871, .723), .191, 1.191, ZINC)
        m.cyl((0, 2.359, .723), .24, .198, COAL)
        m.cyl((0, 2.186, .723), .056, .166, STEEL, top=.204)
    m.box((0, 1.194, -.044), (1.165, .45, 2.091), IRON)
    m.cyl((0, 1.425, .723), .314, .165, COAL)
    m.cyl((0, 1.574, .723), .184, .157, ZINC, top=.069)
    for d in SIDES:
        m.box((d*.956, .413, .723), (.504, .346, .93), COAL)
        m.box((d*.956, .886, .723), (.323, .686, .486), ZINC)
        m.box((d*.956, 1.264, .723), (.722, .111, .928), IRON)
        for i in range(4):
            x = d*(.529+i*.229)
            m.cyl((x, 1.536, .723), .099, .841, STEEL, 'z', 14)
            for s in SIDES:
                m.box((x, 1.419, .723+s*.436), (.128, .303, .091), COAL)
        m.box((d*.647, 1.645, .723), (1.516, .041, .707), SHELL)
    _cabinet(m, 1.429, -1.007, .661, 1.458, 1.187)
    _dial(m, 1.424, 1.123, -.419, .188)
    _cabinet(m, -1.421, -1.005, .635, 1.021, 1.193)
    for d in SIDES:
        for j in range(8):
            m.box((d*.493, 4.158, -.617+.164*j), (.026, .031, .077), STEEL, 0)
    _rail(m, (-1.43, .24, 1.49), (1.43, .24, 1.49), .44, 6)
    _bolt_circle(m, 0, 4.754, .723, .268, 8, size=.034)


def puller(m):
    """Seed chuck pulling a faceted boule vertically from the induction vessel."""
    x, z = -.286, -.174
    m.cyl((x, .446, z), 1.187, .412, COAL, n=32, top=1.061)
    m.cyl((x, 1.166, z), 1.036, 1.077, SHELL, n=32)
    for y, r, h, tone in [(.698, 1.104, .125, IRON), (1.131, 1.058, .056, STEEL),
                           (1.609, 1.092, .143, INK), (1.743, 1.183, .134, ZINC),
                           (1.861, .942, .112, IRON), (1.928, .756, .078, INK)]:
        m.cyl((x, y, z), r, h, tone, n=32)
    _bolt_circle(m, x, 1.819, z, 1.078, 20)
    for dx in SIDES:
        a = x+dx*1.22
        m.box((a, .386, z), (.401, .292, .673), IRON)
        m.box((a, 2.959, z), (.199, 5.013, .359), WHITE)
        m.box((a, 2.974, z+.174), (.111, 4.842, .064), INK)
        for j in range(13):
            m.box((a, 2.233+j*.198, z+.214), (.093 if j%3==0 else .045, .025, .018), WHITE, 0)
        m.box((a, 5.271, z), (.288, .213, .46), STEEL)
        m.beam((a, 4.509, z), (x+dx*.527, 5.441, z), .112, IRON)
    m.box((x, 5.481, z), (2.867, .249, .591), COAL)
    m.cyl((x, 5.653, z), .386, .127, ZINC)
    m.cyl((x, 5.803, z), .242, .186, IRON, n=12)
    _bolt_circle(m, x, 5.723, z, .312, 10)
    m.cyl((x, 5.095, z), .334, .599, SHELL)
    for j in range(6):
        m.cyl((x, 4.896+j*.072, z), .36, .036, STEEL)
    with m.slide((0, .538, 0), 7):
        m.cyl((x, 4.26, z), .091, 1.313, IRON, n=16)
        m.cyl((x, 3.74, z), .228, .204, ZINC)
        m.cyl((x, 3.587, z), .164, .137, COAL, n=8)
        m.cyl((x, 3.319, z), .469, .424, STEEL, n=12, top=.102)
        m.cyl((x, 2.298, z), .469, 1.622, COAL, n=12)
        for i, (c, s) in enumerate(_circle(12)):
            m.box((x+.466*c, 2.337, z+.466*s), (.028, 1.546, .034),
                  WHITE if i%3==0 else STEEL, 0)
    # Gas isolation manifold, sight glass and cabinet cooling fan.
    _cabinet(m, 1.325, 1.055, .923, 1.198, 1.085)
    _fan(m, 1.325, 1.438, 1.055, .337)
    for i in range(2):
        z0 = -1.48+.317*i
        m.pipe([(.256, 1.219, -.927), (.856, 1.219, z0),
                (1.411, 1.219, z0), (1.411, .24, z0)], .072, STEEL)
        m.cyl((1.411, .591, z0), .124, .22, IRON, n=10)
    _dial(m, x, 1.327, z+1.029, .18)
    _rail(m, (-1.708, .24, 1.314), (.469, .24, 1.314), .526, 5)
    # Outer water jacket divided into removable inspection plates.
    for i, (c, s) in enumerate(_circle(16)):
        m.box((x+1.043*c, .956, z+1.043*s), (.039, .223, .256),
              IRON if i%2 else STEEL, .01, (0, -22.5*i, 0))
        m.box((x+1.062*c, .956, z+1.062*s), (.039, .046, .18),
              ZINC, 0, (0, -22.5*i, 0))
    for d in SIDES:
        a = x+d*1.22
        for j in range(6):
            m.box((a, 2.065+.423*j, z-.182), (.235, .053, .054), IRON, 0)
        m.pipe([(a, 1.829, z), (a, 1.829, z-.449), (a, 5.433, z-.449),
                (a, 5.433, z-.256)], .039, STEEL)
    _bolt_circle(m, x, .647, z, 1.055, 16, size=.028)
    _badge(m, x, 5.494, z+.294, .469)


def wiresaw(m):
    """A silicon boule descends onto a multi-wire web between two grooved rolls."""
    _bench(m, 0, 0, 3.621, 3.248, .941)
    for d in SIDES:
        x = 1.138*d
        m.cyl((x, 1.444, 0), .348, 2.754, IRON, 'z', 24)
        for j in range(17):
            m.cyl((x, 1.444, -.96+j*.12), .372, .064, STEEL, 'z', 16)
        for side in SIDES:
            z = 1.215*side
            m.box((x, 1.205, z), (.768, .533, .248), SHELL)
            m.cyl((x, 1.444, z), .427, .251, WHITE, 'z', 20)
            m.cyl((x, 1.444, side*1.358), .318, .057, INK, 'z', 20)
            _bolt_circle(m, x, 1.444, side*1.391, .251, 8, 'z', ZINC, .028)
        with m.spin((x, 1.444, 0), 'z', 87):
            m.cyl((x, 1.444, 1.437), .181, .134, ZINC, 'z', 12)
            m.box((x, 1.444, 1.515), (.259, .044, .024), INK, 0)
    for i in range(16):
        z = -.9+i*.12
        for y in (1.089, 1.799):
            m.rod((-1.136, y, z), (1.136, y, z), .012, INK, 6)
    for d in SIDES:
        z = d*1.352
        m.box((0, 2.337, z), (.483, 2.797, .324), IRON)
        m.box((0, 2.387, z+.161*d), (.306, 2.514, .048), SHELL)
        for i in range(12):
            m.box((0, 1.258+i*.205, z+.19*d),
                  (.211 if i%3==0 else .098, .024, .014), COAL, 0)
        m.box((0, 3.737, z), (.693, .237, .455), COAL)
    m.box((0, 3.925, 0), (.714, .196, 3.258), SHELL, .048)
    m.cyl((0, 4.088, 0), .303, .163, IRON, n=16)
    _bolt_circle(m, 0, 4.175, 0, .202, 6)
    with m.slide((0, -.293, 0), 3.81):
        m.cyl((0, 3.623, 0), .171, .835, STEEL, n=16)
        m.box((0, 3.203, 0), (.637, .255, 2.465), INK)
        m.box((0, 2.989, 0), (.467, .238, 1.982), ZINC)
        m.cyl((0, 2.436, 0), .532, 1.986, COAL, 'z', 32)
        for i in range(11):
            m.cyl((0, 2.436, -.911+i*.1822), .54, .026, STEEL, 'z', 24)
    for d in SIDES:
        m.pipe([(d*.249, 3.93, -.921), (d*1.498, 3.93, -.921),
                (d*1.498, 2.224, -.921), (d*.81, 2.224, -.921)], .059, STEEL)
        m.cyl((d*.811, 2.224, 0), .093, 2.016, COAL, 'z', 12)
        for j in range(7):
            m.cyl((d*.811, 2.103, -.84+j*.28), .036, .116, ZINC, n=8, top=.068)


def lapping(m):
    """Three planetary polishing carriers and overhead slurry dosing arm."""
    x, z = -.037, .122
    m.cyl((x, .356, z), 1.604, .232, INK, n=36)
    m.cyl((x, .907, z), 1.472, .892, WHITE, n=36)
    m.cyl((x, 1.301, z), 1.539, .151, IRON, n=36)
    for i, (c, s) in enumerate(_circle(24)):
        m.box((x+1.472*c, .879, z+1.472*s), (.057, .561, .191), STEEL, .016,
              (0, -i*15, 0))
    m.cyl((x, 1.425, z), 1.59, .15, COAL, n=36)
    m.ring((x, 1.536, z), 1.547, .051, ZINC, n=36)
    with m.spin((x, 1.543, z), 'y', 26):
        m.cyl((x, 1.533, z), 1.447, .091, IRON, n=36)
        for r in (.619, .909, 1.21):
            m.ring((x, 1.575, z), r, .016, STEEL, n=36)
        for c, s in _circle(18):
            m.beam((x+c*.273, 1.578, z+s*.273),
                   (x+c*1.423, 1.578, z+s*1.423), .019, INK)
    m.cyl((x, 1.898, z), .218, .731, INK, n=16)
    m.cyl((x, 2.243, z), .324, .186, WHITE, n=16)
    _bolt_circle(m, x, 2.342, z, .235, 8)
    for c, s in _circle(3, pi/12):
        a, b = x+.856*c, z+.856*s
        m.cyl((a, 1.683, b), .519, .187, SHELL)
        m.cyl((a, 1.817, b), .447, .127, COAL)
        m.cyl((a, 1.903, b), .391, .065, ZINC)
        m.cyl((a, 2.096, b), .149, .356, STEEL)
        m.cyl((a, 2.272, b), .224, .132, WHITE, n=16)
        m.beam((x, 2.192, z), (a, 2.192, b), .176, SHELL)
        _bolt_circle(m, a, 1.951, b, .302, 8)
        for j, (p, q) in enumerate(_circle(10)):
            m.box((a+.45*p, 1.816, b+.45*q), (.044, .129, .051), IRON, 0)
    # Elevated reservoir and twin flexible delivery tubes.
    m.box((-.096, .416, -1.579), (.584, .352, .38), COAL)
    m.cyl((-.096, 1.983, -1.579), .124, 2.901, ZINC, n=12)
    m.box((-.096, 3.072, -1.291), (.385, .187, .826), IRON)
    m.cyl((-.096, 3.214, -.971), .394, .225, STEEL)
    m.cyl((-.096, 3.561, -.971), .388, .514, SHELL, top=.486)
    m.cyl((-.096, 3.857, -.971), .521, .088, COAL)
    m.cyl((-.096, 3.924, -.971), .292, .063, ZINC)
    for s in SIDES:
        m.pipe([(-.096+.268*s, 3.183, -.971), (s*.692, 3.183, -.971),
                (s*.692, 3.183, -.37), (s*.692, 2.741, -.37)], .043, IRON)
        m.cyl((s*.692, 2.659, -.37), .034, .233, COAL, top=.091, n=12)
    _dial(m, -.036, .916, 1.581, .201)
    _cabinet(m, 1.34, -1.347, .813, 1.133, .788)
    _cabinet(m, -1.348, -1.347, .798, 1.133, .788)
    _bolt_circle(m, -.096, 3.909, -.971, .398, 12)
    for side in SIDES:
        a = 1.346*side
        m.pipe([(a, 1.356, -1.342), (a, 1.836, -1.342),
                (side*.711, 1.836, -1.342), (side*.711, 1.405, -1.342)], .047, IRON)
        m.cyl((a, 1.435, -1.342), .093, .133, STEEL, n=12)


def stepper(m):
    """Folded illumination path, mask gate, reduction column and scanning chuck."""
    x, z = -.131, .362
    _bench(m, 0, 0, 3.551, 3.449, 1.201)
    _railpair(m, x, 1.395, z, 3.008, 1.282)
    with m.slide((1.156, 0, 0), 4.04):
        a = x-.578
        m.box((a, 1.501, z), (1.304, .207, 1.539), COAL)
        m.cyl((a, 1.671, z), .639, .145, WHITE)
        m.cyl((a, 1.764, z), .603, .057, INK, n=32)
        for j in range(-4, 5):
            d = j*.127
            length = 2*sqrt(.594**2-d*d)
            m.box((a+d, 1.797, z), (.021, .013, length), STEEL, 0)
            m.box((a, 1.8, z+d), (length, .013, .021), ZINC, 0)
    # Vibration-isolated U-shaped optical bench with light-tight baffles.
    m.box((0, 2.698, -1.221), (2.917, 3.02, .689), INK, .053)
    for s in SIDES:
        a = s*1.191
        m.box((a, 2.826, -1.016), (.551, 3.281, .849), WHITE, .064)
        for j in range(11):
            m.box((a, 1.579+j*.247, -.57), (.336, .126, .072), IRON, .01)
        m.box((s*1.476, 2.831, -1.007), (.073, 2.761, .601), STEEL)
        for j in range(8):
            m.box((s*1.523, 1.757+j*.301, -1.004), (.041, .089, .414), COAL, 0)
    m.box((x, 4.283, -.309), (1.563, .414, 2.059), STEEL)
    m.box((0, 4.518, -1.084), (3.01, .249, .975), SHELL)
    for y, r, h, tone in [
            (2.071, .268, .129, INK), (2.205, .302, .154, ZINC),
            (2.391, .451, .229, COAL), (2.711, .535, .424, WHITE),
            (3.019, .634, .218, IRON), (3.208, .512, .168, SHELL),
            (3.354, .596, .148, INK), (3.929, .455, .441, ZINC),
            (4.563, .614, .261, WHITE), (4.756, .522, .133, COAL),
            (4.921, .441, .211, ZINC), (5.076, .319, .111, IRON)]:
        m.cyl((x, y, z), r, h, tone, n=28)
    _bolt_circle(m, x, 3.136, z, .563, 12)
    _bolt_circle(m, x, 4.696, z, .571, 12)
    for d in SIDES:
        m.pipe([(d*1.026, 4.591, -1.141), (d*1.026, 4.949, -1.141),
                (d*1.026, 4.949, .362), (x+.391*d, 4.949, .362)], .085, IRON)
        m.cyl((d*1.026, 4.711, -1.141), .132, .087, COAL, n=14)
    m.box((x, 3.563, z), (1.557, .327, 1.437), SHELL, .067)
    m.box((x, 3.564, 1.077), (1.207, .182, .057), INK)
    for i in range(9):
        m.box((x+(i-4)*.109, 3.561, 1.112), (.072, .113, .015), ZINC, 0)
    # Vertical strip illuminators on the hood, shallow cassette trays at rear.
    for j in range(8):
        m.box((.231, 1.629+j*.286, -.853), (1.233, .095, .066), STEEL, .012)
        m.box((.231, 1.682+j*.286, -.794), (.981, .034, .212), ZINC, 0)
    for d in SIDES:
        for i in range(6):
            m.box((d*.478, 4.528, -1.583+i*.122), (.599, .265, .039), IRON, 0)
        m.box((x+d*.799, 3.568, .296), (.084, .251, .977), COAL)
        for j in range(6):
            m.cyl((x+d*.844, 3.561, -.081+j*.152), .032, .058, ZINC, 'x', 6)
        for j in range(8):
            m.box((d*1.652, 1.211, -.444+j*.215), (.125, .021, .07),
                  INK, 0, (0, 25, 0))
    _bolt_circle(m, x, 5.141, z, .229, 8, size=.025)


def bonder(m):
    """Stereo inspection head and capillary above a raised wire-bonded die."""
    _bench(m, 0, .101, 3.453, 3.076, 1.044)
    m.box((0, 1.186, .539), (2.454, .285, 1.641), IRON)
    m.box((0, 1.363, .539), (2.164, .106, 1.56), WHITE)
    m.box((0, 1.457, .539), (1.939, .118, 1.392), COAL)
    m.box((0, 1.593, .539), (.772, .163, .658), INK)
    m.box((0, 1.687, .539), (.637, .047, .516), STEEL)
    for side in SIDES:
        for i in range(8):
            z = .539+(i-3.5)*.133
            m.box((side*.812, 1.54, z), (.387, .051, .065), ZINC, .008)
            p = (side*.354, 1.667, .539+(z-.539)*.606)
            q = (side*.484, 1.807, .539+(z-.539)*.861)
            r = (side*.682, 1.559, z)
            m.rod(p, q, .014, WHITE, 6)
            m.rod(q, r, .014, WHITE, 6)
    m.box((0, 2.351, -.971), (1.172, 2.671, .648), SHELL, .094)
    m.box((0, 3.552, -.387), (1.259, .594, 1.969), IRON, .094)
    for s in SIDES:
        m.cyl((s*.626, 3.481, -.632), .24, .326, WHITE, 'x', 18)
        m.cyl((s*.798, 3.481, -.632), .147, .087, INK, 'x', 16)
        # Twin oculars diverge from the microscope head.
        a = (s*.201, 3.513, .241)
        b = (s*.491, 4.397, .966)
        u = tuple((3*p+q)*.25 for p, q in zip(a, b))
        v = tuple((p+5*q)/6 for p, q in zip(a, b))
        m.rod(a, b, .165, COAL, 16)
        m.rod(u, v, .188, WHITE, 16)
        m.rod(v, b, .214, INK, 16)
        m.rod(b, (s*.506, 4.443, 1.005), .166, STEEL, 16)
        m.rod((s*.506, 4.443, 1.005), (s*.51, 4.46, 1.019), .113, INK, 16)
    m.cyl((0, 3.332, .241), .474, .531, WHITE)
    m.cyl((0, 2.971, .241), .363, .226, INK)
    m.cyl((0, 2.803, .241), .302, .144, ZINC)
    _bolt_circle(m, 0, 2.739, .241, .219, 10)
    m.box((1.173, 1.931, -.728), (.326, 1.798, .389), IRON)
    m.cyl((1.171, 2.871, -.342), .187, .731, ZINC, 'z')
    with m.spin((1.171, 2.871, -.109), 'z', 38):
        _reel(m, 1.171, 2.871, -.109, .503, .438)
    m.box((1.163, 2.225, -.079), (.494, .289, 1.382), WHITE)
    m.box((1.061, 2.286, .529), (.531, .493, .326), COAL)
    with m.slide((0, -.218, 0), 1.563):
        m.box((.722, 2.304, .534), (.865, .126, .139), ZINC)
        m.cyl((.319, 2.289, .534), .125, .296, IRON, n=12)
        m.cyl((.319, 2.026, .534), .02, .248, WHITE, n=12, top=.093)
    m.rod((1.565, 2.705, -.109), (1.286, 2.434, .479), .014, STEEL, 6)
    _cabinet(m, -1.112, -.731, .863, .991, 1.136, 1.044)
    _dial(m, -1.112, 1.611, -.162, .133)
    _fan(m, -1.112, 2.033, -.736, .342)
    _badge(m, 1.123, 2.219, .693, .416)
    for d in SIDES:
        _bolt_circle(m, .791*d, 3.481, -.632, .197, 8, 'x', INK, .024)
        for j in range(8):
            m.box((d*.517, 3.855, -.989+j*.139), (.105, .035, .066), ZINC, 0)
        m.pipe([(d*.44, 3.404, -1.202), (d*.44, 3.404, -1.558),
                (d*.44, 1.481, -1.558), (d*.44, 1.481, -1.241)], .061, INK)


def pickplace(m):
    """Seven feeder tracks and a travelling vacuum pickup turret."""
    _bench(m, 0, -.053, 3.604, 3.493, 1.035)
    m.box((0, 1.127, -.361), (3.333, .182, 1.349), IRON)
    _board(m, 0, 1.214, -.35, 1.944, 1.126)
    for i in range(7):
        x = (i-3)*.392
        m.box((x, 1.183, .923), (.323, .311, 1.063), COAL)
        m.box((x, 1.359, .779), (.219, .071, .783), ZINC)
        for j in range(4):
            m.box((x, 1.391, .483+.161*j), (.123, .047, .096), INK, 0)
        m.cyl((x, 1.468, 1.316), .284, .193, STEEL, 'x', 16)
        for s in SIDES:
            m.cyl((x+s*.122, 1.468, 1.316), .33, .064, WHITE, 'x', 20)
            m.cyl((x+s*.163, 1.468, 1.316), .134, .043, IRON, 'x', 10)
    m.cyl((0, 1.468, 1.316), .055, 3.167, INK, 'x', 12)
    for s in SIDES:
        a = s*1.508
        m.box((a, 1.953, -.623), (.393, 1.855, 1.668), SHELL, .081)
        m.box((a, 2.891, -.623), (.442, .115, 1.759), INK)
        m.box((a, 1.212, 1.322), (.203, .409, .315), IRON)
        m.cyl((a, 1.468, 1.316), .153, .183, IRON, 'x', 12)
        _vent(m, a, 2.023, .213, .252, .718, 9)
        m.box((s*1.711, 2.041, -.622), (.023, 1.333, 1.257), ZINC, 0)
        for j in range(9):
            m.box((s*1.73, 2.058, -1.121+j*.126), (.025, .65, .071), IRON, 0)
    _railpair(m, 0, 3.106, -.621, 3.246, .827)
    m.box((0, 2.812, -1.109), (3.261, .346, .356), IRON)
    for i in range(16):
        m.box((-.994+.132*i, 2.807, -.931), (.027, .194 if i%4==0 else .082, .033), WHITE, 0)
    with m.slide((1.769, 0, 0), 3.18):
        x = -.884
        m.box((x, 3.128, -.61), (.735, .323, 1.105), WHITE)
        m.box((x, 2.649, -.359), (.462, .713, .448), COAL)
        m.cyl((x, 2.319, -.359), .369, .268, ZINC)
        m.cyl((x, 2.112, -.359), .398, .188, IRON)
        m.cyl((x, 2.008, -.359), .453, .082, SHELL)
        for c, s in _circle(8):
            a, b = x+.338*c, -.359+.338*s
            m.cyl((a, 1.856, b), .065, .257, COAL, n=8)
            m.cyl((a, 1.657, b), .029, .154, STEEL, n=8)
        _badge(m, x, 3.141, -.058, .522)


def reflow(m):
    """Four insulated zones, recirculation fans and a moving PCB carrier."""
    for x in (-1.434, 0, 1.434):
        m.box((x, .389, .059), (.498, .298, 1.936), COAL)
        m.box((x, .769, .059), (.324, .583, 1.471), SHELL)
        _vent(m, x, .779, .795, .208, .35, 5)
    m.box((0, 1.12, .04), (3.691, .199, 2.094), IRON)
    m.box((0, 1.266, .034), (3.672, .121, 1.388), INK)
    for z in (-.702, .778):
        m.box((0, 1.276, z), (3.692, .139, .123), STEEL)
        for i in range(19):
            m.cyl((-1.674+i*.186, 1.35, z), .036, .038, SHELL, n=8)
    with m.slide((2.643, 0, 0), 5.161):
        _board(m, -1.321, 1.326, .036, .889, 1.017)
    for i in range(4):
        x = (i-1.5)*.64
        for s in SIDES:
            z = .04+.924*s
            m.box((x, 1.622, z), (.587, .849, .233), INK)
            m.box((x, 1.727, z+.111*s), (.527, .667, .092), SHELL)
            m.box((x, 1.819, z+.159*s), (.389, .243, .032), IRON, .008)
            for j in range(3):
                m.box((x-.099+j*.099, 1.823, z+.181*s), (.046, .121, .026), WHITE, 0)
        m.box((x, 2.214, .039), (.611, .503, 2.121), SHELL, .061)
        m.box((x, 2.446, .039), (.543, .092, 1.928), ZINC)
        for j in range(7):
            m.box((x, 2.501, -.036+j*.114), (.422, .029, .049), COAL, 0)
        m.cyl((x, 2.623, -.653), .207, .287, COAL, n=14)
        m.cyl((x, 2.813, -.653), .157, .154, STEEL, n=14, top=.104)
        m.pipe([(x, 2.876, -.653), (x, 3.016, -.653), (x, 3.016, -1.346)],
               .089, IRON, 10)
    m.cyl((0, 3.016, -1.346), .199, 2.517, ZINC, 'x')
    for d in SIDES:
        m.cyl((d*1.224, 3.016, -1.346), .22, .093, IRON, 'x', 16)
        m.box((d*.847, 1.579, -1.36), (.219, 2.678, .229), IRON)
        m.box((d*.847, 2.778, -1.36), (.448, .163, .412), COAL)
        m.box((d*1.292, 2.201, .031), (.067, .406, 1.857), STEEL)
        for j in range(10):
            m.box((d*1.336, 2.195, -.777+j*.179), (.031, .221, .082), IRON, 0)
    _cabinet(m, -.086, -1.365, 1.132, 1.586, .716)
    _fan(m, -.084, 1.826, -1.365, .308)
    _rail(m, (-1.598, .24, 1.466), (1.598, .24, 1.466), .433, 6)


def pcbtest(m):
    """Two independent flying probes approach a clamped board from either side."""
    _bench(m, 0, .027, 3.568, 3.457, .947)
    m.box((0, 1.124, .178), (2.093, .361, 2.267), IRON)
    m.box((0, 1.327, .178), (2.129, .083, 2.287), SHELL)
    _board(m, 0, 1.368, .178, 1.892, 2.056)
    for d in SIDES:
        x = 1.377*d
        for s in SIDES:
            a, b = .955*d, .177+.902*s
            m.box((a, 1.419, b), (.241, .119, .227), INK)
            m.cyl((a, 1.502, b), .069, .068, ZINC, n=6)
            m.box((x, 1.863, 1.279*s), (.435, 1.841, .41), ZINC, .055)
            m.box((x, 2.779, 1.279*s), (.47, .159, .435), COAL)
            m.box((x, 1.793, 1.481*s), (.28, .994, .023), IRON, 0)
            for i in range(7):
                m.box((x, 1.404+i*.128, 1.507*s), (.19, .048, .037), WHITE, 0)
        _railpair(m, x, 2.987, 0, 2.808, .302, 'z')
        with m.slide((0, 0, 1.229*d), 3.581 if d==1 else 2.041):
            z = -.598*d+.143
            m.box((x, 3.034, z), (.627, .321, .44), WHITE)
            m.box((x*.799, 2.868, z), (.336, .321, .243), COAL)
            m.cyl((x*.755, 2.713, z), .191, .399, IRON, 'z', 16)
            m.cyl((x*.755, 2.713, z+.217), .139, .071, WHITE, 'z', 12)
            m.rod((x*.745, 2.713, z), (.434*d, 1.921, z), .134, SHELL, 14)
            m.rod((.571*d, 2.104, z), (.403*d, 1.884, z), .146, INK, 14)
            m.rod((.403*d, 1.884, z), (.292*d, 1.742, z), .071, STEEL)
            m.rod((.292*d, 1.742, z), (.258*d, 1.529, z), .019, INK, 8)
            m.pipe([(x, 3.159, z), (x, 3.587, z), (.924*d, 3.587, z),
                    (.731*d, 3.304, z), (.731*d, 2.316, z)], .047, IRON, 8)
            _badge(m, x, 3.046, z+.218, .471)
    _analyzer(m, 0, -1.468, .947, 2.55, 1.786)


def lensgrind(m):
    """A hinged grinding cup traverses the optical blank on a wet spindle."""
    x, z = -.211, .271
    _turntable(m, x, z, .24, 1.205)
    m.cyl((x, .984, z), .656, .599, SHELL)
    m.cyl((x, 1.289, z), .819, .138, IRON)
    _bolt_circle(m, x, 1.361, z, .738, 16)
    with m.spin((x, 1.374, z), 'y', 62):
        m.cyl((x, 1.421, z), 1.083, .147, INK, n=32)
        m.cyl((x, 1.541, z), 1.003, .114, ZINC, n=32)
        m.ball((x, 1.592, z), (.87, .246, .87), WHITE, n=28)
        m.ring((x, 1.603, z), .88, .046, COAL)
        for i, (c,s) in enumerate(_circle(12)):
            m.box((x+.956*c, 1.627, z+.956*s), (.089, .077, .09), IRON, 0, (0, -i*30, 0))
    # Backbone bracket, horizontal trunnion and reciprocating polishing arm.
    m.box((x, .466, -1.264), (1.277, .452, .849), COAL)
    m.box((x, 2.295, -1.321), (.834, 3.347, .668), SHELL, .097)
    m.box((x, 3.973, -.936), (.927, .448, 1.551), IRON)
    m.cyl((x, 3.986, -.187), .424, .562, WHITE, 'z')
    m.cyl((x, 3.986, .126), .271, .301, INK, 'z')
    with m.hinge((x, 3.986, z), 'z', 15, 4.7):
        m.cyl((x, 3.986, z), .314, .324, STEEL, 'z', 18)
        m.cyl((x, 3.986, z+.168), .202, .084, COAL, 'z', 10)
        _bolt_circle(m, x, 3.986, z+.172, .246, 8, 'z')
        m.box((x, 3.549, z), (.239, .716, .228), COAL)
        m.cyl((x, 3.086, z), .332, .483, SHELL)
        for j in range(7):
            m.cyl((x, 2.848+j*.066, z), .367, .034, STEEL)
        m.cyl((x, 2.684, z), .234, .349, INK)
        m.cyl((x, 2.368, z), .116, .367, ZINC)
        m.cyl((x, 2.099, z), .336, .199, STEEL, top=.141)
        m.cyl((x, 1.932, z), .374, .168, COAL)
    for side in SIDES:
        a = x+side*.509
        m.box((a, 2.378, -1.315), (.212, 2.229, .438), IRON)
        for j in range(9):
            m.box((a, 1.492+j*.221, -1.094), (.131, .091, .039), SHELL, 0)
        m.pipe([(a, 2.889, -1.31), (x+side*1.11, 2.889, -1.31),
                (x+side*1.11, 2.889, .833), (x+side*.671, 2.09, .833)], .052, IRON)
        m.rod((x+side*.74, 2.216, .833), (x+side*.641, 2.034, .833), .077, ZINC)
        for j in range(4):
            m.cyl((x+side*1.11, 2.889, -1.031+j*.463), .076, .062, WHITE, 'z', 10)
    for i, (c, s) in enumerate(_circle(16)):
        m.box((x+.657*c, .954, z+.657*s), (.055, .293, .104), STEEL, .01, (0, -22.5*i, 0))
    _bolt_circle(m, x, 4.205, -.931, .369, 8, 'y', SHELL)
    _cabinet(m, 1.369, -1.019, .859, 1.423, 1.237)
    _cabinet(m, 1.369, .873, .846, .961, .962)
    _fan(m, 1.369, 1.659, -1.019, .351)
    _dial(m, 1.369, .813, 1.347, .131)
    _rail(m, (-1.458, .24, 1.618), (.695, .24, 1.618), .419, 4)



def vacuumcoater(m):
    """Open coating vessel, carousel of substrates and a hinged vacuum door."""
    x, y, z, r = -.413, 2.174, .154, .958
    m.box((x, .393, -.688), (2.455, .306, 1.924), INK)
    for d in SIDES:
        a = x+.683*d
        m.box((a, .967, -.58), (.351, .918, 1.297), ZINC)
        m.box((a, .964, .089), (.266, .658, .064), IRON)
        for j in range(4):
            m.box((a, .772+j*.124, .122), (.187, .058, .033), WHITE, 0)
    m.cyl((x, y, -.651), r, 1.331, SHELL, 'z', 32)
    for b in (-1.302, -.857, -.279, -.038):
        m.cyl((x, y, b), r+.035, .091, STEEL, 'z', 32)
    m.cyl((x, y, .064), 1.091, .144, IRON, 'z', 36)
    m.cyl((x, y, .141), .907, .073, INK, 'z', 32)
    m.ring((x, y, .156), .946, .031, WHITE, 'z')
    _bolt_circle(m, x, y, z, 1.024, 20, 'z', WHITE)
    with m.spin((x, y, .179), 'z', 31):
        m.cyl((x, y, .235), .175, .136, ZINC, 'z', 12)
        for c, s in _circle(6):
            a, h = x+c*.57, y+s*.57
            m.beam((x, y, .211), (a, h, .211), .099, IRON)
            m.cyl((a, h, .243), .241, .102, ZINC, 'z', 16)
            m.cyl((a, h, .306), .194, .058, STEEL, 'z', 16)
            m.cyl((a, h, .341), .151, .029, WHITE, 'z', 16)
    # Steel door stands open at the right, interior faces the lens rack.
    ux, uz = cos(.956), sin(.956)
    axis = (-uz, 0, ux)
    def door(u, h, depth):
        return (.657+ux*u-uz*depth, y+h, .117+uz*u+ux*depth)
    m.cyl((.641, y, .102), .079, 1.649, INK, n=12)
    for h in (-.705, 0, .705):
        m.box((.545, y+h, .034), (.456, .155, .226), STEEL)
        m.cyl((.649, y+h, .102), .114, .196, ZINC, n=12)
    for d, rad, length, t in [(-.111, .789, .147, ZINC), (.003, .927, .116, WHITE),
                               (.079, .786, .074, COAL), (.141, .567, .063, STEEL),
                               (.193, .382, .067, INK), (.231, .311, .046, ZINC)]:
        m.cyl(door(.917, 0, d), rad, length, t, axis, 32)
    for c, s in _circle(18):
        m.cyl(door(.917+.856*c, .856*s, .079), .033, .046, IRON, axis, 6)
    # Turbomolecular pump, dry backing pump and thermal jacket.
    m.cyl((x, 3.381, -.696), .401, .711, IRON, n=20)
    for j in range(8):
        m.cyl((x, 3.194+j*.076, -.696), .446, .049, WHITE, n=20)
    m.cyl((x, 3.806, -.696), .324, .181, COAL, n=16)
    _bolt_circle(m, x, 3.912, -.696, .238, 8)
    _cabinet(m, 1.178, -1.02, 1.001, 1.448, 1.136)
    m.pipe([(x, 3.837, -.696), (x, 4.341, -.696), (1.219, 4.341, -.696),
            (1.219, 1.634, -.696)], .126, STEEL)
    for h in (1.797, 2.36, 3.734, 4.154):
        m.cyl((1.219, h, -.696), .176, .077, COAL, n=16)
    _dial(m, 1.231, 1.241, -.452, .194)
    _cabinet(m, -.821, 1.109, 1.424, .767, .942)
    _fan(m, -.821, 1.005, 1.109, .38)
    # Lifting trolley aligned with the chamber's open side.
    m.box((.943, .377, 1.326), (1.191, .274, .647), COAL)
    for i in range(5):
        a = .499+i*.221
        m.cyl((a, .57, 1.326), .081, .501, ZINC, 'z', 10)
        for s in SIDES:
            m.box((a, .538, 1.326+.246*s), (.114, .155, .068), IRON)
    _rail(m, (.292, .24, 1.696), (1.618, .24, 1.696), .511, 4)
    for dx in SIDES:
        m.pipe([(x+.341*dx, 3.038, -.988), (x+.547*dx, 3.395, -.988),
                (x+.547*dx, 3.395, -1.486), (x+.547*dx, .492, -1.486)], .062, IRON)
        for i in range(4):
            m.cyl((x+.547*dx, .763+i*.721, -1.486), .091, .081, ZINC, n=12)


def _scope(m, centre, direction, length=1.24, radius=.198):
    """Optical tube. Origin is the inboard objective, axis points out."""
    x, y, z = centre
    c, s = direction
    for start, end, r, tone in [
            (0, .109, 1.21, INK), (.104, .187, 1.069, ZINC),
            (.185, .633, 1, SHELL), (.625, .716, 1.134, COAL),
            (.71, .917, .803, STEEL), (.916, 1, 1.052, INK),
            (.995, 1.015, .792, ZINC), (1.012, 1.032, .614, COAL)]:
        d = (start+end)*.5*length
        m.cyl((x+c*d, y, z+s*d), radius*r, (end-start)*length, tone, (c,0,s), 18)
    for i in range(4):
        d = (.218+i*.063)*length
        m.cyl((x+c*d, y, z+s*d), radius*1.016, .022, STEEL, (c,0,s), 16)


def spectro(m):
    """Prism spectrometer: slit telescope, triangular disperser and scanning arm."""
    x, z = -.021, .029
    _turntable(m, x, z, .24, 1.558)
    m.cyl((x, 1.022, z), .738, .677, IRON, n=32, top=.455)
    m.cyl((x, 1.427, z), .973, .167, SHELL, n=36)
    m.cyl((x, 1.544, z), 1.307, .086, INK, n=48)
    for i, (c, s) in enumerate(_circle(60)):
        length = .212 if i%5==0 else .099
        m.beam((x+1.248*c, 1.597, z+1.248*s),
               (x+(1.248-length)*c, 1.597, z+(1.248-length)*s), .026, WHITE)
    m.cyl((x, 1.633, z), .749, .111, ZINC)
    m.cyl((x, 1.772, z), .377, .249, IRON)
    m.cyl((x, 1.938, z), .583, .145, SHELL)
    m.cyl((x, 2.041, z), .519, .081, COAL)
    m.cyl((x, 2.348, z), .492, .539, STEEL, n=3)
    m.cyl((x, 2.625, z), .48, .041, WHITE, n=3)
    for c, s in _circle(3):
        m.cyl((x+c*.487, 2.362, z+s*.487), .026, .589, INK, n=8)
    def collimator(c, s, scope_length):
        m.beam((x, 1.811, z), (x+c*1.721, 1.811, z+s*1.721), .173, COAL)
        for d in (1.004, 1.549):
            m.cyl((x+c*d, 2.039, z+s*d), .084, .403, ZINC, n=12)
            m.cyl((x+c*d, 1.921, z+s*d), .139, .114, IRON, n=12)
        _scope(m, (x+.64*c, 2.349, z+.64*s), (c, s), scope_length, .21)
    collimator(-1, 0, 1.101)
    collimator(0, -1, 1.108)
    with m.hinge((x, 0, z), 'y', 21, 4.886):
        collimator(sqrt(.5), sqrt(.5), 1.142)
        m.cyl((x+.837, 1.716, z+.837), .12, .148, STEEL, n=12)
    _cabinet(m, 1.306, -1.244, .819, 1.183, .866)
    _dial(m, 1.304, .973, -.806, .159)
    _cabinet(m, -1.274, 1.261, .877, .882, .894)
    _rail(m, (-1.506, .24, -1.634), (1.449, .24, -1.634), .484, 6)
    _bolt_circle(m, x, .699, z, 1.235, 16)
    _bolt_circle(m, x, 1.691, z, .647, 12)


def interferometer(m):
    """Optical square with a micrometer mirror and a live fringe screen."""
    _bench(m, 0, 0, 3.558, 3.502, .986)
    for i in range(11):
        for j in range(11):
            if i==5 or j==5 or (i+j)%2: continue
            m.cyl(((i-5)*.281, .998, (j-5)*.279), .031, .023, COAL, n=8)
    y = 1.842
    for s in SIDES:
        m.box((.899*s, 1.039, 0), (1.299, .111, .399), INK)
        m.box((0, 1.039, .863*s), (.416, .111, 1.237), INK)
    m.cyl((0, 1.097, 0), .336, .23, IRON)
    m.cyl((0, 1.293, 0), .16, .198, ZINC)
    m.box((0, 1.41, 0), (.753, .091, .189), COAL, .02, (0, -45, 0))
    m.box((0, y, 0), (.719, .792, .099), ZINC, .014, (0, -45, 0))
    for d in SIDES:
        m.box((d*.255, y, d*.255), (.057, .797, .071), IRON, 0)
    m.box((0, 2.286, 0), (.777, .096, .162), COAL, .01, (0, -45, 0))
    _scope(m, (-.381, y, 0), (-1, 0), 1.246, .233)
    for a in (-1.309, -.754):
        m.cyl((a, 1.352, 0), .088, .593, STEEL, n=12)
        m.cyl((a, 1.199, 0), .136, .249, SHELL, n=12)
    m.box((0, 1.387, -1.306), (.739, .636, .278), IRON)
    m.cyl((0, y, -1.309), .471, .192, SHELL, 'z')
    m.cyl((0, y, -1.185), .363, .089, STEEL, 'z')
    _bolt_circle(m, 0, y, -1.194, .413, 8, 'z')
    m.box((1.126, 1.186, 0), (.739, .185, .685), IRON)
    m.cyl((1.514, y, 0), .129, .571, STEEL, 'x', 16)
    for i in range(7):
        m.cyl((1.421+i*.047, y, 0), .153, .027, INK, 'x', 12)
    m.box((1.443, 1.535, 0), (.194, .611, .39), IRON)
    with m.slide((.197, 0, 0), 3.081):
        m.box((.978, 1.458, 0), (.219, .384, .611), SHELL)
        m.cyl((.968, y, 0), .46, .193, COAL, 'x')
        m.cyl((.872, y, 0), .355, .089, ZINC, 'x')
        m.cyl((1.191, y, 0), .091, .309, IRON, 'x')
        _bolt_circle(m, 1.071, y, 0, .374, 8, 'x', ZINC)
    for d in SIDES:
        m.box((d*.476, 1.442, 1.308), (.113, .919, .229), IRON)
    m.box((0, 1.919, 1.322), (1.474, 1.398, .211), SHELL, .093)
    m.box((0, 1.919, 1.434), (1.276, 1.246, .073), INK)
    for j in range(8):
        m.ring((0, 1.918, 1.474), sqrt(j+1)*.199, .021, WHITE, 'z', 32)
    for d in SIDES:
        m.rod((d*.081, y, 0), (d*(.771 if d==1 else .396), y, 0), .019, WHITE, 6)
        m.rod((0, y, d*.061), (0, y, d*1.227), .019, WHITE, 6)
    _cabinet(m, -1.224, -.995, .742, 1.415, 1.053, .986)
    _fan(m, -1.224, 2.399, -.995, .305)
    _dial(m, -1.226, 1.613, -.472, .131)
    for s in SIDES:
        for i in range(7):
            m.box((.827+i*.095, 1.286, s*.267), (.024, .021, .096 if i%3==0 else .044), ZINC, 0)



def heliostat(m):
    """Jig-supported mirror facets, rear truss and optical alignment sled."""
    _turntable(m, 0, 0, .24, 1.092)
    m.cyl((0, 1.333, 0), .541, 1.293, WHITE, top=.314)
    for h, r in [(.77, .552), (.926, .541), (1.633, .406), (1.874, .392)]:
        m.cyl((0, h, 0), r, .098, IRON)
    k, h, alpha = sqrt(.5), 3.147, radians(33)
    c, s = cos(alpha), sin(alpha)
    axis = (k, 0, -k)
    def at(u, v, w):
        return (k*(u-v*s+w*c), h+v*c+w*s, k*(-u-v*s+w*c))
    for d in SIDES:
        a = (.237*d*k, 1.844, -.237*d*k)
        b = at(d*.928, 0, -.419)
        m.beam(a, b, .189, COAL)
        m.beam((0, 1.713, 0), b, .074, ZINC)
        m.cyl(b, .217, .362, ZINC, axis, 16)
        m.cyl(at(d*1.131, 0, -.419), .146, .134, INK, axis, 12)
    m.cyl(at(0, 0, -.419), .133, 2.401, STEEL, axis, 20)
    # Each facet has four canted corner retainers and an etched datum.
    with m.hinge(at(0, 0, -.419), axis, 8.5, 9.12):
        def box(u, v, w, size, tone, bevel=.009):
            m.box(at(u, v, w), size, tone, bevel, (-33, 45, 0))
        for j in range(5):
            u = (j-2)*.703
            box(u, 0, -.117, (.079, 2.643, .179), IRON)
        for j in range(4):
            v = (j-1.5)*.857
            box(0, v, -.217, (2.899, .071, .116), COAL)
        for d in SIDES:
            box(.663*d, 0, -.313, (.174, .943, .246), SHELL)
            m.beam(at(-1.374, 1.276*d, -.292), at(1.374, -1.276*d, -.292), .049, STEEL)
        for i in range(4):
            for j in range(3):
                u, v = (i-1.5)*.703, (j-1)*.857
                box(u, v, .01, (.694, .849, .132), INK, .016)
                tone = [SHELL, WHITE, ZINC, SHELL][(i-j)%4]
                box(u, v, .091, (.646, .793, .048), tone, .015)
                for a in SIDES:
                    for b in SIDES:
                        box(u+.291*a, v+.364*b, .123, (.062, .045, .026), STEEL, 0)
                box(u-.218, v+.292, .116, (.132, .024, .01), IRON, 0)
        box(0, 0, .159, (.125, .125, .158), COAL)
        m.cyl(at(0, 0, .251), .117, .066, ZINC, (k*c, s, k*c), 14)
    # Calibration equipment and heater control.
    _cabinet(m, -1.184, 1.114, .997, 1.014, 1.05)
    _cabinet(m, 1.164, -1.229, 1.043, 1.319, .847)
    _fan(m, 1.164, 1.557, -1.229, .321)
    _dial(m, -1.174, .69, 1.633, .164)
    _rail(m, (-1.618, .24, -1.638), (.282, .24, -1.638), .489, 4)
    _rail(m, (1.637, .24, -.449), (1.637, .24, 1.536), .489, 4)
    m.cyl((1.119, .821, 1.167), .084, 1.162, IRON, n=12)
    m.cyl((1.119, .357, 1.167), .239, .229, STEEL, n=12)
    m.box((1.119, 1.416, 1.167), (.33, .274, .296), COAL)
    m.rod((1.119, 1.445, 1.167), (.961, 1.641, 1.01), .13, SHELL, 14)


def tracker(m):
    """Azimuth pedestal with an open paraboloid and a suspended feed horn."""
    _turntable(m, 0, 0, .24, 1.281)
    for c, s in _circle(6):
        m.cyl((.875*c, .792, .875*s), .139, .219, STEEL, n=12)
        m.beam((.875*c, .851, .875*s), (.305*c, 2.193, .305*s), .133, WHITE)
        m.beam((.875*c, .851, .875*s), (-.305*s, 2.193, .305*c), .059, IRON)
    m.cyl((0, 1.417, 0), .423, 1.469, COAL, top=.296)
    m.cyl((0, 2.251, 0), .696, .254, SHELL)
    m.cyl((0, 2.406, 0), .564, .114, INK)
    # Distance is measured from the dish vertex in the moving tilt frame.
    t, k = radians(42), sqrt(.5)
    c, s = cos(t), sin(t)
    axis = (k*c, s, k*c)
    def at(u, v, w):
        return (k*(u-v*s+w*c), 3.351+v*c+w*s, k*(-u-v*s+w*c))
    def panel(a, f, offset=0):
        r = 1.386*f
        u, v = cos(a)*r, sin(a)*r
        slope = .371*r
        norm = (k*(c-slope*(cos(a)-s*sin(a))), s-slope*c*sin(a),
                k*(c+slope*(cos(a)+s*sin(a))))
        polarity = -1 if offset<0 else 1
        return at(u, v, .1855*r*r+offset), tuple(polarity*q/sqrt(1+slope*slope) for q in norm)
    with m.spin((0,0,0), 'y', 13):
        m.cyl((0, 2.534, 0), .639, .147, STEEL)
        for d in SIDES:
            m.beam((d*.314, 2.525, -d*.314), at(.549*d, 0, -.412), .204, IRON)
            m.cyl(at(.549*d, 0, -.412), .245, .327, WHITE, (k,0,-k), 16)
            m.cyl(at(.736*d, 0, -.412), .148, .109, INK, (k,0,-k), 12)
        m.cyl(at(0, 0, -.41), .19, 1.301, ZINC, (k,0,-k), 16)
        m.cyl(at(0, 0, -.29), .326, .469, COAL, axis)
        # True concave reflective face with its own reverse, hoops and ribs.
        m._surface(panel, WHITE, 48, 10, False)
        m._surface(lambda a, f: panel(a, f, -.055), STEEL, 48, 10, False)
        m.ring(at(0, 0, .33), 1.38, .052, INK, axis, 48)
        for r in (.662, 1.071):
            m.ring(at(0, 0, .1855*r*r-.066), r, .031, COAL, axis, 32)
        for i, (a, b) in enumerate(_circle(16)):
            for j in range(4):
                u, v = .201+j*.291, .201+(j+1)*.291
                m.beam(at(a*u, b*u, .1855*u*u-.088),
                       at(a*v, b*v, .1855*v*v-.088), .059, IRON)
            if i%4==0:
                m.rod(at(a*1.306, b*1.306, .298), at(a*.091, b*.091, 1.428), .034, IRON, 8)
            if i%2==0:
                for j in range(3):
                    u, v = .222+j*.38, .222+(j+1)*.38
                    m.rod(at(a*u, b*u, .1855*u*u), at(a*v, b*v, .1855*v*v), .011, ZINC, 6)
        m.cyl(at(0, 0, .041), .231, .107, COAL, axis, 18)
        m.cyl(at(0, 0, 1.364), .209, .233, IRON, axis, 16, .109)
        m.cyl(at(0, 0, 1.532), .136, .16, WHITE, axis, 16)
    _cabinet(m, 1.264, -1.3, .856, 1.018, .837)
    _cabinet(m, -1.321, 1.235, .777, .791, .931)
    _fan(m, 1.264, 1.256, -1.3, .318)
    _ladder(m, 0, 1.297, .24, 1.021)


def planetarium(m):
    """Armillary calibrator with a gimballed terrestrial globe and ecliptic scale."""
    _turntable(m, 0, 0, .24, 1.392)
    m.cyl((0, .864, 0), .696, .373, IRON, top=.511)
    m.cyl((0, 1.11, 0), .56, .133, WHITE)
    m.cyl((0, 1.357, 0), .316, .409, STEEL)
    m.cyl((0, 1.548, 0), .422, .133, COAL)
    _bolt_circle(m, 0, 1.179, 0, .45, 12)
    y = 3.231
    p = (0, y, 0)
    k = sqrt(.5)
    axis = (k, 0, k)
    m.ring(p, 1.652, .111, IRON, axis, 48)
    for i, (u, v) in enumerate(_circle(24)):
        m.box((1.333*u, .555, 1.333*v), (.051, .26 if i%3==0 else .169, .052), INK, 0)
    for d in SIDES:
        m.ring((d*.079, y, d*.079), 1.653, .027, SHELL, axis, 48)
        a = d*1.167
        m.cyl((a, y, -a), .187, .411, STEEL, (k,0,-k), 14)
        m.cyl((a+d*.173, y, -a-d*.173), .231, .15, WHITE, (k,0,-k), 16)
        m.cyl((a+d*.241, y, -a-d*.241), .115, .069, COAL, (k,0,-k), 8)
        for s in SIDES:
            m.beam((a, y-.033, -a), (.777*d+.36*s, .664, -.777*d+.36*s), .079, STEEL)
            m.cyl((.777*d+.36*s, .752, -.777*d+.36*s), .112, .172, IRON, n=12)
    for i, (c, s) in enumerate(_circle(60)):
        m.beam((1.714*c*k+.08, y+1.714*s, -1.714*c*k+.08),
               (1.607*c*k+.08, y+1.607*s, -1.607*c*k+.08),
               .044 if i%5==0 else .023, WHITE)
    with m.spin(p, 'y', 21):
        m.cyl(p, .043, 3.249, ZINC)
        for d in SIDES:
            m.cyl((0, y+d*1.497, 0), .149, .209, STEEL, n=14)
        m.ring(p, 1.397, .057, WHITE, 'x', 40)
        m.ring(p, 1.383, .045, IRON, 'z', 40)
        m.ring(p, 1.399, .068, COAL, 'y', 40)
        m.ring(p, 1.377, .052, ZINC, (0,.91,.415), 40)
        for c, s in _circle(24):
            m.box((1.401*c, y+.052, 1.401*s), (.042, .047, .048), WHITE, 0)
        m.ball(p, .652, SHELL, n=24)
        for h in (-.44, -.231, 0, .231, .44):
            m.ring((0, y+h, 0), sqrt(.652**2-h*h), .019, INK if not h else STEEL, n=24)
        for j in range(5):
            m.ring(p, .653, .014, STEEL, (cos(j*pi/5),0,sin(j*pi/5)), 28)
        m.rod((.579, y+.224, 0), (1.047, y+.449, 0), .042, IRON)
        m.ball((1.047, y+.449, 0), .179, COAL, n=16)
    _cabinet(m, -.034, -1.504, 1.019, .632, .605)
    _dial(m, 0, .937, .672, .175)
    _rail(m, (-1.521, .24, 1.599), (.39, .24, 1.599), .511, 5)


def airship(m):
    """Lighter-than-air weather station in its mooring cradle, tail frames exposed."""
    k, h = sqrt(.5), 3.162
    axis = (k, 0, -k)
    def at(u, v=0, w=0):
        return (k*(u+w), h+v, k*(w-u))
    def radius(u):
        return .903*sqrt(max(0, 1-(u/2.199)**2))*(1+.078*u)
    # The cutaway stops at a structural hoop; the crown is not a scaled sphere.
    def hull(a, f):
        u = -1.091+f*3.29
        c, s, r = cos(a), sin(a), radius(u)
        slope = (radius(u+.001)-radius(u-.001))*500
        return at(u, r*c, r*s), tuple(q/sqrt(1+slope*slope) for q in
                                       (k*(s-slope), c, k*(s+slope)))
    m._surface(hull, SHELL, 32, 26, False)
    m.cyl(at(-1.091), radius(-1.091), .029, STEEL, axis)
    for u in (-2.074, -1.864, -1.594, -1.331, -1.084, -.654, .236, 1.047, 1.724, 2.044):
        m.ring(at(u), radius(u), .03, COAL if u<-.86 or u>1.58 else STEEL, axis, 28)
    for i, (c,s) in enumerate(_circle(12)):
        stations = [-2.199, -2.074, -1.864, -1.594, -1.331, -1.084]
        for a, b in zip(stations, stations[1:]):
            m.rod(at(a, radius(a)*c, radius(a)*s), at(b, radius(b)*c, radius(b)*s),
                  .021, STEEL, 7)
        if i%3==0:
            m.rod(at(-2.096), at(-1.131, .442*c, .442*s), .029, IRON, 8)
    m.rod(at(-2.273), at(-.961), .073, INK)
    m.cyl(at(2.147), .246, .223, IRON, axis, 16, .069)
    m.rod(at(2.141), at(2.489), .032, INK, 8)
    # Cruciform tail fins and the underslung observation car.
    for d in SIDES:
        m.box(at(-1.891, .546*d), (.419, .632, .059), WHITE, .013, (0,45,0))
        m.box(at(-1.887, .764*d), (.428, .085, .068), IRON, .008, (0,45,0))
        m.box(at(-1.764, 0, .481*d), (.312, .064, .498), STEEL, .015, (0,45,0))
        for j in (-1, 1):
            m.rod(at(j*.421, -.731, .299*d), at(j*.421, -1.163, .171*d), .038, IRON, 8)
    m.box(at(0, -1.332), (1.176, .451, .434), SHELL, .094, (0,45,0))
    m.box(at(0, -1.461), (1.138, .068, .466), IRON, .021, (0,45,0))
    m.box(at(0, -1.095), (1.201, .079, .521), COAL, .017, (0,45,0))
    for d in SIDES:
        for i in range(5):
            m.box(at((i-2)*.206, -1.253, .221*d), (.147, .14, .033), COAL, .009, (0,45,0))
        m.rod(at(-.174, -1.377, .209*d), at(-.174, -1.12, .808*d), .042, IRON)
        m.cyl(at(-.174, -1.12, .808*d), .127, .467, WHITE, axis, 16)
        p = at(-.438, -1.12, .808*d)
        with m.spin(p, axis, 158*d):
            m.cyl(p, .109, .154, COAL, axis, 12)
            for c,s in _circle(3):
                m.beam(p, at(-.438, -1.12+.352*c, .808*d+.352*s), .071, IRON)
    # Lattice mooring towers on opposite sides of the centreline.
    for d in SIDES:
        for a in (-1.242, 1.242):
            for e in SIDES:
                u, w = a+.162*e, .973*d
                m.box(at(u, .339-h, w), (.232, .198, .228), INK, .021, (0,45,0))
                m.box(at(u, 1.492-h, w), (.082, 2.163, .087), STEEL, .014, (0,45,0))
            for j in range(5):
                v = .477+j*.411-h
                m.beam(at(a-.164, v, .973*d), at(a+.164, v, .973*d), .064, COAL)
                m.beam(at(a-.164*(-1)**j, v, .973*d),
                       at(a+.164*(-1)**j, v+.411, .973*d), .039, ZINC)
            m.box(at(a, 2.579-h, .973*d), (.515, .139, .25), WHITE, .027, (0,45,0))
            m.rod(at(a, 2.644-h, .973*d), at(a, -.272, d*(radius(a)-.052)), .036, COAL)
    m.box((0, .387, 0), (3.264, .294, .645), IRON, .061, (0,45,0))
    for i in range(12):
        m.box(at((i-5.5)*.25, .554-h), (.174, .068, .784), ZINC, .011, (0,45,0))
    _cabinet(m, 1.19, 1.173, .992, 1.131, .943)
    _cabinet(m, -1.218, -1.171, .971, .942, 1.046)
    _fan(m, -1.218, 1.18, -1.171, .352)
