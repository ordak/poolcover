"""
Pool Cover Reel Drive — v6: Steel-Backed Structural Docking & Reaction Load Path
  - 100% steel-to-aluminum latch catch brackets (1/8" 316 SS L-angle + factory POWERTEC 4002 SS catch plate
    recessed flush into PortalMidClusters_ASA and clamped via 3 x 1/4"-20 316 SS through-bolts into 1" Al leg)
  - 0-deg cylindrical 3/8" 316 SS alignment pins (X = ±75, Z = 228 mm) bolted directly through 1" Al crossbar
    (eliminates 25.6-deg ASA cone wedging push-out & cantilevered ASA pin shear)
  - Lower back-face compression bumpers (LowerPitchBumpers_ASA at Z = 128 mm) cutting pitch lever arm from 2.14x -> 1.61x
  - Interior 1/8" SS backing plates behind 4 x #10-24 pod flank latch bolts
Generates: /trunk/poolcover/v6/pool_cover_reel_drive_v6_crown.FCStd
"""

import math
import FreeCAD as App
import Part

DOC_PATH = "/trunk/poolcover/v6/pool_cover_reel_drive_v6_crown.FCStd"


# =============================================================================
# 1. PARAMETRIC SPREADSHEET
# =============================================================================
def create_params_spreadsheet(doc):
    ss = doc.addObject("Spreadsheet::Sheet", "Params")
    ss.Label = "Params"

    rows = [
        ("mod", 5.5, "mod", "mm - Module at mean crown radius"),
        ("z_pinion", 11, "z_pinion", "Spur pinion tooth count"),
        ("z_crown", 55, "z_crown", "Crown gear tooth count (5:1)"),
        ("pressure_angle", 25.0, "pressure_angle", "deg - Prevents undercut, self-guiding"),
        ("backlash", 0.9, "backlash", "mm - Total circumferential backlash"),
        ("extra_root_depth", 1.5, "extra_root_depth", "mm - Added to 1.25*m for debris"),
        ("crown_r_in", 140.0, "crown_r_in", "mm - Inner tooth radius (> 137.1 mm undercut limit)"),
        ("crown_r_out", 166.0, "crown_r_out", "mm - Outer tooth radius (OD = 332 mm < 350 mm bed)"),
        ("crown_back_t", 14.0, "crown_back_t", "mm - Crown gear backplate thickness"),
        ("pinion_face_w", 39.0, "pinion_face_w", "mm - 0.5in longer than 26 mm crown tooth width (+6.5 mm each end)"),
        ("crank_handle_r", 115.0, "crank_handle_r", "mm - Offset crank arm throw radius"),
        ("shaft_3in_od", 76.0, "shaft_3in_od", "mm - VINGLI 2.99in (76 mm) end tube OD"),
        ("stub_end_od", 38.1, "stub_end_od", "mm - 1.5in plastic reel end stub OD"),
        ("stub_end_len", 76.2, "stub_end_len", "mm - 3in plastic reel end stub length"),
        ("hub_od", 78.0, "hub_od", "mm - Short stiff ASA hub OD on 1.5in stub"),
        ("hub_len", 34.0, "hub_len", "mm - Hub engagement length on 1.5in stub"),
        ("motor_shaft_d", 17.0, "motor_shaft_d", "mm - MY1016Z output shaft"),
        ("motor_key_w", 6.0, "motor_key_w", "mm - MY1016Z keyway width"),
        ("bearing_od", 42.0, "bearing_od", "mm - 6004-2RS OD"),
        ("bearing_id", 20.0, "bearing_id", "mm - 6004-2RS ID"),
        ("bearing_w", 12.0, "bearing_w", "mm - 6004-2RS width"),
        ("al_tube_sq", 25.4, "al_tube_sq", "mm - 1in sq 6061-T6 aluminum"),
        ("reel_shaft_z", 410.0, "reel_shaft_z", "mm - Reel shaft height (match opposite VINGLI stand)"),
        ("tube_end_y", -20.0, "tube_end_y", "mm - Where 3in tube meets 1.5in stub"),
        ("crown_back_y", 22.0, "crown_back_y", "mm - Directly against TopBushingBlock (+20) + 2 mm washer"),
        # Trapezoidal portal & circular-arc pod parameters (~16 deg bold trapezoid!)
        ("leg_x_bot", 165.0, "leg_x_bot", "mm - Bottom half-span of trapezoidal 1in Al legs"),
        ("leg_x_top", 60.0, "leg_x_top", "mm - Top half-span of trapezoidal 1in Al legs"),
        ("pod_half_w_bot", 112.0, "pod_half_w_bot", "mm - Reference param"),
        ("pod_half_w_top", 82.0, "pod_half_w_top", "mm - Reference param"),
        ("base_rail_len", 375.0, "base_rail_len", "mm - Base cross-rail length (~14.8 in)"),
        ("print_clearance", 0.35, "print_clearance", "mm - ASA/ABS fit clearance"),
        # Derived formulas
        ("pinion_r_pitch", "=mod*z_pinion/2", "pinion_r_pitch", "mm - 30.25 mm"),
        ("crown_r_mean", "=mod*z_crown/2", "crown_r_mean", "mm - 151.25 mm"),
        ("tooth_dedendum", "=1.25*mod+extra_root_depth", "tooth_dedendum", "mm - 8.375 mm"),
        ("tooth_addendum", "=mod", "tooth_addendum", "mm - 5.5 mm"),
        ("crown_pitch_y", "=crown_back_y+crown_back_t+tooth_dedendum", "crown_pitch_y", "mm - +44.375 mm"),
        ("pinion_axis_y", "=crown_pitch_y+pinion_r_pitch", "pinion_axis_y", "mm - +74.625 mm"),
        ("pinion_z_mid", "=reel_shaft_z-(crown_r_in+crown_r_out)/2", "pinion_z_mid", "mm - 257.0 mm"),
    ]

    ss.set("A1", "Parameter")
    ss.set("B1", "Value")
    ss.set("C1", "Notes")
    for idx, (name, val, alias, note) in enumerate(rows, start=2):
        ss.set(f"A{idx}", name)
        ss.set(f"B{idx}", str(val))
        ss.setAlias(f"B{idx}", alias)
        ss.set(f"C{idx}", note)

    doc.recompute()
    return ss


def get_p(ss):
    keys = [
        "mod", "z_pinion", "z_crown", "pressure_angle", "backlash",
        "extra_root_depth", "crown_r_in", "crown_r_out", "crown_back_t",
        "pinion_face_w", "crank_handle_r", "shaft_3in_od", "stub_end_od",
        "stub_end_len", "hub_od", "hub_len", "motor_shaft_d", "motor_key_w",
        "bearing_od", "bearing_id", "bearing_w", "al_tube_sq", "reel_shaft_z",
        "tube_end_y", "crown_back_y", "leg_x_bot", "leg_x_top",
        "pod_half_w_bot", "pod_half_w_top", "base_rail_len", "print_clearance",
        "pinion_r_pitch", "crown_r_mean", "tooth_dedendum", "tooth_addendum",
        "crown_pitch_y", "pinion_axis_y", "pinion_z_mid",
    ]
    p = {}
    for k in keys:
        p[k] = float(ss.get(k))
    p["z_pinion"] = int(round(p["z_pinion"]))
    p["z_crown"] = int(round(p["z_crown"]))
    return p


def leg_x_at_z(p, z):
    """Exact centerline X (>0) of the right trapezoidal 1" Al leg at height z."""
    z0 = 33.4
    z1 = p["reel_shaft_z"] - 10.0  # 400.0 mm
    frac = (z - z0) / (z1 - z0)
    return p["leg_x_bot"] + frac * (p["leg_x_top"] - p["leg_x_bot"])


def leg_angle_deg(p):
    """Inward cant angle of trapezoidal Al legs from vertical (deg)."""
    z0 = 33.4
    z1 = p["reel_shaft_z"] - 10.0
    return math.degrees(math.atan2(p["leg_x_bot"] - p["leg_x_top"], z1 - z0))


# =============================================================================
# 2. OUTBOARD-FACING 55T CROWN GEAR + OFFSET HUB CRANK ARM (ASA)
# =============================================================================
def build_crown_gear(p):
    z2 = p["z_crown"]
    alpha0 = math.radians(p["pressure_angle"])
    r_m = p["crown_r_mean"]
    r_base_crown = r_m * math.cos(alpha0)
    r_in = p["crown_r_in"]
    r_out = p["crown_r_out"]
    back_t = p["crown_back_t"]
    ded = p["tooth_dedendum"]
    add = p["tooth_addendum"]
    bl = p["backlash"] * 0.5
    r_hub = p["hub_od"] / 2.0
    hub_len = p["hub_len"]
    r_bore = (p["stub_end_od"] + p["print_clearance"]) / 2.0

    r_rim_in = r_in - 12.0
    disc = Part.makeCylinder(r_out, back_t)
    hub = Part.makeCylinder(r_hub, hub_len, App.Vector(0, 0, 0.0))

    # 6 wide spokes (32 mm) with generous filleted pockets (R=8 mm at hub collar, R=16 mm at outer rim)
    spoke_w = 32.0
    half_w = spoke_w / 2.0
    r_inner = max(r_hub + 6.0, spoke_w + 16.0)  # 48 mm hub collar
    r_outer = r_rim_in                          # 128 mm inner rim
    r_fillet_hub = 8.0
    r_fillet_rim = 16.0

    a1_in = math.asin(half_w / r_inner)
    a2_in = math.radians(60.0) - a1_in
    a1_out = math.asin(half_w / r_outer)
    a2_out = math.radians(60.0) - a1_out

    p1 = App.Vector(r_inner * math.cos(a1_in), r_inner * math.sin(a1_in), -1.0)
    p2 = App.Vector(r_outer * math.cos(a1_out), r_outer * math.sin(a1_out), -1.0)
    p3 = App.Vector(r_outer * math.cos(a2_out), r_outer * math.sin(a2_out), -1.0)
    p4 = App.Vector(r_inner * math.cos(a2_in), r_inner * math.sin(a2_in), -1.0)
    pm_out = App.Vector(r_outer * math.cos(math.radians(30.0)), r_outer * math.sin(math.radians(30.0)), -1.0)
    pm_in = App.Vector(r_inner * math.cos(math.radians(30.0)), r_inner * math.sin(math.radians(30.0)), -1.0)

    w_cut = Part.Wire([
        Part.makeLine(p1, p2),
        Part.Arc(p2, pm_out, p3).toShape(),
        Part.makeLine(p3, p4),
        Part.Arc(p4, pm_in, p1).toShape(),
    ])
    pocket = Part.Face(w_cut).extrude(App.Vector(0, 0, back_t + 2.0))
    inner_edges = [
        e for e in pocket.Edges
        if abs(e.Length - (back_t + 2.0)) < 0.1 and math.hypot(e.CenterOfMass.x, e.CenterOfMass.y) < 80.0
    ]
    pocket = pocket.makeFillet(r_fillet_hub, inner_edges)
    outer_edges = [
        e for e in pocket.Edges
        if abs(e.Length - (back_t + 2.0)) < 0.1 and math.hypot(e.CenterOfMass.x, e.CenterOfMass.y) > 80.0
    ]
    pocket = pocket.makeFillet(r_fillet_rim, outer_edges)

    for i in range(6):
        pk = pocket.copy()
        pk.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), i * 60.0)
        disc = disc.cut(pk)
    base_disc = disc.fuse(hub)

    def tooth_section_wire(r):
        cos_a = min(r_base_crown / r, 0.995)
        tan_a = math.tan(math.acos(cos_a))
        p_r = 2.0 * math.pi * r / z2
        w_pitch_half = 0.25 * p_r - 0.5 * bl
        w_tip_half = max(w_pitch_half - add * tan_a, 0.9)
        w_root_half = min(w_pitch_half + ded * tan_a, 0.48 * p_r)

        z_emb = back_t - 0.8
        z_root = back_t
        z_tip = back_t + ded + add
        pts = [
            App.Vector(r, -w_root_half, z_emb),
            App.Vector(r, -w_root_half, z_root),
            App.Vector(r, -w_tip_half, z_tip),
            App.Vector(r, +w_tip_half, z_tip),
            App.Vector(r, +w_root_half, z_root),
            App.Vector(r, +w_root_half, z_emb),
            App.Vector(r, -w_root_half, z_emb),
        ]
        return Part.makePolygon(pts)

    r_mid = 0.5 * (r_in + r_out)
    single_tooth = Part.makeLoft(
        [tooth_section_wire(r_in), tooth_section_wire(r_mid), tooth_section_wire(r_out)],
        True, True
    )

    pitch_deg = 360.0 / z2
    teeth = []
    for k in range(z2):
        t = single_tooth.copy()
        t.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), k * pitch_deg)
        teeth.append(t)
    crown = base_disc.multiFuse(teeth)

    bore = Part.makeCylinder(r_bore, hub_len + 8.0, App.Vector(0, 0, -4.0))
    # Fix 1.4: Spread orthogonal M8 cross-bolts (13.0 mm C-to-C -> 4.6 mm solid wall between bores,
    # 10.2 mm end distance from Y=56.2 stub tip; bolt1 along local Y exits into open spoke pockets!)
    bolt1 = Part.makeCylinder(4.2, r_hub * 2.4, App.Vector(0, -r_hub * 1.2, 11.0), App.Vector(0, 1, 0))
    bolt2 = Part.makeCylinder(4.2, r_hub * 2.4, App.Vector(-r_hub * 1.2, 0, 24.0), App.Vector(1, 0, 0))
    crown = crown.cut(bore).cut(bolt1).cut(bolt2)
    for i in range(4):
        ang = math.radians(i * 90.0 + 45.0)
        ch = Part.makeCylinder(3.45, 16.0, App.Vector(29.0 * math.cos(ang), 29.0 * math.sin(ang), hub_len - 12.0))
        crown = crown.cut(ch)

    crown.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), +0.25 * pitch_deg)
    crown.rotate(App.Vector(0, 0, 0), App.Vector(1, 0, 0), -90.0)
    crown.translate(App.Vector(0.0, p["crown_back_y"], p["reel_shaft_z"]))
    return crown


def build_thrust_washer(p):
    r_od = p["hub_od"] / 2.0 + 2.0
    r_id = (p["stub_end_od"] + 1.0) / 2.0
    return Part.makeCylinder(r_od, 2.0, App.Vector(0, 20.0, p["reel_shaft_z"]), App.Vector(0, 1, 0)).cut(
        Part.makeCylinder(r_id, 4.0, App.Vector(0, 19.0, p["reel_shaft_z"]), App.Vector(0, 1, 0))
    )


def build_factory_wheel_stub_adapter(p):
    """
    Bolt-on ASA Extension Stub Adapter (FactoryWheelStubAdapter_ASA) mounting to the 55T Crown Gear hub
    (Y = +56 mm) and extending a replicated Ø1.5" (38.1 mm) VINGLI stub outboard to Y = +186 mm so the
    factory 12.5" VINGLI handwheel + spinning crank handle slides directly on with a quick-release pin!
      - 4 x M6 bolt holes on R = 29 mm BCD matching the Crown Gear hub
      - Smooth R = 10 mm filleted transition from flange to Ø37.85 mm slip-fit stub
      - Ø10.5 mm central through-bore (+ Ø18 mm counterbore) for an M10 / 3/8" steel reinforcement bolt
      - Ø8.4 mm transverse quick-release clevis/detent pin hole at Y = +160 mm for 2-second wheel removal
    """
    z_sh = p["reel_shaft_z"]
    y_hub_face = p["crown_back_y"] + p["hub_len"]  # 56.0 mm
    y_stub_end = 186.0
    r_stub = (p["stub_end_od"] - 0.25) / 2.0       # 18.925 mm (slip fit for factory 1.5" wheel hub)

    flange = Part.makeCylinder(38.0, 12.0, App.Vector(0, y_hub_face, z_sh), App.Vector(0, 1, 0))
    stub = Part.makeCylinder(r_stub, y_stub_end - (y_hub_face + 10.0), App.Vector(0, y_hub_face + 10.0, z_sh), App.Vector(0, 1, 0))
    adapter = flange.fuse(stub)

    # Smooth R = 6.0 mm fillet at the flange-to-stub junction (Fix 1.7: ends at R = 24.9 mm, clear of R = 29.0 mm M6 BCD!)
    try:
        j_edges = [
            e for e in adapter.Edges
            if abs(e.BoundBox.YMin - (y_hub_face + 12.0)) < 0.5
            and abs(e.BoundBox.YMax - (y_hub_face + 12.0)) < 0.5
            and e.Length < 150.0
        ]
        if j_edges:
            adapter = adapter.makeFillet(6.0, j_edges)
    except Exception:
        pass

    # 4 x 1/4"-20 hub mounting bolt holes (Ø6.9 mm clearance) + Ø15.5 mm flat spotfaces for 1/4" washers
    for i in range(4):
        ang = math.radians(i * 90.0 + 45.0)
        bx, bz = 29.0 * math.cos(ang), z_sh + 29.0 * math.sin(ang)
        ch = Part.makeCylinder(3.45, 20.0, App.Vector(bx, y_hub_face - 2.0, bz), App.Vector(0, 1, 0))
        sf = Part.makeCylinder(7.75, 18.0, App.Vector(bx, y_hub_face + 12.0, bz), App.Vector(0, 1, 0))
        adapter = adapter.cut(ch).cut(sf)

    # Central 3/8"-16 steel reinforcement bolt through-bore (Ø10.2 mm) + Ø24.0 mm outboard counterbore (clears 3/8" hex + 9/16" socket!)
    adapter = adapter.cut(Part.makeCylinder(5.1, (y_stub_end - y_hub_face) + 8.0, App.Vector(0, y_hub_face - 4.0, z_sh), App.Vector(0, 1, 0)))
    adapter = adapter.cut(Part.makeCylinder(12.0, 14.0, App.Vector(0, y_stub_end - 12.0, z_sh), App.Vector(0, 1, 0)))

    # Quick-release cross-pin hole (Ø8.4 mm) at Y = 160 mm for factory wheel retention
    adapter = adapter.cut(Part.makeCylinder(4.2, 50.0, App.Vector(-25.0, 160.0, z_sh), App.Vector(1, 0, 0)))
    return adapter


def build_factory_vingli_handwheel_cots(p):
    """COTS Reference: Factory VINGLI ~12.5" (317.5 mm) OD manual handwheel + spinning grip at Y = 154 mm."""
    z_sh = p["reel_shaft_z"]
    y_hub0 = 142.0
    y_wheel = 154.0
    r_out = 158.75   # 12.5" OD
    r_in = 142.0
    rim = Part.makeCylinder(r_out, 18.0, App.Vector(0, y_wheel - 9.0, z_sh), App.Vector(0, 1, 0)).cut(
        Part.makeCylinder(r_in, 22.0, App.Vector(0, y_wheel - 11.0, z_sh), App.Vector(0, 1, 0))
    )
    hub = Part.makeCylinder(31.0, 32.0, App.Vector(0, y_hub0, z_sh), App.Vector(0, 1, 0))
    spokes = hub
    for i in range(3):
        ang = math.radians(i * 120.0 + 90.0)
        sp = Part.makeBox(22.0, 14.0, r_in - 20.0, App.Vector(-11.0, y_wheel - 7.0, 20.0))
        sp.rotate(App.Vector(0, 0, 0), App.Vector(0, 1, 0), math.degrees(ang) - 90.0)
        sp.translate(App.Vector(0, 0, z_sh))
        spokes = spokes.fuse(sp)
    # Spinning handle grip at top of wheel (R = 148 mm)
    grip = Part.makeCylinder(12.0, 80.0, App.Vector(0, y_wheel + 6.0, z_sh + 148.0), App.Vector(0, 1, 0))
    wheel = rim.fuse(spokes).fuse(grip)
    # Bore for Ø38.1 mm stub + quick-release cross-pin hole
    wheel = wheel.cut(Part.makeCylinder(p["stub_end_od"] / 2.0 + 0.1, 40.0, App.Vector(0, y_hub0 - 4.0, z_sh), App.Vector(0, 1, 0)))
    wheel = wheel.cut(Part.makeCylinder(4.2, 70.0, App.Vector(-35.0, 160.0, z_sh), App.Vector(1, 0, 0)))
    return wheel


# =============================================================================
# 3. 11T STRAIGHT SPUR PINION (VERTICAL AXIS, ABS)
# =============================================================================
def build_spur_pinion(p):
    z = p["z_pinion"]
    m = p["mod"]
    alpha = math.radians(p["pressure_angle"])
    bl = p["backlash"] * 0.5
    erd = p["extra_root_depth"]
    fw = p["pinion_face_w"]

    rp = 0.5 * m * z
    rb = rp * math.cos(alpha)
    ra = rp + m
    rf = rp - (1.25 * m + erd)

    s_p = 0.5 * math.pi * m - bl
    half_tooth_angle = (s_p / 2.0) / rp
    inv_alpha = math.tan(alpha) - alpha
    theta_base_half = half_tooth_angle + inv_alpha

    t_max = math.sqrt(max((ra / rb) ** 2 - 1.0, 1e-6))
    r_start = max(rb, rf + 0.6)
    t_min = math.sqrt(max((r_start / rb) ** 2 - 1.0, 0.0))

    def inv_pt(t, sign):
        r = rb * math.sqrt(1.0 + t * t)
        phi = t - math.atan(t)
        ang = sign * (theta_base_half - phi)
        return r * math.cos(ang), r * math.sin(ang)

    right_flank = []
    ang_start = theta_base_half - (t_min - math.atan(t_min))
    ang_root_fillet = min(ang_start + 0.035 * (2.0 * math.pi / z), math.pi / z - 0.002)
    right_flank.append((rf * math.cos(ang_root_fillet), rf * math.sin(ang_root_fillet)))
    if rf < rb:
        right_flank.append((
            0.5 * (rf + r_start) * math.cos(0.5 * (ang_root_fillet + ang_start)),
            0.5 * (rf + r_start) * math.sin(0.5 * (ang_root_fillet + ang_start)),
        ))
    for i in range(7):
        t = t_min + (t_max - t_min) * (i / 6.0)
        right_flank.append(inv_pt(t, +1.0))

    tooth_pts = [(x, -y) for (x, y) in right_flank] + list(reversed(right_flank))

    phase_rad = -math.pi / 2.0
    all_pts = []
    pitch_ang = 2.0 * math.pi / z
    for k in range(z):
        rot = phase_rad + k * pitch_ang
        cr, sr = math.cos(rot), math.sin(rot)
        for (px, py) in tooth_pts:
            all_pts.append(App.Vector(px * cr - py * sr, px * sr + py * cr, 0.0))
    all_pts.append(all_pts[0])

    gear = Part.Face(Part.makePolygon(all_pts)).extrude(App.Vector(0, 0, fw))
    r_stub = (p["bearing_id"] - 0.15) / 2.0
    stub = Part.makeCylinder(r_stub, 16.0, App.Vector(0, 0, fw - 2.0))
    # 1.0 mm x 45 deg lead-in chamfer on top of Ø19.85 mm bearing journal stub (P0 / B12-F2)
    try:
        top_st_e = [e for e in stub.Edges if abs(e.BoundBox.ZMin - (fw + 14.0)) < 0.2 and abs(e.BoundBox.ZMax - (fw + 14.0)) < 0.2]
        if top_st_e:
            stub = stub.makeChamfer(1.0, top_st_e)
    except Exception:
        pass
    pinion = gear.fuse(stub)

    r_shaft = (p["motor_shaft_d"] + p["print_clearance"]) / 2.0
    shaft_bore = Part.makeCylinder(r_shaft, fw + 2.0, App.Vector(0, 0, -2.0))
    kw = p["motor_key_w"] + p["print_clearance"]
    # Fix B12-F2: R = 0.8 mm vertical corner fillets on the 6.35 mm ABS keyway back corners!
    keyway = Part.makeBox(kw, r_shaft + 3.2, fw + 2.0, App.Vector(-kw / 2.0, 0.0, -2.0))
    try:
        kw_edges = [
            e for e in keyway.Edges
            if abs(e.BoundBox.ZMax - e.BoundBox.ZMin - (fw + 2.0)) < 0.2
            and e.BoundBox.YMin > r_shaft + 2.0
        ]
        if kw_edges:
            keyway = keyway.makeFillet(0.8, kw_edges)
    except Exception:
        pass
    m8_bore = Part.makeCylinder(4.3, 22.0, App.Vector(0, 0, fw - 4.0))
    pinion = pinion.cut(shaft_bore).cut(keyway).cut(m8_bore)

    z_bot = p["pinion_z_mid"] - fw / 2.0
    pinion.translate(App.Vector(0.0, p["pinion_axis_y"], z_bot))
    return pinion


