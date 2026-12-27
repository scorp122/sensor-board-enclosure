"""Two-part FDM enclosure (base + lid) for a 50 x 30 mm sensor PCB.

All dimensions are in millimetres.
[SPEC]    = given in the specification
[ASSUMED] = design assumption, not confirmed on a real board

Assembly coordinates: PCB centre at X = Y = 0, outside bottom at Z = 0,
USB-C side faces +X. PARTS holds the parts in their print orientation.
The checks at the bottom run on every build and stop it if one fails.
"""

import cadquery as cq

# --- PCB -------------------------------------------------------------------
PCB_L = 50.0                # [SPEC]   X
PCB_W = 30.0                # [SPEC]   Y
PCB_T = 1.6                 # [SPEC]  
PCB_HOLE_D = 2.2            # [SPEC]  
PCB_HOLE_INSET = 3.0        # [SPEC]   hole centre to each edge
COMP_H = 8.0                # [SPEC]   tallest component above the PCB
PIN_H = 2.0                 # [SPEC]   pins below the PCB
HOLE_KEEPOUT_D = 5.5        # [ASSUMED] free of parts and pins, both PCB sides

# --- USB-C -----------------------------------------------------------------
USB_W = 9.0                 # [SPEC]   connector width
USB_H = 3.3                 # [SPEC]   connector height, sits on the PCB
USB_CLEARANCE = 0.5         # [ASSUMED] per side, around the connector
USB_RECESS_W = 13.0         # [ASSUMED] opening for the cable plug body
USB_RECESS_H = 7.0          # [ASSUMED]
USB_CORNER_R = 1.0          # [ASSUMED]
PLUG_BODY_W = 12.35         # [ASSUMED] largest cable plug body, for the checks
PLUG_BODY_H = 6.5           # [ASSUMED]

# --- Shell -----------------------------------------------------------------
WALL = 2.0                  # [ASSUMED]
USB_RECESS_DEPTH = WALL     # [ASSUMED] right through, so the plug can seat fully
FLOOR = 2.0                 # [ASSUMED]
LID_T = 2.0                 # [ASSUMED]
PCB_CLEARANCE = 0.5         # [ASSUMED] per side, PCB edge to wall
CAVITY_R = 1.0              # [ASSUMED] inner corner radius
OUTER_R = CAVITY_R + WALL   # [ASSUMED] concentric with the inner radius
RIM_GAP = 0.2               # [ASSUMED] base rim to lid, so posts clamp first

# --- Standoffs, posts and screws -------------------------------------------
STANDOFF_D = 5.0            # [ASSUMED]
STANDOFF_H = 3.0            # [ASSUMED] leaves 1 mm below the pins
SCREW_HOLE_D = 2.4          # [ASSUMED] clearance hole in the base
CSK_D = 4.2                 # [ASSUMED] countersink diameter
CSK_FLAT = 0.4              # [ASSUMED] straight part before the 45 deg cone
POST_D = 5.0                # [ASSUMED]
POST_H = 10.0               # [ASSUMED] PCB top to lid underside
PILOT_D = 1.7               # [ASSUMED] for M2 self-tapping in PETG
PILOT_DEPTH = 7.5           # [ASSUMED] blind
SCREW_D = 2.0               # [ASSUMED] M2 nominal
SCREW_L = 12.0              # [ASSUMED] overall length, countersunk head
SCREW_HEAD_D = 3.8          # [ASSUMED] 90 deg countersunk head

# --- Lid details -----------------------------------------------------------
LIP_H = 1.5                 # [ASSUMED]
LIP_T = 1.2                 # [ASSUMED]
LIP_CLEARANCE = 0.2         # [ASSUMED] per side, lip to cavity
VENT_COUNT = 6              # [ASSUMED]
VENT_W = 2.0                # [ASSUMED]
VENT_L = 16.0               # [ASSUMED]
VENT_PITCH = 4.0            # [ASSUMED]

