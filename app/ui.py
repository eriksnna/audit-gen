import calendar
import os
import sys
import tkinter as tk
import webbrowser
from datetime import date, datetime
from tkinter import font as tkfont
from tkinter import messagebox, ttk

from app import report, rules, service, storage

BG = "#121214"
PANEL = "#1A1A1E"
FIELD = "#202025"
BORDER = "#25252B"
TEXT = "#F2F2F3"
MUTED = "#8B8B96"
ACCENT = "#FF4A1C"
ACCENT_HOVER = "#FF6A42"
DOTS = "#3A3A43"

STATE_COLORS = {"pending": MUTED, "off": "#52525B", "success": "#4ADE80", "warning": "#FACC15",
                "silent_failure": "#C084FC", "error": "#F87171"}
CHIPS = {"pending": ("#26262C", MUTED), "success": ("#12301F", "#4ADE80"), "warning": ("#33290C", "#FACC15"),
         "silent_failure": ("#2E1F3F", "#C084FC"), "error": ("#3A1A1A", "#F87171")}

TRI_LABELS = ["—", "Sim", "Não"]
TRI_VALUES = [None, True, False]
CATEGORY_LABELS = {"warning": "Alerta", "silent_failure": "Falha silenciosa", "error": "Erro"}
CATEGORY_NAMES = {**CATEGORY_LABELS, "none": "Sem efeito no status"}
CATEGORY_COLORS = {"none": MUTED, "warning": STATE_COLORS["warning"],
                   "silent_failure": STATE_COLORS["silent_failure"], "error": STATE_COLORS["error"]}
MONTHS = ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
          "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"]
WEEKDAYS = ["S", "T", "Q", "Q", "S", "S", "D"]
DATE_FORMAT = "%Y-%m-%d"
POINT_FORMAT = "%Y-%m-%d %H:%M"


class Fonts:
    display = body = mono = None

    @classmethod
    def init(cls):
        available = set(tkfont.families())

        def pick(names, fallback):
            return next((n for n in names if n in available), fallback)

        cls.display = pick(["Outfit", "Bahnschrift", "Century Gothic", "Segoe UI Semibold"], "Helvetica")
        cls.body = pick(["Inter", "Segoe UI", "Helvetica"], "Helvetica")
        cls.mono = pick(["JetBrains Mono", "Cascadia Mono", "Consolas", "Courier New"], "Courier")
        cls.brand = (cls.display, 15)
        cls.title = (cls.display, 22)
        cls.hero = (cls.display, 30)
        cls.normal = (cls.body, 10)
        cls.small = (cls.body, 9)
        cls.bold = (cls.body, 10, "bold")
        cls.caption = (cls.mono, 8)
        cls.value = (cls.mono, 10)
        cls.chip = (cls.mono, 9, "bold")


def load_bundled_fonts():
    if sys.platform != "win32":
        return
    import ctypes
    for path in (storage.ASSETS_DIR / "fonts").glob("*.[ot]tf"):
        ctypes.windll.gdi32.AddFontResourceExW(str(path), 0x10, 0)


