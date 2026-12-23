import math
import adsk.core, adsk.fusion

P = adsk.core.Point3D.create
V = adsk.core.ValueInput.createByReal
OPS = adsk.fusion.FeatureOperations

def sketch_at(comp, degrees):
    if degrees % 180 == 0:
        return comp.sketches.add(comp.xYConstructionPlane)
    a = math.radians(degrees)
    for sign in (1, -1):  # keep whichever rotation contains the radial direction
        inp = comp.constructionPlanes.createInput()
        inp.setByAngle(comp.xConstructionAxis, V(sign*a), comp.xYConstructionPlane)
        plane = comp.constructionPlanes.add(inp)
        n = plane.geometry.normal
        if abs(n.y*math.cos(a) + n.z*math.sin(a)) < 1e-6:
            return comp.sketches.add(plane)
        plane.deleteMe()
    raise RuntimeError("could not create sketch plane")

def draw(sk, segments, degrees, offset=0):
    """Segments are lists of (x, radius); two points = line, more = spline."""
    a = math.radians(degrees)
    def pt(p):
        r = p[1] + offset
        return sk.modelToSketchSpace(P(p[0], r*math.cos(a), r*math.sin(a)))
    first = last = None
    for i, seg in enumerate(segments):
        pts = [pt(p) for p in seg]
        if last: pts[0] = last
        if i == len(segments)-1 and first: pts[-1] = first
        if len(pts) == 2:
            c = sk.sketchCurves.sketchLines.addByTwoPoints(*pts)
            start, last = c.startSketchPoint, c.endSketchPoint
        else:
            col = adsk.core.ObjectCollection.create()
            for p in pts: col.add(p)
            c = sk.sketchCurves.sketchFittedSplines.add(col)
            start, last = c.startSketchPoint, c.endSketchPoint
        first = first or start
    return pt

def revolve(comp, part, profile, op):
    sk = sketch_at(comp, part["angle"])
    pt = draw(sk, profile, part["angle"], part["offset"])
    xs = [p[0] for s in profile for p in s]
    axis = sk.sketchCurves.sketchLines.addByTwoPoints(
        pt((min(xs), 0)), pt((max(xs), 0)))
    axis.isConstruction = True
    inp = comp.features.revolveFeatures.createInput(sk.profiles.item(0), axis, op)
    inp.setAngleExtent(False, V(2*math.pi))
    comp.features.revolveFeatures.add(inp)

def fin(comp, part, degrees):
    sk = sketch_at(comp, degrees)
    pts = part["points"]
    draw(sk, [[pts[i], pts[(i+1) % len(pts)]] for i in range(len(pts))], degrees)
    inp = comp.features.extrudeFeatures.createInput(sk.profiles.item(0), OPS.NewBodyFeatureOperation)
    inp.setSymmetricExtent(V(part["thickness"]), True)
    comp.features.extrudeFeatures.add(inp)

def build(design, parts):
    def new(name):
        occ = design.rootComponent.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        occ.component.name = name
        return occ.component
    failed = []
    for part in parts:
        try:
            if part["kind"] == "fin":
                for i, a in enumerate(part["angles"]):
                    fin(new(f'{part["name"]} {i+1}'), part, a)
            else:
                comp = new(part["name"])
                for i, prof in enumerate(part["profiles"]):
                    revolve(comp, part, prof, OPS.JoinFeatureOperation if i else OPS.NewBodyFeatureOperation)
        except Exception as e:
            failed.append(f'{part["name"]}: {e}')
    return failed