# =============================================================================
# 4. COTS REFERENCE COMPONENTS
# =============================================================================
def build_reel_tube_and_plastic_end(p):
    r_od = p["shaft_3in_od"] / 2.0
    r_id = r_od - 4.5
    tube_len = 240.0
    y_end = p["tube_end_y"]

    tube = Part.makeCylinder(r_od, tube_len).cut(
        Part.makeCylinder(r_id, tube_len + 2.0, App.Vector(0, 0, -1.0))
    )
    for i in range(3):
        slot = Part.makeBox(4.0, 8.0, tube_len + 2.0, App.Vector(r_od - 3.0, -4.0, -1.0))
        slot.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), i * 120.0)
        tube = tube.cut(slot)
    tube.rotate(App.Vector(0, 0, 0), App.Vector(1, 0, 0), -90.0)
    tube.translate(App.Vector(0.0, y_end - tube_len, p["reel_shaft_z"]))

    stub = Part.makeCylinder(
        p["stub_end_od"] / 2.0, p["stub_end_len"],
        App.Vector(0, y_end, p["reel_shaft_z"]), App.Vector(0, 1, 0)
    )
    return tube, stub


# Verified physical MY1016Z (24V 250W 75 RPM) 4-lug coordinates relative to output shaft (0, 0)
# in pod XY plane (barrel centered at X = -41.5 mm, Y = pinion_axis_y):
MOTOR_BARREL_OFFSET_X = -41.5
MOTOR_BARREL_OD = 102.1
MOTOR_BODY_LEN = 120.0          # bottom of barrel to top of raised racetrack face (base of shaft)
MOTOR_LUG_STEP_Z = 15.0         # 4 cast lug top faces sit 15.0 mm below raised racetrack face
MOTOR_LUGS_XY = [
    (+10.92, +47.09),           # L1
    (+39.67, +36.97),           # L2
    (+39.67, -36.97),           # L3
    (+12.81, -46.43),           # L4 (shifted +2.0 mm toward L3 per concentric-ring check)
]


def build_vertical_my1016z_motor(p):
    """Verified physical MY1016Z 24V 250W 75 RPM wheelchair gearmotor (120 mm body, Ø102.1 mm barrel, 4 perimeter lugs)."""
    y_sh = p["pinion_axis_y"]
    x_bar = MOTOR_BARREL_OFFSET_X
    r_bar = MOTOR_BARREL_OD / 2.0
    z_face = p["pinion_z_mid"] - p["pinion_face_w"] / 2.0 - 10.0  # 227.5 mm (top of raised racetrack face)
    z_lug_top = z_face - MOTOR_LUG_STEP_Z                         # 212.5 mm

    shaft = Part.makeCylinder(p["motor_shaft_d"] / 2.0, 45.0, App.Vector(0, y_sh, z_face))
    boss = Part.makeCylinder(24.35, 3.0, App.Vector(0, y_sh, z_face - 2.0))  # Ø48.7 mm cast ring around 20x32 oil seal

    # Raised teardrop/racetrack gearbox cover (15 mm proud above lug plane)
    rt_s = Part.makeCylinder(27.0, MOTOR_LUG_STEP_Z, App.Vector(0, y_sh, z_lug_top))
    rt_b = Part.makeCylinder(20.0, MOTOR_LUG_STEP_Z, App.Vector(x_bar * 0.75, y_sh, z_lug_top))
    rt_w = Part.makeBox(abs(x_bar) * 0.75, 40.0, MOTOR_LUG_STEP_Z, App.Vector(x_bar * 0.75, y_sh - 20.0, z_lug_top))

    # Main gearbox housing below lug plane (Z = z_lug_top - 25 .. z_lug_top)
    gb_h = 25.0
    gb_u = Part.makeCylinder(39.0, gb_h, App.Vector(0, y_sh, z_lug_top - gb_h))
    gb_l = Part.makeCylinder(r_bar, gb_h, App.Vector(x_bar, y_sh, z_lug_top - gb_h))
    gb_w = Part.makeBox(abs(x_bar), 76.0, gb_h, App.Vector(x_bar, y_sh - 38.0, z_lug_top - gb_h))

    # Motor barrel (Ø102.1 mm, total height from barrel bottom to z_face = 120.0 mm)
    bar_h = MOTOR_BODY_LEN - MOTOR_LUG_STEP_Z - gb_h  # 80.0 mm
    barrel = Part.makeCylinder(r_bar, bar_h, App.Vector(x_bar, y_sh, z_face - MOTOR_BODY_LEN))

    motor = shaft.fuse(boss).fuse(rt_s).fuse(rt_b).fuse(rt_w).fuse(gb_u).fuse(gb_l).fuse(gb_w).fuse(barrel)

    # 4 cast perimeter mounting lugs (Ø14 mm OD, Ø6.78 mm smooth through-bore, 20 mm thick) + M6 bolts
    for lx, ly in MOTOR_LUGS_XY:
        lug = Part.makeCylinder(7.0, 20.0, App.Vector(lx, y_sh + ly, z_lug_top - 20.0)).cut(
            Part.makeCylinder(3.39, 24.0, App.Vector(lx, y_sh + ly, z_lug_top - 22.0))
        )
        # Web connecting lug to gearbox
        web_len = math.hypot(lx, ly)
        web = Part.makeBox(web_len, 12.0, 18.0, App.Vector(0.0, -6.0, z_lug_top - 19.0))
        web.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), math.degrees(math.atan2(ly, lx)))
        web.translate(App.Vector(0.0, y_sh, 0.0))
        # M6 bolt passing through lug up into pod bulkhead standoff
        bolt = Part.makeCylinder(3.0, 44.0, App.Vector(lx, y_sh + ly, z_lug_top - 22.0))
        head = Part.makeCylinder(5.2, 4.0, App.Vector(lx, y_sh + ly, z_lug_top - 26.0))
        motor = motor.fuse(lug).fuse(web).fuse(bolt).fuse(head)
    return motor


def build_6004_bearing_top(p):
    z_b = p["pinion_z_mid"] + p["pinion_face_w"] / 2.0 + 1.0
    outer = Part.makeCylinder(p["bearing_od"] / 2.0, p["bearing_w"], App.Vector(0, p["pinion_axis_y"], z_b))
    inner = Part.makeCylinder(p["bearing_id"] / 2.0, p["bearing_w"] + 2.0, App.Vector(0, p["pinion_axis_y"], z_b - 1.0))
    return outer.cut(inner)


def build_v3_electronics_and_battery(p):
    # v5 Conformal Smiling Electronics Cartridge interior layout:
    #   - Cytron MD20A (43 x 75 x 21 mm) mounted on the cartridge rear wall (Y=29..50) tilted 15.98 deg parallel to the slanted right flank!
    #   - M5Stack ATOM Lite, DFR0831 5V Buck, and 2 x WAGO 221-413 mounted cleanly along the slanted right inner wall
    #   - 30A ATC FuseHolder on the lower floor bay (X=76..96, Y=62..102, Z=131..149 mm) for straight-in front replacement
    ang = leg_angle_deg(p)
    md20a = Part.makeBox(43.0, 21.0, 75.0, App.Vector(-21.5, 29.0, -37.5))
    md20a.rotate(App.Vector(0, 0, 0), App.Vector(0, 1, 0), -ang)
    md20a.translate(App.Vector(81.5, 0.0, 165.0))
    atom = Part.makeBox(10.0, 24.0, 24.0, App.Vector(84.5, 62.0, 178.0))
    buck = Part.makeBox(7.0, 22.0, 17.0, App.Vector(89.5, 90.0, 180.0))
    wagos = Part.makeBox(9.0, 19.0, 19.0, App.Vector(90.5, 62.0, 152.0)).fuse(
        Part.makeBox(9.0, 19.0, 19.0, App.Vector(90.5, 84.0, 152.0))
    )
    fuse = Part.makeBox(20.0, 40.0, 18.0, App.Vector(76.0, 62.0, 131.0))

    # FWD/OFF/REV rocker switch mounted flush on the main pod front face between battery & cartridge bay (X=+16, Z=208, Y=132)
    rocker = Part.makeBox(29.0, 18.0, 21.0, App.Vector(16.0 - 14.5, 132.0 - 14.0, 208.0 - 10.5))

    # Ridgid 18V 8.0Ah MAX Output Battery (82 x 82 x 125 mm) + TerraFirma 6-Hole Adapter (72 x 14 x 110.5 mm)
    # mounted terminals-down on the flat front face over the motor side (X_center = -46 mm, Y = 132..228 mm, Z = 100.5..225.5 mm)!
    ad_loc = Part.makeBox(72.0, 14.0, 110.5, App.Vector(-46.0 - 36.0, 132.0, 114.0))
    bat_loc = Part.makeBox(82.0, 82.0, 125.0, App.Vector(-46.0 - 41.0, 146.0, 100.5))
    pack = ad_loc.fuse(bat_loc)
    return md20a, atom, buck, wagos, fuse, rocker, pack


def build_horizontal_4002_latches(p):
    """2 x Horizontal GH-4002 / POWERTEC 4002 Triangular-Loop Draw Latches (Ø4 mm wire loop) tilted flush at 15.98 deg on pod flanks (Z = 208 mm)."""
    z_latch = 208.0
    x_leg = leg_x_at_z(p, z_latch)  # 115.0 mm (exact pod side wall = Al leg centerline!)
    ang = leg_angle_deg(p)          # 15.98 deg
    y_base_front = 56.0
    y_hook = 20.0                   # Ø4.0 mm triangular-loop crossbar center in R=2.25 mm (Ø4.5 mm) J-hook cradle
    x_loop = 7.2                    # crossbar center (spans X_local = 5.2..9.2 mm)

    latches = None
    for side in (-1, 1):
        s = float(side)
        # Mounting base plate (28 x 30 x 2.5 mm) + toggle bracket ears + pivot barrel
        bx0 = 0.0 if side > 0 else -2.5
        base_plate = Part.makeBox(2.5, 30.0, 28.0, App.Vector(bx0, y_base_front, -14.0))
        ear_x0 = 0.0 if side > 0 else -14.0
        ear1 = Part.makeBox(14.0, 22.0, 2.5, App.Vector(ear_x0, y_base_front + 4.0, -10.5))
        ear2 = Part.makeBox(14.0, 22.0, 2.5, App.Vector(ear_x0, y_base_front + 4.0, +8.0))
        barrel = Part.makeCylinder(5.0, 16.0, App.Vector(s * 9.0, y_base_front + 14.0, -8.0))

        # Single central M5 threaded drawbar from pivot barrel forward to triangular loop vertex (Y = 44 mm)
        y_tri_v = 44.0
        rod = Part.makeCylinder(2.5, (y_base_front + 18.0) - y_tri_v, App.Vector(s * x_loop, y_tri_v, 0.0), App.Vector(0, 1, 0))

        # Triangular steel wire loop (Ø4.0 mm / R = 2.0 mm wire gauge, Z = ±13 mm corners -> ~22 mm clear inner window!)
        r_w = 2.0
        p_v = App.Vector(s * x_loop, y_tri_v, 0.0)
        p_t = App.Vector(s * x_loop, y_hook, +13.0)
        p_b = App.Vector(s * x_loop, y_hook, -13.0)
        def _seg(a, b):
            d = b - a
            return Part.makeCylinder(r_w, d.Length, a, d)
        tri = (
            _seg(p_v, p_t).fuse(_seg(p_v, p_b)).fuse(_seg(p_t, p_b))
            .fuse(Part.makeSphere(r_w, p_v)).fuse(Part.makeSphere(r_w, p_t)).fuse(Part.makeSphere(r_w, p_b))
        )

        # Red vinyl-dipped U-handle extending forward (+Y) in closed/clamped position
        hx0 = 6.0 if side > 0 else -16.0
        h_arm1 = Part.makeBox(10.0, 46.0, 3.0, App.Vector(hx0, y_base_front + 12.0, -11.0))
        h_arm2 = Part.makeBox(10.0, 46.0, 3.0, App.Vector(hx0, y_base_front + 12.0, +8.0))
        h_grip = Part.makeBox(12.0, 18.0, 24.0, App.Vector(hx0 - 1.0, y_base_front + 54.0, -12.0))

        one = base_plate.fuse(ear1).fuse(ear2).fuse(barrel).fuse(rod).fuse(tri).fuse(h_arm1).fuse(h_arm2).fuse(h_grip)
        one.rotate(App.Vector(0, 0, 0), App.Vector(0, 1, 0), -side * ang)
        one.translate(App.Vector(side * x_leg, 0.0, z_latch))
        latches = one if latches is None else latches.fuse(one)
    return latches


# =============================================================================
# 5. "SMILING" CIRCULAR-ARC TOP/BOTTOM POD WITH STRAIGHT AL-ALIGNED SIDES (ABS)
# =============================================================================
def intersect_leg_with_circle(p, r_circ, x_offset=0.0):
    """
    Find exact (x > 0, z < z_c) where the straight line parallel to the right trapezoidal
    Al leg centerline (shifted inward by x_offset) intersects the circle of radius r_circ
    centered at the Crown Gear Center (0, reel_shaft_z)!
    """
    z_c = p["reel_shaft_z"]
    z0, z1 = 33.4, z_c - 10.0
    m = (p["leg_x_top"] - p["leg_x_bot"]) / (z1 - z0)  # dx/dz < 0
    x_at_zc = (p["leg_x_bot"] - x_offset) + m * (z_c - z0)
    # Solve (x_at_zc + m*dz)^2 + dz^2 = r_circ^2 for dz < 0
    A = 1.0 + m * m
    B = 2.0 * m * x_at_zc
    C = x_at_zc * x_at_zc - r_circ * r_circ
    disc = max(B * B - 4.0 * A * C, 0.0)
    dz = (-B - math.sqrt(disc)) / (2.0 * A)
    z_int = z_c + dz
    x_int = x_at_zc + m * dz
    return x_int, z_int


def make_smiling_pod_profile_face(p, r_top, r_bot, x_inset=0.0, corner_r=14.0):
    """
    Create a sleek, corner-free 2D Part.Face in the XZ plane (Y=0) with:
      - "Smiling" concave-upward circular-arc TOP (centered at Crown Gear Center, radius r_top)
      - "Smiling" concave-upward circular-arc BOTTOM (centered at Crown Gear Center, radius r_bot)
      - STRAIGHT left & right walls COINCIDENT with the trapezoidal 1" Al leg centerlines
      - Smooth parametric B-spline corner blends removing ALL sharp corners!
    """
    z_c = p["reel_shaft_z"]
    x_tr, z_tr = intersect_leg_with_circle(p, r_top, x_offset=x_inset)
    x_br, z_br = intersect_leg_with_circle(p, r_bot, x_offset=x_inset)

    # Sample smooth points along bottom smiling arc, straight legs, and top smiling arc
    # and round all 4 corners cleanly using FreeCAD 2D fillet-like B-spline transitions
    def arc_pt(r, x):
        return App.Vector(x, 0.0, z_c - math.sqrt(max(r * r - x * x, 1.0)))

    def leg_pt(z):
        return App.Vector(leg_x_at_z(p, z) - x_inset, 0.0, z)

    cr = min(corner_r, 28.0)
    # Right side transition points
    p_br_arc = arc_pt(r_bot, x_br - cr)
    p_br_leg = leg_pt(z_br + cr)
    p_tr_leg = leg_pt(z_tr - cr)
    p_tr_arc = arc_pt(r_top, x_tr - cr)

    # Left side mirrors
    p_bl_arc = App.Vector(-p_br_arc.x, 0.0, p_br_arc.z)
    p_bl_leg = App.Vector(-p_br_leg.x, 0.0, p_br_leg.z)
    p_tl_leg = App.Vector(-p_tr_leg.x, 0.0, p_tr_leg.z)
    p_tl_arc = App.Vector(-p_tr_arc.x, 0.0, p_tr_arc.z)

    p_bm = App.Vector(0.0, 0.0, z_c - r_bot)
    p_tm = App.Vector(0.0, 0.0, z_c - r_top)

    # Corner control points pulled slightly inward for G1/G2 smooth corner curves
    def corner_bspline(p0, p_corner, p1):
        bs = Part.BSplineCurve()
        bs.buildFromPoles([p0, p_corner, p1])
        return bs.toShape()

    c_br = App.Vector(x_br, 0.0, z_br)
    c_tr = App.Vector(x_tr, 0.0, z_tr)
    c_tl = App.Vector(-x_tr, 0.0, z_tr)
    c_bl = App.Vector(-x_br, 0.0, z_br)

    edges = [
        Part.Arc(p_bl_arc, p_bm, p_br_arc).toShape(),
        corner_bspline(p_br_arc, c_br, p_br_leg),
        Part.makeLine(p_br_leg, p_tr_leg),
        corner_bspline(p_tr_leg, c_tr, p_tr_arc),
        Part.Arc(p_tr_arc, p_tm, p_tl_arc).toShape(),
        corner_bspline(p_tl_arc, c_tl, p_tl_leg),
        Part.makeLine(p_tl_leg, p_bl_leg),
        corner_bspline(p_bl_leg, c_bl, p_bl_arc),
    ]
    return Part.Face(Part.Wire(edges))


def make_smiling_cartridge_face(p, x_left_hi, d_right, r_top, r_bot, corner_r=7.0, x_left_lo=None, z_step=182.0):
    """
    2D XZ-plane conformal 'smiling-face' L-shaped sector profile for the v5 Electronics Cartridge:
      - Upper inboard vertical edge at x = x_left_hi (clears MY1016Z gearbox at Z >= 186.5 mm & rocker switch)
      - Smooth rounded L-step at z = z_step stepping toward the motor to x = x_left_lo (gains +28 mm lower width!)
      - Concentric smiling top circular arc (r_top) & bottom circular arc (r_bot) centered at reel shaft (0, z_c)
      - 15.98-deg slanted right edge parallel to the pod's right flank (inset by d_right)
      - Smooth G1/G2 B-spline corner blends at all corners!
    """
    z_c = p["reel_shaft_z"]
    if x_left_lo is None:
        x_left_lo = x_left_hi
    x_tr, z_tr = intersect_leg_with_circle(p, r_top, x_offset=d_right)
    x_br, z_br = intersect_leg_with_circle(p, r_bot, x_offset=d_right)

    def arc_pt(r, x):
        return App.Vector(x, 0.0, z_c - math.sqrt(max(r * r - x * x, 1.0)))

    def leg_pt(z):
        return App.Vector(leg_x_at_z(p, z) - d_right, 0.0, z)

    def corner_bspline(p0, p_corner, p1):
        bs = Part.BSplineCurve()
        bs.buildFromPoles([p0, p_corner, p1])
        return bs.toShape()

    z_tl = z_c - math.sqrt(max(r_top * r_top - x_left_hi * x_left_hi, 1.0))
    z_bl = z_c - math.sqrt(max(r_bot * r_bot - x_left_lo * x_left_lo, 1.0))

    cr = min(corner_r, 12.0)
    p_bl_left = App.Vector(x_left_lo, 0.0, z_bl + cr)
    p_bl_arc = arc_pt(r_bot, x_left_lo + cr)
    p_br_arc = arc_pt(r_bot, x_br - cr)
    p_br_leg = leg_pt(z_br + cr)
    p_tr_leg = leg_pt(z_tr - cr)
    p_tr_arc = arc_pt(r_top, x_tr - cr)
    p_tl_arc = arc_pt(r_top, x_left_hi + cr)
    p_tl_left = App.Vector(x_left_hi, 0.0, z_tl - cr)

    p_bm = arc_pt(r_bot, 0.5 * (p_bl_arc.x + p_br_arc.x))
    p_tm = arc_pt(r_top, 0.5 * (p_tl_arc.x + p_tr_arc.x))

    c_bl = App.Vector(x_left_lo, 0.0, z_bl)
    c_br = App.Vector(x_br, 0.0, z_br)
    c_tr = App.Vector(x_tr, 0.0, z_tr)
    c_tl = App.Vector(x_left_hi, 0.0, z_tl)

    edges = [
        Part.Arc(p_bl_arc, p_bm, p_br_arc).toShape(),
        corner_bspline(p_br_arc, c_br, p_br_leg),
        Part.makeLine(p_br_leg, p_tr_leg),
        corner_bspline(p_tr_leg, c_tr, p_tr_arc),
        Part.Arc(p_tr_arc, p_tm, p_tl_arc).toShape(),
        corner_bspline(p_tl_arc, c_tl, p_tl_left),
    ]
    if abs(x_left_hi - x_left_lo) > 1.0:
        cr_s = min(cr, 0.4 * abs(x_left_hi - x_left_lo), 0.4 * max(z_tl - z_step, 4.0))
        c_in = App.Vector(x_left_hi, 0.0, z_step)
        c_out = App.Vector(x_left_lo, 0.0, z_step)
        p_hi_bot = App.Vector(x_left_hi, 0.0, z_step + cr_s)
        p_sh_r = App.Vector(x_left_hi - cr_s, 0.0, z_step)
        p_sh_l = App.Vector(x_left_lo + cr_s, 0.0, z_step)
        p_lo_top = App.Vector(x_left_lo, 0.0, z_step - cr_s)
        edges.extend([
            Part.makeLine(p_tl_left, p_hi_bot),
            corner_bspline(p_hi_bot, c_in, p_sh_r),
            Part.makeLine(p_sh_r, p_sh_l),
            corner_bspline(p_sh_l, c_out, p_lo_top),
            Part.makeLine(p_lo_top, p_bl_left),
        ])
    else:
        edges.append(Part.makeLine(p_tl_left, p_bl_left))
    edges.append(corner_bspline(p_bl_left, c_bl, p_bl_arc))
    return Part.Face(Part.Wire(edges))


def v5_cartridge_mount_pts(p):
    """Exact conformal smiling-L screw coordinates for cartridge->pod (5xM4) and door->cartridge (5xM3)."""
    z_c = p["reel_shaft_z"]
    def z_arc(r, x):
        return z_c - math.sqrt(max(r * r - x * x, 1.0))
    # 5 x M4 cartridge-to-pod screws around the L-shaped smiling flange perimeter
    pod_m4 = [
        (56.0, z_arc(209.5, 56.0)),   # top-left (upper neck)
        (90.0, z_arc(209.5, 90.0)),   # top-right
        (25.0, 185.0),                # mid-left (on L-step flange shelf)
        (28.0, z_arc(304.0, 28.0)),   # bottom-left (L-foot)
        (104.0, z_arc(304.0, 104.0)), # bottom-right
    ]
    # 5 x M3 door-to-cartridge screws tucked inside the 5 outer corners of the L-shaped smiling door
    door_m3 = [
        (52.5, z_arc(217.5, 52.5)),   # top-left (upper neck)
        (90.5, z_arc(217.5, 90.5)),   # top-right
        (24.5, 177.5),                # mid-left (outer L-step corner)
        (24.5, z_arc(296.0, 24.5)),   # bottom-left (L-foot)
        (108.5, z_arc(296.0, 108.5)), # bottom-right
    ]
    return pod_m4, door_m3