def apply_style(root):
    root.configure(bg=BG)
    root.option_add("*TCombobox*Listbox.font", Fonts.normal)
    root.option_add("*TCombobox*Listbox.background", FIELD)
    root.option_add("*TCombobox*Listbox.foreground", TEXT)
    root.option_add("*TCombobox*Listbox.selectBackground", ACCENT)
    root.option_add("*TCombobox*Listbox.selectForeground", "#FFFFFF")
    style = ttk.Style()
    style.theme_use("clam")
    style.configure(".", background=PANEL, foreground=TEXT, font=Fonts.normal, bordercolor=BORDER,
                    lightcolor=PANEL, darkcolor=PANEL, focuscolor=PANEL, troughcolor=PANEL)
    style.configure("Bg.TFrame", background=BG)
    style.configure("Bg.TLabel", background=BG)
    style.configure("TLabel", background=PANEL)
    style.configure("Caption.TLabel", foreground=MUTED, font=Fonts.caption)
    style.configure("Muted.TLabel", foreground=MUTED, font=Fonts.small)
    style.configure("Title.TLabel", font=Fonts.title)
    style.configure("TButton", padding=(14, 7), background="#2A2A31", foreground=TEXT, bordercolor="#2A2A31",
                    lightcolor="#2A2A31", darkcolor="#2A2A31", relief="flat")
    style.map("TButton", background=[("active", "#34343C")], bordercolor=[("active", "#34343C")])
    style.configure("Accent.TButton", background=ACCENT, foreground="#FFFFFF", bordercolor=ACCENT,
                    lightcolor=ACCENT, darkcolor=ACCENT, font=Fonts.bold)
    style.map("Accent.TButton", background=[("active", ACCENT_HOVER), ("disabled", "#40231C")],
              bordercolor=[("active", ACCENT_HOVER), ("disabled", "#40231C")],
              foreground=[("disabled", "#8C6A60")])
    style.configure("Ghost.TButton", background=BG, foreground=MUTED, bordercolor=BG, lightcolor=BG, darkcolor=BG)
    style.map("Ghost.TButton", foreground=[("active", TEXT)], background=[("active", BG)])
    style.configure("Small.TButton", padding=(8, 5), font=Fonts.small)
    style.configure("Link.TButton", padding=(8, 3), font=Fonts.small, background=PANEL, foreground=MUTED,
                    bordercolor=PANEL, lightcolor=PANEL, darkcolor=PANEL)
    style.map("Link.TButton", foreground=[("active", TEXT)], background=[("active", PANEL)],
              bordercolor=[("active", PANEL)])
    style.configure("LinkAccent.TButton", padding=(8, 3), font=Fonts.small, background=PANEL, foreground=ACCENT,
                    bordercolor=PANEL, lightcolor=PANEL, darkcolor=PANEL)
    style.map("LinkAccent.TButton", foreground=[("active", ACCENT_HOVER)], background=[("active", PANEL)],
              bordercolor=[("active", PANEL)])
    for name in ("TEntry", "TSpinbox"):
        style.configure(name, fieldbackground=FIELD, foreground=TEXT, bordercolor=FIELD, lightcolor=FIELD,
                        darkcolor=FIELD, insertcolor=TEXT, padding=6, arrowcolor=MUTED)
        style.map(name, bordercolor=[("focus", ACCENT)], lightcolor=[("focus", ACCENT)], darkcolor=[("focus", ACCENT)])
    style.configure("TCombobox", fieldbackground=FIELD, foreground=TEXT, bordercolor=FIELD, lightcolor=FIELD,
                    darkcolor=FIELD, padding=6, arrowcolor=MUTED, background=FIELD)
    style.map("TCombobox", fieldbackground=[("readonly", FIELD)], foreground=[("readonly", TEXT)],
              bordercolor=[("focus", ACCENT)], selectbackground=[("readonly", FIELD)],
              selectforeground=[("readonly", TEXT)], background=[("active", FIELD)])
    style.configure("TCheckbutton", background=PANEL, foreground=TEXT, indicatorbackground=FIELD,
                    indicatorforeground="#FFFFFF")
    style.map("TCheckbutton", indicatorbackground=[("selected", ACCENT)], background=[("active", PANEL)])
    style.layout("Vertical.TScrollbar", [("Vertical.Scrollbar.trough", {"sticky": "ns", "children": [
        ("Vertical.Scrollbar.thumb", {"expand": "1", "sticky": "nswe"})]})])
    style.configure("Vertical.TScrollbar", background="#2E2E36", troughcolor=PANEL, bordercolor=PANEL,
                    lightcolor="#2E2E36", darkcolor="#2E2E36", arrowsize=8)
    style.map("Vertical.TScrollbar", background=[("active", "#3A3A44"), ("!active", "#2E2E36")],
              lightcolor=[("!active", "#2E2E36")], darkcolor=[("!active", "#2E2E36")])


class Card(tk.Frame):
    def __init__(self, parent, expand=False, width=None, pad=12):
        super().__init__(parent, bg=PANEL, highlightthickness=1, highlightbackground=BORDER,
                         highlightcolor=BORDER)
        self.inner = tk.Frame(self, bg=PANEL)
        self.inner.pack(fill="both", expand=True, padx=pad, pady=pad)
        if width:
            self.configure(width=width)
            self.pack_propagate(False)


def dotted(parent, bg=PANEL):
    canvas = tk.Canvas(parent, height=8, bg=bg, highlightthickness=0, bd=0)

    def draw(event):
        canvas.delete("all")
        canvas.create_line(4, 4, event.width - 4, 4, fill=DOTS, width=3, dash=(1, 6), capstyle="round")

    canvas.bind("<Configure>", draw)
    return canvas


def caption(parent, text):
    return ttk.Label(parent, text=text.upper(), style="Caption.TLabel")


def make_entry(parent, var, width=14, prose=False):
    return ttk.Entry(parent, textvariable=var, width=width, font=Fonts.normal if prose else Fonts.value)


class AutoScrollbar(ttk.Scrollbar):
    def set(self, lo, hi):
        if float(lo) <= 0 and float(hi) >= 1:
            self.grid_remove()
        else:
            self.grid()
        super().set(lo, hi)


def make_list(parent, height, mode=tk.BROWSE, bg=FIELD, select_bg="#2C2C33", select_fg=TEXT):
    frame = tk.Frame(parent, bg=PANEL)
    box = tk.Listbox(frame, height=height, selectmode=mode, exportselection=False, font=Fonts.normal, bg=bg,
                     fg=TEXT, bd=0, highlightthickness=0, selectbackground=select_bg,
                     selectforeground=select_fg, activestyle="none")
    bar = AutoScrollbar(frame, command=box.yview)
    box.configure(yscrollcommand=bar.set)
    frame.columnconfigure(0, weight=1)
    frame.rowconfigure(0, weight=1)
    box.grid(row=0, column=0, sticky="nsew")
    bar.grid(row=0, column=1, sticky="ns")
    return frame, box


