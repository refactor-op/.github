#!/usr/bin/env python3
"""Generate pure-SVG brand marks and avatars for @refactor-op.

Every glyph piece derives from rotating and cropping one symmetric uniform-stroke
U-arch primitive (t=32, R=46, r_in=14) inside an Apple G2 continuous squircle tile.
Pure Python 3 standard library; no external runtime dependencies.
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent

# Palette constants — change ACID here to recolor avatar.svg and logo.svg together.
ACID = "#BBFB05"
INK = "#141412"
CREAM = "#F4F2EC"


def fmt(n: float) -> str:
    s = f"{n:.3f}".rstrip("0").rstrip(".")
    return "0" if s == "-0" else s


def v_add(a: tuple[float, float], b: tuple[float, float]) -> tuple[float, float]:
    return (a[0] + b[0], a[1] + b[1])


def v_sub(a: tuple[float, float], b: tuple[float, float]) -> tuple[float, float]:
    return (a[0] - b[0], a[1] - b[1])


def v_mul(a: tuple[float, float], k: float) -> tuple[float, float]:
    return (a[0] * k, a[1] * k)


def g2_90_params(r: float, s: float) -> tuple[float, float, float, float, float, float]:
    """Compute exact G2 cubic-arc-cubic parameters for a 90-degree corner of radius r."""
    if r <= 1e-6 or s <= 1e-4:
        return (r, r, 0.0, 0.0, 0.0, r)
    beta = math.radians(45.0 * s)
    x_arc = r * (1.0 - math.sin(beta))
    y_arc = r * (1.0 - math.cos(beta))
    c_len = y_arc / math.sin(beta)
    x_int = x_arc + c_len * math.cos(beta)
    b_len = 1.5 * (c_len * c_len) / (r * math.sin(beta))
    p_min = x_int + b_len
    p_target = max(p_min + 0.05 * r, r * (1.0 + 0.72 * s))
    return (p_min, p_target, beta, c_len, b_len, x_int)


def solve_s_for_budget(r: float, p_budget: float, s_max: float) -> tuple[float, float]:
    """Find largest smoothing s <= s_max whose minimum G2 inset fits p_budget."""
    if r <= 1e-6 or s_max <= 1e-4:
        return (0.0, r)
    p_min, p_target, *_ = g2_90_params(r, s_max)
    if p_target <= p_budget:
        return (s_max, p_target)
    if p_min <= p_budget:
        return (s_max, p_budget)
    lo, hi = 0.0, s_max
    for _ in range(28):
        mid = 0.5 * (lo + hi)
        pm, *_ = g2_90_params(r, mid)
        if pm <= p_budget:
            lo = mid
        else:
            hi = mid
    if lo < 0.04:
        return (0.0, min(r, p_budget))
    return (lo, p_budget)


def apple_squircle_rect(x: float, y: float, w: float, h: float, r: float = 56.0) -> str:
    """Exact Apple G2 continuous rounded rectangle (clockwise in Y-down coords)."""
    p = 1.52866483 * r
    assert p <= min(w, h) * 0.5 + 1e-6, f"squircle p={p:.2f} exceeds half-side"
    k1 = 1.08849323 * r
    k2 = 0.86840689 * r
    q1x, q1y = 0.63149399 * r, 0.07491100 * r
    m1x, m1y = 0.37282392 * r, 0.16906013 * r
    m2x, m2y = 0.16906013 * r, 0.37282392 * r
    q2x, q2y = 0.07491100 * r, 0.63149399 * r

    x0, y0, x1, y1 = x, y, x + w, y + h
    return "".join(
        [
            f"M{fmt(x0 + p)},{fmt(y0)}",
            f"L{fmt(x1 - p)},{fmt(y0)}",
            f"C{fmt(x1 - k1)},{fmt(y0)} {fmt(x1 - k2)},{fmt(y0)} {fmt(x1 - q1x)},{fmt(y0 + q1y)}",
            f"C{fmt(x1 - m1x)},{fmt(y0 + m1y)} {fmt(x1 - m2x)},{fmt(y0 + m2y)} {fmt(x1 - q2x)},{fmt(y0 + q2y)}",
            f"C{fmt(x1)},{fmt(y0 + k2)} {fmt(x1)},{fmt(y0 + k1)} {fmt(x1)},{fmt(y0 + p)}",
            f"L{fmt(x1)},{fmt(y1 - p)}",
            f"C{fmt(x1)},{fmt(y1 - k1)} {fmt(x1)},{fmt(y1 - k2)} {fmt(x1 - q1y)},{fmt(y1 - q1x)}",
            f"C{fmt(x1 - m1y)},{fmt(y1 - m1x)} {fmt(x1 - m2y)},{fmt(y1 - m2x)} {fmt(x1 - q2y)},{fmt(y1 - q2x)}",
            f"C{fmt(x1 - k2)},{fmt(y1)} {fmt(x1 - k1)},{fmt(y1)} {fmt(x1 - p)},{fmt(y1)}",
            f"L{fmt(x0 + p)},{fmt(y1)}",
            f"C{fmt(x0 + k1)},{fmt(y1)} {fmt(x0 + k2)},{fmt(y1)} {fmt(x0 + q1x)},{fmt(y1 - q1y)}",
            f"C{fmt(x0 + m1x)},{fmt(y1 - m1y)} {fmt(x0 + m2x)},{fmt(y1 - m2y)} {fmt(x0 + q2x)},{fmt(y1 - q2y)}",
            f"C{fmt(x0)},{fmt(y1 - k2)} {fmt(x0)},{fmt(y1 - k1)} {fmt(x0)},{fmt(y1 - p)}",
            f"L{fmt(x0)},{fmt(y0 + p)}",
            f"C{fmt(x0)},{fmt(y0 + k1)} {fmt(x0)},{fmt(y0 + k2)} {fmt(x0 + q1y)},{fmt(y0 + q1x)}",
            f"C{fmt(x0 + m1y)},{fmt(y0 + m1x)} {fmt(x0 + m2y)},{fmt(y0 + m2x)} {fmt(x0 + q2y)},{fmt(y0 + q2x)}",
            f"C{fmt(x0 + k2)},{fmt(y0)} {fmt(x0 + k1)},{fmt(y0)} {fmt(x0 + p)},{fmt(y0)}",
            "Z",
        ]
    )


def apple_rounded_polygon_path(
    pts: list[tuple[float, float]],
    radii: list[float],
    smoothing: float | list[float] = 0.6,
    p_overrides: dict[int, float] | None = None,
    label: str = "",
) -> str:
    """Build exact SVG closed path for a CW polygon with G2 continuous corners."""
    n = len(pts)
    assert len(radii) == n, f"{label}: radii count mismatch"
    s_list = [smoothing] * n if isinstance(smoothing, (int, float)) else list(smoothing)
    assert len(s_list) == n, f"{label}: smoothing count mismatch"
    p_overrides = p_overrides or {}

    edge_lens = [
        math.hypot(pts[(i + 1) % n][0] - pts[i][0], pts[(i + 1) % n][1] - pts[i][1])
        for i in range(n)
    ]

    info = []
    for i in range(n):
        p_prev = pts[(i - 1) % n]
        p = pts[i]
        p_next = pts[(i + 1) % n]
        lp = edge_lens[(i - 1) % n]
        ln = edge_lens[i]
        e_prev = ((p_prev[0] - p[0]) / lp, (p_prev[1] - p[1]) / lp)
        e_next = ((p_next[0] - p[0]) / ln, (p_next[1] - p[1]) / ln)
        dot = max(-1.0, min(1.0, e_prev[0] * e_next[0] + e_prev[1] * e_next[1]))
        theta = math.acos(dot)
        u = (p[0] - p_prev[0], p[1] - p_prev[1])
        v = (p_next[0] - p[0], p_next[1] - p[1])
        cross = u[0] * v[1] - u[1] * v[0]
        sweep = 1 if cross > 0 else 0
        is_90 = abs(theta - math.pi / 2.0) < 0.04
        r = radii[i]
        s = s_list[i]

        if r <= 1e-6:
            p_want = 0.0
        elif is_90:
            if i in p_overrides:
                p_want = p_overrides[i]
            else:
                _, p_want, *_ = g2_90_params(r, s)
        else:
            d_arc = r / math.tan(theta / 2.0)
            p_want = d_arc * (1.0 + 0.35 * s)

        info.append(
            {
                "p": p,
                "e_prev": e_prev,
                "e_next": e_next,
                "theta": theta,
                "sweep": sweep,
                "is_90": is_90,
                "r": r,
                "s": s,
                "p_want": p_want,
                "p_eff": p_want,
            }
        )

    for i in range(n):
        j = (i + 1) % n
        cap = edge_lens[i] * 0.985
        total = info[i]["p_eff"] + info[j]["p_eff"]
        if total > cap:
            scale = cap / total
            info[i]["p_eff"] *= scale
            info[j]["p_eff"] *= scale

    corners = []
    for c in info:
        p, ep, en, r, theta, sweep = c["p"], c["e_prev"], c["e_next"], c["r"], c["theta"], c["sweep"]
        pe = c["p_eff"]
        if r <= 1e-6:
            corners.append((p, []))
            continue

        if c["is_90"]:
            s_eff, p_final = solve_s_for_budget(r, pe, c["s"])
            assert p_final <= pe + 1e-3
            if s_eff <= 0.04:
                r_fit = min(r, p_final)
                t1 = v_add(p, v_mul(ep, r_fit))
                t2 = v_add(p, v_mul(en, r_fit))
                corners.append((t1, [("A", r_fit, sweep, t2)]))
                c["p_used"] = r_fit
                c["s_used"] = 0.0
            else:
                p_min, _, beta, _c_len, b_len, x_int = g2_90_params(r, s_eff)
                p_use = max(p_min, p_final)
                x_arc = r * (1.0 - math.sin(beta))
                y_arc = r * (1.0 - math.cos(beta))
                p_start = v_add(p, v_mul(ep, p_use))
                c1_a = v_add(p, v_mul(ep, x_int + b_len))
                c2_a = v_add(p, v_mul(ep, x_int))
                p_arc1 = v_add(p, v_add(v_mul(ep, x_arc), v_mul(en, y_arc)))
                p_arc2 = v_add(p, v_add(v_mul(en, x_arc), v_mul(ep, y_arc)))
                c1_b = v_add(p, v_mul(en, x_int))
                c2_b = v_add(p, v_mul(en, x_int + b_len))
                p_end = v_add(p, v_mul(en, p_use))
                corners.append(
                    (
                        p_start,
                        [
                            ("C", c1_a, c2_a, p_arc1),
                            ("A", r, sweep, p_arc2),
                            ("C", c1_b, c2_b, p_end),
                        ],
                    )
                )
                c["p_used"] = p_use
                c["s_used"] = s_eff
        else:
            d_arc = r / math.tan(theta / 2.0)
            if pe >= d_arc * 1.04 and c["s"] > 0.04:
                alpha = (math.pi - theta) / 2.0
                beta = alpha * min(0.32, 0.45 * c["s"])
                bis = v_add(ep, en)
                bl = math.hypot(*bis)
                ub = (bis[0] / bl, bis[1] / bl)
                o = v_add(p, v_mul(ub, r / math.sin(theta / 2.0)))
                half_span = alpha - beta

                def rot(vec: tuple[float, float], ang: float) -> tuple[float, float]:
                    ca, sa = math.cos(ang), math.sin(ang)
                    return (vec[0] * ca - vec[1] * sa, vec[0] * sa + vec[1] * ca)

                base_dir = (-ub[0], -ub[1])
                pa_plus = v_add(o, v_mul(rot(base_dir, half_span), r))
                pa_minus = v_add(o, v_mul(rot(base_dir, -half_span), r))
                if math.hypot(*v_sub(pa_plus, v_add(p, v_mul(ep, d_arc)))) < math.hypot(
                    *v_sub(pa_minus, v_add(p, v_mul(ep, d_arc)))
                ):
                    p_arc1, p_arc2 = pa_plus, pa_minus
                else:
                    p_arc1, p_arc2 = pa_minus, pa_plus

                def edge_tangent_int(pa: tuple[float, float], edge_dir: tuple[float, float]) -> tuple[float, float]:
                    rad = v_sub(pa, o)
                    td = (-rad[1], rad[0])
                    if td[0] * (p[0] - pa[0]) + td[1] * (p[1] - pa[1]) < 0:
                        td = (-td[0], -td[1])
                    det = td[0] * (-edge_dir[1]) - td[1] * (-edge_dir[0])
                    if abs(det) < 1e-6:
                        return v_add(p, v_mul(edge_dir, d_arc))
                    rhs = v_sub(p, pa)
                    w_val = (td[0] * rhs[1] - td[1] * rhs[0]) / det
                    return v_add(p, v_mul(edge_dir, w_val))

                c_int1 = edge_tangent_int(p_arc1, ep)
                c_int2 = edge_tangent_int(p_arc2, en)
                p_start = v_add(p, v_mul(ep, pe))
                p_end = v_add(p, v_mul(en, pe))
                c1_a = (p_start[0] * 0.45 + c_int1[0] * 0.55, p_start[1] * 0.45 + c_int1[1] * 0.55)
                c2_b = (p_end[0] * 0.45 + c_int2[0] * 0.55, p_end[1] * 0.45 + c_int2[1] * 0.55)
                corners.append(
                    (
                        p_start,
                        [
                            ("C", c1_a, c_int1, p_arc1),
                            ("A", r, sweep, p_arc2),
                            ("C", c_int2, c2_b, p_end),
                        ],
                    )
                )
                c["p_used"] = pe
                c["s_used"] = c["s"]
            else:
                r_fit = min(r, pe * math.tan(theta / 2.0))
                d_fit = r_fit / math.tan(theta / 2.0)
                t1 = v_add(p, v_mul(ep, d_fit))
                t2 = v_add(p, v_mul(en, d_fit))
                corners.append((t1, [("A", r_fit, sweep, t2)]))
                c["p_used"] = d_fit
                c["s_used"] = 0.0

    for i in range(n):
        j = (i + 1) % n
        pu = info[i].get("p_used", 0.0) + info[j].get("p_used", 0.0)
        assert pu <= edge_lens[i] + 1e-3, (
            f"{label}: edge {i}->{j} len={edge_lens[i]:.2f} < p_used sum {pu:.2f}"
        )

    def end_pt(idx: int) -> tuple[float, float]:
        p_start, segs = corners[idx]
        return p_start if not segs else segs[-1][-1]

    cmds = [f"M{fmt(end_pt(0)[0])},{fmt(end_pt(0)[1])}"]
    for i in range(1, n + 1):
        p_start, segs = corners[i % n]
        cmds.append(f"L{fmt(p_start[0])},{fmt(p_start[1])}")
        for seg in segs:
            if seg[0] == "A":
                _, rr, sw, ep = seg
                cmds.append(f"A{fmt(rr)},{fmt(rr)} 0 0 {sw} {fmt(ep[0])},{fmt(ep[1])}")
            else:
                _, c1, c2, ep = seg
                cmds.append(
                    f"C{fmt(c1[0])},{fmt(c1[1])} {fmt(c2[0])},{fmt(c2[1])} {fmt(ep[0])},{fmt(ep[1])}"
                )
    cmds.append("Z")
    return "".join(cmds)


def build_pieces() -> dict[str, str]:
    """Build the four symmetric quadrant paths (TL and BR strictly 90-degree congruent)."""
    return {
        "tl": apple_rounded_polygon_path(
            [(0, 0), (80, 0), (80, 32), (32, 32), (32, 108), (0, 108)],
            [46, 7, 7, 14, 7, 7],
            smoothing=0.6,
            label="TL",
        ),
        "tr": apple_rounded_polygon_path(
            [(92, 0), (200, 0), (200, 108), (92, 108), (92, 76), (168, 76), (168, 32), (92, 32)],
            [7, 46, 46, 7, 7, 14, 14, 7],
            smoothing=0.6,
            label="TR",
        ),
        "br": apple_rounded_polygon_path(
            [(92, 120), (200, 120), (200, 200), (168, 200), (168, 152), (92, 152)],
            [7, 46, 7, 7, 14, 7],
            smoothing=0.6,
            label="BR",
        ),
        "bl": apple_rounded_polygon_path(
            [(0, 120), (32, 120), (32, 168), (80, 168), (80, 200), (0, 200)],
            [7, 7, 14, 7, 7, 46],
            smoothing=0.6,
            label="BL",
        ),
    }


def make_svg(
    bg_el: str,
    fill: str,
    pieces: dict[str, str],
    transform: str,
    defs_el: str = "",
    overlay_el: str = "",
) -> str:
    paths = "".join(f'<path fill="{fill}" d="{pieces[k]}"/>' for k in ("tl", "tr", "br", "bl"))
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" '
        'width="256" height="256" role="img" aria-label="refactor-op">'
        f"{defs_el}{bg_el}"
        f'<g transform="{transform}">{paths}</g>'
        f"{overlay_el}"
        "</svg>\n"
    )


def render_all() -> dict[str, str]:
    tile_d = apple_squircle_rect(0, 0, 256, 256, r=56.0)
    pieces = build_pieces()
    tile_tx = "translate(40,40) scale(0.88)"
    bare_tx = "translate(28,28)"
    return {
        "avatar.svg": make_svg(
            f'<rect width="256" height="256" fill="{ACID}"/>',
            INK,
            pieces,
            tile_tx,
        ),
        "logo.svg": make_svg(
            f'<path fill="{ACID}" d="{tile_d}"/>',
            INK,
            pieces,
            tile_tx,
        ),
        "logo-dark.svg": make_svg(
            f'<path fill="{INK}" d="{tile_d}"/>',
            CREAM,
            pieces,
            tile_tx,
        ),
        "logo-cream.svg": make_svg(
            f'<path fill="{CREAM}" d="{tile_d}"/>',
            INK,
            pieces,
            tile_tx,
            defs_el=f'<defs><clipPath id="tile"><path d="{tile_d}"/></clipPath></defs>',
            overlay_el=f'<path fill="none" stroke="{INK}" stroke-opacity="0.14" stroke-width="4" d="{tile_d}" clip-path="url(#tile)"/>',
        ),
        "mark.svg": make_svg("", INK, pieces, bare_tx),
        "mark-inv.svg": make_svg("", CREAM, pieces, bare_tx),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify on-disk SVGs match generated output byte-for-byte.",
    )
    args = parser.parse_args(argv)

    assets = render_all()
    if args.check:
        ok = True
        for name, content in assets.items():
            path = OUT_DIR / name
            if not path.exists():
                print(f"MISSING {name}", file=sys.stderr)
                ok = False
            elif path.read_text(encoding="utf-8") != content:
                print(f"DIFF {name}", file=sys.stderr)
                ok = False
            else:
                print(f"OK {name} ({len(content.encode('utf-8'))} B)")
        return 0 if ok else 1

    for name, content in assets.items():
        path = OUT_DIR / name
        path.write_text(content, encoding="utf-8")
        print(f"WROTE {name} ({len(content.encode('utf-8'))} B)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
