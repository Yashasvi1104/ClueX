"""portraits.py - draws ClueX cartoon faces on a Tkinter Canvas (no image files needed)."""

SKIN = {"Light": "#FFDCC0", "Olive": "#D9A56F", "Dark": "#8A5536"}
SKIN_SHADE = {"Light": "#E8B796", "Olive": "#B8834F", "Dark": "#6B3F26"}
HAIR = {"Black": "#2A2024", "Brown": "#7B4B2A", "Blonde": "#EBC65A"}
EYES = {"Brown": "#6B3F1D", "Blue": "#2F8FE0", "Green": "#3FA55B", "Grey": "#8C99A6"}
BACKGROUNDS = ["#FFE5D9", "#E3F2FD", "#E8F5E9", "#FFF3CD", "#F3E5F5", "#E0F7FA"]
SHIRTS = ["#FF6B4A", "#6C4CE0", "#2EB872", "#3B82F6", "#F5A623", "#E5484D", "#14B8A6"]


def draw_portrait(c, char, index, x, y, size):
    """Draw one cartoon face inside the square (x, y, size, size). Design grid is 100x100."""
    k = size / 100.0
    skin, shade = SKIN[char["skin"]], SKIN_SHADE[char["skin"]]
    hair, eye = HAIR[char["hair_colour"]], EYES[char["eyes"]]
    female = char["gender"] == "Female"
    htype, facial = char["hair_type"], char["facial"]

    def X(v): return x + v * k
    def Y(v): return y + v * k

    def oval(a, b, cc, d, **kw):
        kw.setdefault("outline", "")
        return c.create_oval(X(a), Y(b), X(cc), Y(d), **kw)

    def poly(points, **kw):
        flat = []
        for px, py in points:
            flat += [X(px), Y(py)]
        kw.setdefault("outline", "")
        return c.create_polygon(flat, smooth=True, **kw)

    def line(points, width=2, **kw):
        flat = []
        for px, py in points:
            flat += [X(px), Y(py)]
        return c.create_line(flat, width=max(1.0, width * k), capstyle="round", smooth=True, **kw)

    # 1. background + shoulders (shirt)
    c.create_rectangle(X(0), Y(0), X(100), Y(100), fill=BACKGROUNDS[index % len(BACKGROUNDS)], outline="")
    c.create_arc(X(8), Y(74), X(92), Y(126), start=0, extent=180, fill=SHIRTS[index % len(SHIRTS)], outline="")

    # 2. hair behind the head (long hair, or a bob for short female hair)
    if htype == "Long":
        poly([(20, 44), (22, 22), (36, 10), (50, 8), (64, 10), (78, 22), (80, 44),
              (84, 96), (66, 98), (60, 70), (40, 70), (34, 98), (16, 96)], fill=hair)
    elif htype == "Short" and female:
        poly([(22, 42), (24, 22), (36, 11), (50, 9), (64, 11), (76, 22), (78, 42),
              (80, 66), (70, 70), (66, 56), (34, 56), (30, 70), (20, 66)], fill=hair)

    # 3. neck, collar, ears, head
    c.create_rectangle(X(42), Y(62), X(58), Y(82), fill=shade, outline="")
    c.create_polygon(X(41), Y(78), X(59), Y(78), X(50), Y(91), fill=skin, outline="")
    oval(21, 44, 31, 60, fill=skin)
    oval(69, 44, 79, 60, fill=skin)
    if female:  # small gold earrings
        oval(22, 58, 27, 63, fill="#F5C542")
        oval(73, 58, 78, 63, fill="#F5C542")
    oval(26, 20, 74, 77, fill=skin)

    # 4. hair on top of the head
    if htype == "Bald":
        oval(28, 21, 72, 44, fill=hair, stipple="gray25")      # stubble
        oval(36, 23, 47, 29, fill="white", stipple="gray50")   # shiny head
    else:
        poly([(25, 48), (25, 30), (34, 17), (50, 12), (66, 17), (75, 30), (75, 48),
              (70, 36), (60, 28), (50, 31), (40, 28), (30, 36)], fill=hair)

    # 5. eyebrows and eyes
    line([(33, 41), (40, 39), (46, 41)], width=2.8, fill=hair)
    line([(54, 41), (60, 39), (67, 41)], width=2.8, fill=hair)
    for cx in (40.5, 59.5):
        oval(cx - 6, 44, cx + 6, 54, fill="white", outline=shade)
        oval(cx - 3.8, 45.2, cx + 3.8, 52.8, fill=eye)
        oval(cx - 1.8, 47.2, cx + 1.8, 50.8, fill="#111111")
        oval(cx + 0.4, 46, cx + 2.4, 48, fill="white")
    if female:  # eyelashes
        line([(33, 47), (31, 43)], width=1.8, fill="#222222")
        line([(67, 47), (69, 43)], width=1.8, fill="#222222")

    # 6. nose and cheeks
    line([(50, 50), (47.5, 58), (52, 59)], width=1.8, fill=shade)
    if facial != "Beard":
        oval(29, 56, 38, 62, fill="#FF8F8F", stipple="gray50")
        oval(62, 56, 71, 62, fill="#FF8F8F", stipple="gray50")

    # 7. facial hair + mouth
    if facial == "Beard":
        poly([(26, 50), (28, 70), (38, 82), (50, 86), (62, 82), (72, 70), (74, 50),
              (67, 61), (58, 59), (50, 58), (42, 59), (33, 61)], fill=hair)
        oval(44, 63, 56, 68, fill="#C4504F")
    elif female:
        oval(43, 62, 57, 69, fill="#E0556B")
    else:
        c.create_arc(X(41), Y(58), X(59), Y(72), start=200, extent=140, style="arc",
                     outline="#9B3B3B", width=max(1.5, 2.2 * k))
    if facial in ("Moustache", "Beard"):
        poly([(37, 61), (44, 55), (50, 57), (56, 55), (63, 61), (56, 61), (50, 59), (44, 61)], fill=hair)

    # 8. thin frame around the portrait
    c.create_rectangle(X(0), Y(0), X(100), Y(100), outline="#D9C7AE", width=1)