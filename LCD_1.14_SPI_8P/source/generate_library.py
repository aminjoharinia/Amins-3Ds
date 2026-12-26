"""Generates LCD_1.14_SPI_8P.pretty and LCD_1.14_SPI_8P.kicad_sym.
Run: python3 generate_library.py    (Python 3.14+, no packages). Overwrites both.
The STEP files in ../3dmodels are embedded in the footprints. License: CC0 1.0.
"""
import base64, math, os, uuid
from compression import zstd   # Python 3.14 or newer
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = "LCD_1.14_SPI_8P"
OUT = f"{K}/{LIB}.pretty"
os.makedirs(OUT, exist_ok=True)
E = -15.5
SW = 0.15
CONN = "Omron_XF2M-0815-1A_1x08-1MP_P0.50mm_Horizontal"
DS = "https://omronfs.omron.com/en_US/ecb/products/pdf/en-xf2m.pdf"
NS = uuid.UUID("5b1f0c1e-1140-4135-8240-000000000008")


def mmh3(data, seed=0xABBA2345):
    """MurmurHash3 x64 128, the checksum KiCad uses for embedded files"""
    M = (1 << 64) - 1
    rot = lambda x, r: ((x << r) | (x >> (64 - r))) & M
    c1, c2, h1, h2 = 0x87c37b91114253d5, 0x4cf5ad432745937f, seed, seed

    def mix(k):
        k ^= k >> 33; k = k * 0xff51afd7ed558ccd & M
        k ^= k >> 33; k = k * 0xc4ceb9fe1a85ec53 & M
        return k ^ (k >> 33)
    n = len(data) // 16
    for i in range(n):
        k1 = int.from_bytes(data[16*i:16*i+8], "little"); k2 = int.from_bytes(data[16*i+8:16*i+16], "little")
        h1 ^= rot(k1 * c1 & M, 31) * c2 & M; h1 = ((rot(h1, 27) + h2) * 5 + 0x52dce729) & M
        h2 ^= rot(k2 * c2 & M, 33) * c1 & M; h2 = ((rot(h2, 31) + h1) * 5 + 0x38495ab5) & M
    t = data[16*n:]
    h2 ^= rot(int.from_bytes(t[8:], "little") * c2 & M, 33) * c1 & M
    h1 ^= rot(int.from_bytes(t[:8], "little") * c1 & M, 31) * c2 & M
    h1 ^= len(data); h2 ^= len(data)
    h1 = (h1 + h2) & M; h2 = (h2 + h1) & M
    h1, h2 = mix(h1), mix(h2)
    h1 = (h1 + h2) & M; h2 = (h2 + h1) & M
    return f"{h1:016X}{h2:016X}"


def embed(name):
    d = open(f"{K}/3dmodels/{name}", "rb").read()
    d += b"\n" * (-len(d) % 16)   # KiCad's checksum differs from MurmurHash3 on partial 16-byte blocks
    b = base64.b64encode(zstd.compress(d, level=15)).decode()
    lines = "\n\t\t\t\t".join(b[i:i+76] for i in range(0, len(b), 76))
    return f'\t\t(file (name "{name}") (type model)\n\t\t\t(data |{lines}|)\n\t\t\t(checksum "{mmh3(d)}"))'


