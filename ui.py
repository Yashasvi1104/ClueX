"""ui.py - every screen of the ClueX game (menu, selection, board, win screen)."""
import random
import tkinter as tk
from tkinter import messagebox

from characters import CHARACTERS, CATEGORIES, describe_answer
from game import Game
from portraits import draw_portrait

# ---------------------------------------------------------------- colours / fonts
BG = "#FFF6E9"
PANEL = "#FFFFFF"
PANEL_ALT = "#FFEFD9"
BORDER = "#EBD9C0"
CORAL, CORAL_DARK = "#FF6B4A", "#E4502D"
PURPLE, PURPLE_DARK = "#6C4CE0", "#5236BF"
GREEN, GREEN_DARK = "#2EB872", "#239A5F"
RED = "#E5484D"
CHARCOAL = "#2D2A32"
GREY = "#8B8794"
DISABLED = "#D9D2C8"
PLAYER_COLOURS = {1: (CORAL, CORAL_DARK), 2: (PURPLE, PURPLE_DARK)}
FONT = "Segoe UI"
TITLE_FONT = "Georgia"


def round_rect(c, x1, y1, x2, y2, r=12, **kw):
    """Draw a rounded rectangle on a canvas."""
    pts = [
        x1 + r, y1,
        x2 - r, y1,
        x2, y1,
        x2, y1 + r,
        x2, y2 - r,
        x2, y2,
        x2 - r, y2,
        x1 + r, y2,
        x1, y2,
        x1, y2 - r,
        x1, y1 + r,
        x1, y1
    ]
    return c.create_polygon(pts, smooth=True, **kw)


# ---------------------------------------------------------------- reusable widgets
class RoundedButton(tk.Canvas):
    """A rounded button with a hover effect and a disabled state."""

    def __init__(
        self,
        parent,
        text,
        command,
        bg=CORAL,
        hover=CORAL_DARK,
        fg="white",
        height=44,
        width=200,
        size=12,
        radius=14,
        parent_bg=None
    ):
        super().__init__(
            parent,
            width=width,
            height=height,
            highlightthickness=0,
            bg=parent_bg or parent.cget("bg"),
            cursor="hand2"
        )

        self.text = text
        self.command = command
        self.fg = fg
        self.size = size
        self.radius = radius
        self.colors = (bg, hover)
        self.enabled = True
        self.hovering = False

        self.bind("<Configure>", lambda e: self.redraw())
        self.bind("<Enter>", lambda e: self._hover(True))
        self.bind("<Leave>", lambda e: self._hover(False))
        self.bind("<Button-1>", self._click)

    def _hover(self, state):
        self.hovering = state
        self.redraw()

    def _click(self, _event):
        if self.enabled and self.command:
            self.command()

    def set_enabled(self, flag):
        self.enabled = flag
        self.config(cursor="hand2" if flag else "arrow")
        self.redraw()

    def set_text(self, text):
        self.text = text
        self.redraw()

    def set_colors(self, bg, hover):
        self.colors = (bg, hover)
        self.redraw()

    def redraw(self):
        self.delete("all")

        w, h = self.winfo_width(), self.winfo_height()

        if w < 10:
            w = int(self.cget("width"))
            h = int(self.cget("height"))

        base, hov = self.colors

        if not self.enabled:
            face, lip, fg = DISABLED, "#C5BDB0", "#9A948B"
        else:
            face = hov if self.hovering else base
            lip = hov
            fg = self.fg

        round_rect(
            self,
            1,
            4,
            w - 1,
            h - 1,
            self.radius,
            fill=lip,
            outline=""
        )

        round_rect(
            self,
            1,
            1,
            w - 1,
            h - 4,
            self.radius,
            fill=face,
            outline=""
        )

        self.create_text(
            w / 2,
            (h - 3) / 2,
            text=self.text,
            fill=fg,
            justify="center",
            font=(FONT, self.size, "bold"),
            width=max(20, w - 24)
        )


class ScrollFrame(tk.Frame):
    """A frame with scrollbars. Put widgets inside .inner."""

    def __init__(self, parent, bg=BG, horizontal=False):
        super().__init__(parent, bg=bg)

        self.canvas = tk.Canvas(
            self,
            bg=bg,
            highlightthickness=0
        )

        self.vbar = tk.Scrollbar(
            self,
            orient="vertical",
            command=self.canvas.yview
        )

        self.canvas.configure(
            yscrollcommand=self.vbar.set
        )

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.canvas.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        self.vbar.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        if horizontal:
            hbar = tk.Scrollbar(
                self,
                orient="horizontal",
                command=self.canvas.xview
            )

            self.canvas.configure(
                xscrollcommand=hbar.set
            )

            hbar.grid(
                row=1,
                column=0,
                sticky="ew"
            )

        self.inner = tk.Frame(
            self.canvas,
            bg=bg
        )

        self.window = self.canvas.create_window(
            (0, 0),
            window=self.inner,
            anchor="nw"
        )

        self.inner.bind(
            "<Configure>",
            self._resize
        )

        self.canvas.bind(
            "<Configure>",
            self._resize
        )

    def _resize(self, _event=None):
        width = max(
            self.canvas.winfo_width(),
            self.inner.winfo_reqwidth()
        )

        self.canvas.itemconfigure(
            self.window,
            width=width
        )

        self.canvas.configure(
            scrollregion=self.canvas.bbox("all")
        )

    def scroll(self, step):
        if self.canvas.yview() != (0.0, 1.0):
            self.canvas.yview_scroll(
                step * 2,
                "units"
            )


