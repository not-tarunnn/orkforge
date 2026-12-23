"""Reads .ork files and returns solid descriptions in cm (no Fusion imports)."""
import gzip, io, math, zipfile
import xml.etree.ElementTree as ET

BODY = ("nosecone", "bodytube", "transition")
RINGS = ("innertube", "tubecoupler", "centeringring", "bulkhead", "engineblock", "launchlug")
FINS = ("trapezoidfinset", "ellipticalfinset", "freeformfinset")

def load(path):
    data = open(path, "rb").read()
    if data[:2] == b"PK":
        z = zipfile.ZipFile(io.BytesIO(data))
        name = next(n for n in z.namelist() if n.lower().endswith(".ork"))
        data = z.read(name)
    elif data[:2] == b"\x1f\x8b":
        data = gzip.decompress(data)
    return ET.fromstring(data)

def num(e, tag, default=None):
    """Metres to cm. Handles 'auto 0.012'; a bare 'auto' or 'filled' gives default."""
    words = (e.findtext(tag) or "").split()
    try:
        return float(words[-1]) * 100
    except (IndexError, ValueError):
        return default

def raw(e, tag, default=0.0):
    v = num(e, tag)
    return default if v is None else v / 100

def shape(kind, k, u, L, R):
    if kind == "ogive" and k > 0.001:
        rho = math.sqrt((L*L + R*R) * (((2-k)*L)**2 + (k*R)**2) / (4*(k*R)**2))
        return math.sqrt(max(rho**2 - (L/k - u*L)**2, 0)) - math.sqrt(max(rho**2 - (L/k)**2, 0))
    if kind == "ellipsoid": return R * math.sqrt(max(1 - (1-u)**2, 0))
    if kind == "power": return R * u**max(k, 0.01)
    if kind == "parabolic": return R * (2*u - k*u*u) / (2 - k)
    if kind == "haack":
        t = math.acos(1 - 2*u)
        return R * math.sqrt(max(t - math.sin(2*t)/2 + k*math.sin(t)**3, 0) / math.pi)
    return R * u

def ring(x0, x1, ro, ri):
    p = [(x0, ri), (x0, ro), (x1, ro), (x1, ri)]
    return [[p[i], p[(i+1) % 4]] for i in range(4)]

def shell(x0, L, r0, r1, t, kind, k):
    """Closed profile of a hollow (or solid if t is None) curved shell."""
    n = 2 if kind == "conical" else 40
    out = []
    for i in range(n):
        u = i / (n-1)
        if kind != "conical": u = (1 - math.cos(math.pi*u)) / 2  # denser at ends
        r = r0 + shape(kind, k, u, L, r1-r0) if r1 >= r0 else r1 + shape(kind, k, 1-u, L, r0-r1)
        out.append((x0 + u*L, r))
    inner = [(x, r - t) for x, r in out if r - t > 1e-5] if t else []
    if len(inner) < 2:
        inner = [(out[0][0], 0), (out[-1][0], 0)]
    segs = [out, [out[-1], inner[-1]], inner[::-1]]
    if math.dist(inner[0], out[0]) > 1e-6:
        segs.append([inner[0], out[0]])
    return [s for s in segs if math.dist(s[0], s[-1]) > 1e-6]

def position(e, px, plen, length, default):
    node = e.find("axialoffset")
    if node is None: node = e.find("position")
    if node is None:
        method, off = default, 0.0
    else:
        method = node.get("method") or node.get("type") or default
        off = float(node.text) * 100
    return {"top": px, "middle": px + (plen-length)/2, "bottom": px + plen - length,
            "after": px + plen, "absolute": 0}.get(method, px) + off

def angle(e):
    for tag in ("angleoffset", "radialdirection", "rotation"):
        if e.findtext(tag): return float(e.findtext(tag))
    return 0.0

def fin_points(e):
    if e.tag == "freeformfinset":
        return [(float(p.get("x"))*100, float(p.get("y"))*100) for p in e.iter("point")]
    c, h = num(e, "rootchord"), num(e, "height")
    if e.tag == "ellipticalfinset":
        return [(c/2*(1-math.cos(math.pi*i/30)), h*math.sin(math.pi*i/30)) for i in range(31)]
    s, tip = num(e, "sweeplength", 0), num(e, "tipchord", 0)
    pts = [(0, 0), (s, h), (s+tip, h), (c, 0)]
    return pts[:2] + pts[3:] if tip < 1e-4 else pts

