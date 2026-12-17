"""
Name:    constants.py
Purpose: Pure constants and enumerations for Re-Volt
"""

# --- Bitfield Constants (Faces) ---
FACE_QUAD = 1  # 0x1
FACE_DOUBLE = 2  # 0x2
FACE_TRANSLUCENT = 4  # 0x4
FACE_MIRROR = 128  # 0x80
FACE_TRANSL_TYPE = 256  # 0x100
FACE_TEXANIM = 512  # 0x200
FACE_NOENV = 1024  # 0x400
FACE_ENV = 2048  # 0x800
FACE_CLOTH = 4096  # 0x1000
FACE_SKIP = 8192  # 0x2000

FACE_PROP_MASK = (
    FACE_DOUBLE |
    FACE_TRANSLUCENT |
    FACE_MIRROR |
    FACE_TRANSL_TYPE |
    FACE_TEXANIM |
    FACE_NOENV |
    FACE_ENV |
    FACE_CLOTH
)

# --- Bitfield Constants (NCP) ---
NCP_QUAD = 1
NCP_DOUBLE = 2
NCP_OBJECT_ONLY = 4
NCP_CAMERA_ONLY = 8
NCP_NON_PLANAR = 16
NCP_NO_SKID = 32
NCP_OIL = 64
NCP_NOCOLL = 128

# --- Bitfield Constants (Fin) ---
FIN_ENV = 1
FIN_HIDE = 2
FIN_NO_MIRROR = 4
FIN_NO_LIGHTS = 8
FIN_SET_MODEL_RGB = 16
FIN_NO_OBJECT_COLLISION = 32
FIN_NO_CAMERA_COLLISION = 64

# --- File Formats ---
FORMAT_UNK = -1
FORMAT_BMP = 0
FORMAT_CAR = 1
FORMAT_TA_CSV = 2
FORMAT_FIN = 3
FORMAT_FOB = 4
FORMAT_HUL = 5
FORMAT_LIT = 6
FORMAT_NCP = 7
FORMAT_PRM = 8
FORMAT_RIM = 9
FORMAT_RTU = 10
FORMAT_TAZ = 11
FORMAT_VIS = 12
FORMAT_W = 13

FORMATS = {
    FORMAT_BMP: "Bitmap (.bm*)",
    FORMAT_CAR: "Car Parameters (.txt)",
    FORMAT_TA_CSV: "Texture Animation Sheet (.ta.csv)",
    FORMAT_FIN: "Instances (.fin)",
    FORMAT_FOB: "Objects (.fob)",
    FORMAT_HUL: "Hull (.hul)",
    FORMAT_LIT: "Lights (.lit)",
    FORMAT_NCP: "Collision (.ncp)",
    FORMAT_PRM: "Mesh (.prm/.m)",
    FORMAT_RIM: "Mirrors (.rim)",
    FORMAT_RTU: "Track Editor (.rtu)",
    FORMAT_TAZ: "Track Zones (.taz)",
    FORMAT_VIS: "Visiboxes (.vis)",
    FORMAT_W: "World (.w)",
}

# --- Limits ---
TEX_PAGES_MAX = 64
TEX_ANIM_MAX = 1024
MATERIALS_MAX = 64
POLY_MAX = 65535
VERT_MAX = 65535

# --- UI Constants ---
BAKE_LIGHTS = [
    ("None", "None", "", -1),
    ("HEMI", "Soft", "", 0),
    ("SUN", "Hard", "", 1)
]

BAKE_LIGHT_ORIENTATIONS = [
    ("X", "X (Horizontal)", "", 0),
    ("Y", "Y (Horizontal)", "", 1),
    ("Z", "Z (Vertical)", "", 2)
]

BAKE_SHADOW_METHODS = [
    ("ADAPTIVE_QMC", "Default (fast)", "", "ALIASED", 0),
    ("CONSTANT_QMC", "Nicer (slow)", "", "ANTIALIASED", 1)
]

TA_CSV_HEADER = "Slot,Frame,Texture,Delay,U0,V0,U1,V1,U2,V2,U3,V3"

# --- Materials ---
# (Note: Keep the tuple structure for Blender UI compatibility)
MATERIALS = (
    ("-1", "NONE", "No material", "POTATO", -1),
    ("0", "DEFAULT", "Default material", "POTATO", 0),
    ("1", "MARBLE", "Marble material", "POTATO", 1),
    ("2", "STONE", "Stone material", "POTATO", 2),
    ("3", "WOOD", "Wood material", "POTATO", 3),
    ("4", "SAND", "Sand material", "POTATO", 4),
    ("5", "PLASTIC", "Plastic material", "POTATO", 5),
    ("6", "CARPETTILE", "Carpet Tile material", "POTATO", 6),
    ("7", "CARPETSHAG", "Carpet Shag material", "POTATO", 7),
    ("8", "BOUNDARY", "Boundary material", "POTATO", 8),
    ("9", "GLASS", "Glass material", "POTATO", 9),
    ("10", "ICE1", "Most slippery ice material", "FREEZE", 10),
    ("11", "METAL", "Metal material", "POTATO", 11),
    ("12", "GRASS", "Grass material", "POTATO", 12),
    ("13", "BUMPMETAL", "Bump metal material", "POTATO", 13),
    ("14", "PEBBLES", "Pebbles material", "POTATO", 14),
    ("15", "GRAVEL", "Gravel material", "POTATO", 15),
    ("16", "CONVEYOR1", "First conveyor material", "POTATO", 16),
    ("17", "CONVEYOR2", "Second conveyor material", "POTATO", 17),
    ("18", "DIRT1", "First dirt material", "POTATO", 18),
    ("19", "DIRT2", "Second dirt material", "POTATO", 19),
    ("20", "DIRT3", "Third dirt material", "POTATO", 20),
    ("21", "ICE2", "Medium slippery ice material", "FREEZE", 21),
    ("22", "ICE3", "Least slippery ice material", "FREEZE", 22),
    ("23", "WOOD2", "Second wood material", "POTATO", 23),
    ("24", "CONVEYOR_MARKET1", "First supermarket conveyor", "POTATO", 24),
    ("25", "CONVEYOR_MARKET2", "Second supermarket conveyor", "POTATO", 25),
    ("26", "PAVING", "Paving material", "POTATO", 26),
    # Dynamically generate the rest to match original logic
    *(("{}".format(i), "MATERIAL{}".format(i), "Custom material", "SOLID", i) for i in range(27, MATERIALS_MAX)),
)