class CharacterCard(tk.Canvas):
    """One character card. Normal / flipped / hover / selected states."""

    W, H = 128, 150

    def __init__(
        self,
        parent,
        index,
        on_click,
        bg,
        interactive=True
    ):
        super().__init__(
            parent,
            width=self.W,
            height=self.H,
            bg=bg,
            highlightthickness=0,
            cursor="hand2" if interactive else "arrow"
        )

        self.index = index
        self.char = CHARACTERS[index]
        self.on_click = on_click

        self.flipped = False
        self.selected = False
        self.hover = False

        self.hover_color = CORAL
        self.interactive = interactive

        if interactive:
            self.bind(
                "<Enter>",
                lambda e: self._set_hover(True)
            )

            self.bind(
                "<Leave>",
                lambda e: self._set_hover(False)
            )

            self.bind(
                "<Button-1>",
                lambda e: self.on_click(self.index)
            )

        self.draw()

    def _set_hover(self, state):
        self.hover = state
        self.draw()

    def set_state(
        self,
        flipped=None,
        selected=None,
        hover_color=None
    ):
        if flipped is not None:
            self.flipped = flipped

        if selected is not None:
            self.selected = selected

        if hover_color is not None:
            self.hover_color = hover_color

        self.draw()

    def draw(self):
        self.delete("all")

        W = self.W
        H = self.H
        name = self.char["name"]

        # Shadow
        round_rect(
            self,
            6,
            7,
            W - 2,
            H - 2,
            14,
            fill="#E3D3BC",
            outline=""
        )

        # Flipped card
        if self.flipped:
            edge = (
                self.hover_color
                if self.hover
                else "#4B4653"
            )

            round_rect(
                self,
                2,
                2,
                W - 6,
                H - 8,
                14,
                fill="#6E6877",
                outline=edge,
                width=3 if self.hover else 2
            )

            self.create_text(
                62,
                56,
                text="?",
                font=(TITLE_FONT, 56, "bold"),
                fill="#B9B4C2"
            )

            round_rect(
                self,
                24,
                92,
                100,
                114,
                10,
                fill="#4B4653",
                outline=""
            )

            self.create_text(
                62,
                103,
                text="FLIPPED",
                font=(FONT, 9, "bold"),
                fill="white"
            )

            self.create_text(
                62,
                128,
                text=name,
                font=(FONT, 10),
                fill="#CFCAD8"
            )

            return

        # Normal card
        if self.selected:
            edge = PURPLE
            width = 4
        elif self.hover:
            edge = self.hover_color
            width = 3
        else:
            edge = BORDER
            width = 2

        round_rect(
            self,
            2,
            2,
            W - 6,
            H - 8,
            14,
            fill="white",
            outline=edge,
            width=width
        )

        draw_portrait(
            self,
            self.char,
            self.index,
            14,
            10,
            96
        )

        round_rect(
            self,
            10,
            110,
            114,
            137,
            10,
            fill=CHARCOAL,
            outline=""
        )

        self.create_text(
            62,
            123,
            text=name,
            font=(FONT, 11, "bold"),
            fill="white"
        )

        if self.selected:
            self.create_oval(
                92,
                4,
                116,
                28,
                fill=PURPLE,
                outline="white",
                width=2
            )

            self.create_text(
                104,
                16,
                text="✓",
                font=(FONT, 12, "bold"),
                fill="white"
            )


def build_board(parent, bg, on_click):
    """Build a 5-column x 6-row grid of 30 character cards."""

    grid = tk.Frame(
        parent,
        bg=bg
    )

    grid.pack(pady=8)

    cards = []

    for i in range(len(CHARACTERS)):
        card = CharacterCard(
            grid,
            i,
            on_click,
            bg
        )

        card.grid(
            row=i // 5,
            column=i % 5,
            padx=8,
            pady=8
        )

        cards.append(card)

    return cards


# ---------------------------------------------------------------- screens
class MenuScreen(tk.Frame):

    def __init__(self, app):
        super().__init__(
            app.root,
            bg=BG
        )

        box = tk.Frame(
            self,
            bg=BG
        )

        box.place(
            relx=0.5,
            rely=0.5,
            anchor="center"
        )

        # Character preview
        hero = tk.Canvas(
            box,
            width=580,
            height=122,
            bg=BG,
            highlightthickness=0
        )

        hero.pack(pady=(0, 10))

        for n, idx in enumerate([0, 6, 12, 20, 25]):
            x = n * 116 + 2

            round_rect(
                hero,
                x,
                6,
                x + 108,
                118,
                14,
                fill="#E3D3BC",
                outline=""
            )

            round_rect(
                hero,
                x,
                2,
                x + 106,
                114,
                14,
                fill="white",
                outline=BORDER,
                width=2
            )

            draw_portrait(
                hero,
                CHARACTERS[idx],
                idx,
                x + 9,
                11,
                88
            )

        # ---------------- CHANGE: PROJECT NAME ----------------
        tk.Label(
            box,
            text="CLUEX",
            font=(TITLE_FONT, 56, "bold"),
            bg=BG,
            fg=CORAL
        ).pack()

        tk.Label(
            box,
            text="T H E   U L T I M A T E   C H A R A C T E R   M Y S T E R Y",
            font=(FONT, 11, "bold"),
            bg=BG,
            fg=CHARCOAL
        ).pack(pady=(0, 16))

        pills = tk.Frame(
            box,
            bg=BG
        )

        pills.pack(pady=8)

        for number, label, colour in (
            ("30", "CHARACTERS", CORAL),
            ("6", "ATTRIBUTES", PURPLE),
            ("2", "PLAYERS", GREEN)
        ):
            p = tk.Frame(
                pills,
                bg=PANEL,
                highlightbackground=BORDER,
                highlightthickness=2
            )

            p.pack(
                side="left",
                padx=10
            )

            tk.Label(
                p,
                text=number,
                font=(TITLE_FONT, 28, "bold"),
                bg=PANEL,
                fg=colour
            ).pack(
                padx=26,
                pady=(8, 0)
            )

            tk.Label(
                p,
                text=label,
                font=(FONT, 9, "bold"),
                bg=PANEL,
                fg=GREY
            ).pack(
                pady=(0, 8)
            )

        RoundedButton(
            box,
            "▶  START NEW GAME",
            app.start_new_game,
            height=56,
            width=340,
            size=15,
            parent_bg=BG
        ).pack(pady=(20, 8))

        RoundedButton(
            box,
            "ℹ  HOW TO PLAY",
            app.show_how,
            bg=PURPLE,
            hover=PURPLE_DARK,
            height=46,
            width=340,
            size=12,
            parent_bg=BG
        ).pack(pady=4)

        RoundedButton(
            box,
            "✕  QUIT",
            app.root.destroy,
            bg=CHARCOAL,
            hover="#45414D",
            height=40,
            width=340,
            size=11,
            parent_bg=BG
        ).pack(pady=4)