def build_v3_drive_pod_tub(p):
    """
    Monolithic Sculpted "Smiling" Vertical ABS Drive Pod + Top 6004-2RS Pinion Arch (Y = +18..+132 mm):
      - Single continuous sculpted unibody fusing the smiling circular-arc pod and G2 B-spline
        top bearing arch!
      - Aggressive 3D fillets EVERYWHERE:
          * R = 16.0 mm front/back pod perimeter fillets (+ R = 24 mm 2D B-spline corners)
          * R = 10.0 mm convex fillets along the entire front & back top bearing arch
          * R = 16.0 mm closed-loop CONCAVE junction fillets wrapping all the way around both
            arch legs where the top pinion bracket joins the pod body (front, back, inner
            pinion window, AND outer shoulders)!
    """
    wall = 6.0
    z_c = p["reel_shaft_z"]
    z_bot_center = 90.0  # v4.0: shortened by 44 mm (14.8 mm solid ABS floor under 120 mm motor barrel!)
    z_motor_face = p["pinion_z_mid"] - p["pinion_face_w"] / 2.0 - 10.0  # 227.5 mm
    z_top_center = z_motor_face + 6.0  # 233.5 mm

    r_top_out = z_c - z_top_center  # 176.5 mm
    r_bot_out = z_c - z_bot_center  # 320.0 mm

    y_front = 18.0
    y_rear = 132.0
    y_len = y_rear - y_front
    y_sh = p["pinion_axis_y"]
    x_bar = MOTOR_BARREL_OFFSET_X

    outer = make_smiling_pod_profile_face(p, r_top_out, r_bot_out, x_inset=0.0, corner_r=28.0).extrude(App.Vector(0, y_len, 0))
    outer.translate(App.Vector(0, y_front, 0))

    # Aggressive organic 3D perimeter fillets on front & back faces of pod tub (kept strictly < corner_r!)
    all_y_edges = [
        e for e in outer.Edges
        if (abs(e.BoundBox.YMin - y_front) < 0.5 and abs(e.BoundBox.YMax - y_front) < 0.5)
        or (abs(e.BoundBox.YMin - y_rear) < 0.5 and abs(e.BoundBox.YMax - y_rear) < 0.5)
    ]
    for r_try in (16.0, 14.0, 12.0):
        try:
            if all_y_edges:
                outer = outer.makeFillet(r_try, all_y_edges)
                print(f"      Applied aggressive R = {r_try:.1f} mm 3D perimeter fillets to DrivePod_Tub_Arc_ABS!")
                break
        except Exception:
            continue

    # Build the unified, pebble-smooth Sculpted Master Pinion Dome (R_dome = 48.0 mm, R_top_fillet = 16.0 mm)!
    # Both DrivePod_Tub_Arc_ABS (rear half Y = 55.625..93.625) and the removable PinionShroud_ABS front cap
    # (front half Y = 93.825..122.625) are sliced from this EXACT same master dome for 100% surface continuity!
    z_b = p["pinion_z_mid"] + p["pinion_face_w"] / 2.0 + 1.0  # 277.5 mm
    z_top = z_b + p["bearing_w"] + 6.5                        # 296.0 mm
    depth_y = 41.0
    y_f = y_sh - 19.0                                         # 55.625 mm
    y_b = y_sh + 22.0                                         # 96.625 mm (fully encloses Ø42 mm 6004-2RS bearing!)
    z_bury = 215.0
    r_dome = 48.0

    dome_cyl = Part.makeCylinder(r_dome, z_top - z_bury, App.Vector(0.0, y_sh, z_bury))
    dome_back = Part.makeBox(2.0 * r_dome, y_sh - y_f, z_top - z_bury, App.Vector(-r_dome, y_f, z_bury))
    dome_master = dome_cyl.fuse(dome_back)
    try:
        dome_master = dome_master.removeSplitter()
        top_dome_edges = [
            e for e in dome_master.Edges
            if abs(e.BoundBox.ZMax - z_top) < 0.3 and abs(e.BoundBox.ZMin - z_top) < 0.3
        ]
        for r_dt in (16.0, 14.0, 12.0, 10.0):
            try:
                cand = dome_master.makeFillet(r_dt, top_dome_edges)
                if cand.isValid():
                    dome_master = cand
                    print(f"      Applied high-radius R = {r_dt:.1f} mm top dome fillet to unified pinion housing!")
                    break
            except Exception:
                continue
    except Exception:
        pass

    # Slice rear half (Y <= y_b = 93.625 mm) for the permanent pod 6004 bearing housing!
    rear_clip = Part.makeBox(200.0, y_b - (y_f - 5.0), 120.0, App.Vector(-100.0, y_f - 5.0, z_bury - 5.0))
    bridge_fil = dome_master.common(rear_clip)

    # Fuse outer pod + sculpted rear half-dome -> apply smooth closed-loop concave junction fillets!
    outer = outer.fuse(bridge_fil)
    try:
        outer = outer.removeSplitter()
    except Exception:
        pass

    junc_edges = [
        e for e in outer.Edges
        if e.BoundBox.YMin >= y_f - 1.0 and e.BoundBox.YMax <= y_b + 1.0
        and e.BoundBox.ZMax < 265.0 and e.BoundBox.ZMin > 230.0
    ]
    for r_junc in (12.0, 10.0, 8.0, 6.0):
        try:
            if junc_edges:
                cand = outer.makeFillet(r_junc, junc_edges)
                if cand.isValid():
                    outer = cand
                    print(f"      Applied aggressive R = {r_junc:.1f} mm closed-loop CONCAVE junction fillets ({len(junc_edges)} edges)!")
                    break
        except Exception:
            continue

    # Add 2 sculpted, hill-like ergonomic side-grab handles concentric with the Crown/Bull Gear (0, 410):
    # - Strategy for EXTREME, glassy, hill-like transitions in BOTH the XZ plane AND where the handles
    #   protrude past the Y=132 front/outboard pod face:
    #     1. Build both solid smile-arc handle shells (WITHOUT cutting the finger windows yet, so no thin
    #        sliver blocks OCCT's fillet engine!) and pre-round their outer edges with R = 7.0 mm.
    #     2. Fuse both solid handles into `outer` and apply MASSIVE closed-loop concave junction fillets
    #        (R = 28.0 mm!) wrapping continuously around BOTH the slanted XZ flanks AND the entire Y=132
    #        front-face protrusion seam!
    #     3. Cut the ergonomic 115 x 38 mm rounded finger windows cleanly through the sculpted hills and
    #        fillet ALL window edges (R = 5.0..4.0 mm) for silky hand comfort!
    h_thick = 22.0
    r_h_in = r_top_out + 2.0        # 178.5 mm (moved all the way up to top-left/top-right corners; 5.0 mm clear of CrownGearShroud!)
    r_h_out = r_h_in + h_thick      # 200.5 mm
    y_h0 = y_front                  # 18.0 mm (justified flush with inboard face of pod!)
    y_h1 = y_h0 + 147.0             # 165.0 mm
    y_len_h = y_h1 - y_h0

    def _make_rounded_rect_prism(w_u, w_v, cr, h_rad):
        hw, hh = w_u / 2.0, w_v / 2.0
        r = min(cr, hw - 0.5, hh - 0.5)
        pts = [
            App.Vector(-hw + r, -hh, 0), App.Vector(hw - r, -hh, 0),
            App.Vector(hw, -hh + r, 0),  App.Vector(hw, hh - r, 0),
            App.Vector(hw - r, hh, 0),   App.Vector(-hw + r, hh, 0),
            App.Vector(-hw, hh - r, 0),  App.Vector(-hw, -hh + r, 0),
        ]
        c_br = App.Vector(hw - r, -hh + r, 0)
        c_tr = App.Vector(hw - r, hh - r, 0)
        c_tl = App.Vector(-hw + r, hh - r, 0)
        c_bl = App.Vector(-hw + r, -hh + r, 0)
        s2 = r / math.sqrt(2.0)
        edges = [
            Part.makeLine(pts[0], pts[1]),
            Part.Arc(pts[1], c_br + App.Vector(s2, -s2, 0), pts[2]).toShape(),
            Part.makeLine(pts[2], pts[3]),
            Part.Arc(pts[3], c_tr + App.Vector(s2, s2, 0), pts[4]).toShape(),
            Part.makeLine(pts[4], pts[5]),
            Part.Arc(pts[5], c_tl + App.Vector(-s2, s2, 0), pts[6]).toShape(),
            Part.makeLine(pts[6], pts[7]),
            Part.Arc(pts[7], c_bl + App.Vector(-s2, -s2, 0), pts[0]).toShape(),
        ]
        pr = Part.Face(Part.Wire(edges)).extrude(App.Vector(0, 0, h_rad))
        pr.translate(App.Vector(0, 0, -h_rad / 2.0))
        return pr

    def _make_ellipse_prism(a_u, a_v, h_rad):
        """True analytic OCCT ellipse prism (semi-axes a_u along X/tangent, a_v along Y/reel)."""
        el = Part.Ellipse(App.Vector(0, 0, 0), a_v, a_u)
        el.rotate(App.Placement(App.Vector(0, 0, 0), App.Rotation(App.Vector(0, 0, 1), 90.0)))
        pr = Part.Face(Part.Wire([el.toShape()])).extrude(App.Vector(0, 0, h_rad))
        pr.translate(App.Vector(0, 0, -h_rad / 2.0))
        return pr

    outer_before_handles = outer.copy()
    solid_handles = []
    win_prisms = []
    for side in (-1, 1):
        th0 = math.radians(26.0)
        th1 = math.radians(52.0)    # positioned right at the top-left & top-right corners of the pod!
        th_mid = 0.5 * (th0 + th1)

        def _hpt(r, th):
            return App.Vector(side * r * math.sin(th), 0.0, z_c - r * math.cos(th))

        h_wire = Part.Wire([
            Part.Arc(_hpt(r_h_in, th0), _hpt(r_h_in, th_mid), _hpt(r_h_in, th1)).toShape(),
            Part.makeLine(_hpt(r_h_in, th1), _hpt(r_h_out, th1)),
            Part.Arc(_hpt(r_h_out, th1), _hpt(r_h_out, th_mid), _hpt(r_h_out, th0)).toShape(),
            Part.makeLine(_hpt(r_h_out, th0), _hpt(r_h_in, th0)),
        ])
        shell = Part.Face(h_wire).extrude(App.Vector(0, y_len_h, 0))
        shell.translate(App.Vector(0, y_h0, 0))

        th_w = math.radians(39.0)
        r_h_mid = 0.5 * (r_h_in + r_h_out)
        # True analytic elliptical mask (a_u = 43.0 mm, a_v = 73.5 mm) giving the entire handle wing a sleek elliptical profile!
        outer_mask = _make_ellipse_prism(43.0, y_len_h / 2.0, 120.0)
        outer_mask.rotate(App.Vector(0, 0, 0), App.Vector(0, 1, 0), -side * math.degrees(th_w))
        outer_mask.translate(App.Vector(side * r_h_mid * math.sin(th_w), 0.5 * (y_h0 + y_h1), z_c - r_h_mid * math.cos(th_w)))

        h_solid = shell.common(outer_mask)
        for rf in (7.0, 6.0, 5.0):
            try:
                hf = h_solid.makeFillet(rf, h_solid.Edges)
                if hf.isValid():
                    h_solid = hf
                    if side == 1:
                        print(f"      Applied aggressive R = {rf:.1f} mm 3D fillets to both elliptical smile-arc side handles!")
                    break
            except Exception:
                continue
        solid_handles.append(h_solid)

        # Matching softly ovalized ergonomic finger window (38 x 110 mm, R = 18 mm corners)
        win_prism = _make_rounded_rect_prism(38.0, 110.0, 18.0, 76.0)
        win_prism.rotate(App.Vector(0, 0, 0), App.Vector(0, 1, 0), -side * math.degrees(th_w))
        win_prism.translate(App.Vector(side * r_h_mid * math.sin(th_w), 0.5 * (y_h0 + y_h1), z_c - r_h_mid * math.cos(th_w)))
        win_prisms.append(win_prism)

    outer = outer.fuse(solid_handles[0]).fuse(solid_handles[1])
    try:
        outer = outer.removeSplitter()
    except Exception:
        pass

    # Apply EXTREME closed-loop CONCAVE hill-like fillets wrapping around BOTH the slanted XZ pod flanks
    # AND the entire Y=132 front-face protrusion seam!
    junc_h_edges = []
    for e in outer.Edges:
        mp = e.valueAt(0.5 * (e.FirstParameter + e.LastParameter))
        v = Part.Vertex(mp)
        if v.distToShape(outer_before_handles)[0] < 0.05:
            if v.distToShape(solid_handles[0])[0] < 0.05 or v.distToShape(solid_handles[1])[0] < 0.05:
                # Exclude edges strictly on the coplanar Y=18 inboard face
                if not (abs(e.BoundBox.YMin - y_front) < 0.2 and abs(e.BoundBox.YMax - y_front) < 0.2):
                    junc_h_edges.append(e)

    for r_uh in (28.0, 24.0, 20.0, 16.0, 12.0, 8.0):
        try:
            if junc_h_edges:
                cand = outer.makeFillet(r_uh, junc_h_edges)
                if cand.isValid():
                    outer = cand
                    print(f"      Applied EXTREME R = {r_uh:.1f} mm full-loop XZ + front-protrusion handle hill fillets ({len(junc_h_edges)} edges)!")
                    break
        except Exception:
            continue

    # Continuous full-seam concave underside handle-to-pod fillet (Y = 18..132 mm):
    #   - Runs continuously along the ENTIRE seam where each carrying handle meets the pod body (from Y=18 to Y=132 mm),
    #     sweeping smoothly down the pod's 15.98-deg slanted flank toward the POWERTEC 4002 latch (Z = 223 mm, 4 mm clear!).
    #   - Fused BEFORE cutting win_prisms so the 38 x 110 mm hand opening is 100% unobstructed and the R = 5.0 mm
    #     ergonomic finger-window fillet rolls seamlessly across the entire handle-to-fillet boundary!
    def _make_full_seam_wire(side, y_val, p_handle_out, p_wall_bot, p_corner_in, bulge=0.32):
        hx, hz = p_handle_out
        wx, wz = p_wall_bot
        ix, iz = p_corner_in
        mx, mz = 0.5 * (hx + wx), 0.5 * (hz + wz)
        ax = mx + bulge * (ix - mx)
        az = mz + bulge * (iz - mz)
        v_h = App.Vector(side * hx, y_val, hz)
        v_a = App.Vector(side * ax, y_val, az)
        v_w = App.Vector(side * wx, y_val, wz)
        v_i = App.Vector(side * ix, y_val, iz)
        return Part.Wire([
            Part.Arc(v_h, v_a, v_w).toShape(),
            Part.makeLine(v_w, v_i),
            Part.makeLine(v_i, v_h),
        ])

    for side in (-1, 1):
        # Smooth 3-station monotonic B-spline (ruled=False) loft along full Y = 18..132 mm seam (zero cubic overshoot or flank slivers!):
        # Sweeps cleanly from Y=18 to Y=132 under the solid inboard handle root (|X| <= 116 mm).
        w0 = _make_full_seam_wire(side, y_front + 0.5,       (115.0, 255.0), ( 97.5, 234.0), ( 91.0, 246.0), bulge=0.34)
        wm = _make_full_seam_wire(side, 0.5*(y_front+y_rear),(117.5, 250.0), (110.2, 224.0), ( 96.5, 246.0), bulge=0.35)
        w4 = _make_full_seam_wire(side, y_rear - 0.5,        (110.0, 246.0), ( 97.5, 228.0), ( 91.0, 244.0), bulge=0.34)
        seam_fillet = Part.makeLoft([w0, wm, w4], True, False)
        outer = outer.fuse(seam_fillet)

    # Now cut the ergonomic 110 x 38 mm finger windows cleanly through BOTH handles & continuous seam fillets, then fillet ALL window edges!
    for wp in win_prisms:
        outer = outer.cut(wp)
    win_edges = []
    for e in _sharp_edges(outer, min_angle_deg=20.0):
        mp = e.valueAt(0.5 * (e.FirstParameter + e.LastParameter))
        v = Part.Vertex(mp)
        if v.distToShape(win_prisms[0])[0] < 0.08 or v.distToShape(win_prisms[1])[0] < 0.08:
            win_edges.append(e)
    for rw in (5.0, 4.0, 3.0, 2.0):
        try:
            if win_edges:
                cand = outer.makeFillet(rw, win_edges)
                if cand.isValid():
                    outer = cand
                    print(f"      Applied R = {rw:.1f} mm ergonomic fillets to handle finger windows ({len(win_edges)} edges)!")
                    break
        except Exception:
            continue

    # Smooth organic B-spline Front-Face Handle Gusset / Buttress coincident with Y = 132 mm pod front face:
    #   - Uses rounded-front pill/arch cross-sections lofted with ruled=False (zero sharp facets or horizontal creases!).
    #   - Strictly outboard of |X| = 91.5 mm (>= 4.5 mm clear of 8.0 Ah battery vertical slide path X = -87..-5 mm!).
    #   - Emerges tangentially out of the flat Y = 132 mm front face at Z = z_gus_bot and sweeps smoothly upward & forward
    #     along a concave curve directly into the solid front handle rim (Y = 148..155.5 mm).
    #   - On -X (motor + battery side), extends down to Z = 205 mm; on +X (electronics side), stops cleanly at Z = 227 mm.
    for side in (-1, 1):
        z_gus_bot = 205.0 if side < 0 else 227.0
        z_gus_top = 264.0
        y0_buried = y_rear - 10.0

        def _gus_arc_station(z_val, y_front_val, x_in_abs, x_out_abs):
            xa = min(side * x_in_abs, side * x_out_abs)
            xb = max(side * x_in_abs, side * x_out_abs)
            xm = 0.5 * (xa + xb)
            y_side = (y_rear - 0.6) + 0.45 * (y_front_val - (y_rear - 0.6))
            p_bl = App.Vector(xa, y0_buried, z_val)
            p_br = App.Vector(xb, y0_buried, z_val)
            p_sr = App.Vector(xb, y_side, z_val)
            p_nf = App.Vector(xm, y_front_val, z_val)
            p_sl = App.Vector(xa, y_side, z_val)
            return Part.Wire([
                Part.makeLine(p_bl, p_br),
                Part.makeLine(p_br, p_sr),
                Part.Arc(p_sr, p_nf, p_sl).toShape(),
                Part.makeLine(p_sl, p_bl),
            ])

        t_vals = (0.0, 0.25, 0.55, 0.80, 1.0)
        x_in_vals = (91.5, 91.8, 93.0, 96.5, 102.0)
        x_out_vals = (99.0, 102.0, 106.5, 111.5, 116.5)
        stations = []
        for t, xi, xo in zip(t_vals, x_in_vals, x_out_vals):
            zv = z_gus_bot + t * (z_gus_top - z_gus_bot)
            yf = (y_rear + 0.3) + (154.5 - (y_rear + 0.3)) * (t ** 1.85)
            stations.append(_gus_arc_station(zv, yf, xi, xo))

        front_buttress = Part.makeLoft(stations, True, False)
        # Trim strictly against the finger window prism so the 38 x 110 mm hand opening stays 100% unobstructed!
        front_buttress = front_buttress.cut(win_prisms[0 if side < 0 else 1])
        outer = outer.fuse(front_buttress)

    # Conformal inner smiling cavity (4.5 mm Y-walls give 105.0 mm internal depth for Ø102.1 mm motor barrel!)
    wall_y = 4.5
    cav = make_smiling_pod_profile_face(p, r_top_out + wall, r_bot_out - wall, x_inset=wall, corner_r=18.0).extrude(
        App.Vector(0, y_len - 2 * wall_y, 0)
    )
    cav.translate(App.Vector(0, y_front + wall_y, 0))

    # v5 Frozen Conformal 'Smiley-Face' L-Shaped Front Electronics Cartridge Bay Opening + Flush Flange Rebate:
    #   - Upper neck (Z > 182 mm) stays at X >= 48 mm (clears MY1016Z gearbox & rocker switch)
    #   - Lower L-foot (Z <= 182 mm) extends +28 mm toward motor to X = 20 mm (clears motor pedestal at X <= 17.55 mm!)
    #   - Continuous 8.5 mm thick internal conformal mounting collar (Y = 119.0..127.5) for M4 brass heat-set inserts (Fix 1.8)!
    bay_collar = make_smiling_cartridge_face(p, 38.0, 8.0, 201.0, 312.0, corner_r=10.0, x_left_lo=10.0, z_step=192.0).extrude(App.Vector(0, 10.0, 0))
    bay_collar.translate(App.Vector(0, y_rear - 4.5 - 8.5, 0))
    cav_elec_bay = make_smiling_cartridge_face(p, 47.6, 17.1, 213.1, 300.4, corner_r=7.0, x_left_lo=19.6, z_step=182.4).extrude(App.Vector(0, 24.0, 0))
    cav_elec_bay.translate(App.Vector(0, y_rear - 16.0, 0))
    cart_rebate = make_smiling_cartridge_face(p, 41.6, 11.6, 205.1, 308.4, corner_r=9.0, x_left_lo=13.6, z_step=188.4).extrude(App.Vector(0, 12.0, 0))
    cart_rebate.translate(App.Vector(0, y_rear - 4.5, 0))
    tub = outer.cut(cav).fuse(bay_collar.common(outer)).cut(cav_elec_bay).cut(cart_rebate)

    # 5 x M4 brass heat-set insert pockets in the solid monolithic conformal mounting collar (Ø5.6 mm x 8.5 mm deep, Fix 1.8)
    pod_m4, _ = v5_cartridge_mount_pts(p)
    for bx, bz in pod_m4:
        pilot = Part.makeCylinder(2.8, 9.0, App.Vector(bx, y_rear - 4.5 - 8.5, bz), App.Vector(0, 1, 0))
        tub = tub.cut(pilot)

    # Front-face TerraFirma Ridgid 18V 6-hole battery adapter mount (terminals-down, centered at X = -46.0 mm):
    #   - Bottom wider pair (53.0 mm C-to-C, ±26.5 mm) at Z = 135.0 mm
    #   - Middle closer pair (43.0 mm C-to-C, ±21.5 mm) at Z = 177.0 mm (+42.0 mm -> 42.3 mm diagonal!)
    #   - Top closer pair    (43.0 mm C-to-C, ±21.5 mm) at Z = 214.0 mm (+37.0 mm)
    #   - Ø4.8 mm clearance holes (r = 2.4 mm) for #8-32 stainless bolts + Nylocs + fender washers
    tf_holes = [
        (-46.0 - 26.5, 135.0), (-46.0 + 26.5, 135.0),
        (-46.0 - 21.5, 177.0), (-46.0 + 21.5, 177.0),
        (-46.0 - 21.5, 214.0), (-46.0 + 21.5, 214.0),
    ]
    for hx, hz in tf_holes:
        tub = tub.cut(Part.makeCylinder(2.4, 16.0, App.Vector(hx, y_rear - 10.0, hz), App.Vector(0, 1, 0)))
    # Ø14 mm snap-in rubber wire grommet right beside TerraFirma terminal end at (X = +2.0, Z = 140.0)
    # (5 mm clear of adapter XMax=-10 and cartridge flange XMin=+14; internal Ø24 mm pocket leaves 2.4 mm grommet land!)
    tub = tub.cut(Part.makeCylinder(7.0, 16.0, App.Vector(2.0, y_rear - 10.0, 140.0), App.Vector(0, 1, 0)))
    tub = tub.cut(Part.makeCylinder(12.0, 8.0, App.Vector(2.0, y_rear - 2.4 - 8.0, 140.0), App.Vector(0, 1, 0)))

    # Full-span 8.0 mm internal motor bulkhead diaphragm (X = -135..+135 mm, Z = 227.5..235.5 mm) + 4 x 15.5 mm M6 standoffs!
    # Ties -X handle root, -X master cone (Z=228), MY1016Z 4xM6 mount, pinion dome, +X slotted cone, and +X handle root
    # into ONE continuous monocoque box-beam diaphragm (clears ElectronicsCartridge ZMax=225.8 & RockerSwitch ZMax=218.5!).
    motor_plate = Part.makeBox(270.0, y_len - 2 * wall_y, 8.0, App.Vector(-135.0, y_front + wall_y, z_motor_face))
    for lx, ly in MOTOR_LUGS_XY:
        standoff = Part.makeCylinder(8.0, MOTOR_LUG_STEP_Z + 8.0, App.Vector(lx, y_sh + ly, z_motor_face - MOTOR_LUG_STEP_Z))
        motor_plate = motor_plate.fuse(standoff)
    tub = tub.fuse(motor_plate.common(outer))

    # Exterior front-face gusseted support shelf directly under TerraFirma adapter (Z = 113.8 mm, Y = 132..145.5 mm):
    # Split into left & right pads (X = -80..-64 and X = -28..-12) leaving a 36 mm center wire exit channel for 10 AWG leads!
    sh_pts = [
        App.Vector(0.0, y_rear - 6.0, 102.0),
        App.Vector(0.0, y_rear,       102.0),
        App.Vector(0.0, 145.5,        110.5),
        App.Vector(0.0, 145.5,        113.8),
        App.Vector(0.0, y_rear - 6.0, 113.8),
    ]
    for sx0 in (-80.0, -28.0):
        bat_shelf = Part.Face(Part.makePolygon(sh_pts + [sh_pts[0]])).extrude(App.Vector(16.0, 0.0, 0.0))
        bat_shelf.translate(App.Vector(sx0, 0.0, 0.0))
        try:
            bs_e = [e for e in bat_shelf.Edges if e.BoundBox.YMax > y_rear + 1.0]
            if bs_e:
                bat_shelf = bat_shelf.makeFillet(2.0, bs_e)
        except Exception:
            pass
        tub = tub.fuse(bat_shelf)

    ang = leg_angle_deg(p)
    ang_rad = math.radians(ang)

    # Horizontal 4002 latch holes tilted PERPENDICULAR (15.98 deg) to the slanted pod flanks at Z = 208 mm!
    z_latch = 208.0
    x_latch = leg_x_at_z(p, z_latch)
    y_base_mid = 54.0 + 23.8
    for side in (-1, 1):
        nx_s, nz_s = side * math.cos(ang_rad), math.sin(ang_rad)
        tx_s, tz_s = -side * math.sin(ang_rad), math.cos(ang_rad)
        for dy in (-16.0, 16.0):
            for dt in (-10.0, 10.0):
                p_start = App.Vector(
                    side * x_latch + dt * tx_s - 18.0 * nx_s,
                    y_base_mid + dy,
                    z_latch + dt * tz_s - 18.0 * nz_s,
                )
                tub = tub.cut(Part.makeCylinder(2.6, 32.0, p_start, App.Vector(nx_s, 0.0, nz_s)))

    # 2 x Elevated High Captive Dovetail Slide Shoes co-located right under the 4002 latches (Z = 170..192.0 mm)!
    # Loose 1.2 mm bind-free clearance absorbs ABS/Al thermal expansion & ASA warpage; final ±0.2 mm gear-mesh
    # registration is handled by the kinematic pin-and-slot alignment cones at (X = ±88.0, Z = 228.0, Y = 18..27 mm)!
    x_rail = leg_x_at_z(p, 162.0) + 7.5  # ~135.7 mm
    y_shoe0 = y_front                    # 18.0 mm (butts flush against axial hard-stop shoulder at Y = 18.0 mm!)
    y_shoe1 = 112.0                      # 94 mm long captive dovetail engagement
    for side in (-1, 1):
        xr = side * x_rail
        # Outer sculpted captive-dovetail shoe merging solidly into the pod's slanted flank (Z = 170.0..192.0 mm)
        x_sh_min = (xr - 24.0) if side > 0 else (xr - 18.2)
        x_sh_max = (xr + 18.2) if side > 0 else (xr + 24.0)
        shoe = Part.makeBox(x_sh_max - x_sh_min, y_shoe1 - y_shoe0, 22.0, App.Vector(x_sh_min, y_shoe0, 170.0))
        try:
            sh_e = [
                e for e in shoe.Edges
                if abs(e.BoundBox.YMax - e.BoundBox.YMin - (y_shoe1 - y_shoe0)) < 0.5
            ]
            if sh_e:
                shoe = shoe.makeFillet(3.5, sh_e)
        except Exception:
            pass
        tub = tub.fuse(shoe.cut(cav))

        # Cut generous bind-free 45-deg dovetail slot (1.2 mm slip clearance all around the ASA dovetail rail!)
        clr_s = 1.2
        ch_pts = [
            App.Vector(xr - (7.0 + clr_s),  0.0, 168.0),
            App.Vector(xr - (7.0 + clr_s),  0.0, 175.0 - clr_s),
            App.Vector(xr - (12.0 + clr_s), 0.0, 180.0 - clr_s),
            App.Vector(xr - (12.0 + clr_s), 0.0, 185.0 + clr_s),
            App.Vector(xr + (12.0 + clr_s), 0.0, 185.0 + clr_s),
            App.Vector(xr + (12.0 + clr_s), 0.0, 180.0 - clr_s),
            App.Vector(xr + (7.0 + clr_s),  0.0, 175.0 - clr_s),
            App.Vector(xr + (7.0 + clr_s),  0.0, 168.0),
        ]
        ch_wire = Part.makePolygon(ch_pts + [ch_pts[0]])
        ch_cut = Part.Face(ch_wire).extrude(App.Vector(0.0, (y_shoe1 - y_shoe0) + 6.0, 0.0))
        ch_cut.translate(App.Vector(0.0, y_shoe0 - 3.0, 0.0))
        tub = tub.cut(ch_cut)

    # v6: 2 x Exact-Constraint 0-deg Cylindrical Steel-Pin Alignment Sockets at (X = ±75.0 mm, Z = 228.0 mm, Y = 18.0..30.5 mm):
    #   - Mates with 3/8" (Ø9.525 mm) 316 SS cylindrical alignment pins bolted directly through 1" Al crossbar!
    #   - 0-deg cylindrical engagement eliminates 25.6-deg cone axial wedging push-out (+208 N -> 0 N)!
    #   - Left (-X): Master round Ø9.80 mm bore (0.14 mm/side slip fit -> locks X & Z cleanly) + 2.0 mm x 45-deg mouth chamfer
    #   - Right (+X): Horizontally-slotted Ø9.80 mm x ±2.0 mm stadium bore (exact Z + ±2.0 mm X thermal float!)
    z_cone = 228.0
    x_cone = 75.0
    r_pin_bore = 4.90  # Ø9.80 mm bore for Ø9.525 mm (3/8") 316 SS pin
    for side in (-1, 1):
        xc_c = side * x_cone
        if side < 0:
            boss = Part.makeCylinder(12.0, 16.5, App.Vector(xc_c, y_front, z_cone), App.Vector(0, 1, 0)).common(outer)
            tub = tub.fuse(boss)
            mouth_ch = Part.makeCone(r_pin_bore + 2.5, r_pin_bore, 2.5, App.Vector(xc_c, y_front - 0.5, z_cone), App.Vector(0, 1, 0))
            pin_bore = Part.makeCylinder(r_pin_bore, 13.0, App.Vector(xc_c, y_front - 0.5, z_cone), App.Vector(0, 1, 0))
            tub = tub.cut(mouth_ch).cut(pin_bore)
        else:
            b_l = Part.makeCylinder(12.0, 16.5, App.Vector(xc_c - 2.0, y_front, z_cone), App.Vector(0, 1, 0))
            b_r = Part.makeCylinder(12.0, 16.5, App.Vector(xc_c + 2.0, y_front, z_cone), App.Vector(0, 1, 0))
            b_m = Part.makeBox(4.0, 16.5, 24.0, App.Vector(xc_c - 2.0, y_front, z_cone - 12.0))
            boss = b_l.fuse(b_r).fuse(b_m).common(outer)
            tub = tub.fuse(boss)
            def _stad_wire(y_pos, rad, dx=2.0):
                p1 = App.Vector(xc_c - dx, y_pos, z_cone - rad)
                p2 = App.Vector(xc_c + dx, y_pos, z_cone - rad)
                p3 = App.Vector(xc_c + dx, y_pos, z_cone + rad)
                p4 = App.Vector(xc_c - dx, y_pos, z_cone + rad)
                pm_r = App.Vector(xc_c + dx + rad, y_pos, z_cone)
                pm_l = App.Vector(xc_c - dx - rad, y_pos, z_cone)
                return Part.Wire([
                    Part.makeLine(p1, p2),
                    Part.Arc(p2, pm_r, p3).toShape(),
                    Part.makeLine(p3, p4),
                    Part.Arc(p4, pm_l, p1).toShape(),
                ])
            mouth_slot = Part.makeLoft([_stad_wire(y_front - 0.5, r_pin_bore + 2.5, 2.0), _stad_wire(y_front + 2.0, r_pin_bore, 2.0)], True, True)
            slot_bore = Part.Face(_stad_wire(y_front - 0.5, r_pin_bore, 2.0)).extrude(App.Vector(0.0, 13.0, 0.0))
            tub = tub.cut(mouth_slot).cut(slot_bore)

    # Matching front-face FWD/OFF/REV rocker switch cutout between battery & electronics door (X = +16, Z = 208, Y = 132)
    sw_cut = Part.makeBox(29.6, 24.0, 21.6, App.Vector(16.0 - 14.8, y_rear - 16.0, 208.0 - 10.8))
    tub = tub.cut(sw_cut)

    # Removable Bottom Motor-Insertion Opening + Monolithic Internal Flange Rim + Flush Curved Rebate + 6 x M4 Brass Inserts!
    # Replaces the trapped unibody floor socket so MY1016Z (~2.4 kg) drops straight up from underneath & battery backing plate is accessible!
    hatch_x0, hatch_x1 = -94.5, 48.5
    hatch_y0, hatch_y1 = 23.5, 126.5
    reb_x0, reb_x1 = -108.5, 63.5
    reb_y0, reb_y1 = 22.0, 128.0
    hatch_bolts = [(bx, by) for bx in (-101.0, 56.0) for by in (38.0, 75.0, 112.0)]

    # 1. Monolithic internal seating flange rim (r = 306..320 mm -> leaves 8.0 mm thick continuous solid flange above 6 mm rebate,
    #    trimmed cleanly against electronics bay & rebate for 0.0000 mm^3 overlap!)
    rim_box = Part.makeBox(reb_x1 - reb_x0 + 6.0, reb_y1 - reb_y0 + 6.0, 50.0, App.Vector(reb_x0 - 3.0, reb_y0 - 3.0, 78.0))
    rim_shell = Part.makeCylinder(r_bot_out, 140.0, App.Vector(0, 10.0, z_c), App.Vector(0, 1, 0)).cut(
        Part.makeCylinder(r_bot_out - 14.0, 144.0, App.Vector(0, 8.0, z_c), App.Vector(0, 1, 0))
    )
    tub = tub.fuse(rim_box.common(rim_shell).common(outer)).cut(cav_elec_bay).cut(cart_rebate)

    # 2. Cut clean 143 x 103 mm bottom motor-insertion opening (R = 8 mm vertical corners)
    open_box = Part.makeBox(hatch_x1 - hatch_x0, hatch_y1 - hatch_y0, 46.0, App.Vector(hatch_x0, hatch_y0, 78.0))
    try:
        ob_e = [e for e in open_box.Edges if abs(e.BoundBox.ZMax - e.BoundBox.ZMin - 46.0) < 0.2]
        if ob_e:
            open_box = open_box.makeFillet(8.0, ob_e)
    except Exception:
        pass
    tub = tub.cut(open_box)

    # 3. Cut conformal 6.0 mm deep curved rebate in pod bottom (between R=314 and R=325) so MotorCradle_Hatch_ABS seats flush!
    reb_box = Part.makeBox(reb_x1 - reb_x0, reb_y1 - reb_y0, 45.0, App.Vector(reb_x0, reb_y0, 78.0))
    bot_shell_cut = Part.makeCylinder(r_bot_out + 5.0, 140.0, App.Vector(0, 10.0, z_c), App.Vector(0, 1, 0)).cut(
        Part.makeCylinder(r_bot_out - 6.0, 144.0, App.Vector(0, 8.0, z_c), App.Vector(0, 1, 0))
    )
    tub = tub.cut(reb_box.common(bot_shell_cut))

    # 4. Cut 6 x M4 brass heat-set insert pockets (Ø5.6 mm x 8.0 mm deep) upward into the monolithic internal flange rim
    for bx, by in hatch_bolts:
        z_fl = z_c - math.sqrt(r_bot_out ** 2 - bx ** 2)
        tub = tub.cut(Part.makeCylinder(2.8, 9.0, App.Vector(bx, by, z_fl + 5.5)))

    # Top motor bulkhead Ø52 mm shaft/boss bore (clears Ø48.7 mm cast ring) + 4 x 1/4"-20 bolt holes (Ø6.9 mm) + lug relief at L1-L4!
    tub = tub.cut(Part.makeCylinder(26.0, 28.0, App.Vector(0, y_sh, z_motor_face - 6.0)))
    for lx, ly in MOTOR_LUGS_XY:
        # Local Ø16 mm clearance relief below the standoff face so L1/L4 outer cast rims clear the Y walls cleanly!
        tub = tub.cut(Part.makeCylinder(8.0, 24.0, App.Vector(lx, y_sh + ly, z_motor_face - MOTOR_LUG_STEP_Z - 24.0)))
        tub = tub.cut(Part.makeCylinder(3.45, MOTOR_LUG_STEP_Z + 22.0, App.Vector(lx, y_sh + ly, z_motor_face - MOTOR_LUG_STEP_Z - 4.0)))

    # Matching 4 x horizontal M4 brass heat-set insert pockets (Ø5.6 mm, Fix 1.8) in rear half-dome for PinionShroud_ABS!
    #   - 2 upper bolts at (X = ±30.0, Z = 283.0), 12 mm deep
    #   - 2 lower bolts at (X = ±37.5, Z = 247.0), 10 mm deep
    for side in (-1, 1):
        tub = tub.cut(Part.makeCylinder(2.8, 14.0, App.Vector(side * 30.0, y_b - 12.0, 283.0), App.Vector(0, 1, 0)))
        tub = tub.cut(Part.makeCylinder(2.8, 12.0, App.Vector(side * 37.5, y_b - 10.0, 247.0), App.Vector(0, 1, 0)))

    # Continuous circular pinion cavity (R = 38.5 mm, Z = 233.5..278.0 mm) + inboard -Y crown-mesh slot!
    # Makes the pod's upper bearing housing continuous with the removable front PinionShroud_ABS cap (R_in = 38.5 mm)!
    z_pin_cav_bot = z_top_center + 1.0  # 234.5 mm (3.0 mm below 11T pinion bottom Z=237.5, avoids Z=233.5 tangency!)
    z_pin_cav_top = z_b + 0.5           # 278.0 mm (1.5 mm above 11T pinion top teeth at Z=276.5)
    pin_cav_cyl = Part.makeCylinder(38.5, z_pin_cav_top - z_pin_cav_bot, App.Vector(0.0, y_sh, z_pin_cav_bot))
    pin_mesh_slot = Part.makeBox(77.0, y_sh - (y_f - 2.0), z_pin_cav_top - z_pin_cav_bot, App.Vector(-38.5, y_f - 2.0, z_pin_cav_bot))
    tub = tub.cut(pin_cav_cyl).cut(pin_mesh_slot)

    b_pocket = Part.makeCylinder((p["bearing_od"] + 0.25) / 2.0, p["bearing_w"] + 1.5, App.Vector(0, y_sh, z_b - 1.0))
    m8_acc = Part.makeCylinder(13.0, 28.0, App.Vector(0, y_sh, z_b - 2.0))
    tub = tub.cut(b_pocket).cut(m8_acc)

    return tub


