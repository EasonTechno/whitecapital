"""White Capital • first industrial district.

Units in metres; Y is the mast axis. The deep shadows in the aprons and
drawers are intentional. Porcelain marks service panels, steel marks working
surfaces, and the pale rim on every sheave is readable at district scale.
"""
from math import ceil, cos, degrees, hypot, pi, sin, tau

INK, DARK, IRON, STEEL, CAST, ENAMEL, WHITE = 24, 47, 78, 142, 182, 224, 248


def _rail(m, a, b, height=.32):
    x, y, z = a
    dx, dz = b[0] - x, b[2] - z
    n = ceil(hypot(dx, dz) / .53)
    for i in range(n + 1):
        m.box((x + dx*i/n, y + height/2, z + dz*i/n), (.033, height, .033), DARK, 0)
    for h, r in ((height*.52, .011), (height, .018)):
        m.rod((x, y+h, z), (b[0], y+h, b[2]), r, IRON, 6)


def _ladder(m, x, z, lo, hi, w=.27):
    for u in (x-w/2, x+w/2):
        m.box((u, (hi+lo)/2, z), (.034, hi-lo, .041), DARK, 0)
    for i in range(1, ceil((hi-lo)/.147)):
        m.box((x, lo+i*.147, z), (w, .025, .033), STEEL, 0)


def _plaque(m, x, y, z, w=.56):
    """Enamel maker's plate, with white triple-billet maker's mark."""
    m.box((x, y, z+.009), (w, w*.35, .018), DARK, 0)
    for i in range(3):
        m.box((x + w*(i*.103-.315), y, z+.021),
              (w*.048, w*.205, .007), WHITE, 0, (0, 0, -21))
    for i, l in enumerate((.37, .31, .24)):
        m.box((x+w*(.026+l/2), y+w*(.07-i*.07), z+.021),
              (l*w, w*.024, .008), CAST, 0)


def _wheel(m, x, y, z, r, spokes=10, dark=True):
    """Cast spoked wheel in the XY plane with machined edge and key."""
    color, edge = (DARK, ENAMEL) if dark else (ENAMEL, DARK)
    m.ring((x, y, z), .921*r, .092*r, color, 'z', 40)
    for s in (-1, 1):
        m.ring((x, y, z + s*.067*r), .927*r, .033*r, edge, 'z', 40)
    for i in range(spokes):
        a = i*tau/spokes
        p = (x+.88*r*cos(a), y+.88*r*sin(a), z)
        m.beam((x, y, z), p, .079*r, color, .113*r)
    m.cyl((x, y, z), .229*r, .30*r, color, 'z', 16)
    m.cyl((x, y, z), .172*r, .338*r, edge, 'z', 16)
    m.cyl((x, y, z), .102*r, .362*r, STEEL, 'z', 6)
    m.box((x, y+.149*r, z+.176*r), (.062*r, .06*r, .023*r), DARK, 0)


def _motor(m, x, y, z, r, length):
    """Axial motor along X. Fin stack, end bells, ventilation grille."""
    m.cyl((x, y, z), r*.91, length, IRON, 'x', 20)
    for s in (-1, 1):
        m.cyl((x+s*.45*length, y, z), r*1.04, length*.11, ENAMEL, 'x', 20)
        m.box((x+s*.38*length, y-.83*r, z), (length*.18, .36*r, 1.55*r), STEEL)
    for i in range(8):
        m.cyl((x+(i-3.5)*length*.097, y, z), r, length*.042, CAST, 'x', 20)
    end = x+length*.51
    m.cyl((end, y, z), r*.82, length*.04, DARK, 'x', 20)
    for i in range(-3, 4):
        m.box((end+length*.024, y+.19*r*i, z),
              (.016, .08*r, 2*r*(.64-(i*.19)**2)**.5), STEEL, 0)
    m.box((x, y+r, z), (length*.34, .34*r, .83*r), WHITE)


def _skid(m, x, z, w, d, top=.5):
    m.box((x, (top+.17)/2, z), (w, top-.31, d), DARK)
    m.box((x, top-.038, z), (w+.04, .076, d+.04), CAST, .012)
    for a in (-1, 1):
        for b in (-1, 1):
            m.cyl((x+a*(w/2-.087), top+.018, z+b*(d/2-.087)), .044, .04, IRON, 'y', 6)


