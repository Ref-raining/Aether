"""
Hard-coded scene templates that simulate WorldLabs AI generation output.

The worker picks one of these based on keywords in the prompt.
"""

CYBERPUNK_ISLAND = {
    "scene": {
        "camera": {"position": [0, 8, 15], "fov": 75},
        "environment": {
            "sky": {"type": "gradient", "args": ["#0a001a", "#1a0033", "#330066"]},
            "fog": {"color": "#1a0033", "near": 20, "far": 80},
            "physics": {"gravity": [0, -9.8, 0]},
        },
    },
    "entities": [
        {
            "name": "base_island",
            "type": "mesh",
            "geometry": "cylinder",
            "args": [12, 10, 3, 8],
            "position": [0, -2, 0],
            "scale": [1, 1, 1],
            "material": {"color": "#1a1a2e", "roughness": 0.8},
            "physics": "fixed",
        },
        {
            "name": "neon_tower_1",
            "type": "mesh",
            "geometry": "box",
            "args": [2, 12, 2],
            "position": [-4, 4, -3],
            "scale": [1, 1, 1],
            "material": {"color": "#0f0f23", "emissive": "#ff00ff", "emissiveIntensity": 0.3},
            "physics": "fixed",
        },
        {
            "name": "neon_tower_2",
            "type": "mesh",
            "geometry": "box",
            "args": [3, 8, 3],
            "position": [5, 2, -2],
            "scale": [1, 1, 1],
            "material": {"color": "#0f0f23", "emissive": "#00ffff", "emissiveIntensity": 0.4},
            "physics": "fixed",
        },
        {
            "name": "floating_crystal",
            "type": "mesh",
            "geometry": "octahedron",
            "args": [1.5],
            "position": [0, 10, 0],
            "scale": [1, 1.5, 1],
            "material": {"color": "#ff00ff", "emissive": "#ff00ff", "emissiveIntensity": 0.8, "transparent": True, "opacity": 0.7},
            "animation": {"type": "float", "amplitude": 1.0, "speed": 0.5},
            "physics": "dynamic",
        },
        {
            "name": "hologram_ring",
            "type": "mesh",
            "geometry": "torus",
            "args": [4, 0.1, 16, 64],
            "position": [0, 6, 0],
            "material": {"color": "#00ffff", "emissive": "#00ffff", "emissiveIntensity": 1.0, "transparent": True, "opacity": 0.5},
            "animation": {"type": "rotate", "axis": "y", "speed": 0.3},
            "physics": "kinematic",
        },
        {
            "name": "point_light_pink",
            "type": "light",
            "lightType": "point",
            "color": "#ff00ff",
            "intensity": 2.0,
            "position": [-4, 10, -3],
        },
        {
            "name": "point_light_cyan",
            "type": "light",
            "lightType": "point",
            "color": "#00ffff",
            "intensity": 2.0,
            "position": [5, 8, -2],
        },
    ],
}

FANTASY_ISLAND = {
    "scene": {
        "camera": {"position": [0, 5, 12], "fov": 70},
        "environment": {
            "sky": {"type": "gradient", "args": ["#87CEEB", "#E0F7FA"]},
            "physics": {"gravity": [0, -9.8, 0]},
        },
    },
    "entities": [
        {
            "name": "floating_earth",
            "type": "mesh",
            "geometry": "sphere",
            "args": [8, 32, 32],
            "position": [0, -4, 0],
            "scale": [1, 0.5, 1],
            "material": {"color": "#4a7c59", "roughness": 0.9},
            "physics": "fixed",
        },
        {
            "name": "tree_trunk",
            "type": "mesh",
            "geometry": "cylinder",
            "args": [0.5, 0.3, 4, 8],
            "position": [0, 1, 0],
            "material": {"color": "#8B4513", "roughness": 1.0},
            "physics": "fixed",
        },
        {
            "name": "tree_crown",
            "type": "mesh",
            "geometry": "sphere",
            "args": [2.5, 16, 16],
            "position": [0, 4, 0],
            "material": {"color": "#228B22", "roughness": 0.8},
            "physics": "fixed",
        },
        {
            "name": "waterfall_stream",
            "type": "mesh",
            "geometry": "cylinder",
            "args": [0.3, 0.5, 6, 8],
            "position": [5, -3, 2],
            "material": {"color": "#4FC3F7", "transparent": True, "opacity": 0.6},
            "animation": {"type": "flow", "speed": 1.0},
            "physics": "kinematic",
        },
        {
            "name": "magic_orb",
            "type": "mesh",
            "geometry": "sphere",
            "args": [0.5, 16, 16],
            "position": [-3, 3, 2],
            "material": {"color": "#FFD700", "emissive": "#FFD700", "emissiveIntensity": 0.6},
            "animation": {"type": "float", "amplitude": 0.5, "speed": 0.8},
            "physics": "dynamic",
        },
        {
            "name": "sunlight",
            "type": "light",
            "lightType": "directional",
            "color": "#FFFACD",
            "intensity": 1.5,
            "position": [10, 15, 5],
        },
    ],
}

DEFAULT_ISLAND = {
    "scene": {
        "camera": {"position": [0, 5, 10], "fov": 75},
        "environment": {
            "sky": {"type": "gradient", "args": ["#111111", "#333333"]},
            "physics": {"gravity": [0, -9.8, 0]},
        },
    },
    "entities": [
        {
            "name": "base_island",
            "type": "mesh",
            "geometry": "cylinder",
            "args": [10, 8, 2, 6],
            "position": [0, -1, 0],
            "scale": [1, 1, 1],
            "material": {"color": "#2a2a2a", "roughness": 0.9},
            "physics": "fixed",
        },
        {
            "name": "beacon",
            "type": "mesh",
            "geometry": "cone",
            "args": [1, 4, 8],
            "position": [0, 2, 0],
            "material": {"color": "#ff6600", "emissive": "#ff6600", "emissiveIntensity": 0.5},
            "animation": {"type": "rotate", "axis": "y", "speed": 0.5},
            "physics": "fixed",
        },
        {
            "name": "ambient_light",
            "type": "light",
            "lightType": "ambient",
            "color": "#404040",
            "intensity": 0.5,
        },
        {
            "name": "spot_light",
            "type": "light",
            "lightType": "point",
            "color": "#ff6600",
            "intensity": 3.0,
            "position": [0, 8, 0],
        },
    ],
}


def pick_template(prompt: str) -> dict:
    """Select a scene template based on keywords in the prompt."""
    lower = prompt.lower()
    if any(kw in lower for kw in ["cyber", "赛博", "neon", "霓虹", "punk"]):
        return CYBERPUNK_ISLAND
    if any(kw in lower for kw in ["fantasy", "幻想", "magic", "魔法", "forest", "森林"]):
        return FANTASY_ISLAND
    return DEFAULT_ISLAND
