"""
Timber Statics Engine — Eurocode 5 (EN 1995) beam structural checks.

Provides bending, shear, and deflection verification for rectangular timber
beams under uniform distributed loading. All dimensions in mm, forces in kN,
stresses in MPa.

Uses timber strength classes from lumberLibrary.py.
"""

import math
import sys
import os

# Ensure the TimberFrame package is importable when run standalone
sys.path.insert(0, os.path.dirname(__file__))

from lumberLibrary import TIMBER_CLASSES, LUMBER_SIZES, get_timber_class, get_lumber

# ---------------------------------------------------------------------------
# Disclaimer
# ---------------------------------------------------------------------------

DISCLAIMER = (
    "DISCLAIMER: This module is an educational and preliminary design aid only. "
    "It does NOT replace professional structural engineering analysis. All timber "
    "structures must be designed and verified by a qualified structural engineer "
    "in accordance with the applicable national annexes of Eurocode 5 (EN 1995) "
    "and local building regulations. The authors accept no liability for any "
    "use of these calculations in real construction."
)

# ---------------------------------------------------------------------------
# Safety factors (Eurocode 5, Table 2.3)
# ---------------------------------------------------------------------------

# Partial factor for material properties gamma_M
GAMMA_M = {
    "solid": 1.3,
    "glulam": 1.25,
}

# Modification factor k_mod (Table 3.1, EN 1995-1-1)
# k_mod[service_class][load_duration]
# Service class 1: indoor heated, RH < 65%
# Service class 2: sheltered outdoor, RH < 85%
# Service class 3: exposed outdoor
K_MOD = {
    1: {
        "permanent": 0.60,
        "long_term": 0.70,
        "medium_term": 0.80,
        "short_term": 0.90,
        "instantaneous": 1.10,
    },
    2: {
        "permanent": 0.60,
        "long_term": 0.70,
        "medium_term": 0.80,
        "short_term": 0.90,
        "instantaneous": 1.10,
    },
    3: {
        "permanent": 0.50,
        "long_term": 0.55,
        "medium_term": 0.65,
        "short_term": 0.70,
        "instantaneous": 0.90,
    },
}

# Deflection limits (EN 1995-1-1, Table 7.2)
# Expressed as span / limit_factor
DEFLECTION_LIMITS = {
    "instantaneous": 300,   # L / 300
    "final": 250,           # L / 250 (net final including creep)
}

# Deformation factor k_def for creep (Table 3.2, EN 1995-1-1)
K_DEF = {
    1: {"solid": 0.60, "glulam": 0.60},
    2: {"solid": 0.80, "glulam": 0.80},
    3: {"solid": 2.00, "glulam": 2.00},
}


# ---------------------------------------------------------------------------
# Core calculation functions
# ---------------------------------------------------------------------------

def _section_properties(width_mm, height_mm):
    """Compute section modulus and moment of inertia for a rectangular section.

    Args:
        width_mm: Section width (b) in mm.
        height_mm: Section height (h) in mm.

    Returns:
        (W, I) — elastic section modulus in mm³ and second moment of area in mm⁴.
    """
    I = (width_mm * height_mm ** 3) / 12.0
    W = (width_mm * height_mm ** 2) / 6.0
    return W, I


def _get_gamma_m(timber_type):
    """Return the partial safety factor gamma_M for a timber type."""
    return GAMMA_M.get(timber_type, GAMMA_M["solid"])


def _get_k_mod(service_class, load_duration):
    """Return the modification factor k_mod."""
    sc = K_MOD.get(service_class)
    if sc is None:
        raise ValueError(f"Invalid service class: {service_class}. Use 1, 2, or 3.")
    k = sc.get(load_duration)
    if k is None:
        valid = list(sc.keys())
        raise ValueError(f"Invalid load duration: {load_duration}. Use one of {valid}.")
    return k


