"""
Lumber Library for Zimmerman Timber House Builder.

Pure data/utility module containing standard lumber sizes, Eurocode timber
strength classes, and joinery type definitions. All dimensions in millimeters,
densities in kg/m³, strengths in MPa.

No FreeCAD imports required.
"""

# ---------------------------------------------------------------------------
# Standard lumber sizes — nominal name, actual width/height in mm, typical use
# ---------------------------------------------------------------------------

LUMBER_SIZES = {
    # === European metric (EN standard dressed sizes) ===
    "45x90": {
        "actual_width": 45,
        "actual_height": 90,
        "nominal": "45x90",
        "system": "metric",
        "use_cases": ["light framing", "battens", "noggins"],
    },
    "45x120": {
        "actual_width": 45,
        "actual_height": 120,
        "nominal": "45x120",
        "system": "metric",
        "use_cases": ["wall studs", "light rafters", "floor joists (short span)"],
    },
    "45x145": {
        "actual_width": 45,
        "actual_height": 145,
        "nominal": "45x145",
        "system": "metric",
        "use_cases": ["wall studs", "rafters", "floor joists"],
    },
    "45x170": {
        "actual_width": 45,
        "actual_height": 170,
        "nominal": "45x170",
        "system": "metric",
        "use_cases": ["rafters", "floor joists", "ridge boards"],
    },
    "45x195": {
        "actual_width": 45,
        "actual_height": 195,
        "nominal": "45x195",
        "system": "metric",
        "use_cases": ["floor joists", "rafters", "lintels"],
    },
    "45x220": {
        "actual_width": 45,
        "actual_height": 220,
        "nominal": "45x220",
        "system": "metric",
        "use_cases": ["floor joists (long span)", "ridge beams", "lintels"],
    },
    "60x120": {
        "actual_width": 60,
        "actual_height": 120,
        "nominal": "60x120",
        "system": "metric",
        "use_cases": ["posts", "heavy framing", "bracing"],
    },
    "60x160": {
        "actual_width": 60,
        "actual_height": 160,
        "nominal": "60x160",
        "system": "metric",
        "use_cases": ["beams", "posts", "heavy floor joists"],
    },
    "80x160": {
        "actual_width": 80,
        "actual_height": 160,
        "nominal": "80x160",
        "system": "metric",
        "use_cases": ["main beams", "columns", "structural posts"],
    },
    "80x200": {
        "actual_width": 80,
        "actual_height": 200,
        "nominal": "80x200",
        "system": "metric",
        "use_cases": ["main beams", "girders", "heavy lintels"],
    },
    "100x100": {
        "actual_width": 100,
        "actual_height": 100,
        "nominal": "100x100",
        "system": "metric",
        "use_cases": ["posts", "columns", "fence posts"],
    },
    "120x120": {
        "actual_width": 120,
        "actual_height": 120,
        "nominal": "120x120",
        "system": "metric",
        "use_cases": ["structural columns", "heavy posts", "main supports"],
    },
    "120x200": {
        "actual_width": 120,
        "actual_height": 200,
        "nominal": "120x200",
        "system": "metric",
        "use_cases": ["main beams", "girders", "structural frames"],
    },
    "140x140": {
        "actual_width": 140,
        "actual_height": 140,
        "nominal": "140x140",
        "system": "metric",
        "use_cases": ["heavy columns", "structural posts", "timber frame corners"],
    },
    "160x160": {
        "actual_width": 160,
        "actual_height": 160,
        "nominal": "160x160",
        "system": "metric",
        "use_cases": ["heavy structural columns", "main posts", "timber frame beams"],
    },

    # === Imperial (North American nominal → actual dressed sizes) ===
    "2x4": {
        "actual_width": 38,
        "actual_height": 89,
        "nominal": "2x4",
        "system": "imperial",
        "use_cases": ["wall studs", "light framing", "blocking"],
    },
    "2x6": {
        "actual_width": 38,
        "actual_height": 140,
        "nominal": "2x6",
        "system": "imperial",
        "use_cases": ["wall studs (exterior)", "rafters", "floor joists"],
    },
    "2x8": {
        "actual_width": 38,
        "actual_height": 184,
        "nominal": "2x8",
        "system": "imperial",
        "use_cases": ["floor joists", "rafters", "headers"],
    },
    "2x10": {
        "actual_width": 38,
        "actual_height": 235,
        "nominal": "2x10",
        "system": "imperial",
        "use_cases": ["floor joists", "ridge boards", "headers"],
    },
    "2x12": {
        "actual_width": 38,
        "actual_height": 286,
        "nominal": "2x12",
        "system": "imperial",
        "use_cases": ["floor joists (long span)", "stair stringers", "beams"],
    },
    "4x4": {
        "actual_width": 89,
        "actual_height": 89,
        "nominal": "4x4",
        "system": "imperial",
        "use_cases": ["posts", "columns", "railing posts"],
    },
    "4x6": {
        "actual_width": 89,
        "actual_height": 140,
        "nominal": "4x6",
        "system": "imperial",
        "use_cases": ["beams", "posts", "heavy framing"],
    },
    "6x6": {
        "actual_width": 140,
        "actual_height": 140,
        "nominal": "6x6",
        "system": "imperial",
        "use_cases": ["structural posts", "heavy columns", "timber frame"],
    },
}