def build_v5_motor_cradle_hatch(p):
    """
    Removable Bolted Bottom Motor Cradle / Service Hatch (MotorCradle_Hatch_ABS):
      - Conformal 6.0 mm thick curved smiling bottom plate (R = 320 mm, X = -108..+63, Y = 22.5..127.5 mm)
        seating 100% flush inside the DrivePod_Tub_Arc_ABS bottom rebate.
      - Integrates the 16.0 mm deep Ø103.1 mm self-aligning MY1016Z motor-barrel socket + 3 mm lead-in chamfer +
        Ø38 x 6 mm rear-bearing boss relief.
      - Bolts to the pod via 6 x flush countersunk M4 screws into brass heat-set inserts at X = (-101, +56), Y = (38, 75, 112).
    """
    z_c = p["reel_shaft_z"]
    r_bot_out = z_c - 90.0  # 320.0 mm
    y_sh = p["pinion_axis_y"]
    x_bar = MOTOR_BARREL_OFFSET_X
    z_motor_face = p["pinion_z_mid"] - p["pinion_face_w"] / 2.0 - 10.0  # 227.5 mm
    z_bar_bot = z_motor_face - MOTOR_BODY_LEN  # 107.5 mm

    # 1. Conformal 6.0 mm thick curved bottom plate (0.5 mm perimeter clearance inside pod rebate)
    plate_box = Part.makeBox(171.0, 105.0, 40.0, App.Vector(-108.0, 22.5, 80.0))
    bot_shell = Part.makeCylinder(r_bot_out, 130.0, App.Vector(0, 15.0, z_c), App.Vector(0, 1, 0)).cut(
        Part.makeCylinder(r_bot_out - 6.0, 134.0, App.Vector(0, 13.0, z_c), App.Vector(0, 1, 0))
    )
    hatch = plate_box.common(bot_shell)

    # 2. Integrated 16.0 mm deep Ø103.1 mm self-aligning motor-barrel socket (trimmed cleanly inside hatch Y = 23.5..126.5)
    pocket_depth = 16.0
    r_cav = MOTOR_BARREL_OD / 2.0 + 0.5        # 51.55 mm
    r_ped_out = r_cav + 6.0                    # 57.55 mm (stays cleanly inside hatch opening)
    z_ped_top = z_bar_bot + pocket_depth       # 123.5 mm
    ped_clip = Part.makeBox(141.0, 102.0, 45.0, App.Vector(-93.5, 24.0, 82.0)).common(
        Part.makeCylinder(r_bot_out, 130.0, App.Vector(0, 15.0, z_c), App.Vector(0, 1, 0))
    )
    pedestal = Part.makeCylinder(r_ped_out, z_ped_top - 84.0, App.Vector(x_bar, y_sh, 84.0)).common(ped_clip)
    hatch = hatch.fuse(pedestal)

    cav_cyl = Part.makeCylinder(r_cav, pocket_depth + 4.0, App.Vector(x_bar, y_sh, z_bar_bot))
    lead_cone = Part.makeCone(r_cav, r_cav + 3.0, 3.0, App.Vector(x_bar, y_sh, z_ped_top - 3.0))
    boss_relief = Part.makeCylinder(19.0, 8.0, App.Vector(x_bar, y_sh, z_bar_bot - 6.0))
    hatch = hatch.cut(cav_cyl).cut(lead_cone).cut(boss_relief)

    # 3. 6 x flush countersunk #8-32 mounting holes (Ø4.6 mm through + Ø9.0 mm counterbore from bottom)
    for bx in (-101.0, 56.0):
        for by in (38.0, 75.0, 112.0):
            z_fl = z_c - math.sqrt(r_bot_out ** 2 - bx ** 2)
            hatch = hatch.cut(Part.makeCylinder(2.3, 20.0, App.Vector(bx, by, z_fl - 4.0)))
            hatch = hatch.cut(Part.makeCylinder(4.5, 6.0, App.Vector(bx, by, z_fl - 3.2)))
    return hatch


def build_v5_electronics_cartridge(p):
    """
    v5 Conformal 'Smiley-Face' L-Shaped Skeletonized Open-Frame Slide-In Electronics Cartridge / Sled (ABS):
      - Upper neck (X >= 48 mm) clears MY1016Z gearbox & rocker switch; lower L-foot extends +28 mm to X = 20 mm!
      - Upper & lower arcs and 15.98-deg slanted right edge follow the pod's exact smiley-face contours!
      - Solid flush front mounting flange (Y = 127.5..132.0) keeps pod splash-sealed & bolts via 5 x M4 screws.
      - Conformal stepped front door rebate + 5 x corner M3 door bosses for wire-free front service door access.
      - Aggressively skeletonized internal sled (wide-open top, wide-open L-step -X wire bay, rear/right/floor windows).
    """
    wt = 2.5
    y0, y_fl = 24.5, 127.5
    y_front_face = 132.0
    pod_m4, door_m3 = v5_cartridge_mount_pts(p)

    # Conformal L-shaped smiling slide-in body + flush front flange
    box_outer = make_smiling_cartridge_face(p, 48.0, 17.5, 213.5, 300.0, corner_r=7.0, x_left_lo=20.0, z_step=182.0).extrude(App.Vector(0, y_fl - y0, 0))
    box_outer.translate(App.Vector(0, y0, 0))

    flange = make_smiling_cartridge_face(p, 42.0, 12.0, 205.5, 308.0, corner_r=9.0, x_left_lo=14.0, z_step=188.0).extrude(App.Vector(0, y_front_face - y_fl, 0))
    flange.translate(App.Vector(0, y_fl, 0))
    cart = box_outer.fuse(flange)

    # Hollow conformal L-interior + stepped front door rebate
    inner_cav = make_smiling_cartridge_face(p, 48.0 + wt, 17.5 + wt, 213.5 + wt, 300.0 - wt, corner_r=5.5, x_left_lo=20.0 + wt, z_step=182.0 - wt).extrude(
        App.Vector(0, y_front_face - (y0 + wt) + 2.0, 0)
    )
    inner_cav.translate(App.Vector(0, y0 + wt, 0))

    door_rebate = make_smiling_cartridge_face(p, 48.7, 18.2, 214.2, 299.3, corner_r=6.0, x_left_lo=20.7, z_step=181.3).extrude(App.Vector(0, 4.5, 0))
    door_rebate.translate(App.Vector(0, y_front_face - 3.5, 0))
    cart = cart.cut(inner_cav).cut(door_rebate)

    # --- SKELETONIZATION CUTOUTS (leaves rigid 6 mm perimeter smiling-L rails + local board mounting pads) ---
    # 1. Wide-open Top smiling bay (removes top arc wall between Y=31..119, keeping 6 mm left/right edge rails)
    cut_top = make_smiling_cartridge_face(p, 54.0, 23.5, 208.0, 224.0, corner_r=4.0).extrude(App.Vector(0, 88.0, 0))
    cut_top.translate(App.Vector(0, 31.0, 0))
    # 2. Wide-open Left (-X) wire bay across BOTH the L-shelf and lower L-foot wall (Y=31..119 -> zero wire threading!)
    cut_left_lo = Part.makeBox(wt + 4.0, 88.0, 56.0, App.Vector(18.0, 31.0, 119.0))
    cut_left_shelf = Part.makeBox(26.0, 88.0, 12.0, App.Vector(25.0, 31.0, 176.0))
    # 3. Rear wall central windows (behind Cytron MD20A + in the new lower-left L-foot bay)
    cut_rear_r = Part.makeBox(29.0, wt + 4.0, 52.0, App.Vector(60.0, y0 - 2.0, 138.0))
    cut_rear_l = Part.makeBox(22.0, wt + 4.0, 48.0, App.Vector(28.0, y0 - 2.0, 122.0))
    # 4. Right slanted wall lightening windows (rear beside MD20A + lower beside FuseHolder)
    cut_right_rear = Part.makeBox(40.0, 24.0, 74.0, App.Vector(90.0, 31.0, 134.0))
    cut_right_bot = Part.makeBox(40.0, 58.0, 16.0, App.Vector(96.0, 58.0, 134.0))
    # 5. Bottom smiling floor lightening windows (rear + left-front L-foot)
    cut_floor_rear = make_smiling_cartridge_face(p, 28.0, 23.5, 290.0, 306.0, corner_r=4.0).extrude(App.Vector(0, 24.0, 0))
    cut_floor_rear.translate(App.Vector(0, 31.0, 0))
    cut_floor_left = Part.makeBox(44.0, 58.0, 24.0, App.Vector(28.0, 58.0, 102.0))
    cart = (cart.cut(cut_top).cut(cut_left_lo).cut(cut_left_shelf)
                .cut(cut_rear_r).cut(cut_rear_l)
                .cut(cut_right_rear).cut(cut_right_bot)
                .cut(cut_floor_rear).cut(cut_floor_left))

    # 5 x internal #6-32 brass heat-set insert bosses inside front lip (Ø8.5 mm OD, Ø4.8 mm x 7.0 mm insert bore)
    for dx, dz in door_m3:
        db = Part.makeCylinder(4.25, 7.5, App.Vector(dx, y_front_face - 3.5 - 7.5, dz), App.Vector(0, 1, 0)).common(box_outer)
        cart = cart.fuse(db)
        dp = Part.makeCylinder(2.4, 8.0, App.Vector(dx, y_front_face - 3.5 - 7.0, dz), App.Vector(0, 1, 0))
        cart = cart.cut(dp)

    # 4 x #4-40 standoffs (2.0 mm tall) on rear inner wall (Y = 27.0..29.0 mm) for Cytron MD20A (tilted 15.98 deg at X=81.5, Z=165)
    ang_rad = math.radians(leg_angle_deg(p))
    for lx in (-18.0, 18.0):
        for lz in (-34.0, 34.0):
            sx = 81.5 + lx * math.cos(ang_rad) - lz * math.sin(ang_rad)
            sz = 165.0 + lx * math.sin(ang_rad) + lz * math.cos(ang_rad)
            st = Part.makeCylinder(3.0, 2.0, App.Vector(sx, y0 + wt, sz), App.Vector(0, 1, 0))
            cart = cart.fuse(st)
            sh = Part.makeCylinder(1.15, 4.0, App.Vector(sx, y0 + wt - 1.5, sz), App.Vector(0, 1, 0))
            cart = cart.cut(sh)

    # 5 x #8-32 countersunk mounting holes around the L-shaped smiling flange (Ø4.6 mm clearance + Ø9.0 mm CSK)
    for bx, bz in pod_m4:
        cart = cart.cut(Part.makeCylinder(2.3, 10.0, App.Vector(bx, y_fl - 2.0, bz), App.Vector(0, 1, 0)))
        cart = cart.cut(Part.makeCylinder(4.5, 3.0, App.Vector(bx, y_front_face - 2.5, bz), App.Vector(0, 1, 0)))

    return cart