def check_beam(
    span_mm,
    width_mm,
    height_mm,
    load_kN_per_m,
    timber_class="C24",
    service_class=1,
    load_duration="medium_term",
):
    """Check a simply-supported timber beam under uniform distributed load.

    Verifies bending stress, shear stress, and deflection against Eurocode 5
    design limits.

    Args:
        span_mm: Beam span in mm.
        width_mm: Section width (b) in mm.
        height_mm: Section height (h) in mm.
        load_kN_per_m: Total uniformly distributed load in kN/m (ULS factored).
        timber_class: EN 338 strength class name, e.g. 'C24', 'GL28h'.
        service_class: Eurocode service class (1, 2, or 3).
        load_duration: Load duration class string.

    Returns:
        dict with keys:
            pass_fail (bool), bending_ratio, shear_ratio, deflection_ratio,
            sigma_md (MPa), tau_vd (MPa), delta_mm (mm), delta_limit_mm (mm),
            f_md (MPa), f_vd (MPa), suggestions (list of str).
    """
    tc = get_timber_class(timber_class)
    if tc is None:
        raise ValueError(f"Unknown timber class: {timber_class}")

    timber_type = tc["type"]
    gamma_m = _get_gamma_m(timber_type)
    k_mod = _get_k_mod(service_class, load_duration)

    # Design strengths
    f_md = k_mod * tc["f_mk"] / gamma_m   # bending design strength (MPa)
    f_vd = k_mod * tc["f_vk"] / gamma_m   # shear design strength (MPa)
    E_mean = tc["E_mean"]                  # modulus of elasticity (MPa)

    # Section properties
    W, I = _section_properties(width_mm, height_mm)

    # Convert load to N/mm: kN/m → N/mm (multiply by 1.0)
    q = load_kN_per_m  # kN/m = N/mm
    L = span_mm        # mm

    # Simply-supported beam under UDL
    # Max bending moment: M = q * L² / 8
    M = q * L ** 2 / 8.0   # N·mm

    # Max shear force: V = q * L / 2
    V = q * L / 2.0         # N

    # Bending stress: sigma = M / W
    sigma_md = M / W         # MPa

    # Shear stress: tau = 1.5 * V / A  (rectangular section)
    A = width_mm * height_mm
    tau_vd = 1.5 * V / A     # MPa

    # Instantaneous deflection: delta = 5 * q * L⁴ / (384 * E * I)
    delta_mm = (5.0 * q * L ** 4) / (384.0 * E_mean * I)

    # Deflection limit
    deflection_limit = DEFLECTION_LIMITS["instantaneous"]
    delta_limit_mm = L / deflection_limit

    # Utilisation ratios
    bending_ratio = sigma_md / f_md
    shear_ratio = tau_vd / f_vd
    deflection_ratio = delta_mm / delta_limit_mm

    # Pass/fail
    passed = (bending_ratio <= 1.0 and shear_ratio <= 1.0
              and deflection_ratio <= 1.0)

    # Suggestions
    suggestions = []
    if bending_ratio > 1.0:
        suggestions.append(
            f"Bending FAILS ({bending_ratio:.2f}). "
            "Increase height, use a stronger timber class, or reduce span."
        )
    if shear_ratio > 1.0:
        suggestions.append(
            f"Shear FAILS ({shear_ratio:.2f}). "
            "Increase width or height, or reduce load."
        )
    if deflection_ratio > 1.0:
        suggestions.append(
            f"Deflection FAILS ({deflection_ratio:.2f}). "
            "Increase height or use a stiffer timber class (higher E_mean)."
        )
    if passed:
        max_ratio = max(bending_ratio, shear_ratio, deflection_ratio)
        if max_ratio < 0.5:
            suggestions.append(
                f"Beam is oversized (max ratio {max_ratio:.2f}). "
                "A smaller section may be more economical."
            )

    return {
        "pass_fail": passed,
        "bending_ratio": round(bending_ratio, 4),
        "shear_ratio": round(shear_ratio, 4),
        "deflection_ratio": round(deflection_ratio, 4),
        "sigma_md": round(sigma_md, 2),
        "tau_vd": round(tau_vd, 2),
        "delta_mm": round(delta_mm, 2),
        "delta_limit_mm": round(delta_limit_mm, 2),
        "f_md": round(f_md, 2),
        "f_vd": round(f_vd, 2),
        "suggestions": suggestions,
    }