class HowToScreen(tk.Frame):

    STEPS = [
        "Player 1 secretly chooses a character.",
        "Player 2 secretly chooses a character.",
        "Player 1 asks a YES/NO question by picking a category and an option.",
        "Use the answer to work out which characters are no longer possible.",
        "Click those characters on your board to flip them. Click again to restore a card.",
        "Press ✓ DONE — END MY TURN when you have finished flipping.",
        "Player 2 now takes their turn. Each player keeps their own board!",
        "When you think you know the answer, press 🎯 MAKE A FINAL GUESS. A wrong guess loses the game!",
    ]

    def __init__(self, app):
        super().__init__(
            app.root,
            bg=BG
        )

        RoundedButton(
            self,
            "← BACK TO MENU",
            app.show_menu,
            bg=CHARCOAL,
            hover="#45414D",
            height=40,
            width=190,
            size=11,
            parent_bg=BG
        ).pack(
            anchor="w",
            padx=20,
            pady=14
        )

        sf = ScrollFrame(
            self,
            bg=BG
        )

        sf.pack(
            fill="both",
            expand=True
        )

        box = tk.Frame(
            sf.inner,
            bg=BG
        )

        box.pack(pady=4)

        tk.Label(
            box,
            text="HOW TO PLAY",
            font=(TITLE_FONT, 34, "bold"),
            bg=BG,
            fg=CORAL
        ).pack()

        goal = tk.Frame(
            box,
            bg=PURPLE
        )

        goal.pack(
            fill="x",
            pady=14
        )

        tk.Label(
            goal,
            text="🎯  GOAL: identify your opponent's secret character before they identify yours.",
            font=(FONT, 13, "bold"),
            bg=PURPLE,
            fg="white",
            wraplength=600,
            justify="left",
            padx=18,
            pady=12
        ).pack()

        for n, text in enumerate(self.STEPS, 1):
            row = tk.Frame(
                box,
                bg=PANEL,
                highlightbackground=BORDER,
                highlightthickness=1
            )

            row.pack(
                fill="x",
                pady=5
            )

            badge = tk.Canvas(
                row,
                width=44,
                height=44,
                bg=PANEL,
                highlightthickness=0
            )

            badge.pack(
                side="left",
                padx=12,
                pady=10
            )

            badge.create_oval(
                3,
                3,
                41,
                41,
                fill=CORAL,
                outline=""
            )

            badge.create_text(
                22,
                22,
                text=str(n),
                font=(FONT, 14, "bold"),
                fill="white"
            )

            tk.Label(
                row,
                text=text,
                font=(FONT, 12),
                bg=PANEL,
                fg=CHARCOAL,
                wraplength=520,
                justify="left",
                anchor="w"
            ).pack(
                side="left",
                padx=8,
                pady=10
            )

        tk.Label(
            box,
            text="",
            bg=BG
        ).pack(pady=10)


class PassScreen(tk.Frame):
    """A simple pass-the-computer screen used between players."""

    def __init__(
        self,
        app,
        icon,
        title,
        message,
        button_text,
        command,
        player=1
    ):
        super().__init__(
            app.root,
            bg=BG
        )

        colour, dark = PLAYER_COLOURS[player]

        card = tk.Frame(
            self,
            bg=PANEL,
            highlightbackground=BORDER,
            highlightthickness=2
        )

        card.place(
            relx=0.5,
            rely=0.5,
            anchor="center"
        )

        tk.Label(
            card,
            text=icon,
            font=(FONT, 54),
            bg=PANEL
        ).pack(
            padx=70,
            pady=(30, 0)
        )

        tk.Label(
            card,
            text=title,
            font=(TITLE_FONT, 28, "bold"),
            bg=PANEL,
            fg=colour,
            wraplength=480,
            justify="center"
        ).pack(
            padx=30,
            pady=8
        )

        tk.Label(
            card,
            text=message,
            font=(FONT, 13),
            bg=PANEL,
            fg=CHARCOAL,
            wraplength=460,
            justify="center"
        ).pack(
            padx=30,
            pady=(0, 20)
        )

        RoundedButton(
            card,
            button_text,
            command,
            bg=colour,
            hover=dark,
            height=54,
            width=360,
            size=13,
            parent_bg=PANEL
        ).pack(
            padx=40,
            pady=(0, 34)
        )