class FP:
    def __init__(s, name, descr, tags, attr):
        s.n = 0
        s.files = []
        s.name = name
        s.o = [f'(footprint "{name}"', '\t(version 20241229)', '\t(generator "pcbnew")',
               '\t(generator_version "9.0")', '\t(layer "F.Cu")', f'\t(descr "{descr}")',
               f'\t(tags "{tags}")', f'\t(attr {attr})']

    def u(s):
        s.n += 1
        return f'(uuid "{uuid.uuid5(NS, s.name + str(s.n))}")'

    def prop(s, k, v, x, y, layer, size=1.0, hide=False):
        h = ' (hide yes)' if hide else ''
        s.o.append(f'\t(property "{k}" "{v}" (at {x:.4g} {y:.4g} 0) (layer "{layer}"){h} {s.u()} '
                   f'(effects (font (size {size} {size}) (thickness {size*0.15:.3g}))))')

    def text(s, t, x, y, layer, size=0.8, rot=0):
        j = ' (justify mirror)' if layer.startswith('B.') else ''
        s.o.append(f'\t(fp_text user "{t}" (at {x:.5g} {y:.5g} {rot}) (layer "{layer}") {s.u()} '
                   f'(effects (font (size {size} {size}) (thickness {size*0.15:.3g})){j}))')

    def line(s, a, b, layer, w=SW, style="solid"):
        s.o.append(f'\t(fp_line (start {a[0]:.5g} {a[1]:.5g}) (end {b[0]:.5g} {b[1]:.5g}) '
                   f'(stroke (width {w}) (type {style})) (layer "{layer}") {s.u()})')

    def path(s, pts, layer, w=SW, closed=False, style="solid"):
        q = pts + [pts[0]] if closed else pts
        for a, b in zip(q, q[1:]):
            s.line(a, b, layer, w, style)

    def rect(s, x0, y0, x1, y1, layer, w=SW, style="solid"):
        s.path([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], layer, w, True, style)

    def poly(s, pts, layer):
        p = ' '.join(f'(xy {x:.5g} {y:.5g})' for x, y in pts)
        s.o.append(f'\t(fp_poly (pts {p}) (stroke (width 0.05) (type solid)) (fill solid) (layer "{layer}") {s.u()})')

    def pad(s, num, x, y, w, h, layers):
        s.o.append(f'\t(pad "{num}" smd rect (at {x:.5g} {y:.5g}) (size {w:.4g} {h:.4g}) '
                   f'(layers {" ".join(chr(34)+l+chr(34) for l in layers)}) {s.u()})')

    def model(s, path, off=(0, 0, 0), rot=(0, 0, 0)):
        s.files.append(os.path.basename(path))
        path = "kicad-embed://" + os.path.basename(path)
        s.o.append(f'\t(model "{path}" (offset (xyz {off[0]:.5g} {off[1]:.5g} {off[2]:.5g})) (scale (xyz 1 1 1)) '
                   f'(rotate (xyz {rot[0]} {rot[1]} {rot[2]})))')

    def save(s):
        open(f"{OUT}/{s.name}.kicad_mod", "w").write("\n".join(s.o + ['\t(embedded_fonts no)', '\t(embedded_files'] + [embed(n) for n in s.files] + ['\t)', ')']) + "\n")


# Pads for Omron XF2M-0815-1A, made longer for hand soldering. a = distance from the cable entry.
PAD_LEN = 3.0              # signal pads start at a = 4.3 (Omron: 1.1 long)
MP_A, MP_LEN = 0.2, 3.0    # mounting pads: start and length along the end (Omron: 0.2, 1.5)
MP_W = 2.1                 # mounting pad width, outward from 2.55 (Omron: 1.7)
SLOT = 1.15                # PCB to folded flex; puts the tail in the connector slot


def connector(f, xf, side):
    """xf(a, c): a = distance from FPC entry face along insertion, c = across, +c towards pin 1.
    Pin numbers follow the LCD. Omron's own terminal 1 mark is at the pin 8 end."""
    S = side + "."
    vert = abs(xf(1, 0)[1] - xf(0, 0)[1]) > .5  # insertion runs along footprint Y

    def pad(num, a, c, la, lc, layers):
        x, y = xf(a, c)
        f.pad(num, x, y, *((lc, la) if vert else (la, lc)), layers)
    for i in range(8):
        c = 1.75 - 0.5 * i
        pad(str(i + 1), 4.3 + PAD_LEN / 2, c, PAD_LEN, 0.3, [S + "Cu", S + "Mask"])
        pad("", 4.85, c, 1.1, 0.25, [S + "Paste"])
    for sg in (1, -1):
        pad("MP", MP_A + MP_LEN / 2, sg * (2.55 + MP_W / 2), MP_LEN, MP_W, [S + "Cu", S + "Mask"])
        pad("", 0.95, sg * 3.4, 1.5, 1.7, [S + "Paste"])
    f.path([xf(0, 3.75), xf(4.9, 3.75), xf(4.9, 3.05), xf(5.9, 3.05), xf(5.9, -3.05), xf(4.9, -3.05),
            xf(4.9, -3.75), xf(0, -3.75)], S + "Fab", 0.1, True)
    for sg in (1, -1):
        f.path([xf(3.5, 3.89 * sg), xf(6.05, 3.89 * sg), xf(6.05, 2.25 * sg)], S + "SilkS", 0.12)
        f.path([xf(-0.14, 2.6 * sg), xf(-0.14, 3.89 * sg)], S + "SilkS", 0.12)
    f.poly([xf(7.5, 1.75), xf(7.95, 2.0), xf(7.95, 1.5)], S + "SilkS")
    f.text("1", *xf(8.55, 1.75), S + "SilkS", 0.8)
    f.text("8", *xf(8.55, -1.75), S + "SilkS", 0.8)