def text_box(parent, height):
    return tk.Text(parent, height=height, font=Fonts.normal, bg=FIELD, fg=TEXT, bd=0, wrap="word", padx=8, pady=6,
                   highlightthickness=1, highlightbackground=FIELD, highlightcolor=ACCENT, insertbackground=TEXT)


def tri_box(parent, var):
    return ttk.Combobox(parent, textvariable=var, values=TRI_LABELS, state="readonly", width=8, font=Fonts.value)


def tri_get(var):
    return TRI_VALUES[TRI_LABELS.index(var.get())]


def tri_set(var, value):
    var.set(TRI_LABELS[TRI_VALUES.index(value)])


class CalendarPopup(tk.Toplevel):
    def __init__(self, field, initial, with_time, on_pick):
        top = field.winfo_toplevel()
        super().__init__(top)
        self.configure(bg=PANEL)
        self.title("Escolher data")
        self.resizable(False, False)
        self.transient(top)
        self.with_time = with_time
        self.on_pick = on_pick
        self.selected = initial.date()
        self.year, self.month = initial.year, initial.month
        self.hour = tk.StringVar(value=f"{initial.hour:02d}")
        self.minute = tk.StringVar(value=f"{initial.minute:02d}")

        header = ttk.Frame(self, padding=(12, 12, 12, 4))
        header.pack(fill="x")
        ttk.Button(header, text="‹", width=3, style="Small.TButton", command=lambda: self.shift(-1)).pack(side="left")
        ttk.Button(header, text="›", width=3, style="Small.TButton", command=lambda: self.shift(1)).pack(side="right")
        self.caption = ttk.Label(header, font=Fonts.bold, anchor="center")
        self.caption.pack(side="left", expand=True, fill="x")

        self.days = ttk.Frame(self, padding=(12, 4))
        self.days.pack()

        footer = ttk.Frame(self, padding=12)
        footer.pack(fill="x")
        ttk.Button(footer, text="Agora" if with_time else "Hoje", style="Small.TButton",
                   command=self.pick_today).pack(side="left")
        if with_time:
            ttk.Button(footer, text="OK", style="Accent.TButton", command=self.finish).pack(side="right")
            ttk.Spinbox(footer, from_=0, to=59, wrap=True, width=3, format="%02.0f", font=Fonts.value,
                        textvariable=self.minute).pack(side="right", padx=(2, 12))
            ttk.Label(footer, text=":").pack(side="right")
            ttk.Spinbox(footer, from_=0, to=23, wrap=True, width=3, format="%02.0f", font=Fonts.value,
                        textvariable=self.hour).pack(side="right", padx=2)
        self.draw()
        self.update_idletasks()
        self.geometry(f"+{field.winfo_rootx()}+{field.winfo_rooty() + field.winfo_height() + 4}")
        self.bind("<Escape>", lambda event: self.destroy())
        self.grab_set()

    def shift(self, delta):
        self.month += delta
        if self.month < 1:
            self.month, self.year = 12, self.year - 1
        elif self.month > 12:
            self.month, self.year = 1, self.year + 1
        self.draw()

    def draw(self):
        self.caption.configure(text=f"{MONTHS[self.month - 1]} {self.year}")
        for child in self.days.winfo_children():
            child.destroy()
        for col, name in enumerate(WEEKDAYS):
            ttk.Label(self.days, text=name, style="Caption.TLabel", anchor="center", width=4).grid(row=0, column=col)
        today = date.today()
        for row, week in enumerate(calendar.monthcalendar(self.year, self.month), start=1):
            for col, day in enumerate(week):
                if not day:
                    continue
                current = date(self.year, self.month, day)
                chosen = current == self.selected
                tk.Button(self.days, text=str(day), width=3, bd=0, relief="flat", font=Fonts.value,
                          highlightthickness=0, bg=ACCENT if chosen else PANEL,
                          fg="#FFFFFF" if chosen else (ACCENT if current == today else TEXT),
                          activebackground=FIELD, activeforeground=TEXT, cursor="hand2",
                          command=lambda d=day: self.choose(d)).grid(row=row, column=col, padx=1, pady=1)

    def choose(self, day):
        self.selected = date(self.year, self.month, day)
        if self.with_time:
            self.draw()
        else:
            self.finish()

    def pick_today(self):
        now = datetime.now()
        self.selected = now.date()
        self.year, self.month = now.year, now.month
        self.hour.set(f"{now.hour:02d}")
        self.minute.set(f"{now.minute:02d}")
        if self.with_time:
            self.draw()
        else:
            self.finish()

    def finish(self):
        value = self.selected.isoformat()
        if self.with_time:
            hour = min(max(int(self.hour.get() or 0), 0), 23)
            minute = min(max(int(self.minute.get() or 0), 0), 59)
            value += f" {hour:02d}:{minute:02d}"
        self.destroy()
        self.on_pick(value)


