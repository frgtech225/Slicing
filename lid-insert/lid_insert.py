"""Tumbler-lid straw insert, as plate + separate snap clip or as one piece (all mm).

Run:  pip install cadquery trimesh && python lid_insert.py
Assembly axes: X along the plate (straw hole at +X), Y across, Z up,
Z = 0 is the underside that rests on the lid.
"""
from pathlib import Path
import math
import cadquery as cq

# --- measured with calipers -------------------------------------------------
END_WIDTH = 41.49      # width across the corners
WAIST = 31.81          # narrowest width
RAIL_TOP = 6.03        # overall thickness at the side rails
WEB = 4.08             # thickness between the rails
CLIP_W = 7.97          # width of a clip leg
HOLE_D = 10.8          # straw hole: 10.72 measured, plus a little for print shrink
CLIP_REACH = 13.5      # clip tip below the plate: 19.56 overall minus RAIL_TOP

# --- estimated from the photos: CHECK THESE AGAINST THE OLD PART ------------
LENGTH = 89.0          # overall, tip to tip; the ends are arcs of this diameter
HOLE_X = 33.0          # straw hole centre from the middle of the plate
CSK_D = 16.0           # straw hole chamfer, at the top face
RAIL_W = 4.3           # width of each side rail
HUB_D = 17.4           # across the outsides of the two clip legs
GRIP = 9.0             # underside of plate to the catching edge of the barb
GRIP_STEP = 0.6        # clips are also exported this much shorter and longer
BARB = 0.9             # how far each barb sticks out past its leg
PIP_X = 12.6           # the two little bumps under the plate

# --- design choices ---------------------------------------------------------
LEG_T = 1.9            # leg thickness at its middle (the rounded edges are thinner)
FLANGE_T = 1.6         # clip head, sits flush in the top of the plate
FLANGE_L = 21.2
FIT = 0.15             # clearance per side between clip and plate
SQUEEZE = 1.15         # room for legs to bend inward while passing the plate
PIP_D = 1.85           # blind hole for a stub of 1.75 filament
PIP_DEPTH = 2.4


def plate(for_clip=True):
    """The plate; for_clip adds the seat and slots for the separate clip."""
    r = LENGTH / 2
    hx = math.sqrt(r**2 - (END_WIDTH / 2) ** 2)

    def outline(inset=0.0):
        """Hourglass sides (inset sideways), overshooting nothing at the ends."""
        e, w = END_WIDTH / 2 - inset, WAIST / 2 - inset
        x = math.sqrt(r**2 - e**2)
        return (cq.Workplane("XY").moveTo(-x, -e).threePointArc((0, -w), (x, -e))
                .threePointArc((r, 0), (x, e)).threePointArc((0, w), (-x, e))
                .threePointArc((-r, 0), (-x, -e)).close())

    body = outline().extrude(RAIL_TOP)
    body = body.edges("|Z").edges("<X or >X").fillet(1.0)  # corners
    body = body.faces("<Z").edges().chamfer(0.6)      # printable, hides elephant foot
    body = body.faces(">Z").edges().chamfer(0.8)      # soft top edge
    # channel between the rails, open at both ends
    a, w = END_WIDTH / 2 - RAIL_W, WAIST / 2 - RAIL_W
    k = r + 5
    # same side curve as the outline, continued past the ends
    s = (END_WIDTH - WAIST) / 2
    rad = (hx**2 + s**2) / (2 * s)
    ye = w + rad - math.sqrt(rad**2 - k**2)
    channel = (cq.Workplane("XY", origin=(0, 0, WEB)).moveTo(-k, -ye)
               .threePointArc((0, -w), (k, -ye)).lineTo(k, ye)
               .threePointArc((0, w), (-k, ye)).close().extrude(10))
    body = body.cut(channel)
    ends = [e for e in body.edges().vals() if abs(e.Center().z - WEB) < 1e-3
            and abs(e.Center().x) > r - 3]
    body = body.newObject(ends).chamfer(0.6)
    # straw hole, its 45 degree chamfer on top, a small one below
    d = (CSK_D - HOLE_D) / 2
    body = body.cut(cq.Workplane("XY", origin=(HOLE_X, 0, -1)).circle(HOLE_D / 2).extrude(20))
    body = body.cut(cq.Workplane("XY").add(cq.Solid.makeCone(
        HOLE_D / 2, CSK_D / 2 + 1, d + 1, cq.Vector(HOLE_X, 0, WEB - d))))
    body = body.cut(cq.Workplane("XY").add(cq.Solid.makeCone(
        HOLE_D / 2 + 0.5, HOLE_D / 2, 0.5, cq.Vector(HOLE_X, 0, 0))))
    if not for_clip:
        return body
    # seat for the clip head, and a slot for each leg
    body = body.cut(cq.Workplane("XY", origin=(0, 0, WEB - FLANGE_T - 0.05))
                    .rect(CLIP_W + 2 * FIT, FLANGE_L + 2 * FIT).extrude(10))
    y0, y1 = HUB_D / 2 - LEG_T - SQUEEZE, HUB_D / 2 + FIT
    for sgn in (1, -1):
        body = body.cut(cq.Workplane("XY", origin=(0, sgn * (y0 + y1) / 2, -1))
                        .rect(CLIP_W + 2 * FIT, y1 - y0).extrude(10))
        body = body.cut(cq.Workplane("XY", origin=(sgn * PIP_X, 0, 0))
                        .circle(PIP_D / 2).extrude(PIP_DEPTH))
    return body