def build_v5_electronics_cartridge_door(p):
    """
    v5 Conformal 'Smiley-Face' L-Shaped Removable Wire-Free Front Service Door (ABS):
      - Sits 100% flush inside the conformal L-shaped rebate of ElectronicsCartridge_ABS (3.5 mm thick, Y=128.5..132.0).
      - Secures to the cartridge via 5 x M3 countersunk screws at conformal corner bosses.
    """
    door_t = 3.5
    _, door_m3 = v5_cartridge_mount_pts(p)
    door = make_smiling_cartridge_face(p, 49.0, 18.5, 214.5, 299.0, corner_r=5.8, x_left_lo=21.0, z_step=181.0).extrude(App.Vector(0, door_t, 0))
    door.translate(App.Vector(0, 132.0 - door_t, 0))
    try:
        front_edges = [e for e in door.Edges if abs(e.BoundBox.YMin - 132.0) < 0.3 and abs(e.BoundBox.YMax - 132.0) < 0.3]
        if front_edges:
            door = door.makeFillet(1.0, front_edges)
    except Exception:
        pass
    for dx, dz in door_m3:
        door = door.cut(Part.makeCylinder(1.95, 8.0, App.Vector(dx, 126.0, dz), App.Vector(0, 1, 0)))
        door = door.cut(Part.makeCylinder(3.8, 2.4, App.Vector(dx, 129.8, dz), App.Vector(0, 1, 0)))
    return door


def build_top_cheek_bridge_6004(p):
    """
    Smooth Parametric B-Spline Sculpted "Handle" Arch holding the Top 6004-2RS Bearing (ABS):
      - Morphs seamlessly from the top-left & top-right corners of the smiling pod along the
        exact 9.29-deg trapezoidal Al leg lines into a single organic G2 B-spline arch!
      - ZERO sharp corners anywhere — smooth B-spline outer contour, smooth B-spline inner
        pinion window (rounded top AND bottom corners!), and 3D R = 5.0 mm fillets on ALL
        front/back interior & exterior perimeter edges!
    """
    y_sh = p["pinion_axis_y"]  # +74.625 mm
    z_c = p["reel_shaft_z"]    # 410.0 mm
    z_deck = p["pinion_z_mid"] - p["pinion_face_w"] / 2.0 - 4.0  # 233.5 mm
    r_top_pod = z_c - z_deck   # 176.5 mm
    z_b = p["pinion_z_mid"] + p["pinion_face_w"] / 2.0 + 1.0     # 277.5 mm
    z_top = z_b + p["bearing_w"] + 6.5                           # 296.0 mm
    depth_y = 38.0             # slightly wider for rich 5 mm 3D fillets

    # Start tangent to the straight Al leg lines at z_join = 250 mm (blending straight from pod flanks!)
    z_join = 248.0
    x_join = leg_x_at_z(p, z_join)
    x_mid_up = leg_x_at_z(p, 276.0)
    x_crown = leg_x_at_z(p, z_top) - 18.0

    # Smooth G2 B-spline outer arch from left pod flank -> over 6004-2RS bearing -> right pod flank
    outer_poles = [
        App.Vector(-x_join, 0.0, z_join),
        App.Vector(-x_mid_up, 0.0, 276.0),
        App.Vector(-x_crown - 12.0, 0.0, z_top),
        App.Vector(0.0, 0.0, z_top + 2.0),
        App.Vector(+x_crown + 12.0, 0.0, z_top),
        App.Vector(+x_mid_up, 0.0, 276.0),
        App.Vector(+x_join, 0.0, z_join),
    ]
    bs_outer = Part.BSplineCurve()
    bs_outer.buildFromPoles(outer_poles)

    # Bottom smiling contour matching the pod's smiling top arc (R = 176.5 mm)
    p_bl = App.Vector(-x_join, 0.0, z_join)
    p_br = App.Vector(+x_join, 0.0, z_join)
    p_bm = App.Vector(0.0, 0.0, z_deck)

    # Single smooth continuous bridge face: outer G2 B-spline arch + bottom-left smiling foot
    # -> smooth inner G2 B-spline pinion arch -> bottom-right smiling foot (ZERO cusps!)
    w_in = 54.0
    z_in_top = z_b - 1.0  # 276.5 mm
    z_foot_in = z_c - math.sqrt(r_top_pod * r_top_pod - w_in * w_in)  # exact point on smiling arc!

    in_arch_poles = [
        App.Vector(+w_in, 0.0, z_foot_in),
        App.Vector(+w_in, 0.0, z_in_top - 4.0),
        App.Vector(+w_in * 0.65, 0.0, z_in_top),
        App.Vector(0.0, 0.0, z_in_top + 1.0),
        App.Vector(-w_in * 0.65, 0.0, z_in_top),
        App.Vector(-w_in, 0.0, z_in_top - 4.0),
        App.Vector(-w_in, 0.0, z_foot_in),
    ]
    bs_inner = Part.BSplineCurve()
    bs_inner.buildFromPoles(in_arch_poles)

    p_r_mid_foot = App.Vector(0.5 * (x_join + w_in), 0.0, z_c - math.sqrt(r_top_pod**2 - (0.5 * (x_join + w_in))**2))
    p_l_mid_foot = App.Vector(-0.5 * (x_join + w_in), 0.0, z_c - math.sqrt(r_top_pod**2 - (0.5 * (x_join + w_in))**2))

    arch_wire = Part.Wire([
        bs_outer.toShape(),
        Part.Arc(p_br, p_r_mid_foot, App.Vector(+w_in, 0.0, z_foot_in)).toShape(),
        bs_inner.toShape(),
        Part.Arc(App.Vector(-w_in, 0.0, z_foot_in), p_l_mid_foot, p_bl).toShape(),
    ])
    bridge = Part.Face(arch_wire).extrude(App.Vector(0.0, depth_y, 0.0))
    bridge.translate(App.Vector(0.0, y_sh - depth_y / 2.0, 0.0))

    # Apply AGGRESSIVE 3D R = 10.0 mm fillets to ALL front & back exterior AND interior window edges
    # (gives the top bearing arch a silky, ergonomic nearly-round handle cross-section in transverse view!)
    y_f = y_sh - depth_y / 2.0
    y_b = y_sh + depth_y / 2.0
    f_edges = [
        e for e in bridge.Edges
        if (abs(e.BoundBox.YMin - y_f) < 0.5 and abs(e.BoundBox.YMax - y_f) < 0.5)
        or (abs(e.BoundBox.YMin - y_b) < 0.5 and abs(e.BoundBox.YMax - y_b) < 0.5)
    ]
    for r_try in (11.0, 9.0, 7.0):
        try:
            if f_edges:
                bridge = bridge.makeFillet(r_try, f_edges)
                print(f"      Applied aggressive R = {r_try:.1f} mm 3D fillets to TopCheekBridge_6004_ABS!")
                break
        except Exception:
            continue

    # Cut 6004-2RS bearing pocket + M8 bolt access + 4 x M6 oversized self-centering bolt holes
    # Matching 4 x horizontal M4 brass heat-set insert pockets (Ø5.6 mm, Fix 1.8) in rear half-dome for PinionShroud_ABS!
    #   - 2 upper bolts at (X = ±30.0, Z = 283.0), 12 mm deep
    #   - 2 lower bolts at (X = ±37.5, Z = 247.0), 10 mm deep
    for side in (-1, 1):
        tub = tub.cut(Part.makeCylinder(2.8, 14.0, App.Vector(side * 30.0, y_b - 12.0, 283.0), App.Vector(0, 1, 0)))
        tub = tub.cut(Part.makeCylinder(2.8, 12.0, App.Vector(side * 37.5, y_b - 10.0, 247.0), App.Vector(0, 1, 0)))

    b_pocket = Part.makeCylinder((p["bearing_od"] + 0.25) / 2.0, p["bearing_w"] + 1.5, App.Vector(0, y_sh, z_b - 1.0))
    m8_acc = Part.makeCylinder(13.0, 28.0, App.Vector(0, y_sh, z_b - 2.0))
    bridge = bridge.cut(b_pocket).cut(m8_acc)

    for sx in (-74.0, 74.0):
        for sy in (y_sh - 10.0, y_sh + 10.0):
            bridge = bridge.cut(Part.makeCylinder(3.75, 65.0, App.Vector(sx, sy, z_deck - 4.0)))
    return bridge


# =============================================================================
# 6. TRAPEZOIDAL 1" SQ AL PORTAL FRAME, SLIDE RAILS & ANGLED CATCH HOOKS (ASA)
# =============================================================================
AL_WALL_T = 1.59      # 1/16" (0.0625") Home Depot 1" sq Al tube wall thickness (ID = 22.22 mm = 7/8")
CRUSH_PLUG_W = 21.4   # 0.41 mm slip clearance per side inside 22.22 mm tube ID


def _hollow_tube_box(lx, ly, lz, pos, axis="x", wall_t=AL_WALL_T):
    """Build a true hollow 1/16"-wall square Al tube aligned along 'x', 'y', or 'z'."""
    outer = Part.makeBox(lx, ly, lz, pos)
    if axis == "x":
        inner = Part.makeBox(lx + 4.0, ly - 2 * wall_t, lz - 2 * wall_t,
                             App.Vector(pos.x - 2.0, pos.y + wall_t, pos.z + wall_t))
    elif axis == "y":
        inner = Part.makeBox(lx - 2 * wall_t, ly + 4.0, lz - 2 * wall_t,
                             App.Vector(pos.x + wall_t, pos.y - 2.0, pos.z + wall_t))
    else:
        inner = Part.makeBox(lx - 2 * wall_t, ly - 2 * wall_t, lz + 4.0,
                             App.Vector(pos.x + wall_t, pos.y + wall_t, pos.z - 2.0))
    return outer.cut(inner)


def _make_chamfered_plug_z(length, w=CRUSH_PLUG_W, ch=2.0):
    """Square anti-crush ASA core along +Z (0..length) with a tapered lead-in chamfer at the free +Z tip."""
    base = Part.makeBox(w, w, max(length - ch, 2.0), App.Vector(-w / 2.0, -w / 2.0, 0.0))
    w1, w2 = w / 2.0, (w - 2.0 * ch) / 2.0
    z0, z1 = max(length - ch, 2.0), length
    w_bot = Part.makePolygon([App.Vector(-w1, -w1, z0), App.Vector(w1, -w1, z0),
                              App.Vector(w1, w1, z0), App.Vector(-w1, w1, z0), App.Vector(-w1, -w1, z0)])
    w_top = Part.makePolygon([App.Vector(-w2, -w2, z1), App.Vector(w2, -w2, z1),
                              App.Vector(w2, w2, z1), App.Vector(-w2, w2, z1), App.Vector(-w2, -w2, z1)])
    tip = Part.makeLoft([w_bot, w_top], True, True)
    return base.fuse(tip)


def make_trapezoid_leg(p, side, extra_len=0.0, hollow=False):
    """Build one angled 1" sq Al leg from (side*leg_x_bot, 0, 33.4) to (side*leg_x_top, 0, 400.0)."""
    sq = p["al_tube_sq"]
    z0 = 33.4
    z1 = p["reel_shaft_z"] - 10.0
    dx = side * (p["leg_x_top"] - p["leg_x_bot"])
    dz = z1 - z0
    length = math.hypot(dx, dz) + extra_len
    ang = side * leg_angle_deg(p)  # rotation about Y: +angle tilts +Z toward +X; we want right (+1) to tilt toward -X!

    if hollow:
        box = _hollow_tube_box(sq, sq, length, App.Vector(-sq / 2.0, -sq / 2.0, -extra_len / 2.0), axis="z")
    else:
        box = Part.makeBox(sq, sq, length, App.Vector(-sq / 2.0, -sq / 2.0, -extra_len / 2.0))
    # Rotate about Y axis by -ang so right leg (+1) leans inward (-X) and left leg (-1) leans inward (+X)!
    box.rotate(App.Vector(0, 0, 0), App.Vector(0, 1, 0), -ang)
    box.translate(App.Vector(side * p["leg_x_bot"], 0.0, z0))
    return box


def build_portal_al_frame(p):
    """Trapezoidal 1" sq x 1/16" wall hollow Al Portal Frame — all tube ends terminate inside blind sealed ASA sockets!"""
    sq = p["al_tube_sq"]
    z_rail = 8.0
    x_bot = p["leg_x_bot"]  # 165.0 mm

    # Trim base_cross to X = ±(x_bot + sq/2) = ±177.7 mm so both ends seal completely inside AnchorFeet_ASA!
    base_len = 2.0 * (x_bot + sq / 2.0)  # 355.4 mm
    base_cross = _hollow_tube_box(base_len, sq, sq, App.Vector(-base_len / 2.0, -sq / 2.0, z_rail), axis="x")
    leg_l = make_trapezoid_leg(p, -1, hollow=True)
    leg_r = make_trapezoid_leg(p, +1, hollow=True)
    # Trim skids to Y = +12.7..+140.0 mm (butting cleanly against base_cross at Y=+12.7 and sealing inside FrontCornerBrackets at Y=+140!)
    skid_len = 140.0 - sq / 2.0  # 127.3 mm
    skid_l = _hollow_tube_box(sq, skid_len, sq, App.Vector(-x_bot - sq / 2.0, sq / 2.0, z_rail), axis="y")
    skid_r = _hollow_tube_box(sq, skid_len, sq, App.Vector(x_bot - sq / 2.0, sq / 2.0, z_rail), axis="y")
    tie_f = _hollow_tube_box(2.0 * x_bot - sq, sq, sq, App.Vector(-(x_bot - sq / 2.0), 140.0 - sq, z_rail), axis="x")
    return base_cross.fuse(leg_l).fuse(leg_r).fuse(skid_l).fuse(skid_r).fuse(tie_f)


def _sharp_edges(shape, min_angle_deg=25.0, pred=None):
    """Return edges where the 2 adjacent faces meet at >= min_angle_deg (excludes smooth G1 fillet tangent seams)."""
    thresh = math.radians(min_angle_deg)
    out = []
    for e in shape.Edges:
        if pred is not None and not pred(e):
            continue
        faces = shape.ancestorsOfType(e, Part.Face)
        if len(faces) != 2:
            continue
        try:
            p_mid = e.valueAt(0.5 * (e.FirstParameter + e.LastParameter))
            u1, v1 = faces[0].Surface.parameter(p_mid)
            u2, v2 = faces[1].Surface.parameter(p_mid)
            n1 = faces[0].normalAt(u1, v1)
            n2 = faces[1].normalAt(u2, v2)
            ang = n1.getAngle(n2)
            if min(ang, math.pi - ang) >= thresh:
                out.append(e)
        except Exception:
            continue
    return out


def _make_tapcon_ear(xc, y_root, y_tip, z_t=10.0, r_ear=16.0):
    """Unified rounded stadium/teardrop Tapcon concrete-anchor ear (fused unfilleted so huge concave crotch fillets fire!)."""
    cyl = Part.makeCylinder(r_ear, z_t, App.Vector(xc, y_tip, 0.0))
    y0, y1 = min(y_root, y_tip), max(y_root, y_tip)
    web = Part.makeBox(2.0 * r_ear, y1 - y0, z_t, App.Vector(xc - r_ear, y0, 0.0))
    return cyl.fuse(web)


def build_anchor_feet(p):
    """
    2 x Sculpted Rounded ASA Rear Corner Feet (AnchorFeet_ASA) at (X = ±165 mm, Y = 0):
      - Unified organic tube-hugging motif (38.4 mm sleeve width, R = 16 mm interior tube crotch,
        R = 12 mm sweeping Tapcon-ear crotch fillet, R = 5-6 mm outer fillets).
      - Symmetric rounded teardrop Tapcon ear at (X = ±165.0 mm, Y = -42.0 mm) matching FrontCornerBrackets_ASA!
    """
    sq = p["al_tube_sq"]
    clr = p["print_clearance"]
    x_bot = p["leg_x_bot"]       # 165.0 mm
    z_rail = 8.0                 # Z = 8.0..33.4 mm
    w_sl = sq + 13.0             # 38.4 mm (6.5 mm uniform wall around 1" sq Al tubes)
    z_top_sl = z_rail + sq + 6.1 # 39.5 mm (matches FrontCornerBrackets_ASA height!)
    z_leg_top = 58.0             # sculpted angled boss rising smoothly along canted leg (allows R = 6.0 mm top fillet!)

    feet = []
    for side in (-1.0, 1.0):
        xc = side * x_bot
        arm_y = Part.makeBox(w_sl, 42.0 + w_sl / 2.0, z_top_sl, App.Vector(xc - w_sl / 2.0, -w_sl / 2.0, 0.0))
        x_in = side * (x_bot - 52.0)
        x_out = side * (x_bot + w_sl / 2.0)
        arm_x = Part.makeBox(abs(x_out - x_in), w_sl, z_top_sl, App.Vector(min(x_in, x_out), -w_sl / 2.0, 0.0))
        leg_hub = Part.makeBox(w_sl, w_sl, z_leg_top - 20.0, App.Vector(xc - w_sl / 2.0, -w_sl / 2.0, 20.0))
        # Symmetric inboard rounded teardrop Tapcon ear flush-width (r_ear = w_sl/2 = 19.2 mm -> zero side step!)
        ear = _make_tapcon_ear(xc, -10.0, -42.0, z_t=10.0, r_ear=w_sl / 2.0)

        foot = arm_y.fuse(arm_x).fuse(leg_hub).fuse(ear)
        try:
            foot = foot.removeSplitter()
            # Pass 1: Single 3-way spherical CONCAVE crotch fillet (vertical tube crotch + both Z=39.5 leg-hub steps together!)
            crotch_3way = [
                e for e in foot.Edges
                if (
                    abs(e.BoundBox.ZMax - e.BoundBox.ZMin - z_top_sl) < 1.0
                    and abs(abs(e.BoundBox.XMin) - (x_bot - w_sl / 2.0)) < 1.5
                    and abs(e.BoundBox.YMin - w_sl / 2.0) < 1.5
                ) or (
                    abs(e.BoundBox.ZMin - z_top_sl) < 0.5 and abs(e.BoundBox.ZMax - z_top_sl) < 0.5
                    and (
                        (abs(e.BoundBox.YMin - w_sl / 2.0) < 1.0 and abs(e.BoundBox.YMax - w_sl / 2.0) < 1.0)
                        or (abs(abs(e.BoundBox.XMin) - (x_bot - w_sl / 2.0)) < 1.0 and abs(abs(e.BoundBox.XMax) - (x_bot - w_sl / 2.0)) < 1.0)
                    )
                )
            ]
            for rc in (12.0, 10.0, 8.0):
                try:
                    if crotch_3way:
                        cand = foot.makeFillet(rc, crotch_3way)
                        if cand.isValid():
                            foot = cand
                            if side > 0:
                                print(f"      Applied R = {rc:.1f} mm 3-way spherical interior crotch fillet to AnchorFeet_ASA ({len(crotch_3way)} edges)!")
                            break
                except Exception:
                    continue
            # Pass 2: Max-radius CONCAVE crotch fillet (R = 14..8 mm) blending the flush-width Tapcon ear up into the vertical wall!
            ear_crotch = [
                e for e in foot.Edges
                if abs(e.BoundBox.ZMin - 10.0) < 0.5 and abs(e.BoundBox.ZMax - 10.0) < 0.5
                and abs(e.BoundBox.YMin + w_sl / 2.0) < 1.0 and abs(e.BoundBox.YMax + w_sl / 2.0) < 1.0
            ]
            for re in (14.0, 12.0, 10.0, 8.0):
                try:
                    if ear_crotch:
                        cand = foot.makeFillet(re, ear_crotch)
                        if cand.isValid():
                            foot = cand
                            if side > 0:
                                print(f"      Applied R = {re:.1f} mm Tapcon-ear crotch fillet to AnchorFeet_ASA!")
                            break
                except Exception:
                    continue
            # Pass 3A: Max-radius R = 6.0 mm outer vertical sleeve-end corners
            v_af = _sharp_edges(
                foot, 25.0,
                lambda e: abs(e.BoundBox.XMax - e.BoundBox.XMin) < 0.2
                and abs(e.BoundBox.YMax - e.BoundBox.YMin) < 0.2
                and e.BoundBox.ZMin < 0.5 and e.BoundBox.ZMax > 35.0
            )
            for rf in (6.0, 5.5, 5.0):
                try:
                    if v_af:
                        cand = foot.makeFillet(rf, v_af)
                        if cand.isValid():
                            foot = cand
                            break
                except Exception:
                    continue
            # Pass 3B: Max-radius R = 6.0 mm sleeve top perimeter loop (Z = 39.5 mm)
            top_sl = _sharp_edges(foot, 25.0, lambda e: abs(e.BoundBox.ZMin - z_top_sl) < 0.5 and abs(e.BoundBox.ZMax - z_top_sl) < 0.5)
            for rf in (6.0, 5.5, 5.0, 4.5):
                try:
                    if top_sl:
                        cand = foot.makeFillet(rf, top_sl)
                        if cand.isValid():
                            foot = cand
                            if side > 0:
                                print(f"      Applied R = {rf:.1f} mm outer sleeve-top fillets to AnchorFeet_ASA ({len(top_sl)} edges)!")
                            break
                except Exception:
                    continue
            # Pass 3C: Max-radius R = 6.0 mm leg-hub top perimeter loop (Z = 58.0 mm)
            top_hub = _sharp_edges(foot, 25.0, lambda e: abs(e.BoundBox.ZMin - z_leg_top) < 0.5 and abs(e.BoundBox.ZMax - z_leg_top) < 0.5)
            for rf in (6.0, 5.5, 5.0, 4.5):
                try:
                    if top_hub:
                        cand = foot.makeFillet(rf, top_hub)
                        if cand.isValid():
                            foot = cand
                            if side > 0:
                                print(f"      Applied R = {rf:.1f} mm outer leg-hub fillets to AnchorFeet_ASA ({len(top_hub)} edges)!")
                            break
                except Exception:
                    continue
        except Exception:
            pass

        # Cut BLIND sealed 1" sq Al tube sockets (1 opening per tube, solid >=6 mm outer end-walls sealing all tubes!)
        tw = sq + clr + 0.3
        z_cut0 = z_rail - (clr + 0.3) / 2.0
        # Blind skid socket entering from +Y only (stops at Y = -tw/2, leaving >=8.9 mm solid rear wall!)
        foot = foot.cut(Part.makeBox(tw, 80.0, tw, App.Vector(xc - tw / 2.0, -tw / 2.0, z_cut0)))
        # Blind base_cross socket entering from inboard X only (stops at |X| = x_bot + tw/2, leaving >=6 mm solid outer wall!)
        x_b_in = side * (x_bot - 65.0)
        x_b_out = side * (x_bot + tw / 2.0)
        foot = foot.cut(Part.makeBox(abs(x_b_out - x_b_in), tw, tw, App.Vector(min(x_b_in, x_b_out), -tw / 2.0, z_cut0)))
        # Monolithic integral 21.4 x 21.4 mm anti-crush ASA core growing inward from blind outer end-wall into base_cross
        # (extends from |X|=181.0 past the M6 cross-bolt at |X|=131.0 -> |X|=118.0 mm for zero crushing on 1/16" Al tube!)
        plug_bc = _make_chamfered_plug_z(63.0)
        plug_bc.rotate(App.Vector(0, 0, 0), App.Vector(0, 1, 0), -side * 90.0)
        plug_bc.translate(App.Vector(side * 181.0, 0.0, z_rail + sq / 2.0))
        foot = foot.fuse(plug_bc)

        # Blind canted leg socket entering from top +Z only (cuts cleanly above base_cross & clears plug_bc!)
        foot = foot.cut(make_trapezoid_leg(p, side, extra_len=0.0))

        foot = foot.cut(Part.makeCylinder(3.45, 60.0, App.Vector(xc - 30.0, 28.0, z_rail + sq / 2.0), App.Vector(1, 0, 0)))
        foot = foot.cut(Part.makeCylinder(3.45, 60.0, App.Vector(side * (x_bot - 34.0), -30.0, z_rail + sq / 2.0), App.Vector(0, 1, 0)))
        foot = foot.cut(Part.makeCylinder(5.25, 16.0, App.Vector(xc, -42.0, -2.0)))
        feet.append(foot)
    return feet[0].fuse(feet[1])