def mine(m):
    """Twin-rope headgear. The hoist drum and two sheave rims share a pitch radius."""
    sx, sy, dx, dy, r = -.70, 4.33, 1.03, 1.20, .635
    _skid(m, -.84, 0, 1.87, 2.45, .51)
    _skid(m, 1.03, 0, 1.51, 2.53, .48)
    m.box((-1.04, .525, 0), (1.13, .05, 1.17), INK, 0)
    # Guided lift cage beneath the pair of drop ropes.
    for z in (-.55, .55):
        m.box((-1.34, 2.05, z), (.085, 3.08, .083), CAST, 0)
    with m.slide((0, 1.35, 0), 3.7):
        m.box((-1.223, .795, 0), (.58, .48, .85), CAST)
        for y in (.596, 1.0):
            m.box((-1.223, y, 0), (.607, .076, .903), DARK, .01)
        for z in (-.303, .303):
            m.rod((sx-r, 2.741, z), (sx-r, 1.152, z), .021, INK, 8)
            m.box((-1.335, 1.122, z), (.094, .192, .075), IRON, 0)
            for s in (-1, 1):
                m.beam((-1.335, 1.174, z), (-1.223+s*.26, 1.0, z), .044, DARK)
    # Splayed tower with gusset plates and open lattice bracing.
    for s in (-1, 1):
        z = .817*s
        for x0, x1 in ((-1.57, -1.02), (-.102, -.38)):
            m.box((x0, .606, z), (.352, .19, .356), IRON)
            m.beam((x0, .68, z), (x1, 3.637, z), .158, ENAMEL, .15)
            m.beam((x0, .68, z+s*.082), (x1, 3.637, z+s*.082), .059, WHITE, .072)
        for i in range(4):
            t, u = i/4, (i+1)/4
            y = .686 + 2.95*t
            xl, xr = -1.57+.55*t, -.102-.278*t
            m.beam((xl, y, z), (xr, y, z), .09, IRON)
            for za, xa, xb in ((-.035, xl, -.102-.278*u), (.035, xr, -1.57+.55*u)):
                m.beam((xa, y, z+za), (xb, y+.738, z+za), .058, STEEL)
            for x in (xl, xr):
                m.box((x, y, z+s*.106), (.205, .15, .033), ENAMEL, .008)
                for ex in (-.05, .05):
                    m.cyl((x+ex, y, z+s*.133), .024, .023, DARK, 'z', 6)
            if s == 1:
                m.beam((xr, y, -.817), (xr, y, .817), .081, DARK)
        m.beam((-.388, 3.548, z), (1.36, .42, s*1.51), .157, WHITE)
        m.box((1.36, .36, s*1.51), (.42, .24, .37), IRON)
        m.beam((-.17, 1.51, z), (.75, 1.51, s*1.27), .083, STEEL)
        m.beam((-.28, 2.51, z), (.19, 2.51, s*1.04), .083, STEEL)
    # Service bridge and crown bearing blocks.
    for s in (-1, 1):
        m.box((-.717, 3.62, s*.825), (1.48, .15, .63), DARK)
        m.box((-.717, 3.711, s*.825), (1.55, .071, .69), ENAMEL, .01)
    for x in (-1.55, .095):
        m.box((x, 3.62, 0), (.18, .146, 2.17), CAST)
    _ladder(m, -.73, 1.178, .52, 3.975)
    for s in (-1, 1):
        _rail(m, (-1.438, 3.75, s*1.113), (-.005, 3.75, s*1.113), .248)
        z = s*.683
        for e in (-1, 1):
            m.beam((sx+e*.412, 3.74, z), (sx+e*.086, sy, z), .149, WHITE)
        m.box((sx, sy, z), (.426, .275, .233), ENAMEL)
        m.cyl((sx, sy, z+s*.134), .137, .056, DARK, 'z', 16)
    _plaque(m, -.71, 3.62, 1.14, .362)
    # Half the total lift determines the wheel's angular travel.
    arc = -degrees(.675/r)
    with m.hinge((sx, sy, 0), 'z', arc, 3.7):
        m.cyl((sx, sy, 0), .078, 1.795, STEEL, 'z')
        for z in (-.303, .303):
            _wheel(m, sx, sy, z, r, 10)
    tangent = hypot(dx-sx, dy-sy)
    rx, ry = r*(sy-dy)/tangent, r*(dx-sx)/tangent
    for z in (-.303, .303):
        m.rod((sx+rx, sy+ry, z), (dx+rx, dy+ry, z), .028, INK, 8)
        m.rod((sx-r, sy, z), (sx-r, 2.548, z), .022, INK, 8)
    # Winding drum on two pillow blocks, brake wheel on the exposed end.
    for s in (-1, 1):
        z = s*.864
        m.box((dx, .803, z), (.639, .622, .203), ENAMEL)
        m.cyl((dx, 1.12, z), .319, .202, ENAMEL, 'z')
        m.cyl((dx, dy, z), .186, .254, DARK, 'z')
        m.box((dx, .548, z), (.872, .133, .322), STEEL)
    with m.hinge((dx, dy, 0), 'z', arc, 3.7):
        m.cyl((dx, dy, 0), .105, 2.44, IRON, 'z')
        m.cyl((dx, dy, 0), r-.043, 1.136, IRON, 'z', 32)
        for i in range(17):
            m.ring((dx, dy, (i-8)*.065), r-.028, .029, STEEL, 'z', 24)
        for z in (-.613, .613):
            m.cyl((dx, dy, z), .687, .115, WHITE, 'z', 32)
        _wheel(m, dx, dy, 1.126, .44, 7)
    _rail(m, (-1.64, .508, -1.131), (-.234, .508, -1.131))
    # Maintenance cabinet and a return lead to the drum brake.
    m.box((-1.174, .663, -1.53), (.939, .831, .458), ENAMEL)
    m.box((-1.174, 1.069, -1.53), (.986, .094, .51), IRON)
    for i in range(6):
        m.box((-1.174, .551+i*.063, -1.767), (.689, .033, .026), IRON, 0)
    m.pipe([(-.747, .849, -1.53), (-.139, .849, -1.53), (.183, .544, -1.342),
            (.183, .544, -.947), (.359, .544, -.947), (.758, .544, -.92)], .043, DARK, 8)
    for xx in (-1.575, -.775):
        m.cyl((xx, .911, -1.774), .032, .044, DARK, 'z', 8)
    for i in range(11):
        a = i*tau/11
        for zz in (-.679, .679):
            m.cyl((dx+.551*cos(a), dy+.551*sin(a), zz), .031, .036, DARK, 'z', 6)


def _gallery(m, x, y, z, r, posts=16, height=.31):
    m.cyl((x, y-.055, z), r, .107, DARK, 'y', 32)
    m.cyl((x, y-.006, z), r+.009, .026, CAST, 'y', 32)
    for i in range(posts):
        a = i*tau/posts
        m.cyl((x+r*cos(a), y+height/2, z+r*sin(a)), .018, height, IRON, 'y', 6)
    m.ring((x, y+height, z), r, .023, DARK)
    m.ring((x, y+height/2, z), r, .012, STEEL)