class DateField(ttk.Frame):
    def __init__(self, parent, variable, with_time=False, command=None, style=None):
        super().__init__(parent, style=style or "TFrame")
        self.variable = variable
        self.with_time = with_time
        self.command = command
        self.entry = make_entry(self, variable, 17 if with_time else 11)
        self.entry.pack(side="left")
        ttk.Button(self, text="▾", width=2, style="Small.TButton", command=self.open).pack(side="left", fill="y", padx=(4, 0))
        self.entry.bind("<Return>", lambda event: self.changed())

    def parse(self):
        for fmt in (POINT_FORMAT, DATE_FORMAT):
            try:
                return datetime.strptime(self.variable.get().strip(), fmt)
            except ValueError:
                continue
        return datetime.now()

    def open(self):
        CalendarPopup(self, self.parse(), self.with_time, self.picked)

    def picked(self, value):
        self.variable.set(value)
        self.changed()

    def changed(self):
        if self.command:
            self.command()


class Dialog(tk.Toplevel):
    def __init__(self, parent, title):
        super().__init__(parent)
        self.title(title)
        self.configure(bg=PANEL)
        self.resizable(False, False)
        self.transient(parent)
        self.result = None
        self.body = ttk.Frame(self, padding=20)
        self.body.pack()
        self.bind("<Escape>", lambda event: self.destroy())

    def buttons(self):
        row = ttk.Frame(self.body)
        row.pack(fill="x", pady=(16, 0))
        ttk.Button(row, text="Salvar", style="Accent.TButton", command=self.accept).pack(side="right")
        ttk.Button(row, text="Cancelar", command=self.destroy).pack(side="right", padx=8)

    def show(self):
        self.grab_set()
        self.wait_window()
        return self.result


class CustomAlertDialog(Dialog):
    def __init__(self, parent, current=None):
        super().__init__(parent, "Alerta avulso")
        current = current or {}
        self.title_var = tk.StringVar(value=current.get("title", ""))
        self.category_var = tk.StringVar(value=CATEGORY_LABELS.get(current.get("category"), "Alerta"))
        caption(self.body, "Título (só para você)").pack(anchor="w")
        make_entry(self.body, self.title_var, 52, prose=True).pack(anchor="w", pady=(3, 12))
        caption(self.body, "Categoria").pack(anchor="w")
        ttk.Combobox(self.body, textvariable=self.category_var, values=list(CATEGORY_LABELS.values()),
                     state="readonly", width=22, font=Fonts.value).pack(anchor="w", pady=(3, 12))
        caption(self.body, "Texto para o cliente").pack(anchor="w")
        self.text = text_box(self.body, 5)
        self.text.pack(fill="x", pady=(3, 0))
        self.text.insert("1.0", current.get("client_text", ""))
        self.buttons()

    def accept(self):
        by_label = {v: k for k, v in CATEGORY_LABELS.items()}
        result = {"title": self.title_var.get().strip(),
                  "client_text": self.text.get("1.0", "end").strip(),
                  "category": by_label[self.category_var.get()]}
        if not result["title"] or not result["client_text"]:
            messagebox.showwarning("Alerta avulso", "Preencha o título e o texto para o cliente.", parent=self)
            return
        self.result = result
        self.destroy()


