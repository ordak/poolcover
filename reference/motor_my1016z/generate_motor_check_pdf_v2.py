#!/usr/bin/env python3
"""
Generate a 1:1 scale printable US Letter PDF template (v2) calibrated directly
from the physical MY1016Z 24V 250W 75 RPM motor photos:
  - Barrel OD = Ø102.1 mm (from 12-5/8" tape circumference)
  - Oil seal = 20 x 30 mm (used as 1:1 faceplate-plane calibration)
  - Raised cast boss around oil seal = Ø46.0 mm
  - 4 cast perimeter mounting lugs (L1..L4) extracted from top-down photo
  - Shaft-to-barrel offset ~40.5 mm

Output: /trunk/poolcover/motor_docs/MY1016Z_1to1_hole_pattern_check_v2.pdf
"""

import math
import cairo

MM_TO_PT = 72.0 / 25.4
PAGE_W_MM = 215.9   # US Letter 8.5 in
PAGE_H_MM = 279.4   # US Letter 11.0 in
PRINTER_SCALE_COMP = 100.0 / 97.0  # Compensates for 97% printer scaling (100 mm bar printed as 97 mm)
OUT_PATH = "/trunk/poolcover/motor_docs/MY1016Z_1to1_hole_pattern_check_v2.pdf"

# Exact caliper-verified isosceles trapezoid coordinates in canonical TOP-DOWN frame:
#   Looking TOP-DOWN onto gearbox faceplate (output shaft pointing UP toward viewer)
#   Origin (0, 0) = Output Shaft Center
#   -X = direction toward Motor Barrel Center (-41.5, 0)
#   +Y = UP on page (matches standard right-handed XY)
#   Verified from caliper inside-wall measurements (+ 6.78 mm hole ID):
#     L1-L4 = 94.18 mm, L2-L3 = 73.94 mm, L1-L2 = L3-L4 = 30.48 mm, L1-L3 = L2-L4 = 88.78 mm
BARREL_OFFSET_MM = 41.5
BARREL_OD_MM = 102.1
LUG_HOLE_ID_MM = 6.78
LUGS = [
    ("L1", +10.92, +47.09),
    ("L2", +39.67, +36.97),
    ("L3", +39.67, -36.97),
    ("L4", +12.81, -46.43),  # shifted +2.0 mm straight toward L3 per concentric-ring check!
]


def draw_text(ctx, x, y, text, size_mm=3.2, bold=False, color=(0.1, 0.1, 0.1), align="left", rotate_deg=0.0):
    ctx.save()
    ctx.set_source_rgb(*color)
    weight = cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL
    ctx.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, weight)
    ctx.set_font_size(size_mm)
    ext = ctx.text_extents(text)
    ctx.translate(x, y)
    if rotate_deg:
        ctx.rotate(math.radians(rotate_deg))
    if align == "center":
        dx = -ext.width / 2.0 - ext.x_bearing
    elif align == "right":
        dx = -ext.width - ext.x_bearing
    else:
        dx = 0.0
    ctx.move_to(dx, 0.0)
    ctx.show_text(text)
    ctx.restore()


def draw_crosshair(ctx, cx, cy, r_mm, color=(0.0, 0.0, 0.0), lw=0.2):
    ctx.save()
    ctx.set_source_rgb(*color)
    ctx.set_line_width(lw)
    ctx.new_path()
    ctx.move_to(cx - r_mm, cy)
    ctx.line_to(cx + r_mm, cy)
    ctx.move_to(cx, cy - r_mm)
    ctx.line_to(cx, cy + r_mm)
    ctx.stroke()
    ctx.restore()