def smelter(m):
    """Flared shaft furnace. Twin regenerative stoves and a sealed skip top."""
    x, z = -.46, .144
    _skid(m, x, z, 2.32, 2.26, .435)
    # Hearth, crucible, tapered bosh, cooler bands and top bell.
    profile = [
        (.43, .77, .77, DARK), (.59, .76, .737, STEEL), (.87, .741, .89, ENAMEL),
        (1.17, .89, .89, WHITE), (1.75, .89, .589, ENAMEL),
        (2.925, .589, .49, STEEL), (3.177, .49, .38, ENAMEL),
        (3.57, .38, .38, IRON), (3.745, .38, .55, ENAMEL),
        (4.055, .55, .55, CAST), (4.145, .55, .365, DARK),
        (4.296, .365, .365, WHITE), (4.397, .365, .069, STEEL),
    ]
    for (y0, r0, r1, tone), (y1, *_) in zip(profile, profile[1:]+[(4.588,)]):
        m.cyl((x, (y0+y1)/2, z), r0, y1-y0, tone, 'y', 36, r1)
    m.cyl((x, 4.64, z), .086, .156, DARK, 'y', 12)
    for y, r, h in ((.59, .8, .09), (.87, .78, .06), (1.18, .927, .078),
                    (1.737, .935, .09), (2.181, .82, .068), (2.66, .694, .058),
                    (3.14, .55, .09), (3.57, .415, .076), (4.112, .592, .088)):
        m.cyl((x, y, z), r, h, DARK, 'y', 36)
        m.ring((x, y+h*.39, z), r, .016, CAST)
    _gallery(m, x, 1.731, z, 1.128)
    _gallery(m, x, 3.5, z, .82, 12, .277)
    for i in range(16):
        a = tau*i/16
        u, v = cos(a), sin(a)
        m.rod((x+.898*u, 1.777, z+.898*v), (x+.598*u, 2.936, z+.598*v), .022, CAST, 6)
        m.cyl((x+.516*u, 4.197, z+.516*v), .027, .133, STEEL, 'y', 6)
        if i % 2 == 0:
            m.beam((x+.89*u, 1.282, z+.89*v), (x+1.115*u, 1.64, z+1.115*v), .05, IRON)
            m.beam((x+.57*u, 2.94, z+.57*v), (x+.78*u, 3.403, z+.78*v), .047, DARK)
        if i % 2 == 1:
            m.pipe([(x+1.015*u, 1.415, z+1.015*v), (x+1.015*u, .963, z+1.015*v),
                    (x+.728*u, .815, z+.728*v)], .059, IRON, 8)
            m.cyl((x+1.015*u, 1.076, z+1.015*v), .089, .077, ENAMEL, 'y', 10)
    m.ring((x, 1.418, z), 1.02, .097, STEEL)
    _ladder(m, x-.586, 1.169, .429, 1.959)
    _ladder(m, x, 1.06, 1.74, 3.654)
    m.box((x, 3.44, 1.01), (.324, .121, .172), IRON)
    # Hearth opening and pouring launder.
    m.box((x, .697, 1.013), (.652, .474, .399), CAST)
    m.box((x, .728, 1.219), (.468, .313, .041), INK)
    m.box((x, .665, 1.25), (.321, .124, .033), WHITE, .012)
    for off in (-.251, .251):
        m.beam((x+off, .644, 1.199), (x+off, .462, 1.855), .084, IRON)
    m.beam((x, .608, 1.199), (x, .426, 1.855), .052, STEEL, .462)
    # Two banks of preheaters with bus pipes and vent caps.
    for i, vz in enumerate((-1.179, -.153)):
        xx = 1.347
        _skid(m, xx, vz, .938, .946, .397)
        h = 2.815-i*.573
        m.cyl((xx, h/2+.2, vz), .398, h-.397, ENAMEL, 'y', 28)
        m.ball((xx, h, vz), (.399, .279, .399), WHITE, 20)
        for yy in (.467, .996, h-.26, h):
            m.cyl((xx, yy, vz), .429, .082, IRON, 'y', 24)
        for j in range(8):
            a = j*tau/8
            m.cyl((xx+.402*cos(a), (h+1)/2, vz+.402*sin(a)), .021, h-1, CAST, 'y', 6)
        m.pipe([(xx, h+.225, vz), (xx, h+.526, vz), (.361, h+.526, vz),
                (.361, h+.526, z), (x+.39, h+.526, z)], .113, CAST)
        m.cyl((xx, h+.292, vz), .158, .069, DARK, 'y', 16)
        m.cyl((.906, h+.526, vz), .163, .073, DARK, 'x', 16)
    # Flue and breeching behind the shaft.
    xx, zz = -.964, -1.374
    m.cyl((xx, 2.67, zz), .366, 4.86, CAST, 'y', 28, .248)
    for y, r, h, c in ((.5, .419, .52, IRON), (1.62, .361, .097, IRON), (3.1, .322, .092, IRON),
                       (4.578, .29, .34, DARK), (4.965, .3, .287, DARK), (5.1, .238, .02, INK)):
        m.cyl((xx, y, zz), r, h, c, 'y', 24)
    m.ring((xx, 5.104, zz), .265, .035, ENAMEL)
    m.pipe([(xx, 3.87, zz), (x, 3.87, zz), (x, 3.87, -.241)], .119, DARK)
    # Forced-draft blower and volute.
    bx, by, bz = 1.094, 1.048, 1.065
    _skid(m, bx, bz, 1.32, 1.121, .433)
    m.box((bx, .561, bz), (.691, .271, .638), STEEL)
    m.cyl((bx, by, bz), .539, .684, ENAMEL, 'z', 28)
    m.cyl((bx, by, 1.431), .463, .082, DARK, 'z', 28)
    m.pipe([(bx, by, .728), (bx, 1.421, .532), (.425, 1.421, .532)], .124, IRON)
    with m.spin((bx, by, 1.502), 'z', -164):
        for i in range(9):
            a = i*tau/9
            m.beam((bx, by, 1.502), (bx+.401*cos(a), by+.401*sin(a), 1.502), .095, CAST, .056)
        m.cyl((bx, by, 1.501), .112, .142, WHITE, 'z', 16)
    m.ring((bx, by, 1.571), .427, .024, IRON, 'z')
    for i in (-1, 0, 1):
        length = (.427**2-(.199*i)**2)**.5
        m.box((bx, by+i*.199, 1.58), (length*2, .028, .032), DARK, 0)


def _dial(m, x, y, z, r=.137):
    m.cyl((x, y, z+.027), r, .057, DARK, 'z', 24)
    m.cyl((x, y, z+.059), r*.863, .017, WHITE, 'z', 24)
    for i in range(9):
        a = (i-4)*pi/5.7
        m.box((x+.69*r*sin(a), y+.69*r*cos(a), z+.069),
              (.076*r, .17*r, .008), IRON, 0, (0, 0, -degrees(a)))
    m.beam((x, y, z+.076), (x+.33*r, y+.447*r, z+.076), .079*r, INK)
    m.cyl((x, y, z+.078), r*.129, .02, INK, 'z', 8)