def suggest_beam_size(
    span_mm,
    load_kN_per_m,
    timber_class="C24",
    service_class=1,
    load_duration="medium_term",
    system="metric",
):
    """Find the smallest standard lumber size that passes all checks.

    Iterates through LUMBER_SIZES for the given system, sorted by cross-section
    area, and returns the first one that passes check_beam.

    Args:
        span_mm: Beam span in mm.
        load_kN_per_m: Total UDL in kN/m.
        timber_class: EN 338 strength class.
        service_class: Eurocode service class (1, 2, or 3).
        load_duration: Load duration class.
        system: 'metric' or 'imperial'.

    Returns:
        dict with keys: nominal, width, height, check_result,
        or None if no standard size is adequate.
    """
    candidates = []
    for name, data in LUMBER_SIZES.items():
        if data["system"] != system:
            continue
        area = data["actual_width"] * data["actual_height"]
        candidates.append((area, name, data))

    # Sort by cross-section area (smallest first)
    candidates.sort(key=lambda x: x[0])

    for _, name, data in candidates:
        w = data["actual_width"]
        h = data["actual_height"]

        # Try both orientations — use the taller orientation for beams
        w_beam, h_beam = (w, h) if h >= w else (w, h)

        result = check_beam(
            span_mm, w_beam, h_beam, load_kN_per_m,
            timber_class=timber_class,
            service_class=service_class,
            load_duration=load_duration,
        )
        if result["pass_fail"]:
            return {
                "nominal": data["nominal"],
                "width": w_beam,
                "height": h_beam,
                "check_result": result,
            }

    return None