def build_front_corner_brackets(p):
    """
    2 x Sculpted Rounded 90-deg ASA Front Corner Brackets (FrontCornerBrackets_ASA) at (X = ±165 mm, Y = 127.3 mm):
      - Exact matching sculpted motif (38.4 mm sleeve width, R = 16 mm interior elbow crotch,
        R = 12 mm sweeping Tapcon-ear crotch fillet, R = 5 mm outer fillets) as AnchorFeet_ASA!
      - Symmetric rounded teardrop Tapcon ear at (X = ±165.0 mm, Y = +169.3 mm) forming an exact 330 x 211.3 mm
        4-corner concrete anchor pattern with AnchorFeet_ASA!
    """
    sq = p["al_tube_sq"]
    clr = p["print_clearance"]
    x_bot = p["leg_x_bot"]       # 165.0 mm
    z_rail = 8.0                 # Z = 8.0..33.4 mm
    y_tie_min = 140.0 - sq       # 114.6 mm
    y_tie_c = 0.5 * (y_tie_min + 140.0)  # 127.3 mm
    w_sl = sq + 13.0             # 38.4 mm
    z_top = z_rail + sq + 6.1    # 39.5 mm

    corners = []
    for side in (-1.0, 1.0):
        xc = side * x_bot
        arm_y = Part.makeBox(w_sl, 146.5 - 90.0, z_top, App.Vector(xc - w_sl / 2.0, 90.0, 0.0))
        x_in = side * (x_bot - 52.0)
        x_out = side * (x_bot + w_sl / 2.0)
        arm_x = Part.makeBox(abs(x_out - x_in), w_sl, z_top, App.Vector(min(x_in, x_out), y_tie_c - w_sl / 2.0, 0.0))
        # Exact matching flush-width outboard rounded teardrop Tapcon ear (r_ear = w_sl/2 = 19.2 mm -> zero side step!)
        ear = _make_tapcon_ear(xc, y_tie_c, y_tie_c + 42.0, z_t=10.0, r_ear=w_sl / 2.0)

        c = arm_y.fuse(arm_x).fuse(ear)
        try:
            c = c.removeSplitter()
            # Pass 1: R = 16 mm interior 90-deg elbow crotch fillet!
            crotch_e = [
                e for e in c.Edges
                if abs(e.BoundBox.ZMax - e.BoundBox.ZMin - z_top) < 1.0
                and abs(abs(e.BoundBox.XMin) - (x_bot - w_sl / 2.0)) < 1.5
                and abs(e.BoundBox.YMin - (y_tie_c - w_sl / 2.0)) < 1.5
            ]
            for rc in (16.0, 14.0, 12.0, 10.0):
                try:
                    if crotch_e:
                        cand = c.makeFillet(rc, crotch_e)
                        if cand.isValid():
                            c = cand
                            if side > 0:
                                print(f"      Applied R = {rc:.1f} mm interior elbow crotch fillet to FrontCornerBrackets_ASA!")
                            break
                except Exception:
                    continue
            # Pass 2: Max-radius CONCAVE crotch fillet (R = 14..8 mm) blending the Tapcon ear smoothly up into the vertical wall!
            ear_crotch = [
                e for e in c.Edges
                if abs(e.BoundBox.ZMin - 10.0) < 0.5 and abs(e.BoundBox.ZMax - 10.0) < 0.5
                and abs(e.BoundBox.YMin - 146.5) < 1.0 and abs(e.BoundBox.YMax - 146.5) < 1.0
            ]
            for re in (14.0, 12.0, 10.0, 8.0):
                try:
                    if ear_crotch:
                        cand = c.makeFillet(re, ear_crotch)
                        if cand.isValid():
                            c = cand
                            if side > 0:
                                print(f"      Applied R = {re:.1f} mm Tapcon-ear crotch fillet to FrontCornerBrackets_ASA!")
                            break
                except Exception:
                    continue
            # Pass 3A: Max-radius R = 6.0 mm outer vertical sleeve-end corners
            v4 = _sharp_edges(
                c, 25.0,
                lambda e: abs(e.BoundBox.XMax - e.BoundBox.XMin) < 0.2
                and abs(e.BoundBox.YMax - e.BoundBox.YMin) < 0.2
                and e.BoundBox.ZMin < 0.5 and e.BoundBox.ZMax > 35.0
            )
            for rf in (6.0, 5.5, 5.0):
                try:
                    if v4:
                        cand = c.makeFillet(rf, v4)
                        if cand.isValid():
                            c = cand
                            break
                except Exception:
                    continue
            # Pass 3B: Max-radius R = 6.0 mm entire top perimeter loop (Z = 39.5 mm)
            top_fc = _sharp_edges(c, 25.0, lambda e: abs(e.BoundBox.ZMin - z_top) < 0.5 and abs(e.BoundBox.ZMax - z_top) < 0.5)
            for rf in (6.0, 5.5, 5.0, 4.5):
                try:
                    if top_fc:
                        cand = c.makeFillet(rf, top_fc)
                        if cand.isValid():
                            c = cand
                            if side > 0:
                                print(f"      Applied R = {rf:.1f} mm outer corner & top-perimeter fillets to FrontCornerBrackets_ASA ({len(v4)}+{len(top_fc)} edges)!")
                            break
                except Exception:
                    continue
        except Exception:
            pass

        # Cut BLIND sealed 1" sq Al tube sockets (1 opening per tube, solid >=6 mm outer end-walls sealing all tubes!)
        tw = sq + clr + 0.3
        z_cut0 = z_rail - (clr + 0.3) / 2.0
        # Blind skid socket entering from -Y only (stops at Y = 140.0 + (clr+0.3)/2, leaving >=6 mm solid front wall!)
        y_sk_max = 140.0 + (clr + 0.3) / 2.0
        skid_cut = Part.makeBox(tw, y_sk_max - 80.0, tw, App.Vector(xc - tw / 2.0, 80.0, z_cut0))
        # Blind tie_f socket entering from inboard X only (stops at |X| = x_bot + tw/2, leaving >=6 mm solid outer wall!)
        x_t0 = min(side * (x_bot - 70.0), side * (x_bot + tw / 2.0))
        x_t1 = max(side * (x_bot - 70.0), side * (x_bot + tw / 2.0))
        tie_cut = Part.makeBox(x_t1 - x_t0, tw, tw, App.Vector(x_t0, y_tie_c - tw / 2.0, z_cut0))

        m6_skid = Part.makeCylinder(3.45, 60.0, App.Vector(xc - 30.0, 102.0, z_rail + sq / 2.0), App.Vector(1, 0, 0))
        m6_tie = Part.makeCylinder(3.45, 60.0, App.Vector(side * (x_bot - 34.0), y_tie_c - 30.0, z_rail + sq / 2.0), App.Vector(0, 1, 0))
        tapcon = Part.makeCylinder(5.25, 16.0, App.Vector(xc, y_tie_c + 42.0, -2.0))

        c = c.cut(skid_cut).cut(tie_cut)

        # Monolithic integral 21.4 x 21.4 mm anti-crush ASA core growing backward from blind front end-wall into skid
        # (extends from Y=143.0 past the M6 skid bolt at Y=102.0 -> Y=89.0 mm for zero crushing on 1/16" Al tube!)
        plug_sk = _make_chamfered_plug_z(54.0)
        plug_sk.rotate(App.Vector(0, 0, 0), App.Vector(1, 0, 0), 90.0)
        plug_sk.translate(App.Vector(xc, 143.0, z_rail + sq / 2.0))
        c = c.fuse(plug_sk)

        c = c.cut(m6_skid).cut(m6_tie).cut(tapcon)
        corners.append(c)

    return corners[0].fuse(corners[1])


def build_top_bushing_block(p):
    """
    Sculpted High-Radius Filleted ASA Y-Yoke Pillow Block (TopBushingBlock_1p5in_ASA):
      - Built from ONE clean continuous 2D XZ contour (zero boolean seam slivers!) with large sweeping
        concave joint transitions between the central Ø70 mm bearing hub and both 15.98-deg angled Al leg
        sleeves, extruded 40 mm along Y (Y = -20..+20 mm), and wrapped with R = 6.0 mm 3D perimeter fillets!
    """
    sq = p["al_tube_sq"]
    x_top = p["leg_x_top"]    # 60.0 mm
    z_sh = p["reel_shaft_z"]  # 410.0 mm
    ang_rad = math.radians(leg_angle_deg(p))
    block_y = 40.0            # Y = -20..+20 mm (matches ThrustWasher at Y=+20 mm)
    z_cap = z_sh + 14.0       # 424.0 mm (flat horizontal cap pads at X = ±60 mm for shroud tabs)

    # Helper: point offset perpendicular (outward/inward) from the right (+X) canted Al leg centerline at height z
    def leg_side_pt(z, dn):
        # Outward normal of right (+X) leg is (+cos(ang), +sin(ang))
        xc = leg_x_at_z(p, z)
        return App.Vector(xc + dn * math.cos(ang_rad), 0.0, z + dn * math.sin(ang_rad))

    half_sl = (sq + 13.6) / 2.0  # 19.5 mm (6.8 mm solid ASA wall on both sides of 1" Al leg)
    z_foot = 358.0

    # Build right-side (+X) smooth continuous half-contour from top-center (0, 445) -> right cap -> right outer sleeve
    # -> right sleeve foot -> right inner sleeve -> sweeping concave arch under hub -> bottom-center (0, 375)!
    p_top_c   = App.Vector(0.0, 0.0, z_sh + 35.0)
    p_top_r1  = App.Vector(22.0, 0.0, z_sh + 31.0)
    p_top_r2  = App.Vector(38.0, 0.0, z_cap + 2.0)
    p_cap_in  = App.Vector(48.0, 0.0, z_cap)
    p_cap_out = App.Vector(72.0, 0.0, z_cap)
    p_out_hi  = leg_side_pt(404.0, +half_sl)
    p_out_lo  = leg_side_pt(z_foot + 6.0, +half_sl)
    p_ft_out  = leg_side_pt(z_foot, +half_sl - 5.0)
    p_ft_in   = leg_side_pt(z_foot, -half_sl + 5.0)
    p_in_lo   = leg_side_pt(z_foot + 6.0, -half_sl)
    p_in_hi   = leg_side_pt(380.0, -half_sl)
    p_bot_r1  = App.Vector(36.0, 0.0, z_sh - 27.0)
    p_bot_r2  = App.Vector(20.0, 0.0, z_sh - 33.5)
    p_bot_c   = App.Vector(0.0, 0.0, z_sh - 35.0)

    def _m(v):
        return App.Vector(-v.x, 0.0, v.z)

    def _bs(pts):
        c = Part.BSplineCurve()
        c.interpolate(pts)
        return c.toShape()

    # Smooth symmetric closed 2D contour (only G1/G2 curves + clean flat cap pads & leg walls!)
    edges = [
        _bs([_m(p_cap_in), _m(p_top_r2), _m(p_top_r1), p_top_c, p_top_r1, p_top_r2, p_cap_in]),
        Part.makeLine(p_cap_in, p_cap_out),
        _bs([p_cap_out, App.Vector(79.0, 0.0, z_cap - 4.0), p_out_hi]),
        Part.makeLine(p_out_hi, p_out_lo),
        _bs([p_out_lo, p_ft_out, p_ft_in, p_in_lo]),
        Part.makeLine(p_in_lo, p_in_hi),
        _bs([p_in_hi, p_bot_r1, p_bot_r2, p_bot_c, _m(p_bot_r2), _m(p_bot_r1), _m(p_in_hi)]),
        Part.makeLine(_m(p_in_hi), _m(p_in_lo)),
        _bs([_m(p_in_lo), _m(p_ft_in), _m(p_ft_out), _m(p_out_lo)]),
        Part.makeLine(_m(p_out_lo), _m(p_out_hi)),
        _bs([_m(p_out_hi), App.Vector(-79.0, 0.0, z_cap - 4.0), _m(p_cap_out)]),
        Part.makeLine(_m(p_cap_out), _m(p_cap_in)),
    ]
    block = Part.Face(Part.Wire(edges)).extrude(App.Vector(0.0, block_y, 0.0))
    block.translate(App.Vector(0.0, -block_y / 2.0, 0.0))

    # Large-radius 3D front/back perimeter fillets (R = 6.0..5.0 mm) wrapping seamlessly around the entire yoke!
    fb_edges = [
        e for e in block.Edges
        if (abs(e.BoundBox.YMin + block_y / 2.0) < 0.3 and abs(e.BoundBox.YMax + block_y / 2.0) < 0.3)
        or (abs(e.BoundBox.YMin - block_y / 2.0) < 0.3 and abs(e.BoundBox.YMax - block_y / 2.0) < 0.3)
    ]
    for r_fb in (6.0, 5.0, 4.0):
        try:
            cand = block.makeFillet(r_fb, fb_edges)
            if cand.isValid():
                block = cand
                print(f"      Applied large R = {r_fb:.1f} mm 3D perimeter fillets to sculpted TopBushingBlock_1p5in_ASA ({len(fb_edges)} edges)!")
                break
        except Exception:
            continue

    # Cut exact blind angled sockets for both trapezoidal 1" Al legs + monolithic integral anti-crush ASA cores + M6 bolts!
    ang = leg_angle_deg(p)
    for side in (-1, 1):
        # Blind leg socket stopping cleanly at leg top (Z = 400.0 mm) with solid ASA ceiling above
        leg_cut = make_trapezoid_leg(p, side, extra_len=0.0)
        block = block.cut(leg_cut)

        # Integral 21.4 x 21.4 mm canted anti-crush core growing down from solid Z=405 ceiling past M6 bolt at Z=374 -> Z=360 mm!
        plug_leg = _make_chamfered_plug_z(46.0)
        plug_leg.rotate(App.Vector(0, 0, 0), App.Vector(1, 0, 0), 180.0)  # point tip downward along -Z
        plug_leg.rotate(App.Vector(0, 0, 0), App.Vector(0, 1, 0), -side * ang)
        plug_leg.translate(App.Vector(side * leg_x_at_z(p, 404.0), 0.0, 404.0))
        block = block.fuse(plug_leg)

        x_bolt = leg_x_at_z(p, 374.0)
        block = block.cut(Part.makeCylinder(3.45, 60.0, App.Vector(side * x_bolt, -30.0, 374.0), App.Vector(0, 1, 0)))

    r_bushing_od = p["stub_end_od"] / 2.0 + 4.0
    r_flange_od = r_bushing_od + 4.0  # Ø54.1 mm recessed outboard retention flange (Y = +17..+20 mm)
    block = block.cut(Part.makeCylinder(r_bushing_od, block_y + 4.0, App.Vector(0, -block_y / 2.0 - 2.0, z_sh), App.Vector(0, 1, 0)))
    # Recessed outboard counterbore + anti-rotation key pocket in TopBushingBlock_1p5in_ASA (Fix 1.1)
    block = block.cut(Part.makeCylinder(r_flange_od + 0.25, 4.0, App.Vector(0, block_y / 2.0 - 3.0, z_sh), App.Vector(0, 1, 0)))
    block = block.cut(Part.makeBox(6.5, 4.0, 5.0, App.Vector(-3.25, block_y / 2.0 - 3.0, z_sh + r_flange_od - 1.5)))
    # 2 x 1/4"-20 top-edge mounting holes in TopBushingBlock_1p5in_ASA for CrownGearShroud_ASA upper tabs (X=±60, Z=z_cap, Ø6.9 mm)
    for side in (-1, 1):
        block = block.cut(Part.makeCylinder(3.45, 20.0, App.Vector(side * 60.0, 10.0, z_cap - 16.0)))

    # Fix 1.1: TopBushing_Sleeve_1p5in terminates cleanly at Y = -20..+20 mm (0.000 mm^3 overlap with ThrustWasher at Y=+20..+22
    # and 3" reel tube at Y<=-20), with recessed outboard retention flange + anti-rotation key tab + ID bell-mouth chamfers!
    r_sl_id = (p["stub_end_od"] + 0.4) / 2.0
    bushing = Part.makeCylinder(r_bushing_od, block_y, App.Vector(0, -block_y / 2.0, z_sh), App.Vector(0, 1, 0))
    flange = Part.makeCylinder(r_flange_od, 3.0, App.Vector(0, block_y / 2.0 - 3.0, z_sh), App.Vector(0, 1, 0))
    key_tab = Part.makeBox(6.0, 3.0, 4.5, App.Vector(-3.0, block_y / 2.0 - 3.0, z_sh + r_flange_od - 1.5))
    bushing = bushing.fuse(flange).fuse(key_tab)
    bushing = bushing.cut(Part.makeCylinder(r_sl_id, block_y + 4.0, App.Vector(0, -block_y / 2.0 - 2.0, z_sh), App.Vector(0, 1, 0)))
    # Bell-mouth 0.8 mm ID chamfers on both ends to tolerate reel sag
    ch_in = Part.makeCone(r_sl_id + 0.8, r_sl_id, 0.8, App.Vector(0, -block_y / 2.0, z_sh), App.Vector(0, 1, 0))
    ch_out = Part.makeCone(r_sl_id, r_sl_id + 0.8, 0.8, App.Vector(0, block_y / 2.0 - 0.8, z_sh), App.Vector(0, 1, 0))
    bushing = bushing.cut(ch_in).cut(ch_out)
    return block, bushing


def build_dock_rail_and_latch_brackets(p):
    """
    2 x Option B Co-Located High Captive-Dovetail Rail + Integrated POWERTEC 4002 Catch Brackets
    (DockRailAndLatchBrackets_ASA) — replaces BOTH LowerDockSlideGuides_ASA AND HorizontalLatchHooks_ASA!
      - Leaves the entire lower 100 mm of the canted 1" Al legs completely bare & clean!
      - Single 62 mm tall dual-M6-bolt ASA clamp per leg (Z = 144..206 mm, 4 mm below crossbar tee-coupler):
          * Upper zone (Z = 192 mm): 15.98-deg tilted POWERTEC 4002 catch lug + U-bolt groove + exit slot
          * Lower zone (Z = 144..167 mm): In-line Al-centered captive 45-deg dovetail horizontal slide rail
            (X = ±leg_x_at_z(164) = ±127.6 mm, Y = 18..108 mm) with swept knee-beam spine & tapered lead-in nose!
            Captive dovetail prevents any pod pitching/rocking under motor torque or during horizontal slide-in!
    """
    sq = p["al_tube_sq"]
    clr = p["print_clearance"]
    ang = leg_angle_deg(p)
    z_latch = 192.0
    x_leg_latch = leg_x_at_z(p, z_latch)   # ~119.6 mm
    x_rail = leg_x_at_z(p, 144.0) + 7.5    # ~140.8 mm (clears 15.98-deg pod flank cleanly!)
    z_bot_cl = 144.0                       # leaves Z = 57..144 mm bare clean Al leg!
    z_top_cl = 206.0                       # 4.0 mm clear below CrownThrustRoller_EndBrackets_ASA (Z = 210 mm)!
    z_cl_mid = 0.5 * (z_bot_cl + z_top_cl) # 175.0 mm

    brackets = []
    for side in (-1.0, 1.0):
        xr = side * x_rail
        xc_l = side * x_leg_latch

        # 1. Unified 62 mm tall dual-bolt Al-leg clamp body (Y = -18.5..+17.5 mm) reaching cleanly to x_rail!
        y_back = -(sq / 2.0 + 5.8)   # -18.5 mm
        y_front_cl = 17.5            # 0.5 mm clear of pod inboard face (Y = 18.0 mm)
        x_in = side * (leg_x_at_z(p, z_top_cl) - sq / 2.0 - 7.5)
        x_out = side * (x_rail + 13.0)
        x_cl_min, x_cl_max = min(x_in, x_out), max(x_in, x_out)
        body = Part.makeBox(x_cl_max - x_cl_min, y_front_cl - y_back, z_top_cl - z_bot_cl, App.Vector(x_cl_min, y_back, z_bot_cl))
        try:
            v_edges = [e for e in body.Edges if abs(e.BoundBox.ZMax - e.BoundBox.ZMin) > 55.0]
            if v_edges:
                body = body.makeFillet(4.0, v_edges)
        except Exception:
            pass

        # 2. Integrated 15.98-deg tilted POWERTEC 4002 catch lug at Z = 192 mm (strictly outside pod flank!)
        lug_x0 = 0.5 if side > 0 else -17.5
        lug = Part.makeBox(17.0, 12.0, 26.0, App.Vector(lug_x0, 11.0, -13.0))
        groove = Part.makeCylinder(3.2, 42.0, App.Vector(side * 8.0, 17.0, -21.0))
        u_slot = Part.makeBox(6.4, 14.0, 22.0, App.Vector(side * 8.0 - 3.2, 17.0, -11.0))
        for sh in (lug, groove, u_slot):
            sh.rotate(App.Vector(0, 0, 0), App.Vector(0, 1, 0), -side * ang)
            sh.translate(App.Vector(xc_l, 0.0, z_latch))

        # 3. Co-located Captive 45-deg Dovetail Horizontal Slide Rail (X = ±127.6 mm, Y = 17.5..108.0 mm, Z = 144..167 mm)
        #    Neck X = xr ± 7.0 (Z = 144..157) flaring 45-deg out to X = xr ± 12.0 (Z = 162..167) -> captive anti-pitch lock!
        y_stop = 18.0
        y_tip = 108.0
        rail_pts = [
            App.Vector(xr - 7.0,  0.0, z_bot_cl),
            App.Vector(xr - 7.0,  0.0, 157.0),
            App.Vector(xr - 12.0, 0.0, 162.0),
            App.Vector(xr - 12.0, 0.0, 167.0),
            App.Vector(xr + 12.0, 0.0, 167.0),
            App.Vector(xr + 12.0, 0.0, 162.0),
            App.Vector(xr + 7.0,  0.0, 157.0),
            App.Vector(xr + 7.0,  0.0, z_bot_cl),
        ]
        rail = Part.Face(Part.makePolygon(rail_pts + [rail_pts[0]])).extrude(App.Vector(0.0, y_tip - y_front_cl, 0.0))
        rail.translate(App.Vector(0.0, y_front_cl, 0.0))

        # Swept underside knee taper on the lower spine (Z = 144..151 mm)
        taper_pts = [
            App.Vector(0.0, y_stop + 6.0, z_bot_cl - 2.0),
            App.Vector(0.0, y_tip + 4.0,  z_bot_cl - 2.0),
            App.Vector(0.0, y_tip + 4.0,  151.5),
            App.Vector(0.0, y_stop + 14.0, z_bot_cl),
        ]
        taper_cut = Part.Face(Part.makePolygon(taper_pts + [taper_pts[0]])).extrude(App.Vector(36.0, 0.0, 0.0))
        taper_cut.translate(App.Vector(xr - 18.0, 0.0, 0.0))
        rail = rail.cut(taper_cut)

        # Tapered front lead-in nose (Y = 100..108 mm) for easy blind alignment
        nose_cut = Part.makeBox(30.0, 12.0, 10.0, App.Vector(xr - 15.0, y_tip - 8.0, 163.5))
        nose_cut.rotate(App.Vector(xr, y_tip - 8.0, 167.0), App.Vector(1, 0, 0), -22.0)
        rail = rail.cut(nose_cut)

        # Axial hard-stop pad at Y = 17.5..18.0 mm under the rail
        stop_pad = Part.makeBox(28.0, 1.5, 22.0, App.Vector(xr - 14.0, 16.5, 146.0))

        b = body.fuse(lug).fuse(rail).fuse(stop_pad).cut(groove).cut(u_slot)

        # Cut canted 1" Al leg pocket + 2 x M6 clamping cross-bolts (Z = 156 mm & Z = 192 mm)!
        leg_cut_w = sq + clr + 0.3
        lc = Part.makeBox(leg_cut_w, leg_cut_w, 120.0, App.Vector(-leg_cut_w / 2.0, -leg_cut_w / 2.0, -60.0))
        lc.rotate(App.Vector(0, 0, 0), App.Vector(0, 1, 0), -side * ang)
        lc.translate(App.Vector(side * leg_x_at_z(p, z_cl_mid), 0.0, z_cl_mid))
        b = b.cut(lc)
        for zb in (156.0, 192.0):
            xb = leg_x_at_z(p, zb)
            b = b.cut(Part.makeCylinder(3.3, 60.0, App.Vector(side * xb, -30.0, zb), App.Vector(0, 1, 0)))

        brackets.append(b)

    return brackets[0].fuse(brackets[1])