# --- Derived values --------------------------------------------------------
CAV_L = PCB_L + 2 * PCB_CLEARANCE
CAV_W = PCB_W + 2 * PCB_CLEARANCE
OUT_L = CAV_L + 2 * WALL
OUT_W = CAV_W + 2 * WALL

Z_PCB_BOTTOM = FLOOR + STANDOFF_H
Z_PCB_TOP = Z_PCB_BOTTOM + PCB_T
Z_LID_UNDER = Z_PCB_TOP + POST_H
Z_RIM = Z_LID_UNDER - RIM_GAP
Z_TOP = Z_LID_UNDER + LID_T
Z_LIP = Z_LID_UNDER - LIP_H
Z_USB = Z_PCB_TOP + USB_H / 2
Z_PILOT_END = Z_PCB_TOP + PILOT_DEPTH

USB_OPEN_W = USB_W + 2 * USB_CLEARANCE
USB_OPEN_H = USB_H + 2 * USB_CLEARANCE

# The 90 deg head stops where the 45 deg countersink wall has its diameter.
Z_SCREW_HEAD = CSK_FLAT + (CSK_D - SCREW_HEAD_D) / 2
Z_SCREW_TIP = Z_SCREW_HEAD + SCREW_L
CSK_DEPTH = CSK_FLAT + (CSK_D - SCREW_HOLE_D) / 2

HOLE_X = PCB_L / 2 - PCB_HOLE_INSET
HOLE_Y = PCB_W / 2 - PCB_HOLE_INSET
HOLES = [(sx * HOLE_X, sy * HOLE_Y) for sx in (-1, 1) for sy in (-1, 1)]
VENT_XS = [(i - (VENT_COUNT - 1) / 2) * VENT_PITCH for i in range(VENT_COUNT)]

EPS = 1e-6
OVERLAP = 0.5               # modelling overlap for clean unions


def require(condition, message):
    if not condition:
        raise ValueError("Enclosure check failed: " + message)


def check_parameters():
    require(HOLE_X + STANDOFF_D / 2 < CAV_L / 2, "standoff touches the end wall")
    require(HOLE_Y + STANDOFF_D / 2 < CAV_W / 2, "standoff touches the side wall")
    require((STANDOFF_D - SCREW_HOLE_D) / 2 >= 1.2 - EPS, "standoff wall < 1.2 mm")
    require((POST_D - PILOT_D) / 2 >= 1.2 - EPS, "post wall < 1.2 mm")
    require(STANDOFF_H >= PIN_H + 0.5 - EPS, "pins too close to the floor")
    require(CSK_DEPTH <= FLOOR - 0.4 + EPS, "countersink too deep for the floor")
    require(Z_SCREW_TIP <= Z_PILOT_END - 0.5 + EPS, "screw tip reaches pilot end")
    require(Z_SCREW_TIP - Z_PCB_TOP >= 4.0 - EPS, "thread engagement < 4 mm")
    require(Z_TOP - Z_PILOT_END >= 1.2 - EPS, "pilot hole too close to lid outside")
    require(Z_LIP >= Z_PCB_TOP + COMP_H + 0.3 - EPS, "lip too close to components")
    require(0 < USB_RECESS_DEPTH <= WALL, "USB recess depth must be 0..WALL")
    require(VENT_PITCH - VENT_W >= 1.2 - EPS, "lid bars between vents < 1.2 mm")
    require(max(VENT_XS) + VENT_W / 2 < HOLE_X - POST_D / 2, "vents hit the posts")
    require(VENT_L < CAV_W - 2 * (LIP_CLEARANCE + LIP_T), "vents hit the lip")


# --- Geometry helpers ------------------------------------------------------
def block(length, width, z0, z1, radius=0.0):
    """Box centred in X/Y between z0 and z1, with rounded vertical edges."""
    wp = (
        cq.Workplane("XY")
        .box(length, width, z1 - z0, centered=(True, True, False))
        .translate((0, 0, z0))
    )
    return wp.edges("|Z").fillet(radius) if radius > 0 else wp