def press(m):
    """Four-post ram with a keyed flywheel and guided bolster."""
    _skid(m, 0, 0, 3.242, 2.701, .463)
    m.box((0, .676, 0), (2.938, .446, 1.859), CAST, .058)
    m.box((0, .899, 0), (3.043, .107, 1.929), DARK, .018)
    m.box((0, .988, 0), (1.643, .083, 1.37), ENAMEL)
    # Cast end housings and exposed tie rods.
    for s in (-1, 1):
        x = 1.135*s
        m.box((x, 1.984, 0), (.443, 2.106, .51), CAST, .052)
        for t in (-1, 1):
            z = .635*t
            m.box((x, 1.957, z), (.429, 2.113, .413), ENAMEL, .047)
            m.box((x, 1.974, z+t*.21), (.158, 1.818, .022), STEEL, .009)
            m.box((x, 1.974, z+t*.226), (.048, 1.818, .021), WHITE, 0)
            for y in (1.013, 2.845):
                m.box((x, y, z), (.533, .163, .503), WHITE)
            m.cyl((.81*s, 1.912, z), .063, 1.931, STEEL, 'y', 14)
            for y in (1.032, 2.651):
                m.cyl((.81*s, y, z), .109, .176, DARK, 'y', 12)
            m.cyl((x, 3.51, z), .156, .196, DARK, 'y', 6)
            m.cyl((x, 3.62, z), .096, .09, CAST, 'y', 12)
        m.pipe([(1.34*s, 1.26, 0), (1.556*s, 1.26, 0), (1.556*s, 3.019, 0),
                (1.34*s, 3.019, 0)], .058, DARK)
        for y in (1.49, 2.765):
            m.cyl((1.556*s, y, 0), .084, .081, CAST, 'y', 12)
        for i in range(4):
            m.box((x, .584+i*.072, .939), (.441, .035, .039), IRON, 0)
    # Notched work bed and feed apron.
    for i in range(6):
        m.box(((i-2.5)*.212, 1.061, 0), (.186, .082, 1.326), IRON, .012)
    m.box((0, 1.124, 0), (1.134, .039, .954), WHITE, .009)
    for z in (-1.43, 1.43):
        for x in (-.635, .635):
            m.box((x, .762, z), (.093, .597, .688), IRON)
        for x in (-.59, .59):
            m.box((x, .627, z), (.117, .358, .293), CAST)
        for i in range(4):
            m.cyl((0, 1.018, z+(i-1.5)*.189), .087, 1.195, STEEL, 'x', 12)
    # Crown, cylinder and ram. The die face meets the billet once per rev.
    m.box((0, 3.102, 0), (2.913, .732, 1.81), ENAMEL, .071)
    m.box((0, 2.724, 0), (2.922, .094, 1.895), DARK)
    m.box((0, 3.454, 0), (2.967, .1, 1.919), WHITE)
    m.cyl((0, 2.531, 0), .526, .376, STEEL)
    m.cyl((0, 2.353, 0), .571, .107, DARK)
    with m.slide((0, -.667, 0), 2.5):
        m.cyl((0, 2.58, 0), .417, 1.051, CAST)
        m.box((0, 2.061, 0), (1.736, .235, 1.437), WHITE)
        for x in (-.81, .81):
            for z in (-.635, .635):
                m.cyl((x, 2.057, z), .118, .301, IRON, 'y', 14)
        m.box((0, 1.887, 0), (1.119, .153, .935), DARK)
        m.box((0, 2.069, .724), (1.238, .142, .028), INK, .01)
        for j in range(7):
            m.box(((j-3)*.157, 2.069, .745), (.062, .154, .013), ENAMEL, 0, (0, 0, -31))
    # Cabling in the service way behind the arm, with an access hatch.
    m.box((0, 1.384, -.83), (.855, .493, .147), IRON)
    m.box((0, 1.384, -.916), (.786, .416, .055), CAST)
    for i in range(5):
        m.box((0, 1.24+.07*i, -.95), (.611, .031, .025), DARK, 0)
    for s in (-1,1):
        m.pipe([(s*.39, 1.397, -.837), (s*.58, 1.397, -.837),
                (s*.58, 2.769, -.837)], .037, DARK, 8)
    # Main flywheel and eccentric balance weight.
    m.cyl((0, 3.188, .955), .338, .271, IRON, 'z')
    with m.spin((0, 3.188, 1.196), 'z', -144):
        _wheel(m, 0, 3.188, 1.196, 1.063, 12)
        for i in range(11):
            a = (i-5)*.115
            m.box((.752*sin(a), 3.188-.752*cos(a), 1.196), (.107, .208, .146), DARK, .005,
                  (0, 0, degrees(a)))
        m.cyl((0, 2.461, 1.311), .113, .119, ENAMEL, 'z', 16)
    # Crown inspection plates and the oil return header.
    for sign in (-1, 1):
        m.box((1.462*sign, 3.114, -.563), (.047, .392, .479), STEEL, .008)
        for i in range(5):
            m.box((1.494*sign, 3.114, -.742+.087*i), (.029, .304, .042), DARK, 0)
        for j in range(2):
            m.cyl((sign*1.126, 3.146, -.934+j*1.868), .042, .105, IRON, 'z', 6)
        m.pipe([(.664*sign, 3.826, -.232), (.894*sign, 3.826, -.232),
                (.894*sign, 3.513, -.232)], .084, IRON)
        m.cyl((.894*sign, 3.562, -.232), .131, .145, STEEL, n=12)
        m.box((1.134*sign, 3.126, -.915), (.298, .323, .031), IRON, .008)
    m.box((0, 3.12, -.924), (1.537, .342, .073), CAST)
    for xx in (-.538, -.205, .128, .461):
        m.box((xx, 3.118, -.973), (.186, .205, .037), DARK, .009)
    _plaque(m, 0, 3.092, .905, .651)
    # Cabinet with pressure gauge and oil manifold.
    m.box((1.297, 1.599, 1.081), (.588, .854, .562), CAST)
    m.box((1.297, 1.599, 1.371), (.524, .782, .058), WHITE, .012)
    _dial(m, 1.297, 1.778, 1.4, .168)
    for i in range(3):
        m.cyl((1.147+i*.15, 1.479, 1.42), .047, .081, DARK, 'z', 12)
    _plaque(m, 1.297, 1.316, 1.4, .395)
    _motor(m, 0, 3.826, -.236, .323, 1.538)
    for x in (-.66, -.33, 0, .33, .66):
        m.box((x, .684, .942), (.28, .166, .052), IRON, .013)
        m.cyl((x, .684, .989), .056, .047, CAST, 'z', 6)


def mill(m):
    """Reversing four-high rolling stand with separate upper and lower roll trains."""
    _skid(m, 0, 0, 3.45, 2.536, .464)
    # Twin steel arches seen end on. Window between columns leaves the journals open.
    for s in (-1, 1):
        z = s*.932
        m.box((0, .692, z), (2.118, .462, .572), CAST, .052)
        for x in (-.826, .826):
            m.box((x, 1.776, z), (.402, 2.428, .423), ENAMEL, .047)
            m.box((x, 1.714, z+s*.217), (.179, 1.763, .022), STEEL, .009)
            m.box((x, 1.714, z+s*.236), (.082, 1.675, .024), WHITE, .008)
            for y in (.614, 2.782):
                m.box((x, y, z), (.513, .22, .547), WHITE)
                m.cyl((x, y, z+s*.283), .078, .06, DARK, 'z', 6)
            m.pipe([(x, .889, z), (x*1.38, .889, z),
                    (x*1.38, 2.725, z), (x, 2.725, z)], .052, IRON)
            for y in (1.241, 2.426):
                m.cyl((x*1.38, y, z), .074, .1, CAST, 'y', 10)
        m.box((0, 2.873, z), (2.133, .429, .587), ENAMEL, .058)
        m.box((0, 3.079, z), (2.187, .129, .633), DARK)
        # Screwdown wheel and threaded ram.
        m.cyl((0, 2.852, z), .18, 1.231, IRON)
        for i in range(6):
            m.cyl((0, 3.185+i*.052, z), .214, .026, CAST, 'y', 16)
        m.ring((0, 3.471, z), .47, .056, IRON)
        for a in (0, pi/3, 2*pi/3):
            m.box((0, 3.471, z), (.94, .058, .079), IRON, .01, (0, degrees(a), 0))
        m.cyl((0, 3.47, z), .145, .11, ENAMEL, 'y', 6)
        m.cyl((.468, 3.572, z), .051, .221, DARK, 'y', 12)
        m.box((0, 1.711, z), (1.266, 1.863, .395), DARK)
        if s == 1:
            _plaque(m, 0, 2.885, 1.226, .744)
    # Four rotating cylinders with staggered index marks on the outboard journals.
    for y, r, speed in ((.959, .324, 64), (1.493, .205, -101),
                        (1.951, .205, 101), (2.485, .324, -64)):
        for s in (-1, 1):
            m.box((0, y, s*1.141), (.932, 1.8*r, .159), STEEL, .022)
            m.cyl((0, y, s*1.202), r*.895, .131, INK, 'z', 20)
        with m.spin((0, y, 0), 'z', speed):
            m.cyl((0, y, 0), r, 1.415, ENAMEL, 'z', 28)
            m.cyl((0, y, 0), .124, 2.683, IRON, 'z', 16)
            for s in (-1, 1):
                m.cyl((0, y, s*1.292), r*.733, .087, CAST, 'z', 20)
                m.cyl((0, y, s*1.361), r*.404, .097, DARK, 'z', 6)
                m.box((r*.562, y, s*1.344), (r*.245, .038, .021), WHITE, 0)
                m.cyl((0, y, s*.593), r+.009, .078, IRON, 'z', 24)
    # Pierced service bridges and entry / exit tables.
    for x in (-.805, .805):
        m.box((x, 2.946, 0), (.231, .202, 1.629), ENAMEL)
        _rail(m, (x, 3.046, -.658), (x, 3.046, .658), .272)
    for s in (-1, 1):
        for z in (-.575, .575):
            m.box((1.368*s, 1.578, z), (1.042, .173, .102), DARK, .008)
            for xx in (1.047, 1.648):
                m.box((xx*s, 1.008, z), (.107, 1.098, .105), CAST, .008)
                m.box((xx*s, .509, z), (.19, .113, .207), IRON, .013)
            m.beam((1.047*s, .531, z), (1.648*s, 1.503, z), .064, STEEL)
        for i in range(7):
            x = (.404+.225*i)*s
            m.cyl((x, 1.591, 0), .102, 1.041, STEEL, 'z', 12)
            for t in (-1, 1):
                m.cyl((x, 1.591, t*.623), .036, .066, ENAMEL, 'z', 8)
    m.box((0, 1.721, 0), (3.703, .046, .82), DARK, .012)
    for x in (-1.479, 1.479):
        _motor(m, x, .696, 0, .231, .649)