# ---------- stand-alone connector ----------
f = FP(CONN, f"Omron XF2M-0815-1A FPC connector, 8 pins, 0.5mm pitch, 2.0mm high, top AND bottom contact, back lock, long hand-solder pads, numbered to match the 1.14in LCD tail, {DS}",
       "FPC FFC ZIF dual contact 0.5mm XF2M", "smd")
f.prop("Reference", "REF**", 0, -7.2, "F.SilkS")
f.prop("Value", CONN, 0, 4.2, "F.Fab")
f.prop("Datasheet", DS, 0, 0, "F.Fab", hide=True)
f.prop("Description", "", 0, 0, "F.Fab", hide=True)
connector(f, lambda a, c: (c, 2.9 - a), "F")
f.text("${REFERENCE}", 0, 0.5, "F.Fab", 0.8)
f.rect(-4.9, -4.65, 4.9, 3.15, "F.CrtYd", 0.05)
f.model(f"{K}/Omron_XF2M-0815-1A.step", (0, -2.9, 0))
f.save()

# tail outline, u = distance from display edge, y in model axes (Y up)
UP = [(3.36, 5.49), (3.36, 5.78), (7.46, 5.78), (13.1, 2.25), (23, 2.25)]
LO = [(0, -3.48), (7.46, -3.48), (13.1, -2.25), (23, -2.25)]
UP0 = [(0, 5.49)] + UP
DEPTH = 2.1   # tail tip behind connector entry face


def clip(pts, u0):
    """drop the part of an outline with u < u0"""
    r = []
    for (ua, ya), (ub, yb) in zip(pts, pts[1:]):
        if ub <= u0 + 0.01:     # also skips a sliver that would make the courtyard cross itself
            continue
        if ua < u0:
            r.append((u0, ya + (yb - ya) * (u0 - ua) / (ub - ua)))
        elif not r or r[-1] != (ua, ya):
            r.append((ua, ya))
        r.append((ub, yb))
    return r