def cylinders(diameter, z0, z1):
    """One cylinder at each PCB hole position."""
    return (
        cq.Workplane("XY", origin=(0, 0, z0))
        .pushPoints(HOLES)
        .circle(diameter / 2)
        .extrude(z1 - z0)
    )


def revolved(profile):
    """Revolve a closed (radius, z) profile around the Z axis."""
    return (
        cq.Workplane("XZ")
        .polyline(profile)
        .close()
        .revolve(360, (0, 0, 0), (0, 1, 0))
    )


def x_block(width, height, x0, x1, radius=0.0):
    """Block along X, centred on the USB connector axis."""
    wp = (
        cq.Workplane("YZ", origin=(x0, 0, Z_USB))
        .rect(width, height)
        .extrude(x1 - x0)
    )
    return wp.edges("|X").fillet(radius) if radius > 0 else wp


def single_solid(wp, name):
    solids = wp.solids().vals()
    require(len(solids) == 1, f"{name} has {len(solids)} solids, expected 1")
    require(solids[0].isValid(), f"{name} is not a valid solid")
    return cq.Workplane("XY").newObject([solids[0]])


# --- Parts, in assembly position -------------------------------------------
def make_base():
    base = block(OUT_L, OUT_W, 0, Z_RIM, OUTER_R)
    base = base.cut(block(CAV_L, CAV_W, FLOOR, Z_RIM + 1, CAVITY_R))
    base = base.union(cylinders(STANDOFF_D, FLOOR - OVERLAP, Z_PCB_BOTTOM))

    screw_cutter = revolved([
        (0, -1),
        (CSK_D / 2, -1),
        (CSK_D / 2, CSK_FLAT),
        (SCREW_HOLE_D / 2, CSK_DEPTH),
        (SCREW_HOLE_D / 2, Z_PCB_BOTTOM + 1),
        (0, Z_PCB_BOTTOM + 1),
    ])
    for x, y in HOLES:
        base = base.cut(screw_cutter.translate((x, y, 0)))

    base = base.cut(
        x_block(USB_OPEN_W, USB_OPEN_H, CAV_L / 2 - 0.5, OUT_L / 2 + 1, USB_CORNER_R)
    )
    recess_x = OUT_L / 2 - USB_RECESS_DEPTH
    if USB_RECESS_DEPTH > WALL - EPS:
        recess_x = CAV_L / 2 - 0.5  # start inside the cavity for a clean cut
    base = base.cut(
        x_block(USB_RECESS_W, USB_RECESS_H, recess_x, OUT_L / 2 + 1, USB_CORNER_R)
    )
    return single_solid(base, "base")


def make_lid():
    lid = block(OUT_L, OUT_W, Z_LID_UNDER, Z_TOP, OUTER_R)

    lip_l = CAV_L - 2 * LIP_CLEARANCE
    lip_w = CAV_W - 2 * LIP_CLEARANCE
    lip = block(lip_l, lip_w, Z_LIP, Z_LID_UNDER + OVERLAP, CAVITY_R - LIP_CLEARANCE)
    lip = lip.cut(block(lip_l - 2 * LIP_T, lip_w - 2 * LIP_T, Z_LIP - 1, Z_TOP + 1))

    lid = lid.union(lip)
    lid = lid.union(cylinders(POST_D, Z_PCB_TOP, Z_LID_UNDER + OVERLAP))
    lid = lid.cut(cylinders(PILOT_D, Z_PCB_TOP - 1, Z_PILOT_END))

    vents = (
        cq.Workplane("XY", origin=(0, 0, Z_LID_UNDER - 1))
        .pushPoints([(x, 0) for x in VENT_XS])
        .slot2D(VENT_L, VENT_W, 90)
        .extrude(LID_T + 2)
    )
    return single_solid(lid.cut(vents), "lid")