def generator(m):
    """Induced-draught cooling tower, turbine, alternator and switchyard."""
    x, z = -.798, -.762
    m.cyl((x, .36, z), 1.083, .239, DARK, n=36)
    m.cyl((x, .482, z), 1.091, .077, CAST, n=36)
    m.cyl((x, .674, z), .811, .368, INK, n=32)
    for i in range(24):
        a = i*tau/24
        b = a+.102*(-1 if i%2 else 1)
        m.beam((x+1.028*cos(a), .511, z+1.028*sin(a)),
               (x+.969*cos(b), .879, z+.969*sin(b)), .071, CAST)
    # Thin shell of revolution, from the inlet up to the fan's diffuser.
    def radius(y):
        return .602*(1+((y-3.063)/1.643)**2)**.5
    cuts = [.85, 1.11, 1.37, 1.65, 1.92, 2.194, 2.437, 2.68, 2.94,
            3.13, 3.364, 3.428, 3.658, 3.714, 3.93]
    for low, high in zip(cuts, cuts[1:]):
        tone = DARK if low in (3.364, 3.658) else IRON if low == 3.428 else ENAMEL
        m.cyl((x, (low+high)/2, z), radius(low), high-low, tone, 'y', 40, radius(high))
    for y in (.862, 1.372, 2.196, 2.941, 3.919):
        m.ring((x, y, z), radius(y), .026 if y in (.862, 3.919) else .011, CAST, n=40)
    m.cyl((x, 3.966, z), .712, .091, WHITE, n=40)
    m.cyl((x, 4.011, z), .64, .019, INK, n=40)
    m.ring((x, 4.027, z), .684, .037, CAST, n=40)
    with m.spin((x, 4.03, z), 'y', 77):
        for i in range(9):
            a = i*tau/9
            m.box((x+.361*cos(a), 4.039, z+.361*sin(a)), (.491, .03, .115),
                  STEEL, .008, (12, -degrees(a)-13, 0))
        m.cyl((x, 4.06, z), .163, .101, CAST, n=20)
    # Steam stage and turbine bearing blocks.
    tz, ty = 1.067, 1.13
    _skid(m, 0, tz, 3.524, 1.47, .507)
    m.box((-.952, .654, tz), (1.276, .304, .761), IRON)
    m.cyl((-.957, ty, tz), .579, 1.192, ENAMEL, 'x', 32, .376)
    for i in range(7):
        xx = -1.553+i*.199
        r = .605-i*.034
        m.cyl((xx, ty, tz), r, .048, DARK if i in (0, 6) else CAST, 'x', 24)
        for s in (-1, 1):
            m.box((xx, ty, tz+s*r), (.072, .137, .078), STEEL, .008)
            m.cyl((xx, ty+.09, tz+s*r), .028, .048, INK, 'y', 6)
    m.cyl((-1.654, ty, tz), .306, .169, STEEL, 'x')
    m.cyl((-1.755, ty, tz), .128, .091, DARK, 'x', 8)
    m.pipe([(-1.319, 1.506, tz), (-1.319, 2.023, tz), (-1.319, 2.023, .512),
            (-1.319, 1.787, .285), (-1.319, .665, .285), (-1.319, .665, -.117)], .139, STEEL)
    m.pipe([(-.529, 1.465, tz), (-.529, 1.911, tz), (-.529, 1.911, .434),
            (-.529, .666, .434), (-.529, .666, -.106)], .089, IRON)
    for yy in (1.317, 1.694):
        m.cyl((-1.319, yy, .285), .181, .068, IRON)
    _motor(m, 1.006, ty, tz, .568, 1.279)
    m.box((1.002, .542, tz), (1.236, .078, .956), IRON)
    # Visible shaft coupling with fins and keyed collars.
    with m.spin((0, ty, tz), 'x', 144):
        m.cyl((0, ty, tz), .147, .831, DARK, 'x', 20)
        for xx in (-.217, .217):
            m.cyl((xx, ty, tz), .283, .195, CAST, 'x', 20)
            for i in range(8):
                a = i*tau/8
                m.box((xx, ty+.284*cos(a), tz+.284*sin(a)), (.201, .034, .088),
                      IRON, 0, (degrees(a), 0, 0))
    # Three enamel bushings and cooling fins on the step-up transformer.
    _skid(m, 1.065, -.761, 1.417, 1.851, .421)
    m.box((1.057, 1.148, -.748), (1.034, 1.48, 1.482), CAST, .06)
    for i in range(10):
        for s in (-1, 1):
            m.box((1.057+.545*s, 1.13, -1.373+i*.138), (.306, 1.183, .068), IRON, .01)
    m.box((1.057, 1.874, -.748), (1.299, .138, 1.737), ENAMEL)
    for zz in (-1.217, -.748, -.279):
        m.cyl((1.057, 2.297, zz), .097, .742, DARK, n=12)
        for i in range(6):
            m.cyl((1.057, 2.062+.086*i, zz), .178, .061, WHITE, 'y', 16, .127)
        m.cyl((1.057, 2.659, zz), .126, .097, IRON, n=8)
    for xx in (.833, 1.261):
        m.pipe([(xx, 1.233, .624), (xx, 1.233, .203), (xx, .966, .203),
                (xx, .966, -.053)], .052, DARK, 10)
    _plaque(m, 1.057, 1.53, -.007, .756)
    # Electrical inspection cover and compressor line.
    m.box((1.057, 1.22, -1.511), (.814, .829, .064), ENAMEL)
    for s in (-1, 1):
        for t in (-1, 1):
            m.cyl((1.057+s*.346, 1.217+t*.352, -1.559), .029, .049, DARK, 'z', 6)
    for i in range(6):
        m.box((1.057, 1.031+i*.074, -1.556), (.562, .035, .044), IRON, 0)
    m.pipe([(.894, .757, -1.463), (.894, .757, -1.706),
            (-.333, .757, -1.706), (-.333, .757, -1.397)], .063, IRON, 8)


