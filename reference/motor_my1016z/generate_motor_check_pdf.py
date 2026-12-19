#!/usr/bin/env python3
"""
Generate a 1:1 scale printable US Letter PDF template to verify the physical
MY1016Z 24V 250W 75 RPM wheelchair gearmotor against the FreeCAD v3.7 CAD model.

Output: /trunk/poolcover/motor_docs/MY1016Z_1to1_hole_pattern_check.pdf
"""

import math
import cairo

MM_TO_PT = 72.0 / 25.4
PAGE_W_MM = 215.9   # US Letter 8.5 in
PAGE_H_MM = 279.4   # US Letter 11.0 in
OUT_PATH = "/trunk/poolcover/motor_docs/MY1016Z_1to1_hole_pattern_check.pdf"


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
    ctx.move_to(cx - r_mm, cy)
    ctx.line_to(cx + r_mm, cy)
    ctx.move_to(cx, cy - r_mm)
    ctx.line_to(cx, cy + r_mm)
    ctx.stroke()
    ctx.restore()


def main():
    surf = cairo.PDFSurface(OUT_PATH, PAGE_W_MM * MM_TO_PT, PAGE_H_MM * MM_TO_PT)
    ctx = cairo.Context(surf)
    # Work directly in exact millimeters (origin at top-left, +X right, +Y down)
    ctx.scale(MM_TO_PT, MM_TO_PT)

    # White background
    ctx.set_source_rgb(1, 1, 1)
    ctx.paint()

    # Outer border (10 mm margin)
    ctx.set_source_rgb(0.75, 0.75, 0.75)
    ctx.set_line_width(0.25)
    ctx.rectangle(10.0, 10.0, PAGE_W_MM - 20.0, PAGE_H_MM - 20.0)
    ctx.stroke()

    # Title block
    draw_text(ctx, 16.0, 20.0, "MY1016Z (24V 250W 75 RPM) — 1:1 HOLE PATTERN & FOOTPRINT CHECK", size_mm=4.4, bold=True)
    draw_text(ctx, 16.0, 25.5, "Print at 100% / Actual Size (NO scaling / NO Fit-to-Page). Verify BOTH X & Y 100.0 mm bars with calipers before checking motor!", size_mm=2.7, color=(0.75, 0.1, 0.1), bold=True)
    draw_text(ctx, 16.0, 30.0, "Source CAD: /trunk/poolcover/v3/build_v3_crown_drive.py  |  Tip: Cut out the Ø17 mm shaft circle and slide this sheet straight over the motor shaft.", size_mm=2.5, color=(0.25, 0.25, 0.25))

    # =========================================================================
    # 1. HORIZONTAL SCALE VERIFICATION BARS (100.0 mm + 4.000 in)
    # =========================================================================
    bx0, by0 = 16.0, 40.0
    ctx.set_source_rgb(0.05, 0.05, 0.05)
    ctx.set_line_width(0.35)
    ctx.move_to(bx0, by0)
    ctx.line_to(bx0 + 100.0, by0)
    ctx.stroke()
    for mm in range(0, 101, 5):
        h = 4.0 if mm % 10 == 0 else 2.2
        ctx.set_line_width(0.35 if mm in (0, 50, 100) else 0.22)
        ctx.move_to(bx0 + mm, by0 - h)
        ctx.line_to(bx0 + mm, by0 + 1.2)
        ctx.stroke()
        if mm % 20 == 0:
            draw_text(ctx, bx0 + mm, by0 + 4.2, f"{mm}", size_mm=2.4, align="center")
    draw_text(ctx, bx0 + 50.0, by0 - 5.0, "X-AXIS SCALE CHECK: 100.0 mm EXACT", size_mm=2.6, bold=True, align="center")

    # Imperial 3.000 in (76.2 mm) bar beside it
    ix0, iy0 = 128.0, 40.0
    in3_mm = 3.0 * 25.4  # 76.2 mm
    ctx.set_source_rgb(0.1, 0.3, 0.6)
    ctx.set_line_width(0.35)
    ctx.move_to(ix0, iy0)
    ctx.line_to(ix0 + in3_mm, iy0)
    ctx.stroke()
    for q in range(0, 13):  # 1/4" ticks
        xmm = q * 6.35
        h = 4.0 if q % 4 == 0 else (2.8 if q % 2 == 0 else 1.8)
        ctx.set_line_width(0.35 if q % 4 == 0 else 0.22)
        ctx.move_to(ix0 + xmm, iy0 - h)
        ctx.line_to(ix0 + xmm, iy0 + 1.2)
        ctx.stroke()
        if q % 4 == 0:
            draw_text(ctx, ix0 + xmm, iy0 + 4.2, f'{q // 4}"', size_mm=2.4, align="center", color=(0.1, 0.3, 0.6))
    draw_text(ctx, ix0 + in3_mm / 2.0, iy0 - 5.0, 'IMPERIAL CHECK: 3.000" (76.2 mm)', size_mm=2.6, bold=True, align="center", color=(0.1, 0.3, 0.6))

    # =========================================================================
    # 2. VERTICAL SCALE VERIFICATION BAR (100.0 mm along right edge)
    # =========================================================================
    vx0, vy0 = 196.0, 82.0
    ctx.set_source_rgb(0.05, 0.05, 0.05)
    ctx.set_line_width(0.35)
    ctx.move_to(vx0, vy0)
    ctx.line_to(vx0, vy0 + 100.0)
    ctx.stroke()
    for mm in range(0, 101, 5):
        w = 4.0 if mm % 10 == 0 else 2.2
        ctx.set_line_width(0.35 if mm in (0, 50, 100) else 0.22)
        ctx.move_to(vx0 - w, vy0 + mm)
        ctx.line_to(vx0 + 1.2, vy0 + mm)
        ctx.stroke()
        if mm % 20 == 0:
            draw_text(ctx, vx0 - 5.2, vy0 + mm + 0.9, f"{mm}", size_mm=2.3, align="right")
    draw_text(ctx, vx0 + 4.5, vy0 + 50.0, "Y-AXIS SCALE CHECK: 100.0 mm EXACT", size_mm=2.6, bold=True, align="center", rotate_deg=-90.0)

    # =========================================================================
    # 3. MAIN 1:1 MY1016Z FACEPLATE & FOOTPRINT TEMPLATE
    #    Origin (0, 0) = Output Shaft Center, placed at (cx, cy) = (124.0, 134.0)
    #    so barrel center at X = -35.0 mm sits at 89.0 mm (well centered in page!)
    # =========================================================================
    cx, cy = 124.0, 134.0

    # 10 mm coordinate grid covering X = [-100, +60], Y = [-70, +70] relative to shaft center
    gx_min, gx_max = -100, 60
    gy_min, gy_max = -70, 70
    ctx.save()
    for gx in range(gx_min, gx_max + 1, 10):
        ctx.set_source_rgb(0.86, 0.89, 0.93) if gx != 0 else ctx.set_source_rgb(0.45, 0.45, 0.45)
        ctx.set_line_width(0.18 if gx != 0 else 0.30)
        ctx.move_to(cx + gx, cy + gy_min)
        ctx.line_to(cx + gx, cy + gy_max)
        ctx.stroke()
        if gx % 20 == 0 and gx != 0:
            draw_text(ctx, cx + gx, cy + gy_max + 3.5, f"{gx:+d}", size_mm=2.1, align="center", color=(0.4, 0.4, 0.4))
    for gy in range(gy_min, gy_max + 1, 10):
        ctx.set_source_rgb(0.86, 0.89, 0.93) if gy != 0 else ctx.set_source_rgb(0.45, 0.45, 0.45)
        ctx.set_line_width(0.18 if gy != 0 else 0.30)
        ctx.move_to(cx + gx_min, cy + gy)
        ctx.line_to(cx + gx_max, cy + gy)
        ctx.stroke()
        if gy % 20 == 0 and gy != 0:
            # Flip sign so +Y is UP (matching CAD Y axis)
            draw_text(ctx, cx + gx_min - 1.5, cy + gy + 0.8, f"{-gy:+d}", size_mm=2.1, align="right", color=(0.4, 0.4, 0.4))
    ctx.restore()

    draw_text(ctx, cx, cy + gy_min - 2.5, "10 mm Reference Grid (origin = Output Shaft Center; read actual hole X, Y directly off grid)", size_mm=2.4, align="center", color=(0.35, 0.35, 0.35))

    # Pod Internal Motor Bulkhead Plate outline (84 mm wide in X: [-42, +42], 102 mm in Y: [-56.6, +45.4] around shaft)
    # In CAD: motor_plate X = [-42, +42], Y = [24, 126], shaft at Y = 74.625 -> local Y = [-50.6, +51.4]
    ctx.save()
    ctx.set_source_rgb(0.55, 0.55, 0.60)
    ctx.set_line_width(0.30)
    ctx.set_dash([3.0, 2.0])
    ctx.rectangle(cx - 42.0, cy - 51.4, 84.0, 102.0)
    ctx.stroke()
    ctx.restore()
    draw_text(ctx, cx + 41.0, cy - 48.0, "Pod Bulkhead (84 x 102 mm)", size_mm=2.2, align="right", color=(0.45, 0.45, 0.50))

    # Motor Barrel (Ø101.0 mm, R = 50.5 mm) centered at X = -35.0 mm
    bx = cx - 35.0
    ctx.save()
    ctx.set_source_rgb(0.15, 0.45, 0.75)
    ctx.set_line_width(0.45)
    ctx.set_dash([4.0, 2.0])
    ctx.new_path()
    ctx.arc(bx, cy, 50.5, 0, 2 * math.pi)
    ctx.stroke()
    # Gearbox Lower Housing (Ø96.0 mm, R = 48.0 mm) at X = -35.0 mm
    ctx.set_line_width(0.25)
    ctx.set_dash([2.0, 2.0])
    ctx.new_path()
    ctx.arc(bx, cy, 48.0, 0, 2 * math.pi)
    ctx.stroke()
    ctx.restore()
    draw_crosshair(ctx, bx, cy, 5.0, color=(0.15, 0.45, 0.75), lw=0.35)
    draw_text(ctx, bx, cy - 52.5, "Motor Barrel Ø101 mm (offset -35.0 mm)", size_mm=2.5, bold=True, align="center", color=(0.15, 0.45, 0.75))
    draw_text(ctx, bx, cy + 8.0, "Barrel Center", size_mm=2.2, align="center", color=(0.15, 0.45, 0.75))
    draw_text(ctx, bx, cy + 11.2, "(-35, 0)", size_mm=2.2, align="center", color=(0.15, 0.45, 0.75))

    # Offset dimension arrow between Barrel Center (-35, 0) and Shaft Center (0, 0)
    ctx.save()
    ctx.set_source_rgb(0.15, 0.45, 0.75)
    ctx.set_line_width(0.30)
    dy_arr = 30.0
    ctx.new_path()
    ctx.move_to(bx, cy + dy_arr)
    ctx.line_to(cx, cy + dy_arr)
    ctx.move_to(bx, cy + dy_arr - 2.0)
    ctx.line_to(bx, cy + dy_arr + 2.0)
    ctx.move_to(cx, cy + dy_arr - 2.0)
    ctx.line_to(cx, cy + dy_arr + 2.0)
    ctx.stroke()
    ctx.restore()
    draw_text(ctx, (bx + cx) / 2.0, cy + dy_arr - 1.5, "35.0 mm offset", size_mm=2.4, bold=True, align="center", color=(0.15, 0.45, 0.75))

    # Gearbox Upper Housing (Ø72.0 mm, R = 36.0 mm) centered on shaft
    ctx.save()
    ctx.set_source_rgb(0.35, 0.35, 0.35)
    ctx.set_line_width(0.30)
    ctx.set_dash([2.5, 1.5])
    ctx.new_path()
    ctx.arc(cx, cy, 36.0, 0, 2 * math.pi)
    ctx.stroke()
    ctx.restore()

    # Pod Bulkhead Shaft Bore (Ø44.0 mm, R = 22.0 mm)
    ctx.save()
    ctx.set_source_rgb(0.55, 0.25, 0.65)
    ctx.set_line_width(0.35)
    ctx.set_dash([1.5, 1.5])
    ctx.new_path()
    ctx.arc(cx, cy, 22.0, 0, 2 * math.pi)
    ctx.stroke()
    ctx.restore()
    draw_text(ctx, cx + 24.0, cy - 17.5, "Pod Bore Ø44", size_mm=2.2, color=(0.55, 0.25, 0.65))

    # Gearbox Pilot Boss (Ø40.0 mm, R = 20.0 mm)
    ctx.save()
    ctx.set_source_rgb(0.2, 0.55, 0.25)
    ctx.set_line_width(0.40)
    ctx.new_path()
    ctx.arc(cx, cy, 20.0, 0, 2 * math.pi)
    ctx.stroke()
    ctx.restore()
    draw_text(ctx, cx + 23.0, cy + 19.5, "Pilot Boss Ø40", size_mm=2.2, color=(0.2, 0.55, 0.25))

    # Output Shaft (Ø17.0 mm, R = 8.5 mm) + 6.0 mm keyway on +Y (upward)
    ctx.save()
    ctx.set_source_rgb(0.0, 0.0, 0.0)
    ctx.set_line_width(0.55)
    ctx.new_path()
    ctx.arc(cx, cy, 8.5, 0, 2 * math.pi)
    ctx.stroke()
    # 6.0 mm keyway notch at top of shaft
    ctx.set_source_rgb(0.85, 0.1, 0.1)
    ctx.set_line_width(0.40)
    ctx.new_path()
    ctx.rectangle(cx - 3.0, cy - 8.5 - 3.0, 6.0, 4.0)
    ctx.stroke()
    ctx.restore()
    draw_crosshair(ctx, cx, cy, 11.0, color=(0.0, 0.0, 0.0), lw=0.25)
    draw_text(ctx, cx + 24.0, cy - 1.5, "Ø17.0 Shaft", size_mm=2.4, bold=True)
    draw_text(ctx, cx + 24.0, cy + 2.0, "(6 mm keyway)", size_mm=2.1, color=(0.8, 0.1, 0.1))

    # 4 x Mounting Holes (Ø7.2 mm, R = 3.6 mm) on 30.0 x 30.0 mm square (±15, ±15)
    # Dashed pitch square connecting the 4 holes
    ctx.save()
    ctx.set_source_rgb(0.82, 0.12, 0.12)
    ctx.set_line_width(0.28)
    ctx.set_dash([1.5, 1.5])
    ctx.new_path()
    ctx.rectangle(cx - 15.0, cy - 15.0, 30.0, 30.0)
    ctx.stroke()
    ctx.restore()

    for sx in (-15.0, 15.0):
        for sy in (-15.0, 15.0):
            hx, hy = cx + sx, cy + sy
            ctx.save()
            ctx.set_source_rgb(0.85, 0.10, 0.10)
            ctx.set_line_width(0.50)
            ctx.new_path()
            ctx.arc(hx, hy, 3.6, 0, 2 * math.pi)  # Ø7.2 mm (M6 clearance)
            ctx.stroke()
            ctx.restore()
            draw_crosshair(ctx, hx, hy, 5.2, color=(0.85, 0.10, 0.10), lw=0.25)

    draw_text(ctx, cx, cy - 26.5, "4 x Ø7.2 mm (M6) on 30.0 x 30.0 mm Square (BCD Ø42.43 mm)", size_mm=2.5, bold=True, align="center", color=(0.82, 0.10, 0.10))

    # =========================================================================
    # 4. BOTTOM QUICK-CHECK GAUGES + MEASUREMENT NOTES BOX
    # =========================================================================
    gy_base = 216.0
    ctx.set_source_rgb(0.75, 0.75, 0.75)
    ctx.set_line_width(0.25)
    ctx.move_to(16.0, gy_base - 6.0)
    ctx.line_to(PAGE_W_MM - 16.0, gy_base - 6.0)
    ctx.stroke()

    draw_text(ctx, 16.0, gy_base, "QUICK-CHECK BOLT & KEYWAY GAUGES (1:1):", size_mm=2.8, bold=True)

    # Bolt / shaft diameter gauge circles
    gx_pos = 24.0
    for d in (5.0, 6.0, 7.0, 8.0, 10.0, 17.0):
        r = d / 2.0
        ctx.save()
        ctx.set_source_rgb(0.1, 0.1, 0.1)
        ctx.set_line_width(0.40)
        ctx.new_path()
        ctx.arc(gx_pos, gy_base + 12.0, r, 0, 2 * math.pi)
        ctx.stroke()
        ctx.restore()
        draw_crosshair(ctx, gx_pos, gy_base + 12.0, r + 1.5, color=(0.5, 0.5, 0.5), lw=0.18)
        draw_text(ctx, gx_pos, gy_base + 23.5, f"Ø{d:.0f}", size_mm=2.4, align="center")
        gx_pos += max(d + 8.5, 16.0)

    # Keyway width slots (4 mm, 5 mm, 6 mm)
    kx = 136.0
    draw_text(ctx, kx, gy_base, "KEYWAY WIDTHS:", size_mm=2.8, bold=True)
    for kw in (4.0, 5.0, 6.0):
        ctx.save()
        ctx.set_source_rgb(0.82, 0.10, 0.10)
        ctx.set_line_width(0.45)
        ctx.rectangle(kx, gy_base + 4.5, kw, 14.0)
        ctx.stroke()
        ctx.restore()
        draw_text(ctx, kx + kw / 2.0, gy_base + 23.5, f"{kw:.0f} mm", size_mm=2.4, align="center", color=(0.82, 0.10, 0.10))
        kx += 18.0

    # Fill-in checklist at bottom
    ny = 250.0
    draw_text(ctx, 16.0, ny, "VERIFICATION CHECKLIST (write actual measurements if different from CAD):", size_mm=2.7, bold=True)
    draw_text(ctx, 16.0, ny + 5.0, "[ ] Shaft OD: _______ mm (CAD: 17.0)    [ ] Shaft Len: _______ mm (CAD: 45.0)    [ ] Keyway: _______ mm (CAD: 6.0)    [ ] End Thread: M_____ (CAD: M8)", size_mm=2.4)
    draw_text(ctx, 16.0, ny + 10.0, "[ ] Hole Pitch: _______ x _______ mm (CAD: 30 x 30)    [ ] Hole Thread/OD: _______ mm (CAD: M6/Ø7)    [ ] Pilot Boss OD x H: _______ x _______ mm", size_mm=2.4)
    draw_text(ctx, 16.0, ny + 15.0, "[ ] Barrel OD: _______ mm (CAD: 101.0)    [ ] Shaft-to-Barrel Offset: _______ mm (CAD: 35.0)    [ ] Body Length (excl. shaft): _______ mm (CAD: 170.0)", size_mm=2.4)

    surf.show_page()
    surf.finish()
    print(f"Wrote 1:1 printable PDF to {OUT_PATH}")


if __name__ == "__main__":
    main()