def clip():
    top = WEB - 0.05
    under = top - FLANGE_T
    yo, yi, yf = HUB_D / 2, HUB_D / 2 - LEG_T, FLANGE_L / 2
    f = 0.9                                            # fillet where the old one broke
    tip = -CLIP_REACH
    half = [(0, top), (yf, top), (yf, under), (yo, under), (yo, -GRIP),
            (yo + BARB, -GRIP - 0.4), (yo + BARB, -GRIP - 1.2),
            (yo - 0.6, tip), (yi, tip), (yi, under - f)]
    w = cq.Workplane("YZ", origin=(-CLIP_W / 2, 0, 0)).polyline(half)
    w = w.radiusArc((yi - f, under), -f).lineTo(0, under).close()
    right = w.extrude(CLIP_W)
    # round the legs so the pair makes a round hub that can turn in the lid
    legs = cq.Workplane("XY", origin=(0, 0, tip - 1)).circle(HUB_D / 2 + BARB).extrude(-tip + 1)
    stem = cq.Workplane("XY", origin=(0, 0, -GRIP)).circle(HUB_D / 2).extrude(GRIP)
    barb = legs.intersect(cq.Workplane("XY", origin=(0, 0, tip - 1)).rect(60, 60).extrude(-tip - GRIP + 1))
    lead = cq.Workplane("XY").add(cq.Solid.makeCone(
        HUB_D / 2 - 0.6, HUB_D / 2 + BARB, CLIP_REACH - GRIP - 1.2, cq.Vector(0, 0, tip)))
    lead = lead.union(cq.Workplane("XY", origin=(0, 0, -GRIP - 1.2)).circle(HUB_D / 2 + BARB).extrude(1.2))
    head = cq.Workplane("XY").rect(60, 60).extrude(10)
    keep = head.union(stem).union(barb.intersect(lead))
    right = right.intersect(keep)
    return right.union(right.mirror("XZ")).clean()


def one_piece():
    """Plate with the clip legs and the two bumps grown out of its underside."""
    below = cq.Workplane("XY", origin=(0, 0, -50)).rect(200, 200).extrude(51)
    body = plate(for_clip=False).union(clip().intersect(below))
    yo, yi = HUB_D / 2, HUB_D / 2 - LEG_T

    def root(outer):
        def ok(e):
            c, b = e.Center(), e.BoundingBox()
            if abs(b.zmin) > 1e-3 or abs(b.zmax) > 1e-3 or b.xlen < CLIP_W - 0.1 or b.xlen > CLIP_W + 0.1:
                return False
            return (abs(c.y) > yi + 0.2) == outer
        es = [e for e in body.edges().vals() if ok(e)]
        assert len(es) == 2, len(es)
        return body.newObject(es)

    body = root(False).fillet(1.5)       # roomy fillets where the old one broke
    body = root(True).fillet(0.4)        # small, so the plate still sits down on the lid
    for sgn in (1, -1):
        body = body.union(cq.Workplane("XY", origin=(sgn * PIP_X, 0, -0.5))
                          .rect(1.2, 3.3).extrude(1.5).edges("|Z").fillet(0.5))
    return body


def on_edge(s):
    """Stand it on its long edge, so strands run along the clip legs."""
    s = s.rotate((0, 0, 0), (1, 0, 0), 90)
    return s.translate((0, 0, -s.val().BoundingBox().zmin))


def main():
    global GRIP
    import trimesh
    here = Path(__file__).parent
    p, c = plate(), clip()
    cq.exporters.export(p, str(here / "plate.stl"), tolerance=0.01, angularTolerance=0.1)
    asm = cq.Assembly()
    asm.add(p, name="plate", color=cq.Color(0.80, 0.76, 0.64))
    asm.add(c, name="clip", color=cq.Color(0.80, 0.76, 0.64))
    asm.export(str(here / "lid_insert.step"))
    nominal, tests = GRIP, []
    for name, g in (("short", nominal - GRIP_STEP), ("medium", nominal), ("long", nominal + GRIP_STEP)):
        GRIP = g
        print(f"{name}: grip {g:.1f}, snap strain {150 * LEG_T * BARB / g**2:.1f} %")
        s = clip().rotate((0, 0, 0), (0, 1, 0), 90)    # lie it on its side
        s = s.translate((0, 0, -s.val().BoundingBox().zmin))
        cq.exporters.export(s, str(here / f"clip_{name}.stl"), tolerance=0.01, angularTolerance=0.1)
        one = one_piece()
        assert one.solids().size() == 1 and one.val().isValid()
        cq.exporters.export(on_edge(one), str(here / f"one_piece_{name}.stl"), tolerance=0.01, angularTolerance=0.1)
        # middle slice only, marked 1/2/3 dots for short/medium/long
        i = ("short", "medium", "long").index(name)
        bit = one.intersect(cq.Workplane("XY").box(30, 100, 100))
        bit = bit.cut(cq.Workplane("XY", origin=(0, 0, WEB - 0.8))
                      .pushPoints([(4 * k - 2 * i, 0) for k in range(i + 1)]).circle(1).extrude(10))
        tests.append(on_edge(bit).translate((0, 35 * i, 0)).val())
    GRIP = nominal
    cq.exporters.export(cq.Workplane(cq.Compound.makeCompound(tests)), str(here / "one_piece_fit_test.stl"),
                        tolerance=0.01, angularTolerance=0.1)
    one_piece().val().exportStep(str(here / "one_piece.step"))
    for f in sorted(here.glob("*.stl")):
        m = trimesh.load(f)
        assert m.is_watertight and m.body_count == (3 if "test" in f.name else 1), f
        print(f.name, m.extents.round(2), f"{m.volume/1000:.2f} cm3")
    bb = p.val().BoundingBox()
    print("plate/clip overlap mm3:", round(p.intersect(c).val().Volume() if p.intersect(c).vals() else 0, 4))


if __name__ == "__main__":
    main()