def max_span_for_beam(
    width_mm,
    height_mm,
    load_kN_per_m,
    timber_class="C24",
    service_class=1,
    load_duration="medium_term",
    step_mm=50,
    max_search_mm=15000,
):
    """Find the maximum allowable span for a given beam section and load.

    Uses a bisection search between 0 and max_search_mm.

    Args:
        width_mm: Section width in mm.
        height_mm: Section height in mm.
        load_kN_per_m: Total UDL in kN/m.
        timber_class: EN 338 strength class.
        service_class: Eurocode service class (1, 2, or 3).
        load_duration: Load duration class.
        step_mm: Resolution of the result in mm.
        max_search_mm: Upper bound of search range in mm.

    Returns:
        dict with keys: max_span_mm, check_result (at max span).
    """
    lo = 0
    hi = max_search_mm

    # Bisection: find largest span that still passes
    while hi - lo > step_mm:
        mid = (lo + hi) / 2.0
        result = check_beam(
            mid, width_mm, height_mm, load_kN_per_m,
            timber_class=timber_class,
            service_class=service_class,
            load_duration=load_duration,
        )
        if result["pass_fail"]:
            lo = mid
        else:
            hi = mid

    # Round down to nearest step
    max_span = int(lo // step_mm) * step_mm

    # Get the check result at the final span
    final_result = check_beam(
        max_span, width_mm, height_mm, load_kN_per_m,
        timber_class=timber_class,
        service_class=service_class,
        load_duration=load_duration,
    ) if max_span > 0 else None

    return {
        "max_span_mm": max_span,
        "check_result": final_result,
    }


# ---------------------------------------------------------------------------
# Unit tests
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print(DISCLAIMER)
    print()
    print("=" * 70)
    print("UNIT TESTS: C24 45x195 beam, 4 m span, 5 kN/m UDL")
    print("=" * 70)

    # Note: the spec says 45x200 but the closest standard metric size is 45x195.
    # We test with actual dimensions 45x195 as found in LUMBER_SIZES.

    result = check_beam(
        span_mm=4000,
        width_mm=45,
        height_mm=195,
        load_kN_per_m=5.0,
        timber_class="C24",
        service_class=1,
        load_duration="medium_term",
    )

    print(f"\n--- check_beam results ---")
    print(f"  Pass/Fail:        {'PASS' if result['pass_fail'] else 'FAIL'}")
    print(f"  Bending stress:   {result['sigma_md']:.2f} MPa "
          f"(design limit {result['f_md']:.2f} MPa, ratio {result['bending_ratio']:.4f})")
    print(f"  Shear stress:     {result['tau_vd']:.2f} MPa "
          f"(design limit {result['f_vd']:.2f} MPa, ratio {result['shear_ratio']:.4f})")
    print(f"  Deflection:       {result['delta_mm']:.2f} mm "
          f"(limit {result['delta_limit_mm']:.2f} mm, ratio {result['deflection_ratio']:.4f})")
    if result["suggestions"]:
        print(f"  Suggestions:")
        for s in result["suggestions"]:
            print(f"    - {s}")

    # Verify calculations manually
    # C24: f_mk=24, f_vk=4.0, E_mean=11000
    # k_mod (SC1, medium_term) = 0.80
    # gamma_M (solid) = 1.3
    # f_md = 0.80 * 24 / 1.3 = 14.769 MPa
    # f_vd = 0.80 * 4.0 / 1.3 = 2.462 MPa
    # W = 45 * 195^2 / 6 = 285187.5 mm^3
    # I = 45 * 195^3 / 12 = 27805781.25 mm^4
    # q = 5.0 N/mm, L = 4000 mm
    # M = 5.0 * 4000^2 / 8 = 10_000_000 N·mm
    # V = 5.0 * 4000 / 2 = 10_000 N
    # sigma = 10_000_000 / 285187.5 = 35.06 MPa
    # tau = 1.5 * 10_000 / (45*195) = 1.71 MPa
    # delta = 5 * 5.0 * 4000^4 / (384 * 11000 * 27805781.25) = 54.49 mm
    # delta_limit = 4000 / 300 = 13.33 mm

    assert abs(result["f_md"] - 14.77) < 0.1, f"f_md expected ~14.77, got {result['f_md']}"
    assert abs(result["f_vd"] - 2.46) < 0.1, f"f_vd expected ~2.46, got {result['f_vd']}"
    assert abs(result["sigma_md"] - 35.06) < 0.5, f"sigma expected ~35.06, got {result['sigma_md']}"
    assert abs(result["tau_vd"] - 1.71) < 0.1, f"tau expected ~1.71, got {result['tau_vd']}"
    assert abs(result["delta_mm"] - 54.49) < 0.5, f"delta expected ~54.49, got {result['delta_mm']}"

    # 45x195 under 5 kN/m at 4m: fails bending AND deflection, shear passes
    assert result["bending_ratio"] > 1.0, "Expected bending failure for this configuration"
    assert result["shear_ratio"] < 1.0, "Expected shear to pass"
    assert result["deflection_ratio"] > 1.0, "Expected deflection failure for this configuration"
    assert result["pass_fail"] is False, "Expected overall FAIL"

    print("\n[OK] check_beam assertions passed.")

    # --- suggest_beam_size ---
    print(f"\n--- suggest_beam_size (metric, C24, 4m, 5 kN/m) ---")
    suggestion = suggest_beam_size(
        span_mm=4000,
        load_kN_per_m=5.0,
        timber_class="C24",
        service_class=1,
        load_duration="medium_term",
        system="metric",
    )
    if suggestion:
        print(f"  Suggested: {suggestion['nominal']} "
              f"({suggestion['width']}x{suggestion['height']} mm)")
        sr = suggestion["check_result"]
        print(f"  Bending ratio:    {sr['bending_ratio']:.4f}")
        print(f"  Shear ratio:      {sr['shear_ratio']:.4f}")
        print(f"  Deflection ratio: {sr['deflection_ratio']:.4f}")
        assert suggestion["check_result"]["pass_fail"] is True
        print("  [OK] Suggested beam passes all checks.")
    else:
        print("  No standard size adequate — consider glulam or reduced span.")

    # --- max_span_for_beam ---
    print(f"\n--- max_span_for_beam (45x195, C24, 5 kN/m) ---")
    max_result = max_span_for_beam(
        width_mm=45,
        height_mm=195,
        load_kN_per_m=5.0,
        timber_class="C24",
        service_class=1,
        load_duration="medium_term",
    )
    print(f"  Max span: {max_result['max_span_mm']} mm")
    if max_result["check_result"]:
        mr = max_result["check_result"]
        print(f"  At max span — bending: {mr['bending_ratio']:.4f}, "
              f"shear: {mr['shear_ratio']:.4f}, "
              f"deflection: {mr['deflection_ratio']:.4f}")
        assert max_result["max_span_mm"] > 0
        assert max_result["check_result"]["pass_fail"] is True
        print("  [OK] Max span check passed.")

    print(f"\n{'=' * 70}")
    print("ALL TESTS PASSED")
    print(f"{'=' * 70}")