def pump(m):
    """Walking beam pump with radiused horsehead, two bridle wires and polished rod."""
    x, y, radius = .112, 2.69, 1.343
    well = x+radius
    _skid(m, -.014, .016, 3.615, 1.815, .435)
    # A-frame, foot saddles and bearing caps.
    for s in (-1, 1):
        for t in (-1, 1):
            xx, zz = x+.718*t, s*.755
            m.box((xx, .501, zz), (.346, .133, .307), DARK)
            m.beam((xx, .544, zz), (x+.063*t, y, s*.436), .145, ENAMEL)
            m.beam((xx, .544, zz+s*.073), (x+.063*t, y, s*.509), .057, WHITE)
        for i in range(3):
            h = .92+i*.526
            w = .607-i*.161
            z = (.699-i*.079)*s
            m.beam((x-w, h, z), (x+w, h, z), .075, IRON)
            if i < 2:
                m.beam((x-w, h, z), (x+w-.161, h+.526, z-s*.079), .047, STEEL)
                m.beam((x+w, h, z), (x-w+.161, h+.526, z-s*.079), .047, STEEL)
        m.box((x, y-.084, s*.431), (.537, .202, .231), DARK)
        m.cyl((x, y, s*.431), .169, .294, CAST, 'z', 18)
        m.cyl((x, y, s*.603), .104, .106, DARK, 'z', 6)
    m.cyl((x, y, 0), .119, 1.017, DARK, 'z', 18)
    # Machined I-section with flanges and a segmented swept end.
    with m.hinge((x, y, 0), 'z', 8, 4.0):
        m.box((-.174, y, 0), (2.771, .351, .187), ENAMEL)
        for s in (-1, 1):
            m.box((-.174, y+s*.182, 0), (2.752, .071, .509), DARK, .014)
            for i in range(11):
                m.box((-1.456+.241*i, y, s*.159), (.04, .309, .134), WHITE, 0)
        # A pair of cheeks cut to a constant radius around the fulcrum.
        for i in range(-6, 7):
            a = i*.085
            co, si = cos(a), sin(a)
            for s in (-1, 1):
                zz = .253*s
                m.box((x+1.173*co, y+1.173*si, zz), (.331, .113, .106),
                      DARK, .005, (0, 0, degrees(a)))
                m.box((x+1.321*co, y+1.321*si, zz), (.046, .116, .125),
                      ENAMEL, 0, (0, 0, degrees(a)))
                if i%2 == 0:
                    m.cyl((x+1.195*co, y+1.195*si, zz+s*.057), .034, .023, CAST, 'z', 8)
            m.box((x+1.296*co, y+1.296*si, 0), (.057, .117, .431),
                  STEEL, 0, (0, 0, degrees(a)))
        for s in (-1, 1):
            m.beam((.841, y, s*.188), (1.068, y+s*.563, s*.241), .082, CAST)
        m.cyl((-1.309, y, 0), .151, .944, IRON, 'z', 14)
        for zz in (-.414, .414):
            m.cyl((-1.309, y, zz), .157, .138, ENAMEL, 'z', 14)
            m.cyl((-1.309, y, zz), .081, .174, DARK, 'z', 8)
    # Replaceable deep well gland and the hydraulic tail ram.
    for yy, r, h, tone in ((.541, .291, .173, DARK), (.857, .174, .511, CAST),
                           (.764, .233, .081, DARK), (1.113, .247, .094, IRON),
                           (1.242, .166, .175, ENAMEL), (1.337, .213, .062, IRON)):
        m.cyl((well, yy, 0), r, h, tone)
    for zz in (-.212, .212):
        m.cyl((well, 2.416, zz), .017, .548, INK, n=8)
    with m.slide((0, .374, 0), 4.0):
        m.cyl((well, 1.338, 0), .059, .856, STEEL, n=12)
        m.box((well, 1.761, 0), (.144, .11, .529), IRON)
        for zz in (-.212, .212):
            m.cyl((well, 1.746, zz), .052, .171, ENAMEL, n=8)
            m.cyl((well, 1.973, zz), .025, .439, IRON, n=8)
    with m.slide((0, -.395, 0), 4.0):
        m.cyl((-1.309, 2.25, 0), .103, 1.28, CAST, n=16)
    m.cyl((-1.309, 1.186, 0), .22, 1.491, IRON)
    for yy in (.573, 1.496, 1.896):
        m.cyl((-1.309, yy, 0), .285, .109, CAST, n=16)
    m.box((-1.309, 1.01, .468), (.749, 1.143, .781), ENAMEL, .057)
    m.cyl((-1.309, 1.016, .897), .307, .185, DARK, 'z', 20)
    with m.spin((-1.309, 1.016, 1.146), 'z', 90):
        _wheel(m, -1.309, 1.016, 1.146, .542, 8)
        m.cyl((-1.309, 1.016, 1.011), .11, .437, STEEL, 'z', 16)
        m.cyl((-1.048, 1.016, 1.22), .146, .116, CAST, 'z', 16)
    # Braced separator drum behind the rocker and a paired valve station.
    for xx in (-1.23, .081):
        m.box((xx, .466, -1.397), (.185, .449, .716), IRON)
    m.cyl((-.548, .899, -1.397), .426, 1.858, WHITE, 'x', 24)
    for xx in (-1.478, .383):
        m.ball((xx, .899, -1.397), (.25, .426, .426), ENAMEL, 18)
    for xx in (-1.358, -.239, .259):
        m.cyl((xx, .899, -1.397), .449, .073, DARK, 'x', 24)
    m.pipe([(well, .924, 0), (well, .924, -1.397), (.539, .924, -1.397)], .095, IRON)
    for xx in (.811, 1.216):
        m.cyl((xx, 1.009, -1.397), .129, .323, STEEL, n=10)
        m.cyl((xx, 1.194, -1.397), .053, .197, IRON, n=10)
        m.ring((xx, 1.306, -1.397), .145, .024, DARK, n=20)
        m.box((xx, 1.306, -1.397), (.289, .046, .041), DARK, 0)
    _skid(m, .607, 1.378, 1.686, .771, .405)
    _motor(m, .848, .69, 1.378, .28, .917)
    m.box((.075, .817, 1.378), (.521, .831, .524), ENAMEL)
    _dial(m, .075, 1.011, 1.641, .144)
    _plaque(m, .075, .66, 1.641, .411)
    for i in range(5):
        m.box((-.931, .98+i*.073, .413), (.031, .033, .43), IRON, 0)
    m.cyl((-.601, 1.391, -1.397), .112, .222, DARK, n=12)
    m.cyl((-.601, 1.539, -1.397), .173, .103, CAST, n=12)
    m.pipe([(-1.309, 1.425, 0), (-1.309, 1.425, -.568), (-1.309, .903, -.568),
            (-1.309, .903, -1.039)], .069, DARK)
    m.pipe([(.817, .681, 1.379), (.596, .681, 1.379), (.596, .681, 1.016),
            (-1.311, .681, 1.016), (-1.311, .681, .854)], .037, DARK, 8)