def lcd(name, step, t=None, s=0.0, foam=0, tight=None, out=None):
    """t: PCB thickness, s: straight length before the bend, foam: sheet between LCD and PCB,
    tight: (start, end) inside radii of two 90 degree bends; None = one round bend,
    out: PCB edge from the LCD edge, if it is not s"""
    fold = t is not None
    d = (f"1.14in 135x240 IPS TFT ST7789, 8-pin SPI FPC, " +
         (f"tail bends {s:g}mm from display edge round a {t}mm PCB to a connector on the back" if fold and not foam
          else f"on {foam:g}mm foam, " + (f"tail makes two 90deg bends (inside radius {tight[0]:g} and {tight[1]:g}mm)" if tight
          else "tail makes one round bend") + (f" starting {s:g}mm from display edge" if s else "") + f" round the foam and a {t}mm PCB to a connector on the back" if fold
          else "tail straight, connector on the display side") + "; connector Omron XF2M-0815-1A")
    f = FP(name, d, "LCD TFT IPS ST7789 1.14 SPI FPC", "smd exclude_from_pos_files")
    f.prop("Reference", "REF**", 0, -10.1, "F.SilkS")
    f.prop("Value", name, 0, 10.2, "F.Fab")
    f.prop("Datasheet", "http://www.buydisplay.com/download/manual/ER-TFT1.14-2_Datasheet.pdf", 0, 0, "F.Fab", hide=True)
    f.prop("Description", "", 0, 0, "F.Fab", hide=True)
    m = 0.15
    X0, X1, Y = E - m, 15.5 + m, 8.8 + m
    # display on both sides
    f.rect(E, -8.8, 15.5, 8.8, "F.Fab", 0.1)
    f.rect(-11.01, -7.43, 13.9, 7.43, "F.Fab", 0.1)
    f.text("${REFERENCE}", 1.5, 0, "F.Fab", 1)
    f.rect(-11.01, -7.43, 13.9, 7.43, "F.SilkS", 0.12, "dash")
    f.text("1.14in LCD 240x135", 1.5, -1, "F.SilkS", 1)
    f.text("ACTIVE AREA", 1.5, 1, "F.SilkS", 0.8)
    if fold:
        H = 1.32 + SLOT + t + foam      # height between the two flat parts of the tail
        if tight:
            r1, r2 = tight[0] + .06, tight[1] + .06     # to the middle of the 0.12 flex
            uf = s + math.pi / 2 * (r1 + r2) + H - r1 - r2
            tip = E - s - r1 + r2 + 23 - uf
        else:
            R = H / 2
            uf = s + math.pi * R        # tail length used when it is flat again on the back
            tip = E - 2 * s + 23 - math.pi * R
        if out is not None:
            s = out                     # from here on s only places the PCB edge
        edge = E - s
        X = lambda u: tip - (23 - u)
        front = tip - DEPTH
        side = "B"
        xf = lambda a, c: (front + a, -c)
        if s == 0:      # left display edge is the PCB edge: no silk there
            f.path([(edge + .3, -Y), (X1, -Y), (X1, Y), (edge + .3, Y)], "F.SilkS")
        else:
            f.path([(X0, 6.8), (X0, Y), (X1, Y), (X1, -Y), (X0, -Y), (X0, -6.5)], "F.SilkS")
            ue = s - 0.3
            pts = lambda P: [(E - u, -y) for u, y in P if u <= ue]
            for P in (UP0, LO):
                q = []
                for (ua, ya), (ub, yb) in zip(P, P[1:]):
                    if ua >= ue: break
                    if not q: q.append((ua + .15, ya))
                    k = min(1, (ue - ua) / (ub - ua)) if ub > ua else 1
                    q.append((ua + (ub - ua) * k, ya + (yb - ya) * k))
                f.path([(E - u, -y) for u, y in q], "F.SilkS")
        u0 = uf + 0.3
        uend = 23 - DEPTH - 0.25
        for P in (UP0, LO):
            q = clip(P, u0)
            q = [p for p in q if p[0] < uend] + [(uend, q[-1][1])]
            f.path([(X(u), -y) for u, y in q], "B.SilkS")
            f.path([(X(u), -y) for u, y in clip(P, u0 - .3)], "B.Fab", 0.1)
        f.line((tip, -2.25), (tip, 2.25), "B.Fab", 0.1)
        # display corners seen from the back
        L = 2.5
        for sx, x in ((1, X0 if s else edge + .3), (-1, X1)):
            for sy in (1, -1):
                y = -Y * sy
                f.line((x, y), (x + sx * L, y), "B.SilkS")
                if not (s == 0 and sx == 1):
                    f.line((x, y), (x, y + sy * L), "B.SilkS")
        f.text("LCD ON OTHER SIDE", 7 if s < 3 else 5, 7.6, "B.SilkS", 0.8)
        f.text("${REFERENCE}", front + 10.6, 0, "B.SilkS", 1, 90)
        if foam:
            f.text(f"{foam:g}mm FOAM UNDER LCD", 1.5, 3, "F.SilkS", 0.8)
        # board edge guide
        f.line((edge, -10.5), (edge, 10.5), "Dwgs.User", 0.1, "dash")
        f.text(f"PCB EDGE HERE ({t}mm board)", edge - 1.2, 0, "Dwgs.User", 0.8, 90)
        # courtyards
        fc = [(E - .25, -9.05), (15.75, -9.05), (15.75, 9.05), (E - .25, 9.05)]
        if s:
            fc += [(E - .25, 3.75), (edge, 3.75), (edge, -6.05), (E - .25, -6.05)]
        f.path(fc, "F.CrtYd", 0.05, True)
        up = clip(UP0, u0 - .3); lo = clip(LO, u0 - .3)
        cx = front - .25
        g = .25
        a = [(X(u), -(y + g)) for u, y in up if X(u) < cx]
        b = [(X(u), -(y - g)) for u, y in lo if X(u) < cx]
        f.path(a + [(cx, -2.5), (cx, -4.9), (front + 7.55, -4.9), (front + 7.55, 4.9), (cx, 4.9), (cx, 2.5)] + b[::-1],
               "B.CrtYd", 0.05, True)
        f.model(f"{K}/{step}", (0, 0, foam))
        f.model(f"{K}/Omron_XF2M-0815-1A.step", (front, 0, -t), (180, 0, -90))
    else:
        side = "F"
        tip = E - 23
        front = tip + DEPTH
        xf = lambda a, c: (front - a, -c)
        f.path([(X0, 6.8), (X0, Y), (X1, Y), (X1, -Y), (X0, -Y), (X0, -6.5)], "F.SilkS")
        f.rect(X0, -Y, X1, Y, "B.SilkS", SW, "dash")
        uend = 23 - DEPTH - 0.25
        for P in (UP0, LO):
            q = [(max(u, .15), y) for u, y in P if u < uend] + [(uend, P[-1][1])]
            f.path([(E - u, -y) for u, y in q], "F.SilkS")
            f.path([(E - u, -y) for u, y in q], "B.SilkS", SW, False, "dash")
            f.path([(E - u, -y) for u, y in P], "F.Fab", 0.1)
        f.line((tip, -2.25), (tip, 2.25), "F.Fab", 0.1)
        f.text("LCD ON OTHER SIDE", 0, 0, "B.SilkS", 1)
        f.rect(front - 6.05, -3.89, front + .14, 3.89, "B.SilkS", 0.12, "dash")
        g = .25
        fc = [(15.75, -9.05), (15.75, 9.05), (E - g, 9.05), (E - g, 3.73), (E - 7.46, 3.73), (E - 13.1, 2.5),
              (front + g, 2.5), (front + g, 4.9), (front - 7.55, 4.9), (front - 7.55, -4.9), (front + g, -4.9), (front + g, -2.5),
              (E - 13.1, -2.5), (E - 7.46, -6.03), (E - g, -6.03), (E - g, -9.05)]
        f.path(fc, "F.CrtYd", 0.05, True)
        f.model(f"{K}/{step}")
        f.model(f"{K}/Omron_XF2M-0815-1A.step", (front, 0, 0), (0, 0, -90))
    connector(f, xf, side)
    f.save()


