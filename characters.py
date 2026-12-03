"""characters.py - the 30 characters and the question categories.

Every character is a dictionary like:
    {"name": "Alex", "gender": "Male", "eyes": "Brown", "hair_type": "Short",
     "hair_colour": "Black", "skin": "Light", "facial": "None"}
(Bald characters still have a hair colour - it is drawn as stubble and eyebrows.)
"""

# The six question categories shown in the right-hand panel.
CATEGORIES = [
    {"key": "gender",      "label": "Gender",      "icon": "👤", "options": ["Male", "Female"]},
    {"key": "eyes",        "label": "Eye Colour",  "icon": "👁", "options": ["Brown", "Blue", "Green", "Grey"]},
    {"key": "hair_type",   "label": "Hair Type",   "icon": "💇", "options": ["Bald", "Short", "Long"]},
    {"key": "hair_colour", "label": "Hair Colour", "icon": "🎨", "options": ["Black", "Brown", "Blonde"]},
    {"key": "skin",        "label": "Skin Tone",   "icon": "🖐", "options": ["Light", "Olive", "Dark"]},
    {"key": "facial",      "label": "Facial Hair", "icon": "🧔", "options": ["None", "Moustache", "Beard"]},
]

# name, gender, eyes, hair type, hair colour, skin, facial hair
_RAW = [
    # ---- Black hair (10) ----
    ("Alex",   "Male",   "Brown", "Short", "Black",  "Light", "None"),
    ("Bruno",  "Male",   "Brown", "Bald",  "Black",  "Dark",  "Beard"),
    ("Carlos", "Male",   "Green", "Short", "Black",  "Olive", "Moustache"),
    ("Dev",    "Male",   "Brown", "Short", "Black",  "Olive", "Beard"),
    ("Eli",    "Male",   "Grey",  "Long",  "Black",  "Light", "None"),
    ("Fatima", "Female", "Brown", "Long",  "Black",  "Olive", "None"),
    ("Grace",  "Female", "Blue",  "Short", "Black",  "Light", "None"),
    ("Hana",   "Female", "Brown", "Long",  "Black",  "Dark",  "None"),
    ("Isaac",  "Male",   "Brown", "Bald",  "Black",  "Dark",  "None"),
    ("Jade",   "Female", "Green", "Long",  "Black",  "Olive", "None"),
    # ---- Brown hair (10) ----
    ("Kai",    "Male",   "Blue",  "Short", "Brown",  "Light", "Moustache"),
    ("Leo",    "Male",   "Green", "Short", "Brown",  "Olive", "None"),
    ("Mona",   "Female", "Brown", "Short", "Brown",  "Dark",  "None"),
    ("Nate",   "Male",   "Grey",  "Bald",  "Brown",  "Light", "Beard"),
    ("Olga",   "Female", "Blue",  "Long",  "Brown",  "Light", "None"),
    ("Paul",   "Male",   "Brown", "Long",  "Brown",  "Olive", "Beard"),
    ("Quinn",  "Female", "Green", "Short", "Brown",  "Light", "None"),
    ("Raj",    "Male",   "Brown", "Short", "Brown",  "Dark",  "Moustache"),
    ("Sara",   "Female", "Grey",  "Long",  "Brown",  "Olive", "None"),
    ("Tom",    "Male",   "Blue",  "Bald",  "Brown",  "Light", "None"),
    # ---- Blonde hair (10) ----
    ("Uma",    "Female", "Blue",  "Long",  "Blonde", "Light", "None"),
    ("Victor", "Male",   "Blue",  "Short", "Blonde", "Light", "Moustache"),
    ("Wendy",  "Female", "Green", "Short", "Blonde", "Light", "None"),
    ("Xavier", "Male",   "Grey",  "Long",  "Blonde", "Olive", "Beard"),
    ("Yara",   "Female", "Brown", "Long",  "Blonde", "Olive", "None"),
    ("Zack",   "Male",   "Green", "Bald",  "Blonde", "Light", "None"),
    ("Amy",    "Female", "Grey",  "Short", "Blonde", "Light", "None"),
    ("Ben",    "Male",   "Blue",  "Short", "Blonde", "Dark",  "Beard"),
    ("Chloe",  "Female", "Blue",  "Long",  "Blonde", "Dark",  "None"),
    ("Dan",    "Male",   "Brown", "Short", "Blonde", "Olive", "None"),
]

_KEYS = ["name"] + [cat["key"] for cat in CATEGORIES]
CHARACTERS = [dict(zip(_KEYS, row)) for row in _RAW]


def category_label(key):
    """Return the nice label (e.g. 'Hair Colour') for a category key."""
    for cat in CATEGORIES:
        if cat["key"] == key:
            return cat["label"]
    return key


def describe_answer(key, value, answer):
    """Build the sentence shown under YES / NO, e.g. 'The secret character has blonde hair.'"""
    v = value.lower()
    if key == "gender":
        yes, no = f"is {v}", f"is not {v}"
    elif key == "eyes":
        yes, no = f"has {v} eyes", f"does not have {v} eyes"
    elif key == "hair_type":
        if value == "Bald":
            yes, no = "is bald", "is not bald"
        else:
            yes, no = f"has {v} hair", f"does not have {v} hair"
    elif key == "hair_colour":
        yes, no = f"has {v} hair", f"does not have {v} hair"
    elif key == "skin":
        yes, no = f"has {v} skin", f"does not have {v} skin"
    else:  # facial hair
        if value == "None":
            yes, no = "has no facial hair", "has some facial hair"
        else:
            yes, no = f"has a {v}", f"does not have a {v}"
    return f"The secret character {yes if answer else no}."


def _self_check():
    """Runs when the program starts: makes sure the data follows the project rules."""
    assert len(CHARACTERS) == 30, "There must be exactly 30 characters"
    assert len({c["name"] for c in CHARACTERS}) == 30, "Names must be unique"
    for colour in ("Black", "Brown", "Blonde"):
        assert sum(c["hair_colour"] == colour for c in CHARACTERS) == 10, "Hair colours must be 10/10/10"
    for c in CHARACTERS:
        for cat in CATEGORIES:
            assert c[cat["key"]] in cat["options"], f"Bad value for {c['name']}"
    assert len(CATEGORIES) == 6


_self_check()