class AlertEditor:
    def __init__(self, catalog_parent, custom_parent, catalog):
        self.catalog = catalog
        self.ids = list(catalog)
        self.extra, self.custom = [], []

        self.catalog_frame = ttk.Frame(catalog_parent)
        caption(self.catalog_frame, "Alertas do catálogo").pack(anchor="w", pady=(0, 6))
        frame, self.catalog_list = make_list(self.catalog_frame, 6, tk.MULTIPLE, select_bg="#3A2219", select_fg="#FFB199")
        frame.pack(fill="both", expand=True)
        for index, alert_id in enumerate(self.ids):
            entry = catalog[alert_id]
            self.catalog_list.insert(tk.END, f'  {entry["name"]}')
            color = CATEGORY_COLORS[entry["category"]]
            self.catalog_list.itemconfig(index, fg=color, selectforeground=color)
        self.detail = tk.Label(self.catalog_frame, text="Passe o mouse sobre um alerta para ver a mensagem do console.",
                               font=Fonts.caption, bg=PANEL, fg=MUTED, anchor="nw", justify="left", height=3,
                               wraplength=340)
        self.detail.pack(fill="x", pady=(6, 0))
        self.hovered = None
        self.catalog_list.bind("<Motion>", self.hover)

        self.custom_frame = ttk.Frame(custom_parent)
        caption(self.custom_frame, "Alertas avulsos · só desta semana").pack(anchor="w", pady=(0, 6))
        frame, self.custom_list = make_list(self.custom_frame, 2)
        frame.pack(fill="x")
        row = ttk.Frame(self.custom_frame)
        row.pack(anchor="e", pady=(6, 0))
        for text, command, style in (("+ Novo", self.add, "LinkAccent.TButton"), ("Editar", self.edit, "Link.TButton"),
                                     ("Remover", self.remove, "Link.TButton")):
            ttk.Button(row, text=text, style=style, width=8, command=command).pack(side="left")

    def hover(self, event):
        index = self.catalog_list.nearest(event.y)
        if index == self.hovered or not 0 <= index < len(self.ids):
            return
        self.hovered = index
        entry = self.catalog[self.ids[index]]
        message = entry.get("console_message") or entry["client_text"]
        self.detail.configure(text=f'{CATEGORY_NAMES[entry["category"]]}  ·  {message}')

    def load(self, block):
        alerts = block.get("alerts", [])
        self.catalog_list.selection_clear(0, tk.END)
        for index, alert_id in enumerate(self.ids):
            if alert_id in alerts:
                self.catalog_list.selection_set(index)
        self.extra = [a for a in alerts if a not in self.catalog]
        self.custom = [dict(c) for c in block.get("custom_alerts", [])]
        self.refresh_custom()

    def dump(self, block):
        block["alerts"] = [self.ids[i] for i in self.catalog_list.curselection()] + self.extra
        block["custom_alerts"] = [dict(c) for c in self.custom]

    def refresh_custom(self):
        self.custom_list.delete(0, tk.END)
        for custom in self.custom:
            self.custom_list.insert(tk.END, f'  [{CATEGORY_LABELS.get(custom.get("category"), "?")}] {custom.get("title", "")}')

    def selected(self):
        selection = self.custom_list.curselection()
        return selection[0] if selection else None

    def add(self):
        result = CustomAlertDialog(self.custom_frame.winfo_toplevel()).show()
        if result:
            self.custom.append(result)
            self.refresh_custom()

    def edit(self):
        index = self.selected()
        if index is None:
            return
        result = CustomAlertDialog(self.custom_frame.winfo_toplevel(), self.custom[index]).show()
        if result:
            self.custom[index] = result
            self.refresh_custom()

    def remove(self):
        index = self.selected()
        if index is not None:
            del self.custom[index]
            self.refresh_custom()


class ExceptionDialog(Dialog):
    def __init__(self, parent, catalog, databases, current=None):
        super().__init__(parent, "Exceção de banco")
        current = current or {}
        self.database_var = tk.StringVar(value=current.get("database", ""))
        self.note_var = tk.StringVar(value=current.get("note", ""))
        caption(self.body, "Banco").pack(anchor="w")
        ttk.Combobox(self.body, textvariable=self.database_var, values=databases, width=30, font=Fonts.value).pack(anchor="w", pady=(3, 12))
        self.alerts = AlertEditor(self.body, self.body, catalog)
        self.alerts.catalog_frame.pack(fill="x")
        self.alerts.custom_frame.pack(fill="x", pady=(12, 0))
        self.alerts.load(current)
        caption(self.body, "Nota (aparece no cartão da instância)").pack(anchor="w", pady=(12, 0))
        make_entry(self.body, self.note_var, 56, prose=True).pack(anchor="w", pady=(3, 0))
        self.buttons()

    def accept(self):
        if not self.database_var.get().strip():
            messagebox.showwarning("Exceção", "Escolha o banco.", parent=self)
            return
        result = {"database": self.database_var.get().strip(), "note": self.note_var.get().strip()}
        self.alerts.dump(result)
        self.result = result
        self.destroy()