class SelectScreen(tk.Frame):
    """Each player secretly picks a character here."""

    def __init__(self, app, player):
        super().__init__(
            app.root,
            bg=BG
        )

        self.app = app
        self.player = player
        self.chosen = None

        colour, dark = PLAYER_COLOURS[player]

        head = tk.Frame(
            self,
            bg=colour
        )

        head.pack(
            fill="x"
        )

        left = tk.Frame(
            head,
            bg=colour
        )

        left.pack(
            side="left",
            padx=24,
            pady=10
        )

        tk.Label(
            left,
            text=f"PLAYER {player}",
            font=(TITLE_FONT, 30, "bold"),
            bg=colour,
            fg="white"
        ).pack(anchor="w")

        tk.Label(
            left,
            text="SELECT YOUR SECRET CHARACTER",
            font=(FONT, 15, "bold"),
            bg=colour,
            fg="white"
        ).pack(anchor="w")

        tk.Label(
            left,
            text="Choose one character and keep it secret.",
            font=(FONT, 11),
            bg=colour,
            fg="#FFF0E8"
        ).pack(anchor="w")

        RoundedButton(
            head,
            "↻ NEW GAME",
            app.confirm_new_game,
            bg=CHARCOAL,
            hover="#45414D",
            height=40,
            width=150,
            size=11,
            parent_bg=colour
        ).pack(
            side="right",
            padx=20
        )

        foot = tk.Frame(
            self,
            bg=PANEL,
            highlightbackground=BORDER,
            highlightthickness=1
        )

        foot.pack(
            side="bottom",
            fill="x"
        )

        self.status = tk.Label(
            foot,
            text="👆 Click a character to choose it.",
            font=(FONT, 12, "bold"),
            bg=PANEL,
            fg=GREY
        )

        self.status.pack(
            side="left",
            padx=24,
            pady=14
        )

        self.lock_btn = RoundedButton(
            foot,
            "🔒  LOCK IN CHARACTER",
            self.lock,
            bg=GREEN,
            hover=GREEN_DARK,
            height=48,
            width=280,
            size=12,
            parent_bg=PANEL
        )

        self.lock_btn.pack(
            side="right",
            padx=24,
            pady=10
        )

        self.lock_btn.set_enabled(False)

        sf = ScrollFrame(
            self,
            bg=BG,
            horizontal=True
        )

        sf.pack(
            fill="both",
            expand=True
        )

        self.cards = build_board(
            sf.inner,
            BG,
            self.choose
        )

        for card in self.cards:
            card.hover_color = colour

    def choose(self, index):
        self.chosen = index

        for card in self.cards:
            card.set_state(
                selected=(card.index == index)
            )

        self.status.config(
            text="✓ Character chosen. Press LOCK IN when you are sure.",
            fg=GREEN_DARK
        )

        self.lock_btn.set_enabled(True)

    def lock(self):
        if self.chosen is not None:
            self.app.lock_secret(
                self.player,
                self.chosen
            )