for t in (0.8, 1.6):
    for s in (0, 3, 6, 9):
        n = f"LCD_1.14_SPI_8P_PCB{t}_Bend{s}mm"
        lcd(n, n + ".step", t, s)
for foam, n, s, tight in ((5, "Round", 0, None), (5, "Tight0.5mm", 0, (0.5, 1.0)), (5, "Tight1.5mm", 0, (1.5, 1.5)),
                          (5, "Bend1.5mm_Tight1.5mm", 1.5, (1.5, 1.5)), (5, "Bend3mm_Tight1.5mm", 3, (1.5, 1.5)),
                          (3, "Bend1.5mm_Tight1.5mm", 1.5, (1.5, 1.5)), (3, "Bend3mm_Tight1.5mm", 3, (1.5, 1.5))):
    n = f"LCD_1.14_SPI_8P_PCB1.6_Foam{foam}_{n}"
    lcd(n, n + ".step", 1.6, s, foam, tight)
for n, s, out in (("Curve5mm_2mm", 0, 3), ("Bend2mm_Curve5mm_2mm", 2, 5)):
    n = f"LCD_1.14_SPI_8P_PCB1.6_Foam3_{n}"
    lcd(n, n + ".step", 1.6, s, 3, (4.94, 2.0), out)    # 4.94: at 4.95 the two bends touch and the CAD model fails