def main():
    surf = cairo.PDFSurface(OUT_PATH, PAGE_W_MM * MM_TO_PT, PAGE_H_MM * MM_TO_PT)
    ctx = cairo.Context(surf)
    # Apply exact 100/97 (103.09%) printer-scale compensation centered on the US Letter page
    ctx.scale(MM_TO_PT, MM_TO_PT)
    ctx.set_source_rgb(1, 1, 1)
    ctx.paint()
    ctx.translate(PAGE_W_MM / 2.0, PAGE_H_MM / 2.0)
    ctx.scale(PRINTER_SCALE_COMP, PRINTER_SCALE_COMP)
    ctx.translate(-PAGE_W_MM / 2.0, -PAGE_H_MM / 2.0)

    # Border (12 mm margin so even after 103.09% scaling it stays cleanly inside printable area)
    ctx.set_source_rgb(0.75, 0.75, 0.75)
    ctx.set_line_width(0.25)
    ctx.new_path()
    ctx.rectangle(12.0, 12.0, PAGE_W_MM - 24.0, PAGE_H_MM - 24.0)
    ctx.stroke()

    # Title block
    draw_text(ctx, 16.0, 20.0, "MY1016Z REAL MOTOR (v3) — CALIPER-VERIFIED 4-LUG TEMPLATE (TOP-DOWN)", size_mm=4.1, bold=True)
    draw_text(ctx, 16.0, 25.5, "Pre-compensated 103.09% (100/97) for your printer | View: TOP-DOWN onto gearbox faceplate (shaft pointing UP toward you)", size_mm=2.55, color=(0.75, 0.1, 0.1), bold=True)
    draw_text(ctx, 16.0, 30.0, "Exact caliper trapezoid: L1-L4=94.18, L2-L3=73.94, L1-L2=L3-L4=30.48, diag=88.78 mm (Ø6.78 mm holes), Ø32 seal, Ø49 boss.", size_mm=2.45, color=(0.25, 0.25, 0.25))

    # =========================================================================
    # 1. HORIZONTAL SCALE VERIFICATION BARS (100.0 mm + 3.000 in)
    # =========================================================================
    bx0, by0 = 16.0, 40.0
    ctx.set_source_rgb(0.05, 0.05, 0.05)
    ctx.set_line_width(0.35)
    ctx.new_path()
    ctx.move_to(bx0, by0)
    ctx.line_to(bx0 + 100.0, by0)
    ctx.stroke()
    for mm in range(0, 101, 5):
        h = 4.0 if mm % 10 == 0 else 2.2
        ctx.set_line_width(0.35 if mm in (0, 50, 100) else 0.22)
        ctx.new_path()
        ctx.move_to(bx0 + mm, by0 - h)
        ctx.line_to(bx0 + mm, by0 + 1.2)
        ctx.stroke()
        if mm % 20 == 0:
            draw_text(ctx, bx0 + mm, by0 + 4.2, f"{mm}", size_mm=2.4, align="center")
    draw_text(ctx, bx0 + 50.0, by0 - 5.0, "X-AXIS SCALE CHECK: 100.0 mm EXACT", size_mm=2.6, bold=True, align="center")

    ix0, iy0 = 128.0, 40.0
    in3_mm = 3.0 * 25.4
    ctx.set_source_rgb(0.1, 0.3, 0.6)
    ctx.set_line_width(0.35)
    ctx.new_path()
    ctx.move_to(ix0, iy0)
    ctx.line_to(ix0 + in3_mm, iy0)
    ctx.stroke()
    for q in range(0, 13):
        xmm = q * 6.35
        h = 4.0 if q % 4 == 0 else (2.8 if q % 2 == 0 else 1.8)
        ctx.set_line_width(0.35 if q % 4 == 0 else 0.22)
        ctx.new_path()
        ctx.move_to(ix0 + xmm, iy0 - h)
        ctx.line_to(ix0 + xmm, iy0 + 1.2)
        ctx.stroke()
        if q % 4 == 0:
            draw_text(ctx, ix0 + xmm, iy0 + 4.2, f'{q // 4}"', size_mm=2.4, align="center", color=(0.1, 0.3, 0.6))
    draw_text(ctx, ix0 + in3_mm / 2.0, iy0 - 5.0, 'IMPERIAL CHECK: 3.000" (76.2 mm)', size_mm=2.6, bold=True, align="center", color=(0.1, 0.3, 0.6))

    # =========================================================================
    # 2. VERTICAL SCALE VERIFICATION BAR (100.0 mm)
    # =========================================================================
    vx0, vy0 = 196.0, 82.0
    ctx.set_source_rgb(0.05, 0.05, 0.05)
    ctx.set_line_width(0.35)
    ctx.new_path()
    ctx.move_to(vx0, vy0)
    ctx.line_to(vx0, vy0 + 100.0)
    ctx.stroke()
    for mm in range(0, 101, 5):
        w = 4.0 if mm % 10 == 0 else 2.2
        ctx.set_line_width(0.35 if mm in (0, 50, 100) else 0.22)
        ctx.new_path()
        ctx.move_to(vx0 - w, vy0 + mm)
        ctx.line_to(vx0 + 1.2, vy0 + mm)
        ctx.stroke()
        if mm % 20 == 0:
            draw_text(ctx, vx0 - 5.2, vy0 + mm + 0.9, f"{mm}", size_mm=2.3, align="right")
    draw_text(ctx, vx0 + 4.5, vy0 + 50.0, "Y-AXIS SCALE CHECK: 100.0 mm EXACT", size_mm=2.6, bold=True, align="center", rotate_deg=-90.0)

    # =========================================================================
    # 3. MAIN 1:1 FACEPLATE + 4-LUG TEMPLATE
    #    Origin (0, 0) = Shaft Center at (cx, cy) = (126.0, 134.0)
    # =========================================================================
    cx, cy = 126.0, 134.0

    # 10 mm reference grid: X = [-100, +60], Y = [-70, +70]
    gx_min, gx_max = -100, 60
    gy_min, gy_max = -70, 70
    ctx.save()
    for gx in range(gx_min, gx_max + 1, 10):
        ctx.set_source_rgb(0.86, 0.89, 0.93) if gx != 0 else ctx.set_source_rgb(0.45, 0.45, 0.45)
        ctx.set_line_width(0.18 if gx != 0 else 0.30)
        ctx.new_path()
        ctx.move_to(cx + gx, cy + gy_min)
        ctx.line_to(cx + gx, cy + gy_max)
        ctx.stroke()
        if gx % 20 == 0 and gx != 0:
            draw_text(ctx, cx + gx, cy + gy_max + 3.5, f"{gx:+d}", size_mm=2.1, align="center", color=(0.4, 0.4, 0.4))
    for gy in range(gy_min, gy_max + 1, 10):
        ctx.set_source_rgb(0.86, 0.89, 0.93) if gy != 0 else ctx.set_source_rgb(0.45, 0.45, 0.45)
        ctx.set_line_width(0.18 if gy != 0 else 0.30)
        ctx.new_path()
        ctx.move_to(cx + gx_min, cy + gy)
        ctx.line_to(cx + gx_max, cy + gy)
        ctx.stroke()
        if gy % 20 == 0 and gy != 0:
            draw_text(ctx, cx + gx_min - 1.5, cy + gy + 0.8, f"{-gy:+d}", size_mm=2.1, align="right", color=(0.4, 0.4, 0.4))
    ctx.restore()
    draw_text(ctx, cx - 20.0, cy + gy_min - 2.5, "10 mm Grid (Origin = Output Shaft Center; Barrel Center on -X axis)", size_mm=2.4, align="center", color=(0.35, 0.35, 0.35))

    # Pod Internal Bulkhead outline (84 x 102 mm)
    ctx.save()
    ctx.set_source_rgb(0.55, 0.55, 0.60)
    ctx.set_line_width(0.30)
    ctx.set_dash([3.0, 2.0])
    ctx.new_path()
    ctx.rectangle(cx - 42.0, cy - 51.4, 84.0, 102.0)
    ctx.stroke()
    ctx.restore()
    draw_text(ctx, cx + 41.0, cy - 53.0, "Pod Bulkhead (84 x 102 mm)", size_mm=2.2, align="right", color=(0.45, 0.45, 0.50))

    # Motor Barrel (Ø102.1 mm, R = 51.05 mm) centered at X = -40.5 mm
    bx = cx - BARREL_OFFSET_MM
    ctx.save()
    ctx.set_source_rgb(0.15, 0.45, 0.75)
    ctx.set_line_width(0.45)
    ctx.set_dash([4.0, 2.0])
    ctx.new_path()
    ctx.arc(bx, cy, BARREL_OD_MM / 2.0, 0, 2 * math.pi)
    ctx.stroke()
    ctx.restore()
    draw_crosshair(ctx, bx, cy, 5.0, color=(0.15, 0.45, 0.75), lw=0.35)
    draw_text(ctx, bx, cy - 53.0, f"Motor Barrel Ø{BARREL_OD_MM:.1f} mm (offset -{BARREL_OFFSET_MM:.1f})", size_mm=2.4, bold=True, align="center", color=(0.15, 0.45, 0.75))
    draw_text(ctx, bx, cy + 8.0, "Barrel Center", size_mm=2.1, align="center", color=(0.15, 0.45, 0.75))
    draw_text(ctx, bx, cy + 11.0, f"(-{BARREL_OFFSET_MM:.1f}, 0)", size_mm=2.1, align="center", color=(0.15, 0.45, 0.75))

    # Raised Cast Boss around oil seal (Ø48.7 mm -> recommended pod bore Ø52.0 mm!)
    ctx.save()
    ctx.set_source_rgb(0.2, 0.55, 0.25)
    ctx.set_line_width(0.42)
    ctx.new_path()
    ctx.arc(cx, cy, 24.35, 0, 2 * math.pi)  # Ø48.7 mm cast boss
    ctx.stroke()
    ctx.set_source_rgb(0.55, 0.25, 0.65)
    ctx.set_line_width(0.32)
    ctx.set_dash([1.8, 1.5])
    ctx.new_path()
    ctx.arc(cx, cy, 26.0, 0, 2 * math.pi)  # Ø52.0 mm pod clearance bore
    ctx.stroke()
    ctx.restore()
    draw_text(ctx, cx - 18.0, cy - 27.5, "Cast Boss Ø49 / Pod Bore Ø52", size_mm=2.2, align="center", color=(0.2, 0.55, 0.25))

    # Oil Seal OD (Ø32.0 mm)
    ctx.save()
    ctx.set_source_rgb(0.35, 0.35, 0.35)
    ctx.set_line_width(0.35)
    ctx.new_path()
    ctx.arc(cx, cy, 16.0, 0, 2 * math.pi)
    ctx.stroke()
    ctx.restore()

    # Output Shaft (Ø17.0 mm)
    ctx.save()
    ctx.set_source_rgb(0.0, 0.0, 0.0)
    ctx.set_line_width(0.55)
    ctx.new_path()
    ctx.arc(cx, cy, 8.5, 0, 2 * math.pi)
    ctx.stroke()
    ctx.restore()
    draw_crosshair(ctx, cx, cy, 11.0, color=(0.0, 0.0, 0.0), lw=0.25)
    draw_text(ctx, cx + 10.5, cy + 1.0, "Ø17 Shaft", size_mm=2.3, bold=True)
    draw_text(ctx, cx + 10.5, cy + 4.2, "Ø32 Seal", size_mm=2.1, color=(0.35, 0.35, 0.35))

    # 4 Cast Perimeter Mounting Lugs (L1..L4)
    # Note: CAD +Y is UP, Cairo +Y is DOWN, so cairo_y = cy - ym!
    ctx.save()
    ctx.set_source_rgb(0.85, 0.12, 0.12)
    ctx.set_line_width(0.25)
    ctx.set_dash([2.0, 2.0])
    ctx.new_path()
    for idx, (_, xm, ym) in enumerate(LUGS):
        px, py = cx + xm, cy - ym
        if idx == 0:
            ctx.move_to(px, py)
        else:
            ctx.line_to(px, py)
    ctx.close_path()
    ctx.stroke()
    ctx.restore()

    for name, xm, ym in LUGS:
        px, py = cx + xm, cy - ym
        r_bore = LUG_HOLE_ID_MM / 2.0  # 3.39 mm

        # Outer cast lug rim (~Ø14 mm, r = 7.0 mm) + outward +1/+2/+3 mm reference rings (light gray)
        ctx.save()
        ctx.set_source_rgb(0.70, 0.70, 0.70)
        ctx.set_line_width(0.18)
        ctx.set_dash([1.2, 1.0])
        ctx.new_path()
        ctx.arc(px, py, 7.0, 0, 2 * math.pi)
        ctx.stroke()
        ctx.set_dash([])
        ctx.set_source_rgb(0.80, 0.80, 0.85)
        ctx.set_line_width(0.15)
        for dr in (1.0, 2.0, 3.0):
            ctx.new_path()
            ctx.arc(px, py, r_bore + dr, 0, 2 * math.pi)
            ctx.stroke()

        # Actual borehole (Ø6.78 mm, r = 3.39 mm) — bold red
        ctx.set_source_rgb(0.85, 0.08, 0.08)
        ctx.set_line_width(0.45)
        ctx.new_path()
        ctx.arc(px, py, r_bore, 0, 2 * math.pi)
        ctx.stroke()

        # 3 concentric inset rings (-1 mm, -2 mm, -3 mm from borehole wall)
        inset_styles = [
            (1.0, (0.10, 0.45, 0.85), 0.28),  # -1 mm (r = 2.39 mm) blue
            (2.0, (0.10, 0.60, 0.25), 0.25),  # -2 mm (r = 1.39 mm) green
            (3.0, (0.10, 0.10, 0.10), 0.22),  # -3 mm (r = 0.39 mm) black bullseye
        ]
        for inset_mm, col, lw in inset_styles:
            r_in = r_bore - inset_mm
            if r_in > 0.05:
                ctx.set_source_rgb(*col)
                ctx.set_line_width(lw)
                ctx.new_path()
                ctx.arc(px, py, r_in, 0, 2 * math.pi)
                ctx.stroke()
        ctx.restore()

        draw_crosshair(ctx, px, py, 7.8, color=(0.85, 0.08, 0.08), lw=0.16)
        lbl_x = px + 9.0 if xm > 20 else px + 8.0
        lbl_y = py - 2.0 if ym > 0 else py + 4.5
        draw_text(ctx, lbl_x, lbl_y, f"{name} ({xm:+.1f}, {ym:+.1f})", size_mm=2.2, bold=True, color=(0.82, 0.08, 0.08))

    # =========================================================================
    # 4. BOTTOM CHECKLIST & CORRECTION NOTES
    # =========================================================================
    ny = 216.0
    ctx.set_source_rgb(0.75, 0.75, 0.75)
    ctx.set_line_width(0.25)
    ctx.new_path()
    ctx.move_to(16.0, ny - 5.0)
    ctx.line_to(PAGE_W_MM - 16.0, ny - 5.0)
    ctx.stroke()

    draw_text(ctx, 16.0, ny, "HOW TO CHECK (5 SECONDS):", size_mm=2.9, bold=True)
    draw_text(ctx, 16.0, ny + 5.0, "1. Cut out the Ø17 mm shaft circle (or Ø30 mm oil seal circle) and slide the sheet down onto the gearbox faceplate.", size_mm=2.5)
    draw_text(ctx, 16.0, ny + 9.5, "2. Align the motor barrel with the blue Ø102.1 mm dashed circle on the left (-X).", size_mm=2.5)
    draw_text(ctx, 16.0, ny + 14.0, "3. Target rings around each bore: RED = Ø6.78 mm bore | BLUE = -1 mm | GREEN = -2 mm | BLACK = -3 mm | GRAY = +1/+2/+3 mm outward.", size_mm=2.4, bold=True, color=(0.15, 0.15, 0.15))

    draw_text(ctx, 16.0, ny + 22.0, "L1 (+10.9, +47.1):  [ ] Spot-on   or  shift X by _____ mm      Are L1-L4 threaded M8 or smooth Ø6.8 through-holes?", size_mm=2.4)
    draw_text(ctx, 16.0, ny + 27.0, "L2 (+39.7, +37.0):  [ ] Spot-on                                Do the 4 lug faces sit FLUSH with or BELOW the raised racetrack cover?", size_mm=2.4)
    draw_text(ctx, 16.0, ny + 32.0, "L3 (+39.7, -37.0):  [ ] Spot-on                                If recessed, how many mm taller is the racetrack cover? _____ mm", size_mm=2.4)
    draw_text(ctx, 16.0, ny + 37.0, "L4 (+10.9, -47.1):  [ ] Spot-on                                Shaft OD / Len / Keyway: _____ / _____ / _____ mm", size_mm=2.4)

    surf.show_page()
    surf.finish()
    print(f"Wrote v2 1:1 printable PDF to {OUT_PATH}")


if __name__ == "__main__":
    main()