# ---------------------------------------------------------------------------
# Eurocode EN 338 timber strength classes
# All values: f_mk (bending) and f_vk (shear) in MPa,
#             E_mean (modulus of elasticity) in MPa,
#             rho_k (characteristic density) in kg/m³
# ---------------------------------------------------------------------------

TIMBER_CLASSES = {
    # === Solid timber (softwood) ===
    "C14": {
        "name": "C14",
        "type": "solid",
        "f_mk": 14,
        "f_vk": 3.0,
        "E_mean": 7000,
        "rho_k": 290,
        "description": "Low-grade structural softwood",
    },
    "C16": {
        "name": "C16",
        "type": "solid",
        "f_mk": 16,
        "f_vk": 3.2,
        "E_mean": 8000,
        "rho_k": 310,
        "description": "Common structural grade, general framing",
    },
    "C18": {
        "name": "C18",
        "type": "solid",
        "f_mk": 18,
        "f_vk": 3.4,
        "E_mean": 9000,
        "rho_k": 320,
        "description": "Standard structural softwood",
    },
    "C20": {
        "name": "C20",
        "type": "solid",
        "f_mk": 20,
        "f_vk": 3.6,
        "E_mean": 9500,
        "rho_k": 330,
        "description": "Moderate structural grade",
    },
    "C22": {
        "name": "C22",
        "type": "solid",
        "f_mk": 22,
        "f_vk": 3.8,
        "E_mean": 10000,
        "rho_k": 340,
        "description": "Good structural softwood",
    },
    "C24": {
        "name": "C24",
        "type": "solid",
        "f_mk": 24,
        "f_vk": 4.0,
        "E_mean": 11000,
        "rho_k": 350,
        "description": "High-quality structural grade, most common in timber framing",
    },
    "C27": {
        "name": "C27",
        "type": "solid",
        "f_mk": 27,
        "f_vk": 4.0,
        "E_mean": 11500,
        "rho_k": 370,
        "description": "Superior structural softwood",
    },
    "C30": {
        "name": "C30",
        "type": "solid",
        "f_mk": 30,
        "f_vk": 4.0,
        "E_mean": 12000,
        "rho_k": 380,
        "description": "High-strength structural softwood",
    },
    "C35": {
        "name": "C35",
        "type": "solid",
        "f_mk": 35,
        "f_vk": 4.0,
        "E_mean": 13000,
        "rho_k": 400,
        "description": "Premium structural softwood",
    },
    "C40": {
        "name": "C40",
        "type": "solid",
        "f_mk": 40,
        "f_vk": 4.0,
        "E_mean": 14000,
        "rho_k": 420,
        "description": "Highest grade structural softwood",
    },

    # === Glued laminated timber (glulam) ===
    "GL24h": {
        "name": "GL24h",
        "type": "glulam",
        "f_mk": 24,
        "f_vk": 3.5,
        "E_mean": 11600,
        "rho_k": 385,
        "description": "Standard glulam, homogeneous layup",
    },
    "GL28h": {
        "name": "GL28h",
        "type": "glulam",
        "f_mk": 28,
        "f_vk": 3.5,
        "E_mean": 12600,
        "rho_k": 410,
        "description": "High-strength glulam for beams and columns",
    },
    "GL32h": {
        "name": "GL32h",
        "type": "glulam",
        "f_mk": 32,
        "f_vk": 3.5,
        "E_mean": 13700,
        "rho_k": 430,
        "description": "Premium glulam for long-span and heavy-load applications",
    },
}