class GameScreen(tk.Frame):
    """The main board: character grid on the left, question panel on the right."""

    PANEL_W = 350

    def __init__(self, app):
        super().__init__(
            app.root,
            bg=BG
        )

        self.app = app
        self.game = app.game

        self.guess_mode = False
        self.open_cat = None
        self.peek_on = False

        self.option_buttons = []
        self.cat_widgets = {}

        self._build_header()
        self._build_body()
        self.refresh()

    # ---------- building the layout
    def _build_header(self):
        bar = tk.Frame(
            self,
            bg=CHARCOAL,
            height=64
        )

        bar.pack(
            fill="x"
        )

        bar.pack_propagate(False)

        # ---------------- CHANGE: PROJECT NAME ----------------
        tk.Label(
            bar,
            text="🕵  CLUEX",
            font=(TITLE_FONT, 20, "bold"),
            bg=CHARCOAL,
            fg="#FFB59E"
        ).pack(
            side="left",
            padx=20
        )

        RoundedButton(
            bar,
            "↻ NEW GAME",
            self.app.confirm_new_game,
            height=40,
            width=150,
            size=11,
            parent_bg=CHARCOAL
        ).pack(
            side="right",
            padx=16,
            pady=12
        )

        self.turn_badge = tk.Label(
            bar,
            font=(FONT, 14, "bold"),
            fg="white",
            padx=22,
            pady=6
        )

        self.turn_badge.place(
            relx=0.5,
            rely=0.5,
            anchor="center"
        )

    def _build_body(self):
        body = tk.Frame(
            self,
            bg=BG
        )

        body.pack(
            fill="both",
            expand=True
        )

        body.grid_columnconfigure(
            0,
            weight=1
        )

        body.grid_rowconfigure(
            0,
            weight=1
        )

        # ----- left side
        left = tk.Frame(
            body,
            bg=BG
        )

        left.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        left.grid_columnconfigure(
            0,
            weight=1
        )

        left.grid_rowconfigure(
            2,
            weight=1
        )

        info = tk.Frame(
            left,
            bg=PANEL,
            highlightbackground=BORDER,
            highlightthickness=1
        )

        info.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=12,
            pady=(12, 6)
        )

        top = tk.Frame(
            info,
            bg=PANEL
        )

        top.pack(
            fill="x"
        )

        self.board_title = tk.Label(
            top,
            font=(FONT, 13, "bold"),
            bg=PANEL
        )

        self.board_title.pack(
            side="left",
            padx=14,
            pady=(8, 0)
        )

        self.count_label = tk.Label(
            top,
            font=(FONT, 11, "bold"),
            bg=PANEL,
            fg=GREY
        )

        self.count_label.pack(
            side="right",
            padx=14,
            pady=(8, 0)
        )

        tk.Label(
            info,
            text="Click a card to flip it out. Click a flipped card to bring it back.",
            font=(FONT, 10),
            bg=PANEL,
            fg=GREY,
            anchor="w"
        ).pack(
            fill="x",
            padx=14,
            pady=(0, 8)
        )

        self.banner = tk.Label(
            left,
            text="🎯  Click the character you believe is your opponent's secret character.",
            font=(FONT, 13, "bold"),
            bg=PURPLE,
            fg="white",
            wraplength=680,
            pady=10
        )

        self.banner.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=12,
            pady=6
        )

        self.banner.grid_remove()

        scroll = ScrollFrame(
            left,
            bg=BG,
            horizontal=True
        )

        scroll.grid(
            row=2,
            column=0,
            sticky="nsew"
        )

        self.cards = build_board(
            scroll.inner,
            BG,
            self.on_card
        )

        # ----- right side
        right = tk.Frame(
            body,
            bg=PANEL_ALT,
            width=self.PANEL_W,
            highlightbackground=BORDER,
            highlightthickness=1
        )

        right.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        right.pack_propagate(False)

        sf = ScrollFrame(
            right,
            bg=PANEL_ALT
        )

        sf.pack(
            fill="both",
            expand=True
        )

        p = sf.inner

        wrap = self.PANEL_W - 80

        # stats card
        stats = self._card(p)

        tk.Label(
            stats,
            text="📊  QUESTIONS ASKED",
            font=(FONT, 10, "bold"),
            bg=PANEL,
            fg=GREY
        ).pack(
            anchor="w",
            padx=14,
            pady=(10, 4)
        )

        row = tk.Frame(
            stats,
            bg=PANEL
        )

        row.pack(
            fill="x",
            padx=10,
            pady=(0, 10)
        )

        self.stat_labels = {}

        for pl in (1, 2):
            col = tk.Frame(
                row,
                bg=PLAYER_COLOURS[pl][0]
            )

            col.pack(
                side="left",
                expand=True,
                fill="x",
                padx=4
            )

            tk.Label(
                col,
                text=f"PLAYER {pl}",
                font=(FONT, 9, "bold"),
                bg=PLAYER_COLOURS[pl][0],
                fg="white"
            ).pack(
                pady=(6, 0)
            )

            self.stat_labels[pl] = tk.Label(
                col,
                text="0",
                font=(TITLE_FONT, 20, "bold"),
                bg=PLAYER_COLOURS[pl][0],
                fg="white"
            )

            self.stat_labels[pl].pack(
                pady=(0, 6)
            )

        # question accordion
        tk.Label(
            p,
            text="❓  ASK A QUESTION",
            font=(FONT, 13, "bold"),
            bg=PANEL_ALT,
            fg=CHARCOAL
        ).pack(
            anchor="w",
            padx=16,
            pady=(14, 2)
        )

        self.hint = tk.Label(
            p,
            font=(FONT, 10),
            bg=PANEL_ALT,
            fg=GREY,
            wraplength=wrap,
            justify="left",
            anchor="w"
        )

        self.hint.pack(
            fill="x",
            padx=16,
            pady=(0, 4)
        )

        for cat in CATEGORIES:
            self._build_category(
                p,
                cat
            )

        # result card
        tk.Label(
            p,
            text="💬  RESULT",
            font=(FONT, 13, "bold"),
            bg=PANEL_ALT,
            fg=CHARCOAL
        ).pack(
            anchor="w",
            padx=16,
            pady=(14, 2)
        )

        self.result_box = self._card(p)

        self.result_title = tk.Label(
            self.result_box,
            font=(TITLE_FONT, 34, "bold"),
            bg=PANEL
        )

        self.result_title.pack(
            pady=(12, 0)
        )

        self.result_text = tk.Label(
            self.result_box,
            font=(FONT, 11, "bold"),
            bg=PANEL,
            fg=CHARCOAL,
            wraplength=wrap,
            justify="center"
        )

        self.result_text.pack(
            padx=12,
            pady=(2, 4)
        )

        self.result_sub = tk.Label(
            self.result_box,
            font=(FONT, 10),
            bg=PANEL,
            fg=GREY,
            wraplength=wrap,
            justify="center"
        )

        self.result_sub.pack(
            padx=12,
            pady=(0, 12)
        )

        # action buttons
        tk.Label(
            p,
            text="🎮  ACTIONS",
            font=(FONT, 13, "bold"),
            bg=PANEL_ALT,
            fg=CHARCOAL
        ).pack(
            anchor="w",
            padx=16,
            pady=(14, 2)
        )

        act = self._card(p)

        self.done_btn = RoundedButton(
            act,
            "✓  DONE — END MY TURN",
            self.done,
            bg=GREEN,
            hover=GREEN_DARK,
            height=58,
            size=13,
            parent_bg=PANEL
        )

        self.done_btn.pack(
            fill="x",
            padx=12,
            pady=(12, 4)
        )

        self.done_hint = tk.Label(
            act,
            font=(FONT, 9),
            bg=PANEL,
            fg=GREY,
            wraplength=wrap,
            justify="center"
        )

        self.done_hint.pack(
            padx=12
        )

        self.guess_btn = RoundedButton(
            act,
            "🎯  MAKE A FINAL GUESS",
            self.toggle_guess,
            bg=PURPLE,
            hover=PURPLE_DARK,
            height=50,
            size=12,
            parent_bg=PANEL
        )

        self.guess_btn.pack(
            fill="x",
            padx=12,
            pady=(10, 4)
        )

        self.peek_btn = RoundedButton(
            act,
            "👁  PEEK AT MY CHARACTER",
            self.toggle_peek,
            bg=CHARCOAL,
            hover="#45414D",
            height=40,
            size=10,
            parent_bg=PANEL
        )

        self.peek_btn.pack(
            fill="x",
            padx=12,
            pady=(4, 12)
        )

        self.peek_box = tk.Frame(
            act,
            bg=PANEL
        )

        self.peek_box.pack(
            pady=(0, 8)
        )

        tk.Label(
            p,
            text="",
            bg=PANEL_ALT
        ).pack(
            pady=6
        )

    @staticmethod
    def _card(parent):
        f = tk.Frame(
            parent,
            bg=PANEL,
            highlightbackground=BORDER,
            highlightthickness=1
        )

        f.pack(
            fill="x",
            padx=12,
            pady=5
        )

        return f

    def _build_category(self, parent, cat):
        box = self._card(parent)

        head = tk.Frame(
            box,
            bg=PANEL,
            cursor="hand2"
        )

        head.pack(
            fill="x"
        )

        title = tk.Label(
            head,
            text=f"{cat['icon']}  {cat['label'].upper()}",
            font=(FONT, 11, "bold"),
            bg=PANEL,
            fg=CHARCOAL,
            cursor="hand2"
        )

        title.pack(
            side="left",
            padx=12,
            pady=10
        )

        arrow = tk.Label(
            head,
            text="▸",
            font=(FONT, 12, "bold"),
            bg=PANEL,
            fg=CORAL,
            cursor="hand2"
        )

        arrow.pack(
            side="right",
            padx=12
        )

        opts = tk.Frame(
            box,
            bg="#F7F2FF"
        )

        for value in cat["options"]:
            b = RoundedButton(
                opts,
                value,
                lambda c=cat, v=value: self.ask(c, v),
                bg=PURPLE,
                hover=PURPLE_DARK,
                height=38,
                size=11,
                radius=12,
                parent_bg="#F7F2FF"
            )

            b.pack(
                fill="x",
                padx=12,
                pady=4
            )

            self.option_buttons.append(b)

        for w in (head, title, arrow):
            w.bind(
                "<Button-1>",
                lambda e, k=cat["key"]: self.toggle_category(k)
            )

        self.cat_widgets[cat["key"]] = (
            opts,
            arrow
        )

    # ---------- actions
    def toggle_category(self, key):
        """Only one category is open at a time."""

        old = self.open_cat

        if old:
            opts, arrow = self.cat_widgets[old]
            opts.pack_forget()
            arrow.config(text="▸")

        if old == key:
            self.open_cat = None
            return

        opts, arrow = self.cat_widgets[key]

        opts.pack(
            fill="x",
            pady=(0, 8)
        )

        arrow.config(text="▾")
        self.open_cat = key

    def ask(self, cat, value):
        if self.guess_mode:
            return

        if self.game.ask(cat["key"], value) is not None:
            self.refresh()

    def on_card(self, index):
        if self.guess_mode:
            name = CHARACTERS[index]["name"]

            if messagebox.askyesno(
                "Final guess",
                f"Is {name} your opponent's secret character?\n\n"
                "This will end the game!"
            ):
                self.game.make_guess(index)
                self.app.show_win()

            return

        self.game.toggle_flip(index)

        self.cards[index].set_state(
            flipped=index in self.game.flipped[self.game.current]
        )

        self.update_count()

    def toggle_guess(self):
        self.guess_mode = not self.guess_mode

        if self.guess_mode:
            self.banner.grid()
        else:
            self.banner.grid_remove()

        self.refresh()

    def toggle_peek(self):
        self.peek_on = not self.peek_on
        self.refresh_peek()

    def done(self):
        if self.guess_mode or not self.game.end_turn():
            return

        nxt = self.game.current

        self.app.show_pass(
            "🔄",
            "TURN COMPLETE",
            f"Please pass the computer to Player {nxt}.\n"
            f"Player {nxt}, press the button when you are ready.",
            f"I'M PLAYER {nxt} — LET'S GO ▶",
            self.app.show_game,
            nxt
        )

    # ---------- refreshing the display
    def refresh(self):
        g = self.game

        colour, dark = PLAYER_COLOURS[g.current]

        self.turn_badge.config(
            text=f"PLAYER {g.current}'S TURN",
            bg=colour
        )

        self.board_title.config(
            text=f"🃏  PLAYER {g.current}'S BOARD",
            fg=colour
        )

        board = g.flipped[g.current]

        for card in self.cards:
            card.set_state(
                flipped=card.index in board,
                hover_color=(
                    PURPLE
                    if self.guess_mode
                    else colour
                )
            )

        self.update_count()

        for pl in (1, 2):
            self.stat_labels[pl].config(
                text=str(g.questions[pl])
            )

        locked = g.question_asked

        for b in self.option_buttons:
            b.set_enabled(
                not locked and not self.guess_mode
            )

        self.hint.config(
            text=(
                "🔒 You already asked this turn. "
                "Flip cards, then press DONE."
                if locked
                else "Tap a category, then choose an option."
            )
        )

        self.refresh_result()

        self.done_btn.set_enabled(
            locked and not self.guess_mode
        )

        self.done_hint.config(
            text=(
                "Flip cards on the board, then press DONE."
                if locked
                else "Ask a question first to unlock this button."
            )
        )

        self.guess_btn.set_text(
            "✕  CANCEL GUESS"
            if self.guess_mode
            else "🎯  MAKE A FINAL GUESS"
        )

        self.guess_btn.set_colors(
            *(
                (RED, "#C23A3F")
                if self.guess_mode
                else (PURPLE, PURPLE_DARK)
            )
        )

        self.peek_on = False
        self.refresh_peek()

    def update_count(self):
        n = len(
            self.game.flipped[self.game.current]
        )

        self.count_label.config(
            text=f"{n} flipped  •  {30 - n} left"
        )

    def refresh_result(self):
        q = self.game.last_question

        if q is None:
            bg, title, colour = PANEL, "—", GREY

            text = (
                "No question asked yet."
            )

            sub = (
                "Pick a category above and choose an option "
                "to ask about your opponent's secret character."
            )

        else:
            yes = q["answer"]

            bg = (
                "#E3F8EC"
                if yes
                else "#FDE8E8"
            )

            title, colour = (
                ("✓ YES", GREEN)
                if yes
                else ("✕ NO", RED)
            )

            text = describe_answer(
                q["key"],
                q["value"],
                yes
            )

            sub = (
                f"You asked: {q['label']} → {q['value']}\n"
                "Now flip the characters on the board "
                "that cannot be the secret one."
            )

        self.result_box.config(
            bg=bg
        )

        self.result_title.config(
            text=title,
            fg=colour,
            bg=bg
        )

        self.result_text.config(
            text=text,
            bg=bg
        )

        self.result_sub.config(
            text=sub,
            bg=bg
        )

    def refresh_peek(self):
        for w in self.peek_box.winfo_children():
            w.destroy()

        self.peek_btn.set_text(
            "🙈  HIDE MY CHARACTER"
            if self.peek_on
            else "👁  PEEK AT MY CHARACTER"
        )

        if self.peek_on:
            tk.Label(
                self.peek_box,
                text="Your secret character:",
                font=(FONT, 9, "bold"),
                bg=PANEL,
                fg=GREY
            ).pack()

            CharacterCard(
                self.peek_box,
                self.game.secrets[self.game.current],
                None,
                PANEL,
                interactive=False
            ).pack()