class App:
    def __init__(self, root):
        self.root = root
        self.catalog = storage.load_catalog()
        self.week = None
        self.slug = None
        self.items = []
        self.current = None

        root.title("Auditoria semanal de backup")
        root.geometry("1120x840")
        root.minsize(980, 700)
        Fonts.init()
        apply_style(root)
        self.build_top()
        self.build_main()
        self.root.bind("<Control-s>", lambda event: self.save())
        self.show_empty("Nenhuma ficha aberta", "Escolha o cliente e a data no topo\npara abrir a ficha da semana.")

    def build_top(self):
        bar = ttk.Frame(self.root, style="Bg.TFrame", padding=(24, 16))
        bar.pack(fill="x")
        brand = tk.Frame(bar, bg=BG)
        brand.pack(side="left", padx=(0, 32))
        tk.Label(brand, text="auditoria", font=Fonts.brand, bg=BG, fg=TEXT).pack(side="left")
        tk.Label(brand, text=".semanal", font=Fonts.brand, bg=BG, fg=ACCENT).pack(side="left")

        self.client_var = tk.StringVar()
        combo = ttk.Combobox(bar, textvariable=self.client_var, values=storage.list_clients(), state="readonly",
                             width=22, font=Fonts.value)
        combo.pack(side="left")
        combo.bind("<<ComboboxSelected>>", lambda event: self.on_pick())
        self.date_var = tk.StringVar(value=date.today().isoformat())
        DateField(bar, self.date_var, command=self.on_pick, style="Bg.TFrame").pack(side="left", padx=12)

        self.generate_button = ttk.Button(bar, text="Gerar relatório", style="Accent.TButton", command=self.generate)
        self.generate_button.pack(side="right")
        self.save_button = ttk.Button(bar, text="Salvar", command=self.save)
        self.save_button.pack(side="right", padx=8)
        ttk.Button(bar, text="Pasta de saída", style="Ghost.TButton", command=self.open_output).pack(side="right")

        self.status_var = tk.StringVar()
        footer = ttk.Frame(self.root, style="Bg.TFrame", padding=(24, 4, 24, 14))
        footer.pack(fill="x", side="bottom")
        ttk.Label(footer, textvariable=self.status_var, style="Muted.TLabel", background=BG,
                  font=Fonts.caption).pack(side="left")
        self.chip = tk.Label(footer, font=Fonts.chip, padx=12, pady=4, bd=0)
        self.chip.pack(side="right")

    def build_main(self):
        self.main = ttk.Frame(self.root, style="Bg.TFrame")
        self.main.pack(fill="both", expand=True)
        self.main.rowconfigure(0, weight=1)
        self.main.columnconfigure(0, weight=1)
        self.build_workspace()
        self.build_empty()

    def build_empty(self):
        self.empty = ttk.Frame(self.main, style="Bg.TFrame")
        self.empty.grid(row=0, column=0, sticky="nsew")
        center = tk.Frame(self.empty, bg=BG)
        center.place(relx=0.5, rely=0.4, anchor="center")
        self.empty_title = tk.Label(center, font=Fonts.hero, bg=BG, fg=TEXT)
        self.empty_title.pack()
        dotted(center, BG).pack(fill="x", pady=14)
        self.empty_text = tk.Label(center, font=Fonts.normal, bg=BG, fg=MUTED, justify="center")
        self.empty_text.pack(pady=(0, 18))
        self.create_button = ttk.Button(center, text="Criar ficha", style="Accent.TButton", command=self.create_week)

    def build_workspace(self):
        self.workspace = ttk.Frame(self.main, style="Bg.TFrame")
        self.workspace.grid(row=0, column=0, sticky="nsew")
        self.workspace.rowconfigure(0, weight=1)
        self.workspace.columnconfigure(1, weight=1)

        side = Card(self.workspace, expand=True, width=270)
        side.grid(row=0, column=0, sticky="ns", padx=(24, 12), pady=(4, 16))
        caption(side.inner, "Itens").pack(anchor="w", pady=(0, 8))
        frame, self.item_list = make_list(side.inner, 20, bg=PANEL)
        frame.pack(fill="both", expand=True)
        self.item_list.bind("<<ListboxSelect>>", lambda event: self.select())

        editor = ttk.Frame(self.workspace, style="Bg.TFrame")
        editor.grid(row=0, column=1, sticky="nsew", padx=(0, 24), pady=(4, 16))

        head = Card(editor)
        head.pack(fill="x")
        self.kind_label = caption(head.inner, "")
        self.kind_label.pack(anchor="w")
        self.item_title = ttk.Label(head.inner, font=Fonts.title)
        self.item_title.pack(anchor="w", pady=(2, 0))
        dotted(head.inner).pack(fill="x", pady=8)
        self.build_form(head.inner)

        lower = ttk.Frame(editor, style="Bg.TFrame")
        lower.pack(fill="x", pady=10)
        lower.columnconfigure(0, weight=1, uniform="cols")
        lower.columnconfigure(1, weight=1, uniform="cols")
        catalog_card = Card(lower)
        catalog_card.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        right = ttk.Frame(lower, style="Bg.TFrame")
        right.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
        custom_card = Card(right)
        custom_card.pack(fill="x")
        self.alerts = AlertEditor(catalog_card.inner, custom_card.inner, self.catalog)
        self.alerts.catalog_frame.pack(fill="both", expand=True)
        self.alerts.custom_frame.pack(fill="x")

        self.exceptions_box = Card(right)
        caption(self.exceptions_box.inner, "Exceções de banco").pack(anchor="w", pady=(0, 6))
        frame, self.exception_list = make_list(self.exceptions_box.inner, 2)
        frame.pack(fill="x")
        row = ttk.Frame(self.exceptions_box.inner)
        row.pack(anchor="e", pady=(6, 0))
        for text, command, style in (("+ Nova", self.add_exception, "LinkAccent.TButton"),
                                     ("Editar", self.edit_exception, "Link.TButton"),
                                     ("Remover", self.remove_exception, "Link.TButton")):
            ttk.Button(row, text=text, style=style, width=8, command=command).pack(side="left")

        notes = Card(editor)
        notes.pack(fill="x")
        caption(notes.inner, "Observações da semana · vão para o relatório").pack(anchor="w", pady=(0, 6))
        self.observations = text_box(notes.inner, 2)
        self.observations.pack(fill="x")

    def build_form(self, parent):
        self.audited_var = tk.BooleanVar()
        self.protected_var = tk.StringVar()
        self.restore_var = tk.StringVar()
        self.last_point_var = tk.StringVar()
        self.incremental_var = tk.StringVar()
        self.total_var = tk.StringVar()
        self.note_var = tk.StringVar()

        form = ttk.Frame(parent)
        form.pack(fill="x")
        self.audited_toggle = tk.Checkbutton(form, variable=self.audited_var, indicatoron=False, bd=0, font=Fonts.small,
                                             bg=FIELD, activebackground=FIELD, selectcolor="#3A2219", fg=TEXT,
                                             activeforeground=TEXT, padx=12, pady=5, cursor="hand2", highlightthickness=0,
                                             command=self.update_toggle)
        self.audited_toggle.grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 12))
        fields = [
            (1, 0, "Protegido", tri_box(form, self.protected_var), False),
            (1, 1, "Último ponto", DateField(form, self.last_point_var, with_time=True), False),
            (1, 2, "Restauro listou diretórios", tri_box(form, self.restore_var), True),
            (3, 0, "Incremental", make_entry(form, self.incremental_var, 14), True),
            (3, 1, "Total em nuvem", make_entry(form, self.total_var, 14), True),
        ]
        self.server_widgets = []
        for row, col, text, widget, server_only in fields:
            label = caption(form, text)
            label.grid(row=row, column=col, sticky="w", padx=(0, 22))
            widget.grid(row=row + 1, column=col, sticky="w", padx=(0, 22), pady=(3, 6))
            if server_only:
                self.server_widgets += [label, widget]
        caption(form, "Nota · rodapé do relatório").grid(row=5, column=0, columnspan=3, sticky="w")
        make_entry(form, self.note_var, prose=True).grid(row=6, column=0, columnspan=3, sticky="ew", pady=(3, 0))
        form.columnconfigure(2, weight=1)

    def update_toggle(self):
        on = self.audited_var.get()
        self.audited_toggle.configure(text="✓  Auditado nesta semana" if on else "Fora desta auditoria",
                                      fg="#FFB199" if on else MUTED)

    def show_empty(self, title, text, can_create=False):
        self.empty_title.configure(text=title)
        self.empty_text.configure(text=text)
        if can_create:
            self.create_button.pack()
        else:
            self.create_button.pack_forget()
        self.empty.tkraise()
        for button in (self.save_button, self.generate_button):
            button.state(["disabled"])
        self.set_chip("pending", "SEM FICHA")
        self.status_var.set("")

    def show_workspace(self):
        self.workspace.tkraise()
        for button in (self.save_button, self.generate_button):
            button.state(["!disabled"])

    def set_chip(self, state, text):
        background, foreground = CHIPS[state]
        self.chip.configure(text=text, bg=background, fg=foreground)

    def on_pick(self):
        slug = self.client_var.get()
        day = self.date_var.get().strip()
        if not slug:
            return
        if self.week:
            self.write()
        try:
            datetime.strptime(day, DATE_FORMAT)
        except ValueError:
            self.week = None
            self.show_empty("Data inválida", "Use AAAA-MM-DD ou escolha pelo calendário (▾).")
            return
        if storage.week_path(slug, day).exists():
            self.load_week(slug, day)
        else:
            self.week = None
            self.slug = slug
            pretty = datetime.strptime(day, DATE_FORMAT).strftime("%d/%m/%Y")
            self.show_empty("Ficha ainda não criada", f"{slug} não tem ficha em {pretty}.", can_create=True)

    def create_week(self):
        slug, day = self.client_var.get(), self.date_var.get().strip()
        storage.write_json(storage.week_path(slug, day), storage.blank_week(storage.load_client(slug), day))
        self.load_week(slug, day)

    def load_week(self, slug, day):
        self.slug = slug
        self.week = storage.load_week(slug, day)
        self.items = [("servers", s) for s in self.week["servers"]] + \
                     [("sql_instances", s) for s in self.week["sql_instances"]]
        self.current = None
        self.item_list.delete(0, tk.END)
        self.observations.delete("1.0", tk.END)
        self.observations.insert("1.0", self.week.get("observations", ""))
        self.show_workspace()
        self.refresh_items()
        if self.items:
            self.item_list.selection_set(0)
            self.select()
        self.status_var.set(f"{slug.upper()}  ·  {day}")
        self.refresh_result()

    def item_state(self, key, item):
        if not item.get("audited", True):
            return "off"
        mini = {"servers": [item] if key == "servers" else [], "sql_instances": [] if key == "servers" else [item]}
        if rules.find_problems(mini, self.catalog):
            return "pending"
        return rules.item_status(item, self.catalog, key == "servers")

    def refresh_items(self):
        if self.item_list.size() != len(self.items):
            self.item_list.delete(0, tk.END)
            for key, item in self.items:
                kind = "" if key == "servers" else "   SQL"
                self.item_list.insert(tk.END, f'  ●  {item["name"]}{kind}')
        for index, (key, item) in enumerate(self.items):
            color = STATE_COLORS[self.item_state(key, item)]
            self.item_list.itemconfig(index, fg=color, selectforeground=color)

    def select(self):
        self.commit()
        selection = self.item_list.curselection()
        if not selection:
            return
        key, item = self.items[selection[0]]
        self.current = (key, item)
        is_server = key == "servers"
        self.kind_label.configure(text="SERVIDOR" if is_server else "INSTÂNCIA SQL")
        self.item_title.configure(text=item["name"])
        self.audited_var.set(item.get("audited", True))
        self.update_toggle()
        tri_set(self.protected_var, item.get("protected"))
        self.last_point_var.set(item.get("last_point", ""))
        tri_set(self.restore_var, item.get("restore_listed_dirs"))
        self.incremental_var.set(item.get("incremental_size", ""))
        self.total_var.set(item.get("total_size", ""))
        self.note_var.set(item.get("note", ""))
        for widget in self.server_widgets:
            widget.grid() if is_server else widget.grid_remove()
        self.alerts.load(item)
        if is_server:
            self.exceptions_box.pack_forget()
        else:
            self.exceptions_box.pack(fill="x", pady=(10, 0))
            self.refresh_exceptions()
        self.refresh_items()

    def commit(self):
        if not self.current:
            return
        key, item = self.current
        item["audited"] = self.audited_var.get()
        item["protected"] = tri_get(self.protected_var)
        item["last_point"] = self.last_point_var.get().strip()
        item["note"] = self.note_var.get().strip()
        if key == "servers":
            item["restore_listed_dirs"] = tri_get(self.restore_var)
            item["incremental_size"] = self.incremental_var.get().strip()
            item["total_size"] = self.total_var.get().strip()
        self.alerts.dump(item)

    def commit_all(self):
        if self.week:
            self.commit()
            self.week["observations"] = self.observations.get("1.0", "end").strip()

    def refresh_exceptions(self):
        self.exception_list.delete(0, tk.END)
        for exc in self.current[1].get("exceptions", []):
            count = len(exc.get("alerts", [])) + len(exc.get("custom_alerts", []))
            self.exception_list.insert(tk.END, f'  {exc["database"]}  ·  {count} alerta(s)')

    def exception_index(self):
        selection = self.exception_list.curselection()
        return selection[0] if selection else None

    def add_exception(self):
        item = self.current[1]
        result = ExceptionDialog(self.root, self.catalog, item.get("databases", [])).show()
        if result:
            item.setdefault("exceptions", []).append(result)
            self.refresh_exceptions()

    def edit_exception(self):
        index = self.exception_index()
        if index is None:
            return
        item = self.current[1]
        result = ExceptionDialog(self.root, self.catalog, item.get("databases", []), item["exceptions"][index]).show()
        if result:
            item["exceptions"][index] = result
            self.refresh_exceptions()

    def remove_exception(self):
        index = self.exception_index()
        if index is not None:
            del self.current[1]["exceptions"][index]
            self.refresh_exceptions()

    def refresh_result(self):
        problems = rules.find_problems(self.week, self.catalog)
        if problems:
            self.set_chip("pending", f"{len(problems)} PENDÊNCIA(S)")
            return
        today = datetime.strptime(self.week["date"], DATE_FORMAT)
        status = rules.evaluate(self.week, self.catalog, today)["status"]
        self.set_chip(status, report.STATUS_LABELS[status].upper())

    def write(self):
        self.commit_all()
        storage.write_json(storage.week_path(self.slug, self.week["date"]), self.week)

    def save(self):
        if not self.week:
            return
        self.write()
        self.refresh_items()
        self.refresh_result()
        self.status_var.set(f"{self.slug.upper()}  ·  {self.week['date']}  ·  salvo às {datetime.now():%H:%M:%S}")

    def generate(self):
        if not self.week:
            return
        self.save()
        problems = rules.find_problems(self.week, self.catalog)
        if problems:
            shown = "\n".join(f"- {p}" for p in problems[:15])
            more = f"\n... e mais {len(problems) - 15}" if len(problems) > 15 else ""
            messagebox.showwarning("Corrija antes de gerar", shown + more)
            return
        result, html_path, text_path, message = service.generate(self.week, self.catalog)
        self.root.clipboard_clear()
        self.root.clipboard_append(message)
        skipped = f"\nNão documentados: {', '.join(result['skipped'])}" if result["skipped"] else ""
        self.status_var.set(f"RELATÓRIO GERADO  ·  {html_path.name}")
        if messagebox.askyesno("Relatório gerado",
                               f"Status: {report.STATUS_LABELS[result['status']]}{skipped}\n\n"
                               "O texto para o cliente foi copiado.\nAbrir o relatório no navegador (Ctrl+P para PDF)?"):
            webbrowser.open(html_path.as_uri())

    def open_output(self):
        storage.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        if hasattr(os, "startfile"):
            os.startfile(storage.OUTPUT_DIR)
        else:
            webbrowser.open(storage.OUTPUT_DIR.as_uri())


def run():
    load_bundled_fonts()
    root = tk.Tk()
    App(root)
    root.mainloop()