def parse(path):
    rocket = load(path).find("rocket")
    parts, warns = [], []
    body = [c for s in rocket.findall("subcomponents/stage")
            for c in s.findall("subcomponents/*") if c.tag in BODY]
    radii = []  # [fore, aft] per body component; None means 'auto'
    for c in body:
        if c.tag == "bodytube": radii.append([num(c, "radius")]*2)
        elif c.tag == "nosecone": radii.append([0, num(c, "aftradius")])
        else: radii.append([num(c, "foreradius"), num(c, "aftradius")])
    for i, c in enumerate(body):
        for end, j in ((0, i-1), (1, i+1)):
            if radii[i][end] is None and 0 <= j < len(body):
                radii[i][end] = radii[j][1-end]
        if c.tag == "bodytube":
            radii[i] = [radii[i][0] or radii[i][1]]*2
        if None in radii[i]:
            raise ValueError("cannot resolve automatic radius of " + c.findtext("name", c.tag))

    def add(name, **kw):
        parts.append(dict(name=name, **kw))

    def children(e, px, plen, ro, ri):
        kids = e.findall("subcomponents/*")
        for c in kids:
            name = c.findtext("name", c.tag)
            if c.tag in FINS:
                pts = fin_points(c)
                chord = pts[-1][0]
                x = position(c, px, plen, chord, "bottom")
                poly = [(x+a, ro+b) for a, b in pts]
                th, tl = num(c, "tabheight", 0), num(c, "tablength", 0)
                if th > 0 and tl > 0:
                    node = c.findall("tabposition")[-1:] 
                    rel = node[0].get("relativeto", "center") if node else "center"
                    off = float(node[0].text)*100 if node else 0
                    a = off + {"front": 0, "top": 0, "end": chord-tl, "bottom": chord-tl}.get(rel, (chord-tl)/2)
                    poly += [(x+a+tl, ro), (x+a+tl, ro-th), (x+a, ro-th), (x+a, ro)]
                    warns.append(name + ": fin tabs modelled, but tube slots are not cut")
                if raw(c, "cant"): warns.append(name + ": fin cant ignored")
                n = int(c.findtext("instancecount") or c.findtext("fincount") or 3)
                add(name, kind="fin", points=poly, thickness=num(c, "thickness"),
                    angles=[angle(c) + 360*i/n for i in range(n)])
            elif c.tag in RINGS:
                length = num(c, "length")
                x = position(c, px, plen, length, "bottom")
                lug = c.tag == "launchlug"
                r = num(c, "radius" if lug else "outerradius", ri)
                t = num(c, "thickness")
                if c.tag in ("bulkhead", "centeringring"):
                    hole = 0
                    if c.tag == "centeringring":
                        tubes = [num(k, "outerradius") for k in kids if k.tag == "innertube"]
                        hole = num(c, "innerradius", max([v for v in tubes if v], default=0))
                else:
                    hole = max(r - t, 0) if t else 0
                off = ro + r if lug else num(c, "radialposition", 0)
                count = int(c.findtext("instancecount") or 1)
                step = num(c, "instanceseparation", 0)
                if c.findtext("clusterconfiguration", "single") != "single":
                    warns.append(name + ": cluster shown as one tube")
                for i in range(count):
                    add(name, kind="rev", profiles=[ring(x+i*step, x+i*step+length, r, hole)],
                        angle=angle(c), offset=off)
                children(c, x, length, r, hole)
            else:
                warns.append(f"{name}: {c.tag} not modelled")

    x = 0.0
    for c, (r0, r1) in zip(body, radii):
        name, L = c.findtext("name", c.tag), num(c, "length")
        t = num(c, "thickness")
        kind = "conical" if c.tag == "bodytube" else c.findtext("shape", "conical").strip()
        k = raw(c, "shapeparameter", 1.0 if kind == "ogive" else 0.0)
        if c.tag == "transition" and kind != "conical" and c.findtext("shapeclipped") != "false":
            warns.append(name + ": clipped transition approximated as unclipped")
        flipped = c.findtext("isflipped") == "true"
        if flipped: warns.append(name + ": flipped nose cone needs manual check")
        profiles = [shell(x, L, r0, r1, t, kind, k)]
        for side, edge, sign, R in (("fore", x, -1, r0), ("aft", x+L, 1, r1)):
            sl, sr = num(c, side+"shoulderlength", 0), num(c, side+"shoulderradius", 0)
            if sl <= 0 or sr <= 0: continue
            st = num(c, side+"shoulderthickness", 0)
            si = max(sr-st, 0) if st else 0
            end = edge + sign*sl
            profiles.append(ring(min(edge, end), max(edge, end), sr, si))
            if t and R - t > si:  # lip that fuses shoulder to wall
                lip = min(t, L/10)
                profiles.append(ring(min(edge, edge-sign*lip), max(edge, edge-sign*lip), R-t/2, si))
            if c.findtext(side+"shouldercapped") == "true" and st and si:
                profiles.append(ring(min(end, end-sign*st), max(end, end-sign*st), si, 0))
        add(name, kind="rev", profiles=profiles, angle=0, offset=0)
        ro = max(r0, r1)
        children(c, x, L, ro, max(ro - t, 0) if t else 0)
        x += L
    for tag in ("parallelstage", "podset"):
        if rocket.find(".//" + tag) is not None:
            warns.append(tag + " assemblies are not modelled")
    return rocket.findtext("name", "Rocket"), parts, warns