class WinScreen(tk.Frame):
    """Victory screen with confetti, revealed characters and statistics."""

    def __init__(self, app):
        super().__init__(
            app.root,
            bg=BG
        )

        g = app.game

        self.canvas = tk.Canvas(
            self,
            bg="#FFEBC9",
            highlightthickness=0
        )

        self.canvas.pack(
            fill="both",
            expand=True
        )

        self.pieces = []

        for _ in range(80):
            x = random.randint(0, 1500)
            y = random.randint(-700, 700)
            s = random.randint(6, 12)

            item = self.canvas.create_rectangle(
                x,
                y,
                x + s,
                y + s * 1.6,
                outline="",
                fill=random.choice([
                    CORAL,
                    PURPLE,
                    GREEN,
                    "#F5A623",
                    "#3B82F6",
                    RED
                ])
            )

            self.pieces.append(
                (item, random.randint(2, 6))
            )

        winner = g.winner

        colour, dark = PLAYER_COLOURS[winner]

        card = tk.Frame(
            self.canvas,
            bg=PANEL,
            highlightbackground=colour,
            highlightthickness=3
        )

        card.place(
            relx=0.5,
            rely=0.5,
            anchor="center"
        )

        tk.Label(
            card,
            text="🏆 VICTORY!",
            font=(TITLE_FONT, 38, "bold"),
            bg=PANEL,
            fg="#F5A623"
        ).pack(
            padx=50,
            pady=(16, 0)
        )

        tk.Label(
            card,
            text=f"PLAYER {winner} WINS",
            font=(FONT, 22, "bold"),
            bg=PANEL,
            fg=colour
        ).pack()

        guessed = CHARACTERS[g.guessed_index]["name"]

        reason = (
            f"Player {g.guesser} correctly guessed {guessed}!"
            if g.guess_correct
            else (
                f"Player {g.guesser} guessed {guessed} — wrong! "
                f"Player {winner} wins."
            )
        )

        tk.Label(
            card,
            text=reason,
            font=(FONT, 12),
            bg=PANEL,
            fg=CHARCOAL,
            wraplength=600
        ).pack(
            pady=(2, 8)
        )

        row = tk.Frame(
            card,
            bg=PANEL
        )

        row.pack(
            padx=20
        )

        for pl in (1, 2):
            self._reveal(
                row,
                pl,
                g,
                highlight=(
                    pl == g.opponent(g.guesser)
                    if g.guess_correct
                    else pl == g.guesser
                )
            )

        stats = tk.Frame(
            card,
            bg=PANEL
        )

        stats.pack(
            pady=8
        )

        for pl in (1, 2):
            tk.Label(
                stats,
                text=(
                    f"Player {pl} asked "
                    f"{g.questions[pl]} question"
                    f"{'s' if g.questions[pl] != 1 else ''}"
                ),
                font=(FONT, 11, "bold"),
                bg=PLAYER_COLOURS[pl][0],
                fg="white",
                padx=14,
                pady=5
            ).pack(
                side="left",
                padx=6
            )

        btns = tk.Frame(
            card,
            bg=PANEL
        )

        btns.pack(
            pady=(4, 18)
        )

        RoundedButton(
            btns,
            "↻  PLAY AGAIN",
            app.start_new_game,
            bg=GREEN,
            hover=GREEN_DARK,
            height=48,
            width=210,
            size=12,
            parent_bg=PANEL
        ).pack(
            side="left",
            padx=8
        )

        RoundedButton(
            btns,
            "🏠  MAIN MENU",
            app.show_menu,
            bg=CHARCOAL,
            hover="#45414D",
            height=48,
            width=210,
            size=12,
            parent_bg=PANEL
        ).pack(
            side="left",
            padx=8
        )

        self.animate()

    def _reveal(self, parent, player, g, highlight):
        char = CHARACTERS[g.secrets[player]]

        colour = PLAYER_COLOURS[player][0]

        box = tk.Frame(
            parent,
            bg="#FFF7EC" if highlight else PANEL,
            highlightbackground=(
                colour
                if highlight
                else BORDER
            ),
            highlightthickness=(
                3
                if highlight
                else 1
            )
        )

        box.pack(
            side="left",
            padx=8,
            pady=4
        )

        tk.Label(
            box,
            text=f"PLAYER {player}'S SECRET",
            font=(FONT, 10, "bold"),
            bg=colour,
            fg="white",
            padx=10,
            pady=3
        ).pack(
            fill="x"
        )

        inner = tk.Frame(
            box,
            bg=box.cget("bg")
        )

        inner.pack(
            padx=10,
            pady=8
        )

        CharacterCard(
            inner,
            g.secrets[player],
            None,
            box.cget("bg"),
            interactive=False
        ).pack(
            side="left",
            padx=(0, 10)
        )

        details = tk.Frame(
            inner,
            bg=box.cget("bg")
        )

        details.pack(
            side="left"
        )

        for label, key in (
            ("Gender", "gender"),
            ("Eye colour", "eyes"),
            ("Hair type", "hair_type"),
            ("Hair colour", "hair_colour"),
            ("Skin tone", "skin"),
            ("Facial hair", "facial")
        ):
            line = tk.Frame(
                details,
                bg=box.cget("bg")
            )

            line.pack(
                anchor="w"
            )

            tk.Label(
                line,
                text=f"{label}:",
                font=(FONT, 10),
                bg=box.cget("bg"),
                fg=GREY,
                width=11,
                anchor="w"
            ).pack(
                side="left"
            )

            tk.Label(
                line,
                text=char[key],
                font=(FONT, 10, "bold"),
                bg=box.cget("bg"),
                fg=CHARCOAL
            ).pack(
                side="left"
            )

    def animate(self):
        """Move confetti down a little, then call ourselves again."""

        try:
            if not self.winfo_exists():
                return

            height = max(
                self.canvas.winfo_height(),
                400
            )

            for item, speed in self.pieces:
                self.canvas.move(
                    item,
                    0,
                    speed
                )

                if self.canvas.coords(item)[1] > height:
                    self.canvas.move(
                        item,
                        0,
                        -height - 60
                    )

            self.after(
                40,
                self.animate
            )

        except tk.TclError:
            pass