def build_crown_gear_shroud(p):
    """
    Sculpted Permanent Outdoor 360-deg Safety Shroud (CrownGearShroud_ASA, ASA) enclosing the 55T Crown Gear:
      - Concentric with Crown Gear (0, 410): R_in = 169.5 mm (3.5 mm radial clearance to R=166 teeth),
        R_out = 173.5 mm (OD = 347.0 mm < 350 mm Kobra S1 Max bed, AND 3.0 mm concentric clearance
        to the pod's R = 176.5 mm smiling top!).
      - Sculpted domed profile: R = 10.0 mm outer front/back perimeter fillets + matching R = 6.0 mm
        inner cavity fillets -> uniform 3.5-4.0 mm ASA wall thickness all the way around the curve!
      - 4-point outdoor mounting:
          * 2 lower M6 tabs at Z = 325 mm bolting to the trapezoidal 1" Al portal legs
          * 2 upper M6 tabs at Z = 410 mm, X = ±76 mm bolting into TopBushingBlock_1p5in_ASA
      - Rounded Ø82 mm front center bore (R = 2.0 mm lip) + rounded bottom pinion-mesh throat.
    """
    z_c = p["reel_shaft_z"]
    r_in = p["crown_r_out"] + 3.5    # 169.5 mm
    r_out = r_in + 4.0               # 173.5 mm (OD = 347.0 mm)
    y_back0 = 14.5                   # 1.8 mm clear of Al portal legs (Y = +12.7 mm)
    y_back1 = 17.8                   # 4.2 mm clear of crown gear backplate (Y = +22.0 mm) & 0.2 mm behind pod
    y_front0 = 51.0                  # 1.125 mm clear of crown gear tooth tips (Y = +49.875 mm)
    y_front1 = 54.0                  # Fix 1.6: 1.625 mm nominal axial clearance behind Pod Pinion Dome (Y = +55.625 mm)!

    # 1. Sculpted domed outer shell (R = 10.0 mm front & back circumferential fillets!)
    outer_cyl = Part.makeCylinder(r_out, y_front1 - y_back0, App.Vector(0, y_back0, z_c), App.Vector(0, 1, 0))
    outer_rim_edges = [e for e in outer_cyl.Edges if e.Length > 500.0]
    try:
        outer_cyl = outer_cyl.makeFillet(10.0, outer_rim_edges)
    except Exception:
        pass

    # 2. Matching domed inner cavity (R = 6.0 mm fillets -> uniform ~3.5-4.0 mm wall thickness!)
    inner_cyl = Part.makeCylinder(r_in, y_front0 - y_back1, App.Vector(0, y_back1, z_c), App.Vector(0, 1, 0))
    inner_rim_edges = [e for e in inner_cyl.Edges if e.Length > 500.0]
    try:
        inner_cyl = inner_cyl.makeFillet(6.0, inner_rim_edges)
    except Exception:
        pass

    shroud = outer_cyl.cut(inner_cyl)

    # 3. Front Ø82 mm center bore clearing FactoryWheelStubAdapter_ASA (with soft R = 1.5 mm front lip)
    hub_cut = Part.makeCylinder(41.0, 12.0, App.Vector(0, y_front0 - 4.0, z_c), App.Vector(0, 1, 0))
    shroud = shroud.cut(hub_cut)
    try:
        hub_edges = [
            e for e in shroud.Edges
            if abs(e.BoundBox.YMin - y_front1) < 0.3 and abs(e.BoundBox.YMax - y_front1) < 0.3
            and 200.0 < e.Length < 300.0
        ]
        if hub_edges:
            cand = shroud.makeFillet(1.5, hub_edges)
            if cand.isValid():
                shroud = cand
    except Exception:
        pass

    # 4. Rounded rear cutout clearing sculpted TopBushingBlock_1p5in_ASA (R = 22 mm corners, no boxy rectangle!)
    tb_w = 2.0 * p["leg_x_top"] + p["al_tube_sq"] + 42.0  # 187.4 mm
    tb_cut = Part.makeBox(tb_w, 12.0, 102.0, App.Vector(-tb_w / 2.0, y_back0 - 4.0, z_c - 58.0))
    try:
        tb_edges = [e for e in tb_cut.Edges if abs(e.BoundBox.YMax - e.BoundBox.YMin - 12.0) < 0.5]
        if tb_edges:
            tb_cut = tb_cut.makeFillet(22.0, tb_edges)
    except Exception:
        pass
    shroud = shroud.cut(tb_cut)

    # 5. Rounded bottom pinion-mesh throat (X=[-49,+49], Z=232..298, Y>=34) clearing pod pinion dome cleanly (Fix 1.3: zero sliver!)
    throat_box = Part.makeBox(98.0, 26.0, 66.0, App.Vector(-49.0, 34.0, 232.0))
    try:
        t_edges = [e for e in throat_box.Edges if abs(e.BoundBox.ZMin - 298.0) < 0.3 and abs(e.BoundBox.ZMax - 298.0) < 0.3 and abs(e.BoundBox.XMax - e.BoundBox.XMin) < 0.5]
        if t_edges:
            throat_box = throat_box.makeFillet(12.0, t_edges)
    except Exception:
        pass
    shroud = shroud.cut(throat_box)

    # 6. 4-Point Outdoor Mount (Fix 1.3: monolithically fused upper tabs + vertically slotted lower tabs for thermal float!):
    #    - 2 lower M6 tabs at Z = 325 mm with ±2.5 mm vertical thermal float slot
    #    - 2 upper M6 tabs at Z = 424 mm bridged solidly upward into the shroud rear wall (Z = 454..468 mm)
    z_tab = 325.0
    x_leg_tab = leg_x_at_z(p, z_tab)
    for side in (-1, 1):
        tab_lo = Part.makeBox(26.0, 7.5, 30.0, App.Vector(side * x_leg_tab - 13.0, 12.7, z_tab - 15.0))
        try:
            tab_lo = tab_lo.makeFillet(3.0, [e for e in tab_lo.Edges if abs(e.BoundBox.YMax - e.BoundBox.YMin) > 5.0])
        except Exception:
            pass
        # Vertical stadium slot (Ø6.9 mm for 1/4"-20, ±2.5 mm Z float -> prevents ASA-vs-Al solar bimetallic bowing!)
        sl_top = Part.makeCylinder(3.45, 18.0, App.Vector(side * x_leg_tab, 10.0, z_tab + 2.5), App.Vector(0, 1, 0))
        sl_bot = Part.makeCylinder(3.45, 18.0, App.Vector(side * x_leg_tab, 10.0, z_tab - 2.5), App.Vector(0, 1, 0))
        sl_mid = Part.makeBox(6.9, 18.0, 5.0, App.Vector(side * x_leg_tab - 3.45, 10.0, z_tab - 2.5))
        tab_lo = tab_lo.cut(sl_top.fuse(sl_bot).fuse(sl_mid))
        shroud = shroud.fuse(tab_lo)

        # Upper tab at Z = 424.0 mm (flush on TopBushingBlock_1p5in_ASA cap pads, Y=2..20 for 8 mm rear edge margin)
        # + integral vertical bridge spine (Y=14.5..20.0, Z=424..468 mm) fusing monolithically into shroud rear wall!
        tab_hi = Part.makeBox(24.0, 18.0, 6.0, App.Vector(side * 60.0 - 12.0, 2.0, z_c + 14.0))
        tab_bridge = Part.makeBox(16.0, 5.5, 44.0, App.Vector(side * 60.0 - 8.0, y_back0, z_c + 14.0))
        tab_hi_full = tab_hi.fuse(tab_bridge)
        tab_hi_full = tab_hi_full.cut(Part.makeCylinder(3.45, 14.0, App.Vector(side * 60.0, 10.0, z_c + 10.0)))
        shroud = shroud.fuse(tab_hi_full)

    try:
        shroud = shroud.removeSplitter()
    except Exception:
        pass
    return shroud


def build_pinion_shroud(p):
    """
    Unified High-Radius Sculpted Removable Front Pinion Cowling (PinionShroud_ABS, ABS):
      - Sliced from the EXACT same Master Pinion Dome (R_dome = 48.0 mm, Z_top = 296.0 mm, R = 16.0 mm
        top dome fillet) as the pod's permanent rear half-dome for 100% continuous exterior & interior curvature!
      - ZERO protruding ears or tabs: attaches via 4 flush recessed/countersunk horizontal M4 bolts
        (2 upper at X = ±30.0, Z = 283.0 + 2 lower at X = ±39.5, Z = 247.0) threading straight into the
        pod's rear half-dome at Y = 93.625 mm!
    """
    y_sh = p["pinion_axis_y"]                                        # 74.625 mm
    z_deck = p["pinion_z_mid"] - p["pinion_face_w"] / 2.0 - 4.0      # 233.5 mm
    z_b = p["pinion_z_mid"] + p["pinion_face_w"] / 2.0 + 1.0         # 277.5 mm
    z_top = z_b + p["bearing_w"] + 6.5                               # 296.0 mm
    r_in = 38.5                                                      # continuous with pod pinion cavity
    r_dome = 48.0                                                    # continuous with pod rear half-dome
    y_f = y_sh - 19.0                                                # 55.625 mm
    y_back_cut = y_sh + 22.2                                         # 96.825 mm (0.2 mm hairline seam, clear of 6004 bearing!)

    # Build exact same Master Pinion Dome (R_dome = 48.0 mm, R = 16.0 mm top dome fillet)
    dome_cyl = Part.makeCylinder(r_dome, z_top - (z_deck - 10.0), App.Vector(0.0, y_sh, z_deck - 10.0))
    dome_back = Part.makeBox(2.0 * r_dome, y_sh - y_f, z_top - (z_deck - 10.0), App.Vector(-r_dome, y_f, z_deck - 10.0))
    dome_master = dome_cyl.fuse(dome_back)
    try:
        dome_master = dome_master.removeSplitter()
        top_edges = [e for e in dome_master.Edges if abs(e.BoundBox.ZMax - z_top) < 0.3 and abs(e.BoundBox.ZMin - z_top) < 0.3]
        for r_dt in (16.0, 14.0, 12.0, 10.0):
            try:
                cand = dome_master.makeFillet(r_dt, top_edges)
                if cand.isValid():
                    dome_master = cand
                    break
            except Exception:
                continue
    except Exception:
        pass

    # Slice strictly front half (Y >= 93.825 mm) and hollow interior to match pod's R = 38.5 mm pinion bore!
    y_clip = Part.makeBox(200.0, 120.0, 140.0, App.Vector(-100.0, y_back_cut, z_deck - 15.0))
    hood = dome_master.common(y_clip)
    inner_cyl = Part.makeCylinder(r_in, (z_b + 0.5) - (z_deck - 15.0), App.Vector(0.0, y_sh, z_deck - 15.0))
    hood = hood.cut(inner_cyl)

    # Clip bottom cleanly 0.4 mm above the pod's smiling top (R = 176.5 mm)
    z_c = p["reel_shaft_z"]
    r_top_pod = z_c - z_deck  # 176.5 mm
    pod_smile_cut = Part.makeCylinder(r_top_pod - 0.4, 140.0, App.Vector(0, 10.0, z_c), App.Vector(0, 1, 0))
    hood = hood.common(pod_smile_cut)

    # 4 flush recessed/countersunk horizontal #8-32 bolt pockets (ZERO protruding tabs!)
    for side in (-1, 1):
        # Upper recessed #8-32 bolt at (X = ±30.0, Z = 283.0): Ø4.6 mm through-hole + Ø8.6 mm counterbore from Y=103
        hood = hood.cut(Part.makeCylinder(2.3, 35.0, App.Vector(side * 30.0, y_back_cut - 2.0, 283.0), App.Vector(0, 1, 0)))
        hood = hood.cut(Part.makeCylinder(4.3, 30.0, App.Vector(side * 30.0, 103.0, 283.0), App.Vector(0, 1, 0)))
        # Lower recessed #8-32 bolt at (X = ±37.5, Z = 247.0): Ø4.6 mm through-hole + Ø8.4 mm counterbore from Y=101.5
        hood = hood.cut(Part.makeCylinder(2.3, 35.0, App.Vector(side * 37.5, y_back_cut - 2.0, 247.0), App.Vector(0, 1, 0)))
        hood = hood.cut(Part.makeCylinder(4.2, 30.0, App.Vector(side * 37.5, 101.5, 247.0), App.Vector(0, 1, 0)))

    try:
        hood = hood.removeSplitter()
    except Exception:
        pass
    return hood


def build_crown_thrust_roller(p):
    """
    v4b Monolithic Mid-Frame Cluster + In-Plane Aluminum-Core Rear Backup Thrust Roller Assembly:
      - CrownThrustCrossbar_1in_Al: Single continuous 1" sq 6061-T6 Al tube (25.4 x 25.4 x 184.1 mm)
        mounted 100% IN-PLANE (Y = 0, Y = -12.7..+12.7 mm) between the canted Al legs at Z = 228.0 mm!
      - CrownThrustRoller_CenterClevis_ASA: Compact slide-over ASA clevis rising above the Al tube
        (Z = 241..272 mm) holding twin stacked 608-2RS bearings tangent to CrownGear backplate (Y = 22 mm).
      - PortalMidClusters_ASA: 2 monolithic ASA side-cluster brackets (Z = 162..246 mm) fusing the
        crossbar tee-coupler (Z = 228 mm), tilted POWERTEC 4002 catch lug (Z = 208 mm), AND elevated
        captive 45-deg dovetail horizontal slide rail (Z = 162..185 mm, X = ±135.7 mm) into ONE part per leg!
        Leaves Z = 57..162 mm (105 mm!) of bare, clean aluminum legs below!
    Returns (crossbar_al, center_clevis_asa, mid_clusters_asa, roller_cots, shroud_cutout).
    """
    z_mid = p["pinion_z_mid"]            # 257.0 mm (bearing / mesh center)
    z_bar = 228.0                        # in-plane horizontal Al crossbar center
    y_back = p["crown_back_y"]           # 22.0 mm
    r_brg = 11.0                         # 608-2RS OD = 22.0 mm
    y_ax = y_back - r_brg                # 11.0 mm (bearing OD tangent to crown backplate Y=22.0)
    sq = p["al_tube_sq"]                 # 25.4 mm
    clr = p["print_clearance"]
    ang = leg_angle_deg(p)
    x_leg_bar = leg_x_at_z(p, z_bar)     # ~109.3 mm

    # 1. Single continuous 1" sq x 1/16" wall hollow Al crossbar IN-PLANE (Y = -12.7..+12.7 mm) between the two canted legs!
    bar_half_x = x_leg_bar - sq / 2.0 - 4.5  # ~92.1 mm
    bar_len = 2.0 * bar_half_x               # ~184.1 mm
    crossbar_al = _hollow_tube_box(bar_len, sq, sq, App.Vector(-bar_half_x, -sq / 2.0, z_bar - sq / 2.0), axis="x")
    # Cut Ø9.8 mm through-bores at X = ±75.0 mm for 3/8" 316 SS alignment pins + Ø6.9 mm center bore at X = 0!
    for side in (-1, 1):
        crossbar_al = crossbar_al.cut(Part.makeCylinder(4.90, 40.0, App.Vector(side * 75.0, -20.0, z_bar), App.Vector(0, 1, 0)))
    crossbar_al = crossbar_al.cut(Part.makeCylinder(3.45, 40.0, App.Vector(0.0, -20.0, z_bar), App.Vector(0, 1, 0)))

    bar_cut = Part.makeBox(
        bar_len + 0.6, sq + clr + 0.3, sq + clr + 0.3,
        App.Vector(-bar_half_x - 0.3, -(sq + clr + 0.3) / 2.0, z_bar - (sq + clr + 0.3) / 2.0)
    )

    # 2. Sculpted Slide-Over ASA Center Roller Clevis (smooth tapered dome rising cleanly above Z=228 Al tube!)
    clev_w = 34.0
    y_sl_min = -(sq / 2.0 + 5.8)         # -18.5 mm
    y_sl_max = 17.5                      # 0.5 mm clear of pod inboard face (Y = 18.0 mm)
    z_sl_bot = z_bar - sq / 2.0 - 5.3    # 210.0 mm
    z_sl_top = z_bar + sq / 2.0 + 5.3    # 246.0 mm
    z_twr_bot = z_bar + sq / 2.0         # 240.7 mm
    z_twr_top = z_mid + 15.0             # 272.0 mm

    # Smooth single-contour YZ side profile (swept back-slope from crossbar sleeve up into rounded roller clevis!)
    clev_pts = [
        App.Vector(0.0, y_sl_min, z_sl_bot),
        App.Vector(0.0, y_sl_max, z_sl_bot),
        App.Vector(0.0, y_sl_max, 228.0),
        App.Vector(0.0, 19.5,     z_twr_bot),
        App.Vector(0.0, 19.5,     z_twr_top),
        App.Vector(0.0, -4.0,     z_twr_top),
        App.Vector(0.0, y_sl_min, z_sl_top),
    ]
    clevis = Part.Face(Part.makePolygon(clev_pts + [clev_pts[0]])).extrude(App.Vector(clev_w, 0.0, 0.0))
    clevis.translate(App.Vector(-clev_w / 2.0, 0.0, 0.0))
    clev_sharp = _sharp_edges(clevis, min_angle_deg=25.0)
    for rf in (6.0, 5.5, 5.0, 4.5, 4.0, 3.0):
        try:
            cand = clevis.makeFillet(rf, clev_sharp)
            if cand.isValid():
                clevis = cand
                print(f"      Applied R = {rf:.1f} mm outer corner fillets to CrownThrustRoller_CenterClevis_ASA ({len(clev_sharp)} edges)!")
                break
        except Exception:
            continue

    slot_h = 15.0
    brg_slot = Part.makeBox(26.0, 24.0, slot_h, App.Vector(-13.0, y_ax - r_brg - 1.5, z_mid - slot_h / 2.0))
    m8_bore = Part.makeCylinder(4.2, z_twr_top - z_twr_bot + 4.0, App.Vector(0.0, y_ax, z_twr_bot - 1.0))
    m6_pin = Part.makeCylinder(3.45, 50.0, App.Vector(0.0, -25.0, z_bar), App.Vector(0, 1, 0))
    center_clevis_asa = clevis.cut(bar_cut).cut(brg_slot).cut(m8_bore).cut(m6_pin)

    # 3. 2 x Sculpted Monolithic ASA Mid-Frame Side Clusters (PortalMidClusters_ASA, Z = 162..246 mm):
    #    Single continuous swept 2D XZ silhouette following the 15.98-deg leg cant (zero Mondrian stacked boxes!)
    #    wrapped with R = 5-6 mm 3D perimeter fillets!
    z_latch = 208.0
    x_leg_latch = leg_x_at_z(p, z_latch)     # ~115.0 mm
    z_bot_cl = 162.0                         # leaves 105 mm of bare clean Al leg below!
    z_cl_mid = 0.5 * (z_bot_cl + z_sl_top)   # 204.0 mm
    x_rail = leg_x_at_z(p, z_bot_cl) + 7.5   # ~135.7 mm
    leg_cut_w = sq + clr + 0.3
    ang_rad = math.radians(ang)
    half_sl = (sq + 13.0) / 2.0              # 19.2 mm (unified 38.4 mm sleeve width across all fittings!)

    clusters = []
    for side in (-1.0, 1.0):
        xr = side * x_rail
        xc_l = side * x_leg_latch

        # Smooth single-contour 2D XZ silhouette (follows 15.98-deg canted leg, sweeps seamlessly into Z=228 crossbar
        # socket on the inside and smoothly down to the Z=162..185 dovetail rail root on the outside!)
        x_t_in = side * (bar_half_x - 24.0)                          # ±68.1 mm (24 mm crossbar socket)
        x_in_hi = side * (leg_x_at_z(p, z_sl_top) - half_sl)         # ±84.9 mm
        x_out_hi = side * (leg_x_at_z(p, z_sl_top) + half_sl)        # ±123.3 mm
        x_out_lo = side * (x_rail + 13.0)                            # ±148.7 mm (smooth flare into rail base)
        x_in_lo = side * (leg_x_at_z(p, z_bot_cl) - half_sl)         # ±109.0 mm
        x_in_mid = side * (leg_x_at_z(p, z_sl_bot) - half_sl)        # ±95.2 mm

        cl_pts = [
            App.Vector(x_t_in,   0.0, z_sl_top),
            App.Vector(x_out_hi, 0.0, z_sl_top),
            App.Vector(x_out_lo, 0.0, z_bot_cl),
            App.Vector(x_in_lo,  0.0, z_bot_cl),
            App.Vector(x_in_mid, 0.0, z_sl_bot),
            App.Vector(x_t_in,   0.0, z_sl_bot),
        ]
        if side < 0:
            cl_pts.reverse()
        body = Part.Face(Part.makePolygon(cl_pts + [cl_pts[0]])).extrude(App.Vector(0.0, y_sl_max - y_sl_min, 0.0))
        body.translate(App.Vector(0.0, y_sl_min, 0.0))
        # Pass 1: Huge R = 18..12 mm CONCAVE interior crotch fillet under the Z=228 crossbar socket!
        crotch_e = [
            e for e in body.Edges
            if abs(e.BoundBox.YMax - e.BoundBox.YMin - (y_sl_max - y_sl_min)) < 1.0
            and abs(e.BoundBox.ZMin - z_sl_bot) < 1.5
            and abs(abs(e.BoundBox.XMin) - abs(x_in_mid)) < 1.5
        ]
        for rc in (18.0, 16.0, 14.0, 12.0, 10.0):
            try:
                if crotch_e:
                    cand = body.makeFillet(rc, crotch_e)
                    if cand.isValid():
                        body = cand
                        if side > 0:
                            print(f"      Applied R = {rc:.1f} mm interior crotch fillet to PortalMidClusters_ASA!")
                        break
            except Exception:
                continue
        # Pass 2: Max-radius outer corner fillets on ALL remaining sharp edges of the sculpted cluster!
        cl_sharp = _sharp_edges(body, min_angle_deg=25.0)
        for rf in (6.0, 5.5, 5.0, 4.5, 4.0, 3.0):
            try:
                if cl_sharp:
                    cand = body.makeFillet(rf, cl_sharp)
                    if cand.isValid():
                        body = cand
                        if side > 0:
                            print(f"      Applied R = {rf:.1f} mm outer corner fillets to PortalMidClusters_ASA ({len(cl_sharp)} edges)!")
                        break
            except Exception:
                continue

        # v6: ZERO printed ASA J-hook! Cut flush 3.5 mm front pocket (Y = 14.0..18.5 mm) in PortalMidClusters_ASA
        # to seat the 1/8" (3.2 mm) 316 SS L-Bracket + Factory POWERTEC 4002 SS Catch Plate clamped directly to the
        # 1" Al leg by ALL THREE 1/4"-20 316 SS flat-head CSK through-bolts (Z = 174, 208, 228 mm -> 0.0 MPa ASA tension!).
        s = side
        pk_x0 = -11.5 if side > 0 else -4.3
        pk_w = 15.8
        ss_pocket = Part.makeBox(pk_w, 5.0, 74.0, App.Vector(pk_x0, 14.0, -44.0))
        ss_pocket.rotate(App.Vector(0, 0, 0), App.Vector(0, 1, 0), -side * ang)
        ss_pocket.translate(App.Vector(xc_l, 0.0, z_latch))

        # Elevated Captive 45-deg Dovetail Horizontal Slide Rail (X = ±135.7 mm, Y = 17.5..108.0 mm, Z = 162..185 mm)
        y_stop = 18.0
        y_tip = 108.0
        rail_pts = [
            App.Vector(xr - 7.0,  0.0, z_bot_cl),
            App.Vector(xr - 7.0,  0.0, 175.0),
            App.Vector(xr - 12.0, 0.0, 180.0),
            App.Vector(xr - 12.0, 0.0, 185.0),
            App.Vector(xr + 12.0, 0.0, 185.0),
            App.Vector(xr + 12.0, 0.0, 180.0),
            App.Vector(xr + 7.0,  0.0, 175.0),
            App.Vector(xr + 7.0,  0.0, z_bot_cl),
        ]
        rail = Part.Face(Part.makePolygon(rail_pts + [rail_pts[0]])).extrude(App.Vector(0.0, y_tip - y_sl_max + 4.0, 0.0))
        rail.translate(App.Vector(0.0, y_sl_max - 4.0, 0.0))

        # Swept underside knee taper (Z = 162..169.5 mm)
        taper_pts = [
            App.Vector(0.0, y_stop + 6.0, z_bot_cl - 2.0),
            App.Vector(0.0, y_tip + 4.0,  z_bot_cl - 2.0),
            App.Vector(0.0, y_tip + 4.0,  169.5),
            App.Vector(0.0, y_stop + 14.0, z_bot_cl),
        ]
        taper_cut = Part.Face(Part.makePolygon(taper_pts + [taper_pts[0]])).extrude(App.Vector(36.0, 0.0, 0.0))
        taper_cut.translate(App.Vector(xr - 18.0, 0.0, 0.0))
        rail = rail.cut(taper_cut)

        # Tapered front lead-in nose (Y = 100..108 mm)
        nose_cut = Part.makeBox(30.0, 12.0, 10.0, App.Vector(xr - 15.0, y_tip - 8.0, 181.5))
        nose_cut.rotate(App.Vector(xr, y_tip - 8.0, 185.0), App.Vector(1, 0, 0), -22.0)
        rail = rail.cut(nose_cut)

        # v6: NO printed ASA alignment cone! Crossbar through-bolt at (X = ±75.0, Z = 228.0) is upgraded to a
        # 3/8" (Ø9.525 mm) 316 SS cylindrical alignment pin passing straight through 1" Al crossbar + integral core!
        cl = body.fuse(rail).cut(ss_pocket)

        # Cut canted 1" Al leg pocket, in-plane horizontal Al crossbar socket, 3/8" steel pin bore, and 1/4"-20 leg bolts!
        lc = Part.makeBox(leg_cut_w, leg_cut_w, 140.0, App.Vector(-leg_cut_w / 2.0, -leg_cut_w / 2.0, -70.0))
        lc.rotate(App.Vector(0, 0, 0), App.Vector(0, 1, 0), -side * ang)
        lc.translate(App.Vector(side * leg_x_at_z(p, z_cl_mid), 0.0, z_cl_mid))
        pin_38_bar = Part.makeCylinder(4.90, 60.0, App.Vector(side * 75.0, -30.0, z_bar), App.Vector(0, 1, 0))
        cl = cl.cut(bar_cut)

        # Monolithic integral 21.4 x 21.4 mm anti-crush ASA core growing inward from crossbar blind end-wall (|X|=94.0 -> 62 mm)
        # passing cleanly through the 3/8" 316 SS alignment pin / crossbar bolt at |X|=75.0 mm!
        plug_bar = _make_chamfered_plug_z(32.0)
        plug_bar.rotate(App.Vector(0, 0, 0), App.Vector(0, 1, 0), -side * 90.0)
        plug_bar.translate(App.Vector(side * 94.0, 0.0, z_bar))
        cl = cl.fuse(plug_bar).cut(lc)

        cl = cl.cut(pin_38_bar)
        for zb in (174.0, 208.0, z_bar):
            xb = leg_x_at_z(p, zb)
            cl = cl.cut(Part.makeCylinder(3.45, 60.0, App.Vector(side * xb, -30.0, zb), App.Vector(0, 1, 0)))

        clusters.append(cl)

    mid_clusters_asa = clusters[0].fuse(clusters[1])

    # 4. Twin stacked 608-2RS bearings (OD 22, ID 8, W 7 each) + M8 vertical axle bolt (Z = 241..272 mm)
    b1 = Part.makeCylinder(r_brg, 6.9, App.Vector(0.0, y_ax, z_mid - 7.0)).cut(
        Part.makeCylinder(4.0, 8.0, App.Vector(0.0, y_ax, z_mid - 7.5))
    )
    b2 = Part.makeCylinder(r_brg, 6.9, App.Vector(0.0, y_ax, z_mid + 0.1)).cut(
        Part.makeCylinder(4.0, 8.0, App.Vector(0.0, y_ax, z_mid - 0.4))
    )
    bolt_shank = Part.makeCylinder(4.0, z_twr_top - z_twr_bot + 4.0, App.Vector(0.0, y_ax, z_twr_bot))
    bolt_head = Part.makeCylinder(6.5, 5.5, App.Vector(0.0, y_ax, z_twr_top))
    roller_cots = b1.fuse(b2).fuse(bolt_shank).fuse(bolt_head)

    # Clean clearance window to cut out of CrownGearShroud_ASA rear wall (clears upper clevis tower + M8 head)
    shroud_cutout = Part.makeBox(38.0, 12.0, (z_twr_top - z_twr_bot) + 14.0, App.Vector(-19.0, 11.0, z_twr_bot - 4.0))
    return crossbar_al, center_clevis_asa, mid_clusters_asa, roller_cots, shroud_cutout