# --- Stand-ins used only by the checks -------------------------------------
def make_pcb_dummies():
    keepout = cylinders(HOLE_KEEPOUT_D, 0, Z_TOP)
    board = block(PCB_L, PCB_W, Z_PCB_BOTTOM, Z_PCB_TOP).cut(
        cylinders(PCB_HOLE_D, 0, Z_TOP)
    )
    return {
        "PCB": board,
        "8 mm component space":
            block(PCB_L, PCB_W, Z_PCB_TOP, Z_PCB_TOP + COMP_H).cut(keepout),
        "2 mm pin space":
            block(PCB_L, PCB_W, Z_PCB_BOTTOM - PIN_H, Z_PCB_BOTTOM).cut(keepout),
        # Extended outwards to prove the way through the wall is open.
        "USB-C connector": x_block(USB_W, USB_H, PCB_L / 2 - 8, OUT_L / 2 + 5),
        # Plug body pushed up to a connector that is flush with the PCB edge.
        "USB-C plug body": x_block(
            PLUG_BODY_W, PLUG_BODY_H, PCB_L / 2, OUT_L / 2 + 5, USB_CORNER_R),
    }


def make_screw_dummy():
    # 0.02 mm below the seated position, to avoid coincident cone surfaces.
    z = Z_SCREW_HEAD - 0.02
    return revolved([
        (0, z),
        (SCREW_HEAD_D / 2, z),
        (SCREW_D / 2, z + (SCREW_HEAD_D - SCREW_D) / 2),
        (SCREW_D / 2, z + SCREW_L),
        (0, z + SCREW_L),
    ])


# --- Geometry checks -------------------------------------------------------
def common_volume(a, b):
    total = 0.0
    for sa in a.solids().vals():
        for sb in b.solids().vals():
            total += sum(s.Volume() for s in sa.intersect(sb).Solids())
    return total


def check_size(part, size, name):
    bb = part.val().BoundingBox()
    for got, want in zip((bb.xlen, bb.ylen, bb.zlen), size):
        require(abs(got - want) < 0.05, f"{name} size {got:.3f}, expected {want:.3f}")


def steep_faces(part):
    """Flat faces pointing down steeper than 45 deg, not on the print bed."""
    return [
        f for f in part.faces("%PLANE").vals()
        if f.normalAt().z < -0.75 and f.Center().z > 0.01
    ]


def check_geometry(base, lid, lid_print):
    tol = 0.001  # mm^3

    check_size(base, (OUT_L, OUT_W, Z_RIM), "base")
    check_size(lid, (OUT_L, OUT_W, Z_TOP - Z_PCB_TOP), "lid")
    require(common_volume(base, lid) < tol, "base and lid collide")

    dummies = make_pcb_dummies()
    for name, dummy in dummies.items():
        require(common_volume(dummy, base) < tol, f"{name} hits the base")
        require(common_volume(dummy, lid) < tol, f"{name} hits the lid")

    screw = make_screw_dummy()
    for x, y in HOLES:
        placed = screw.translate((x, y, 0))
        require(common_volume(placed, base) < tol, "screw jams in the base")
        require(common_volume(placed, dummies["PCB"]) < tol, "screw hits the PCB")
        require(common_volume(placed, lid) > 1.0, "screw does not grip the lid")

    for x in VENT_XS:
        probe = block(VENT_W / 2, VENT_L / 2, Z_LID_UNDER - 1, Z_TOP + 1)
        probe = probe.translate((x, 0, 0))
        require(common_volume(probe, lid) < tol, f"vent at X={x} is not open")

    for face in steep_faces(base):
        require(face.Center().x > CAV_L / 2 - 0.01,
                "base has a flat overhang outside the USB opening")
    require(not steep_faces(lid_print), "lid has a flat overhang")


# --- Build -----------------------------------------------------------------
check_parameters()

BASE = make_base()
LID = make_lid()

# The lid prints with its outer face on the bed and the posts pointing up.
LID_PRINT = LID.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, Z_TOP))

check_geometry(BASE, LID, LID_PRINT)

PARTS = {
    "base": BASE,
    "lid": LID_PRINT,
}