def washer(m):
    """Rotary trommel on paired trunnions. A stationary spray bar washes the screen."""
    x, y = -.309, 1.745
    _skid(m, x, 0, 2.413, 3.489, .464)
    # A box sump beneath the drum, with pressed stiffening ribs.
    m.box((x, .633, .165), (1.84, .353, 2.787), CAST)
    m.box((x, .809, .164), (1.747, .055, 2.69), INK)
    for s in (-1, 1):
        m.box((x+s*.918, .797, .164), (.101, .118, 2.839), DARK)
        for i in range(7):
            m.box((x+s*.947, .627, -1.066+i*.409), (.076, .318, .067), STEEL, .009)
    for z in (-.571, 1.042):
        for s in (-1, 1):
            xx = x+s*.813
            m.box((xx, .892, z), (.285, .855, .329), ENAMEL)
            m.box((xx, .533, z), (.444, .154, .459), IRON)
            m.cyl((xx, 1.298, z), .155, .421, DARK, 'z', 20)
            m.cyl((xx, 1.298, z), .069, .474, CAST, 'z', 8)
            m.beam((xx, 1.057, z), (x+s*1.071, .514, z), .106, STEEL)
    # Spaced longitudinal ribs over the darker screening surface.
    with m.spin((x, y, 0), 'z', 48):
        m.cyl((x, y, .224), .682, 2.197, IRON, 'z', 36)
        for i in range(24):
            a = tau*i/24
            m.box((x+.688*cos(a), y+.688*sin(a), .214), (.051, .091, 2.151),
                  CAST if i%3 else ENAMEL, 0, (0, 0, degrees(a)))
        for i in range(12):
            z = -.785+i*.184
            m.cyl((x, y, z), .704, .027, STEEL, 'z', 32)
        for z in (-.815, -.571, .241, 1.042, 1.288):
            m.cyl((x, y, z), .759, .139, ENAMEL, 'z', 32)
            for s in (-1, 1):
                m.cyl((x, y, z+s*.071), .776, .039, DARK, 'z', 32)
        m.cyl((x, y, 1.388), .632, .051, INK, 'z', 36)
        m.ring((x, y, 1.433), .625, .04, STEEL, 'z', 40)
        for i in range(12):
            a = tau*i/12
            m.cyl((x+.707*cos(a), y+.707*sin(a), 1.371), .032, .036, DARK, 'z', 6)
            if i%2 == 0:
                m.beam((x, y, 1.444), (x+.607*cos(a), y+.607*sin(a), 1.444),
                       .085, ENAMEL, .068)
        m.cyl((x, y, 1.467), .169, .155, IRON, 'z', 18)
        m.cyl((x, y, 1.562), .119, .088, CAST, 'z', 6)
    # Slurry overflow lip.
    m.box((x, .746, 1.676), (1.399, .081, .364), STEEL, .009, (12, 0, 0))
    for s in (-1, 1):
        m.box((x+s*.682, .815, 1.676), (.068, .202, .368), DARK, .009, (12, 0, 0))
    # Fixed feed casing and flared hopper. Coal pieces stay below the lip.
    for s in (-1, 1):
        for t in (-1, 1):
            m.box((x+s*.724, 1.542, -1.298+t*.317), (.121, 2.151, .128), IRON, .013)
        m.beam((x+s*.724, .548, -1.605), (x+s*.724, 1.611, -.963), .059, CAST)
    m.box((x, 1.902, -1.292), (1.273, 1.288, .773), CAST)
    m.cyl((x, y, -.907), .502, .297, STEEL, 'z', 20)
    m.box((x, 2.497, -1.29), (1.763, .164, .959), DARK)
    m.box((x, 2.79, -1.289), (1.311, .512, .731), IRON)
    for s in (-1, 1):
        m.box((x+s*.751, 2.885, -1.289), (.088, .841, 1.034),
              ENAMEL, .01, (0, 0, -25*s))
        m.box((x, 2.873, -1.289+s*.424), (1.613, .739, .098),
              ENAMEL, .01, (13*s, 0, 0))
        m.box((x, 3.256, -1.289+s*.501), (1.956, .092, .103), DARK, .013)
        m.box((x+s*.925, 3.256, -1.289), (.105, .092, .917), DARK, .013)
    m.box((x, 3.183, -1.289), (1.755, .082, .911), IRON)
    for i in range(5):
        for j in range(3):
            m.box((x+(i-2)*.311, 3.217, -1.289+(j-1)*.231),
                  (.265, .136+.051*sin(12*i+j), .218), 67+((i+j*3)*19)%72,
                  .039, (i*17, 22+31*i, 19*j))
    # Retainer straps and clean-out hatch on the back of the hopper.
    m.box((x, 1.921, -1.691), (.968, .942, .074), IRON)
    m.box((x, 1.921, -1.729), (.843, .814, .044), ENAMEL)
    for s in (-1, 1):
        for t in (-1, 1):
            m.cyl((x+s*.351, 1.922+t*.343, -1.76), .031, .042, DARK, 'z', 6)
        m.box((x+s*.143, 1.911, -1.784), (.041, .051, .091), DARK, 0)
    m.box((x, 1.911, -1.825), (.327, .053, .038), DARK, 0)
    # Spray nozzles, inlet pressure vessel and check valve.
    m.pipe([(1.337, 1.965, -.956), (1.337, 2.839, -.956),
            (1.337, 2.839, -.505), (x, 2.839, -.505), (x, 2.839, 1.335)], .078, DARK)
    for i in range(5):
        zz = -.301+i*.362
        m.cyl((x, 2.816, zz), .118, .089, CAST, 'z', 12)
        m.cyl((x, 2.715, zz), .078, .145, STEEL, 'y', 12, .044)
    _skid(m, 1.336, -.939, .936, 1.2, .365)
    m.cyl((1.336, 1.226, -.939), .392, 1.726, ENAMEL)
    m.ball((1.336, 2.09, -.939), (.393, .231, .393), WHITE, 18)
    for yy in (.471, .913, 1.886, 2.096):
        m.cyl((1.336, yy, -.939), .42, .084, IRON)
    _dial(m, 1.336, 1.58, -.55, .167)
    m.pipe([(1.336, .788, -.71), (1.336, .788, .377), (1.336, .691, .801)], .113, IRON)
    _skid(m, 1.339, .976, .943, 1.275, .404)
    _motor(m, 1.339, .757, .976, .342, .79)
    _ladder(m, -1.627, .566, .24, 1.665)
    m.box((-1.621, 1.359, -.414), (.436, .129, 1.927), CAST)
    for zz in (-1.214, .334):
        m.box((-1.709, .792, zz), (.093, 1.102, .094), DARK)
    _rail(m, (-1.793, 1.415, -1.329), (-1.793, 1.415, .304))


def _freight(m, x, y, z, tone=CAST, band=DARK):
    m.box((x, y, z), (.884, .442, .633), tone, .021)
    for i in range(6):
        m.box((x-.361+i*.144, y, z+.321), (.069, .376, .027), band, 0)
    for s in (-1, 1):
        m.box((x+s*.303, y, z), (.051, .464, .689), band, 0)
        m.box((x, y+s*.202, z), (.917, .049, .67), band, 0)
        m.box((x+s*.451, y, z), (.039, .346, .031), band, 0)
    m.box((x+.089, y+.042, z+.339), (.22, .129, .018), WHITE, 0)
    m.box((x+.067, y+.064, z+.351), (.138, .031, .011), INK, 0)