def build_v6_steel_docking_hardware(p):
    """
    v6 100% Steel-to-Aluminum Docking & Reaction Hardware (zero ASA in tension/bending/pin shear!):
      1. LatchCatchBrackets_316SS: 2 x 1/8" (3.2 mm) 316 SS L-brackets seated flush in PortalMidClusters_ASA
         front pockets (Y = 14.3..17.5 mm) and bolted straight through the 1" Al legs + anti-crush blocks
         via 3 x 1/4"-20 flat-head CSK 316 SS bolts (Z = 174, 208, 228 mm), carrying the factory stamped
         stainless POWERTEC 4002 catch plate at X_local = ±4.0 mm (wire cradle at X_local = ±7.2, Y = 20.0 mm).
      2. AlignmentPins_316SS: 2 x 3/8" (Ø9.525 mm) 316 SS cylindrical alignment pins / shoulder bolts at
         (X = ±75.0, Z = 228.0 mm) passing straight through PortalMidClusters_ASA + 1" Al crossbar + integral
         anti-crush core, protruding 10.5 mm forward (Y = 18.0..28.5 mm) with 2.0 mm chamfered lead-in nose
         and 0-deg cylindrical engagement (zero axial wedging push-out!).
      3. LowerPitchBumpers_ASA: 2 x sculpted ASA leg-clamp compression bumper blocks at Z = 128.0 mm
         (Z = 116..140 mm) bearing flush against the flat lower pod back face at Y = 18.0 mm (cuts pitch
         lever-arm amplification from 2.14x -> 1.61x, dropping peak single-latch tension from 832 N -> ~500 N!).
      4. PodLatchBackingPlates_SS: 2 x 1/8" (3.2 mm) stainless/Al interior backing plates inside the pod's
         6 mm slanted ABS flanks behind the 4 x #10-24 POWERTEC 4002 latch through-bolts.
    """
    sq = p["al_tube_sq"]
    clr = p["print_clearance"]
    ang = leg_angle_deg(p)
    ang_rad = math.radians(ang)
    z_latch = 208.0
    x_leg_latch = leg_x_at_z(p, z_latch)

    # 1. LatchCatchBrackets_316SS (1/8" 316 SS L-angle + factory POWERTEC 4002 stamped SS catch plate)
    catch_parts = []
    for side in (-1, 1):
        s = float(side)
        # Back flange seated flush in Y = 14.3..17.5 mm pocket, spanning Z_local = -40..+26 mm (covers Z=174, 208, 228 bolts)
        bf_x0 = -11.0 if side > 0 else -4.0
        back_flange = Part.makeBox(15.0, 3.2, 66.0, App.Vector(bf_x0, 14.3, -40.0))
        # Forward flange at X_local = ±0.8..±4.0 mm (0.8 mm clear of pod flank at X_local=0!), Y = 14.3..36.0 mm, Z = -14..+14 mm
        ff_x0 = 0.8 if side > 0 else -4.0
        fwd_flange = Part.makeBox(3.2, 21.7, 28.0, App.Vector(ff_x0, 14.3, -14.0))
        # Factory POWERTEC 4002 stamped SS catch plate (2.5 mm thick) bolted on +X_local face at X_local = ±4.0 mm,
        # wrapping its rolled steel hook lip cleanly around the Ø4.0 mm wire loop at (X_local = ±7.2, Y = 20.0 mm, X = 5.2..9.2)!
        cp_base_x0 = 4.0 if side > 0 else -5.1
        cp_base = Part.makeBox(1.1, 16.0, 20.0, App.Vector(cp_base_x0, 22.3, -10.0))
        cp_hook_x0 = 4.0 if side > 0 else -11.8
        cp_hook = Part.makeBox(7.8, 3.0, 16.0, App.Vector(cp_hook_x0, 22.3, -8.0))
        cp_lip_x0 = 9.5 if side > 0 else -11.8
        cp_lip = Part.makeBox(2.3, 6.0, 16.0, App.Vector(cp_lip_x0, 19.3, -8.0))
        br = back_flange.fuse(fwd_flange).fuse(cp_base).fuse(cp_hook).fuse(cp_lip)
        br.rotate(App.Vector(0, 0, 0), App.Vector(0, 1, 0), -side * ang)
        br.translate(App.Vector(s * x_leg_latch, 0.0, z_latch))
        # Cut 3 x 1/4"-20 bolt holes at Z = 174, 208, 228 mm
        for zb in (174.0, 208.0, 228.0):
            xb = leg_x_at_z(p, zb)
            br = br.cut(Part.makeCylinder(3.45, 40.0, App.Vector(s * xb, 0.0, zb), App.Vector(0, 1, 0)))
        catch_parts.append(br)
    catch_brackets_ss = catch_parts[0].fuse(catch_parts[1])

    # 2. AlignmentPins_316SS (2 x 3/8" / Ø9.525 mm cylindrical 316 SS shoulder bolts at X = ±75.0, Z = 228.0 mm)
    pin_parts = []
    r_pin = 4.7625  # 3/8" = 9.525 mm OD
    for side in (-1, 1):
        xc = side * 75.0
        shank = Part.makeCylinder(r_pin, 46.5, App.Vector(xc, -20.0, 228.0), App.Vector(0, 1, 0))
        nose = Part.makeCone(r_pin, r_pin - 1.5, 2.0, App.Vector(xc, 26.5, 228.0), App.Vector(0, 1, 0))
        nut_rear = Part.makeCylinder(8.5, 8.0, App.Vector(xc, -26.5, 228.0), App.Vector(0, 1, 0))
        pin_parts.append(shank.fuse(nose).fuse(nut_rear))
    align_pins_ss = pin_parts[0].fuse(pin_parts[1])

    # 3. LowerPitchBumpers_ASA (2 x leg-clamp compression bumpers at Z = 128.0 mm, front pad flush at Y = 18.0 mm)
    z_bump = 128.0
    bump_h = 24.0
    leg_cut_w = sq + clr + 0.3
    y_b_min = -(sq / 2.0 + 5.5)  # -18.2 mm
    y_b_max = 18.0               # flush against flat lower pod back face (Y = 18.0 mm)!
    bumper_parts = []
    for side in (-1, 1):
        s = float(side)
        xb_leg = leg_x_at_z(p, z_bump)  # ~137.9 mm
        # Sleeve around canted 1" Al leg + inboard compression pad reaching |X| = 104 mm (inside pod R=16 perimeter fillet!)
        x_in = s * 104.0
        x_out = s * (xb_leg + sq / 2.0 + 5.5)
        x0, x1 = min(x_in, x_out), max(x_in, x_out)
        blk = Part.makeBox(x1 - x0, y_b_max - y_b_min, bump_h, App.Vector(x0, y_b_min, z_bump - bump_h / 2.0))
        try:
            sh_e = _sharp_edges(blk, 25.0)
            for rf in (3.0, 2.5, 2.0):
                try:
                    cand = blk.makeFillet(rf, sh_e)
                    if cand.isValid():
                        blk = cand
                        break
                except Exception:
                    continue
        except Exception:
            pass
        # Cut canted 1" Al leg pocket + 1/4"-20 through-bolt at Z = 128.0 mm
        lc = Part.makeBox(leg_cut_w, leg_cut_w, 60.0, App.Vector(-leg_cut_w / 2.0, -leg_cut_w / 2.0, -30.0))
        lc.rotate(App.Vector(0, 0, 0), App.Vector(0, 1, 0), -side * ang)
        lc.translate(App.Vector(s * xb_leg, 0.0, z_bump))
        blk = blk.cut(lc).cut(Part.makeCylinder(3.45, 60.0, App.Vector(s * xb_leg, -30.0, z_bump), App.Vector(0, 1, 0)))
        bumper_parts.append(blk)
    lower_bumpers_asa = bumper_parts[0].fuse(bumper_parts[1])

    # 4. PodLatchBackingPlates_SS (2 x 1/8" interior backing strips behind 4 x #10-24 latch bolts inside 6 mm pod flanks)
    y_base_mid = 54.0 + 23.8
    bp_parts = []
    for side in (-1, 1):
        s = float(side)
        # Inner face of 6 mm slanted ABS flank is at X_local = -6.0 (side>0) or +6.0 (side<0)
        bx0 = -9.2 if side > 0 else 6.0
        bp = Part.makeBox(3.2, 46.0, 30.0, App.Vector(bx0, y_base_mid - 23.0, -15.0))
        for dy in (-16.0, 16.0):
            for dt in (-10.0, 10.0):
                bp = bp.cut(Part.makeCylinder(2.6, 12.0, App.Vector(bx0 - 4.0, y_base_mid + dy, dt), App.Vector(1, 0, 0)))
        bp.rotate(App.Vector(0, 0, 0), App.Vector(0, 1, 0), -side * ang)
        bp.translate(App.Vector(s * x_leg_latch, 0.0, z_latch))
        bp_parts.append(bp)
    pod_backing_ss = bp_parts[0].fuse(bp_parts[1])

    return catch_brackets_ss, align_pins_ss, lower_bumpers_asa, pod_backing_ss


def build_altube_anticrush_blocks(p):
    """
    13 x Drop-In ASA Anti-Crush Spacer Blocks (21.4 x 21.4 x 24 mm, Ø6.9 mm 1/4"-20 hole) for all non-blind 1/16" Al tube joints:
      - 2 x lower pitch bumper blocks at Z = 128 mm x 2 canted legs (inside LowerPitchBumpers_ASA)
      - 8 x mid-leg + shroud pass-through blocks at Z = (174, 208, 228, 325 mm) x 2 canted legs
      - 2 x rear skid blocks at (X = ±165, Y = 28 mm) (inside AnchorFeet_ASA)
      - 2 x front tie-bar blocks at (X = ±131, Y = 127.3 mm) (inside FrontCornerBrackets_ASA)
      - 1 x crossbar center block at (X = 0, Z = 228 mm) (inside CrownThrustRoller_CenterClevis_ASA)
    """
    w = CRUSH_PLUG_W
    bl = 24.0
    z_mid = 8.0 + p["al_tube_sq"] / 2.0  # 20.7 mm
    x_bot = p["leg_x_bot"]
    ang = leg_angle_deg(p)
    blocks = []

    # 10 x canted leg pass-through crush blocks (Z = 128, 174, 208, 228, 325 mm, Ø6.9 mm for 1/4"-20!)
    for side in (-1, 1):
        for zb in (128.0, 174.0, 208.0, 228.0, 325.0):
            xb = side * leg_x_at_z(p, zb)
            blk = Part.makeBox(w, w, bl, App.Vector(-w / 2.0, -w / 2.0, -bl / 2.0))
            blk = blk.cut(Part.makeCylinder(3.45, w + 4.0, App.Vector(0.0, -(w + 4.0) / 2.0, 0.0), App.Vector(0, 1, 0)))
            blk.rotate(App.Vector(0, 0, 0), App.Vector(0, 1, 0), -side * ang)
            blk.translate(App.Vector(xb, 0.0, zb))
            blocks.append(blk)

        # 2 x rear skid blocks (Y = 28.0 mm, 1/4"-20 bolt along X)
        sk_blk = Part.makeBox(w, bl, w, App.Vector(side * x_bot - w / 2.0, 28.0 - bl / 2.0, z_mid - w / 2.0))
        sk_blk = sk_blk.cut(Part.makeCylinder(3.45, w + 4.0, App.Vector(side * x_bot - (w + 4.0) / 2.0, 28.0, z_mid), App.Vector(1, 0, 0)))
        blocks.append(sk_blk)

        # 2 x front tie-bar blocks (|X| = 131.0 mm, Y = 127.3 mm, 1/4"-20 bolt along Y)
        tie_blk = Part.makeBox(bl, w, w, App.Vector(side * (x_bot - 34.0) - bl / 2.0, 140.0 - p["al_tube_sq"] / 2.0 - w / 2.0, z_mid - w / 2.0))
        tie_blk = tie_blk.cut(Part.makeCylinder(3.45, w + 4.0, App.Vector(side * (x_bot - 34.0), 140.0 - p["al_tube_sq"] / 2.0 - (w + 4.0) / 2.0, z_mid), App.Vector(0, 1, 0)))
        blocks.append(tie_blk)

    # 1 x crossbar center anti-crush block (X = 0, Y = 0, Z = 228.0 mm, 1/4"-20 bolt along Y for CrownThrustRoller_CenterClevis_ASA!)
    cb_blk = Part.makeBox(bl, w, w, App.Vector(-bl / 2.0, -w / 2.0, 228.0 - w / 2.0))
    cb_blk = cb_blk.cut(Part.makeCylinder(3.45, w + 4.0, App.Vector(0.0, -(w + 4.0) / 2.0, 228.0), App.Vector(0, 1, 0)))
    blocks.append(cb_blk)

    res = blocks[0]
    for b_i in blocks[1:]:
        res = res.fuse(b_i)
    return res


# =============================================================================
# 7. DOCUMENT ASSEMBLY
# =============================================================================
def add_part(doc, group, name, shape, transparency=0):
    obj = doc.addObject("Part::Feature", name)
    obj.Shape = shape
    group.addObject(obj)
    if transparency and getattr(App, "GuiUp", False) and hasattr(obj, "ViewObject") and obj.ViewObject:
        obj.ViewObject.Transparency = int(transparency)
    return obj


def build_all():
    doc = App.newDocument("pool_cover_reel_drive_v6_crown")

    print("[1/5] Creating v6 (Steel-Backed Structural Docking & Reaction Load Path) Params...")
    ss = create_params_spreadsheet(doc)
    p = get_p(ss)
    print(f"      Trapezoid leg cant = {leg_angle_deg(p):.2f} deg (X_bot=±{p['leg_x_bot']:.0f} -> X_top=±{p['leg_x_top']:.0f} mm)")

    grp_outdoor = doc.addObject("App::DocumentObjectGroup", "Outdoor_Frame_and_CrownGear_ASA")
    grp_pod = doc.addObject("App::DocumentObjectGroup", "Indoor_Vertical_Pod_ABS")
    grp_cots = doc.addObject("App::DocumentObjectGroup", "COTS_Reference")

    print("[2/5] Building Outboard-Teeth 55T ASA Crown Gear, Factory Wheel Stub Adapter & 11T Spur Pinion...")
    crown = build_crown_gear(p)
    washer = build_thrust_washer(p)
    wheel_stub = build_factory_wheel_stub_adapter(p)
    factory_wheel = build_factory_vingli_handwheel_cots(p)
    pinion = build_spur_pinion(p)

    add_part(doc, grp_outdoor, "CrownGear_55T_ASA", crown, transparency=45)
    add_part(doc, grp_outdoor, "ThrustWasher_PTFE_or_ASA", washer)
    add_part(doc, grp_outdoor, "FactoryWheelStubAdapter_ASA", wheel_stub, transparency=45)
    add_part(doc, grp_cots, "VINGLI_FactoryHandwheel_12p5in", factory_wheel)
    add_part(doc, grp_pod, "Pinion_11T_Spur_ABS", pinion)

    print("[3/5] Building Monolithic Sculpted Circular-Arc Drive Pod + Bolted Motor Cradle Hatch + Electronics Cartridge (ABS)...")
    tub = build_v3_drive_pod_tub(p)
    motor_hatch = build_v5_motor_cradle_hatch(p)
    cartridge = build_v5_electronics_cartridge(p)
    cart_door = build_v5_electronics_cartridge_door(p)

    add_part(doc, grp_pod, "DrivePod_Tub_Arc_ABS", tub, transparency=45)
    add_part(doc, grp_pod, "MotorCradle_Hatch_ABS", motor_hatch, transparency=45)
    add_part(doc, grp_pod, "ElectronicsCartridge_ABS", cartridge, transparency=45)
    add_part(doc, grp_pod, "ElectronicsCartridge_Door_ABS", cart_door, transparency=45)

    reel_tube, plastic_end = build_reel_tube_and_plastic_end(p)
    motor = build_vertical_my1016z_motor(p)
    bearing = build_6004_bearing_top(p)
    md20a, atom, buck, wagos, fuse, rocker, battery = build_v3_electronics_and_battery(p)
    latches = build_horizontal_4002_latches(p)

    add_part(doc, grp_cots, "ReelShaft_3in_VINGLI_Tube", reel_tube)
    add_part(doc, grp_cots, "ReelShaft_1p5in_PlasticEndStub", plastic_end)
    add_part(doc, grp_cots, "MY1016Z_Gearmotor_Vertical", motor)
    add_part(doc, grp_cots, "Bearing_6004_2RS", bearing)
    add_part(doc, grp_cots, "Cytron_MD20A", md20a)
    add_part(doc, grp_cots, "M5Stack_ATOM_Lite", atom)
    add_part(doc, grp_cots, "DFR0831_5V_Buck", buck)
    add_part(doc, grp_cots, "WAGO_221_413_x2", wagos)
    add_part(doc, grp_cots, "FuseHolder_30A_ATC", fuse)
    add_part(doc, grp_cots, "RockerSwitch_FWD_OFF_REV", rocker)
    add_part(doc, grp_cots, "Ridgid_18V_Battery_and_Adapter", battery)
    add_part(doc, grp_cots, "Powertec_4002_HorizontalLatches_x2", latches)

    print("[4/5] Building Trapezoidal 1in Sq Al Portal Frame, Extruded Slide Guides, Thrust Roller & Safety Shrouds...")
    al_frame = build_portal_al_frame(p)
    anchor_feet = build_anchor_feet(p)
    front_corners = build_front_corner_brackets(p)
    top_block, top_bushing = build_top_bushing_block(p)
    crossbar_al, center_clevis_asa, mid_clusters_asa, roller_cots, roller_shroud_cut = build_crown_thrust_roller(p)
    catch_brackets_ss, align_pins_ss, lower_bumpers_asa, pod_backing_ss = build_v6_steel_docking_hardware(p)
    crush_blocks_asa = build_altube_anticrush_blocks(p)
    crown_shroud = build_crown_gear_shroud(p).cut(tub).cut(roller_shroud_cut).cut(top_block)
    pinion_shroud = build_pinion_shroud(p).cut(tub)

    add_part(doc, grp_outdoor, "PortalFrame_Trapezoid_1in_Al", al_frame)
    add_part(doc, grp_outdoor, "CrownThrustCrossbar_1in_Al", crossbar_al)
    add_part(doc, grp_outdoor, "AnchorFeet_ASA", anchor_feet, transparency=45)
    add_part(doc, grp_outdoor, "FrontCornerBrackets_ASA", front_corners, transparency=45)
    add_part(doc, grp_outdoor, "TopBushingBlock_1p5in_ASA", top_block, transparency=45)
    add_part(doc, grp_outdoor, "TopBushing_Sleeve_1p5in", top_bushing)
    add_part(doc, grp_outdoor, "CrownThrustRoller_CenterClevis_ASA", center_clevis_asa, transparency=45)
    add_part(doc, grp_outdoor, "PortalMidClusters_ASA", mid_clusters_asa, transparency=45)
    add_part(doc, grp_outdoor, "LowerPitchBumpers_ASA", lower_bumpers_asa, transparency=45)
    add_part(doc, grp_outdoor, "LatchCatchBrackets_316SS", catch_brackets_ss)
    add_part(doc, grp_outdoor, "AlignmentPins_316SS", align_pins_ss)
    add_part(doc, grp_outdoor, "AlTube_AntiCrushBlocks_ASA", crush_blocks_asa)
    add_part(doc, grp_pod, "PodLatchBackingPlates_SS", pod_backing_ss)
    add_part(doc, grp_cots, "CrownThrustRoller_608_2RS_x2", roller_cots)
    add_part(doc, grp_outdoor, "CrownGearShroud_ASA", crown_shroud, transparency=45)
    add_part(doc, grp_pod, "PinionShroud_ABS", pinion_shroud, transparency=45)

    doc.recompute()
    doc.saveAs(DOC_PATH)
    print(f"[5/5] Saved v6 Steel-Backed Structural Docking assembly to {DOC_PATH}")


if __name__ == "__main__":
    build_all()