# ---------------------------------------------------------------- application
class App:
    """Owns the window and the Game object, and switches between screens."""

    def __init__(self):
        self.root = tk.Tk()

        # ---------------- CHANGE: WINDOW TITLE ----------------
        self.root.title(
            "ClueX — The Ultimate Character Mystery"
        )

        self.root.configure(
            bg=BG
        )

        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()

        w = min(
            1280,
            sw - 40
        )

        h = min(
            800,
            sh - 80
        )

        self.root.geometry(
            f"{w}x{h}+{(sw - w) // 2}+{max(0, (sh - h) // 2 - 20)}"
        )

        self.root.minsize(
            min(1100, w),
            min(660, h)
        )

        self.game = Game()
        self.screen = None

        for seq in (
            "<MouseWheel>",
            "<Button-4>",
            "<Button-5>"
        ):
            self.root.bind_all(
                seq,
                self._wheel
            )

        self.show_menu()

    def run(self):
        self.root.mainloop()

    def _wheel(self, event):
        """Mouse wheel scrolls whichever ScrollFrame is under the mouse."""

        step = (
            -1
            if (
                event.num == 4
                or event.delta > 0
            )
            else 1
        )

        w = event.widget

        while (
            w is not None
            and not isinstance(w, ScrollFrame)
        ):
            w = getattr(
                w,
                "master",
                None
            )

        if w is not None:
            w.scroll(step)

    def _show(self, screen):
        if self.screen is not None:
            self.screen.destroy()

        self.screen = screen

        screen.pack(
            fill="both",
            expand=True
        )

    # ----- navigation
    def show_menu(self):
        self._show(
            MenuScreen(self)
        )

    def show_how(self):
        self._show(
            HowToScreen(self)
        )

    def show_select(self, player):
        self._show(
            SelectScreen(
                self,
                player
            )
        )

    def show_pass(
        self,
        icon,
        title,
        message,
        button_text,
        command,
        player=1
    ):
        self._show(
            PassScreen(
                self,
                icon,
                title,
                message,
                button_text,
                command,
                player
            )
        )

    def show_game(self):
        self._show(
            GameScreen(self)
        )

    def show_win(self):
        self._show(
            WinScreen(self)
        )

    # ----- game flow
    def start_new_game(self):
        self.game.reset()
        self.show_select(1)

    def confirm_new_game(self):
        if messagebox.askyesno(
            "New game",
            "Are you sure you want to start a new game?"
        ):
            self.start_new_game()

    def lock_secret(self, player, index):
        self.game.set_secret(
            player,
            index
        )

        if player == 1:
            self.show_pass(
                "🔒",
                "PLAYER 1 CHARACTER LOCKED",
                "Please pass the computer to Player 2.",
                "I'M PLAYER 2 — CONTINUE ▶",
                lambda: self.show_select(2),
                2
            )

        else:
            self.show_pass(
                "✅",
                "BOTH CHARACTERS LOCKED",
                "Player 1 will start the game.",
                "▶  START GAME",
                self.show_game,
                1
            )