lcd("LCD_1.14_SPI_8P_Flat", "LCD_1.14_SPI_8P_Flat.step")

# ---------- symbols ----------
eff = '(effects (font (size 1.27 1.27))%s)'


def symbol(name, ref, val, fp, descr, filt, pins, w, extra=()):
    ys = [p[2] for p in pins if p[3] != 'b']
    top, bot = max(ys) + 2.54, min(ys) - 2.54
    o = [f'\t(symbol "{name}" (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)']
    P = [("Reference", ref, -w, top + 1.27, ''), ("Value", val, -w, top + 3.81, ''), ("Footprint", fp, 0, 0, ' (hide yes)'),
         ("Datasheet", DS if ref == "J" else "http://www.buydisplay.com/download/manual/ER-TFT1.14-2_Datasheet.pdf", 0, 0, ' (hide yes)'),
         ("Description", descr, 0, 0, ' (hide yes)'), ("ki_keywords", "LCD TFT ST7789 SPI FPC", 0, 0, ' (hide yes)'),
         ("ki_fp_filters", filt, 0, 0, ' (hide yes)')] + [(k, v, 0, 0, ' (hide yes)') for k, v in extra]
    for k, v, x, y, h in P:
        j = ' (justify left)' if k in ("Reference", "Value") else ''
        o.append(f'\t\t(property "{k}" "{v}" (at {x:g} {y:g} 0) ' + eff % (j + h) + ')')
    o.append(f'\t\t(symbol "{name}_0_1" (rectangle (start {-w:g} {top:g}) (end {w:g} {bot:g}) (stroke (width 0.254) (type default)) (fill (type background))))')
    o.append(f'\t\t(symbol "{name}_1_1"')
    for num, nm, y, sd, ty in pins:
        at = f'{-w-2.54:g} {y:g} 0' if sd == 'l' else f'0 {bot-2.54:g} 90'
        o.append(f'\t\t\t(pin {ty} line (at {at}) (length 2.54) (name "{nm}" ' + eff % '' + f') (number "{num}" ' + eff % '' + '))')
    o += ['\t\t)', '\t\t(embedded_fonts no)', '\t)']
    return "\n".join(o)


N = [("LEDA", "passive"), ("GND", "power_in"), ("~{RESET}", "input"), ("RS/DC", "input"), ("SDA/MOSI", "bidirectional"),
     ("SCL/SCK", "input"), ("VCC", "power_in"), ("~{CS}", "input")]
Y0 = 8.89
pl = [(str(i + 1), n, Y0 - 2.54 * i, 'l', ty) for i, (n, ty) in enumerate(N)] + [("MP", "MP", 0, 'b', "passive")]
pc = [(str(i + 1), f"Pin_{i+1}", Y0 - 2.54 * i, 'l', "passive") for i in range(8)] + [("MP", "MP", 0, 'b', "passive")]
ex = [("MPN", "XF2M-0815-1A"), ("Manufacturer", "Omron")]
s = ['(kicad_symbol_lib', '\t(version 20241209)', '\t(generator "kicad_symbol_editor")', '\t(generator_version "9.0")',
     symbol("LCD_1.14_SPI_8P", "DS", "LCD_1.14_SPI_8P", f"{LIB}:LCD_1.14_SPI_8P_PCB1.6_Bend0mm",
            "1.14in 135x240 IPS TFT, ST7789, 4-wire SPI, 8-pin FPC, with XF2M-0815-1A connector", "LCD_1.14_SPI_8P*", pl, 8.89, ex),
     symbol("XF2M-0815-1A", "J", "XF2M-0815-1A", f"{LIB}:{CONN}",
            "FPC connector, 8 pins, 0.5mm, top and bottom contact", "Omron?XF2M?0815*", pc, 6.35, ex), ')']
open(f"{K}/{LIB}.kicad_sym", "w").write("\n".join(s) + "\n")
print(sorted(os.listdir(OUT)))