# ---------------------------------------------------------------------------
# Joinery types for timber construction
# ---------------------------------------------------------------------------

JOINERY_TYPES = {
    "mortise_tenon": {
        "name": "Mortise and Tenon",
        "description": "A projecting tenon on one member fits into a mortise "
                       "(rectangular hole) in another. The strongest traditional "
                       "timber joint for frame connections.",
        "use_cases": ["post-to-beam", "beam-to-beam", "frame corners", "door frames"],
        "strength_rating": 5,
        "difficulty": 4,
    },
    "half_lap": {
        "name": "Half Lap",
        "description": "Each member is cut to half its depth so they overlap flush. "
                       "Simple, effective joint for crossing or corner connections.",
        "use_cases": ["cross bracing", "frame corners", "plate joints", "light framing"],
        "strength_rating": 3,
        "difficulty": 2,
    },
    "birdsmouth": {
        "name": "Birdsmouth",
        "description": "A V-shaped notch cut into a rafter to sit securely on "
                       "the wall plate. Essential for roof framing.",
        "use_cases": ["rafter-to-wall plate", "roof framing", "pitched roof connections"],
        "strength_rating": 4,
        "difficulty": 3,
    },
    "scarf": {
        "name": "Scarf Joint",
        "description": "Angled or stepped cuts that join two members end-to-end "
                       "to extend their length. Used where single-length timber "
                       "is unavailable.",
        "use_cases": ["beam extension", "plate extension", "sill plates", "ridge beams"],
        "strength_rating": 3,
        "difficulty": 4,
    },
    "dovetail": {
        "name": "Dovetail",
        "description": "Interlocking fan-shaped pins and tails that resist pulling "
                       "apart. Extremely strong in tension.",
        "use_cases": ["beam-to-post", "tie beams", "log construction", "heavy timber"],
        "strength_rating": 5,
        "difficulty": 5,
    },
    "butt_with_bracket": {
        "name": "Butt Joint with Bracket",
        "description": "Members meet end-to-face and are secured with metal "
                       "brackets, plates, or bolts. Fast to assemble, relies "
                       "on hardware for strength.",
        "use_cases": ["quick framing", "temporary structures", "light loads",
                      "repairs", "modern timber frame"],
        "strength_rating": 2,
        "difficulty": 1,
    },
}


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------

def get_lumber(name):
    """Look up a lumber size by nominal name.

    Args:
        name: Nominal lumber name, e.g. '45x145' or '2x4'.

    Returns:
        dict with actual dimensions, system, and use cases,
        or None if not found.
    """
    return LUMBER_SIZES.get(name)


def get_timber_class(name):
    """Look up an EN 338 timber strength class.

    Args:
        name: Strength class name, e.g. 'C24' or 'GL28h'.

    Returns:
        dict with mechanical properties (f_mk, f_vk, E_mean, rho_k),
        or None if not found.
    """
    return TIMBER_CLASSES.get(name)


def get_joinery_for_use_case(use_case):
    """Find all joinery types applicable to a given use case.

    Args:
        use_case: A string describing the use case, e.g. 'roof framing'
                  or 'beam-to-post'. Matches are case-insensitive substrings.

    Returns:
        list of (key, dict) tuples for matching joinery types,
        sorted by strength_rating descending.
    """
    use_lower = use_case.lower()
    matches = []
    for key, joint in JOINERY_TYPES.items():
        for uc in joint["use_cases"]:
            if use_lower in uc.lower() or uc.lower() in use_lower:
                matches.append((key, joint))
                break
    matches.sort(key=lambda x: x[1]["strength_rating"], reverse=True)
    return matches