def depot(m):
    """Transfer hall with a clerestory, bonded storage, and a travelling container crane."""
    _skid(m, 0, -1.023, 3.517, 1.603, .526)
    # Industrial hall and outer masonry piers.
    m.box((0, 1.315, -1.043), (3.327, 1.586, 1.402), ENAMEL, .041)
    m.box((0, 2.108, -1.036), (3.515, .115, 1.526), IRON)
    m.box((0, 2.188, -1.036), (3.584, .081, 1.582), WHITE, .012)
    for i in range(6):
        xx = (i-2.5)*.627
        m.box((xx, 1.326, -1.745), (.113, 1.503, .118), CAST, .009)
        m.box((xx, 1.338, -.321), (.107, 1.525, .161), WHITE, .009)
        if i < 5:
            m.box((xx+.314, 1.444, -1.753), (.455, .696, .047), DARK, .01)
            m.box((xx+.314, 1.445, -1.78), (.022, .693, .033), CAST, 0)
            m.box((xx+.314, 1.551, -1.78), (.455, .033, .033), CAST, 0)
    for s in (-1, 1):
        xx = s*1.665
        m.box((xx, 1.54, -1.046), (.079, .579, 1.106), DARK)
        for i in range(5):
            m.box((xx+s*.044, 1.54, -1.046+(i-2)*.194), (.039, .579, .026), CAST, 0)
        m.box((xx+s*.044, 1.644, -1.046), (.039, .027, 1.118), CAST, 0)
        m.box((xx+s*.065, 1.242, -1.046), (.146, .081, 1.158), WHITE)
        for i in range(5):
            m.box((xx+s*.032, .766+i*.068, -1.046), (.076, .029, .698), IRON, 0)
        m.box((xx, 1.295, -1.674), (.138, 1.539, .119), CAST)
        m.box((xx, 1.295, -.402), (.138, 1.539, .119), CAST)
    # Roof monitor. Overhang, light band, flashing and standing seams.
    m.box((.386, 2.464, -1.032), (2.259, .478, .758), DARK)
    for zz in (-1.442, -.621):
        m.box((.386, 2.452, zz), (2.277, .331, .063), IRON)
        for j in range(11):
            m.box((.386+.213*(j-5), 2.464, zz), (.031, .424, .076), ENAMEL, 0)
    m.box((.386, 2.709, -1.032), (2.49, .096, 1.132), WHITE)
    for i in range(12):
        m.box((.386+.211*(i-5.5), 2.767, -1.032), (.027, .027, 1.126), CAST, 0)
    # Dispatcher tower with a recessed dial and finial.
    xx = -1.218
    m.box((xx, 2.657, -1.048), (.941, 1.047, 1.226), ENAMEL)
    m.box((xx, 3.135, -1.048), (1.056, .115, 1.353), INK)
    m.box((xx, 3.224, -1.048), (1.093, .077, 1.407), WHITE)
    m.box((xx, 3.287, -1.048), (.911, .062, 1.223), CAST)
    for i in range(6):
        m.box((xx, 3.331, -1.048+(i-2.5)*.166), (.718, .037, .071), IRON, 0)
    for s in (-1, 1):
        m.box((xx+s*.475, 2.713, -1.048), (.044, .453, .938), DARK, .008)
        for i in range(4):
            m.box((xx+s*.504, 2.714, -1.048+.231*(i-1.5)), (.027, .453, .026), CAST, 0)
    _dial(m, xx, 2.707, -.433, .33)
    m.cyl((xx-.291, 3.616, -1.519), .022, .682, IRON, n=8)
    m.cyl((xx-.291, 3.982, -1.519), .073, .137, DARK, n=12)
    m.ball((xx-.291, 4.048, -1.519), .076, WHITE)
    # Freight doors, recessed loading bays, canopy and dockside goods.
    for i, xx in enumerate((-.949, .007, .949)):
        m.box((xx, 1.103, -.275), (.838, 1.157, .168), INK)
        m.box((xx, 1.711, -.255), (.917, .131, .229), CAST)
        for j in range((9, 2, 5)[i]):
            m.box((xx, 1.575-j*.111, -.178), (.776, .091, .049), STEEL, .008)
        m.box((xx, 1.91, -.3), (.692, .179, .116), DARK)
        for k in range(3):
            m.box((xx+.178*(k-1), 1.91, -.237), (.026, .179, .021), CAST, 0)
    m.box((0, .418, -.056), (3.415, .352, .497), IRON)
    m.box((0, .602, -.032), (3.457, .093, .504), CAST)
    # Bridge gantry and runway. Each bent has a diagonal brace and double rail.
    for s in (-1, 1):
        x = s*1.553
        for t in (-1, 1):
            z = .921+t*.563
            m.box((x, .357, z), (.419, .226, .316), DARK)
            m.box((x, 1.528, z), (.187, 2.156, .179), ENAMEL)
            m.box((x+s*.101, 1.508, z), (.027, 2.122, .086), STEEL, 0)
            m.box((x, 2.578, z), (.278, .183, .276), IRON)
            m.beam((x, 2.039, z), (x-s*.459, 2.591, z), .103, CAST)
        m.beam((x, .523, .353), (x, 1.388, 1.486), .069, DARK)
        for t in (-1, 1):
            m.beam((x-s*.46, 2.584, .921+t*.571),
                   (x-s*.46, 2.641, .921+t*.335), .107, DARK)
        m.beam((x, 1.388, 1.486), (x, 2.434, .353), .069, DARK)
        m.box((x, 2.634, .921), (.241, .143, 1.437), DARK)
        z = .921+s*.331
        m.box((0, 2.835, z), (3.673, .307, .159), ENAMEL)
        for y in (2.689, 2.973):
            m.box((0, y, z), (3.691, .051, .229), DARK, .008)
        for i in range(12):
            m.box(((i-5.5)*.304, 2.831, z+s*.089), (.027, .242, .05), CAST, 0)
    _plaque(m, 0, 2.84, 1.361, .578)
    m.box((0, 2.842, 1.339), (.62, .229, .044), ENAMEL, .01)
    _ladder(m, -1.548, 1.639, .243, 2.704, .271)
    # Reversible winch trolley and suspended load.
    with m.slide((1.533, 0, 0), 5.9):
        tx, tz = -.763, .921
        m.box((tx, 3.061, tz), (.795, .119, 1.059), DARK)
        _motor(m, tx, 3.288, tz, .168, .623)
        m.box((tx, 3.123, tz), (.653, .056, .424), CAST, .01)
        for s in (-1, 1):
            m.box((tx+s*.22, 2.827, tz), (.087, .43, .293), STEEL)
            for t in (-1, 1):
                m.cyl((tx+s*.274, 3.037, tz+t*.327), .081, .294, CAST, 'z', 14)
                m.cyl((tx+s*.309, 2.322, tz+t*.216), .019, .585, DARK, n=6)
        m.box((tx, 2.608, tz), (.702, .098, .508), IRON)
        m.box((tx, 2.024, tz), (.827, .127, .558), DARK)
        _freight(m, tx, 1.739, tz, WHITE, IRON)
    # Steel deck, track, buffer stops, pallets and container stacks.
    for s in (-1, 1):
        m.box((0, .312, .887+s*.283), (3.773, .087, .072), DARK, 0)
    for i in range(14):
        m.box(((i-6.5)*.243, .267, .887), (.102, .042, .753), STEEL, 0)
    m.box((0, .394, .887), (2.866, .097, .874), IRON, .012)
    _freight(m, -.965, .666, .887, CAST, DARK)
    _freight(m, 0, .666, .887, DARK, STEEL)
    _freight(m, .965, .666, .887, WHITE, IRON)
    _freight(m, .965, 1.121, .887, ENAMEL, IRON)
