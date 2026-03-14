"""
JobHunt Pro - Company Target List Module
Pre-loaded 85 companies across 5 tiers with filtering and quick-apply.
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import webbrowser
import database as db

MAIN_BG = "#F4F6F9"
CARD_BG = "#FFFFFF"
ACCENT  = "#2196F3"
GREEN   = "#4CAF50"
YELLOW  = "#FFC107"
RED     = "#F44336"
ORANGE  = "#FF9800"
TEXT_DK = "#1A1A2E"
TEXT_LT = "#666666"
FONT    = "Segoe UI"

TIER_COLORS = {
    1: ("#FF8F00", "Dream 🌟"),
    2: ("#9C27B0", "Stretch 💪"),
    3: ("#2196F3", "Reachable 🎯"),
    4: ("#4CAF50", "Scraping Specialist 🕷"),
    5: ("#00BCD4", "Remote/Global 🌍"),
}

STATUS_OPTS = ["Watchlist", "Applied", "Interviewing", "Pass"]
PRIORITY_OPTS = ["High", "Medium", "Low"]

COLUMNS = [
    ("id",               "#",           35,  False),
    ("name",             "Company",    140,  True),
    ("tier",             "Tier",        50,  False),
    ("role",             "Role",       130,  True),
    ("salary_range",     "Salary",      90,  True),
    ("location",         "Location",   100,  True),
    ("difficulty",       "Difficulty",  90,  True),
    ("skills_required",  "Key Skills", 180,  True),
    ("priority",         "Priority",    70,  False),
    ("status",           "Status",      90,  True),
]


class CompanyTargetModule(tk.Frame):

    def __init__(self, parent, tracker_module=None, **kw):
        super().__init__(parent, bg=MAIN_BG, **kw)
        self.tracker = tracker_module
        self._companies = []
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        # Header
        hdr = tk.Frame(self, bg=MAIN_BG)
        hdr.pack(fill="x", padx=24, pady=(20, 10))
        tk.Label(hdr, text="Company Target List", font=(FONT, 18, "bold"),
                 fg=TEXT_DK, bg=MAIN_BG).pack(side="left")
        tk.Label(hdr, text="85 companies across 5 tiers", font=(FONT, 10),
                 fg=TEXT_LT, bg=MAIN_BG).pack(side="left", padx=12)

        # Tier legend
        legend = tk.Frame(self, bg=MAIN_BG)
        legend.pack(fill="x", padx=24, pady=(0, 8))
        for tier, (color, label) in TIER_COLORS.items():
            tk.Label(legend, text=f"  ● T{tier}: {label}  ",
                     font=(FONT, 8), fg=color, bg=MAIN_BG).pack(side="left")

        # Toolbar
        toolbar = tk.Frame(self, bg=CARD_BG, pady=8)
        toolbar.pack(fill="x", padx=24)

        tk.Button(toolbar, text="＋ Add Company", font=(FONT, 9),
                  fg="white", bg=ACCENT, relief="flat",
                  padx=12, pady=5, cursor="hand2",
                  command=self._add_company).pack(side="left", padx=(8, 4))

        tk.Button(toolbar, text="🔗 Open URL", font=(FONT, 9),
                  fg=TEXT_DK, bg="#EEEEEE", relief="flat",
                  padx=12, pady=5, cursor="hand2",
                  command=self._open_url).pack(side="left", padx=4)

        tk.Button(toolbar, text="📋 Mark Applied", font=(FONT, 9),
                  fg="white", bg=GREEN, relief="flat",
                  padx=12, pady=5, cursor="hand2",
                  command=self._mark_applied).pack(side="left", padx=4)

        # Filters
        ff = tk.Frame(toolbar, bg=CARD_BG)
        ff.pack(side="right", padx=8)

        tk.Label(ff, text="Tier:", font=(FONT, 9), fg=TEXT_LT,
                 bg=CARD_BG).pack(side="left")
        self.tier_filter = tk.StringVar(value="All")
        ttk.Combobox(ff, textvariable=self.tier_filter,
                     values=["All", "1", "2", "3", "4", "5"],
                     state="readonly", width=4).pack(side="left", padx=4)
        self.tier_filter.trace_add("write", lambda *_: self._apply_filter())

        tk.Label(ff, text="Priority:", font=(FONT, 9), fg=TEXT_LT,
                 bg=CARD_BG).pack(side="left", padx=(8, 2))
        self.prio_filter = tk.StringVar(value="All")
        ttk.Combobox(ff, textvariable=self.prio_filter,
                     values=["All"] + PRIORITY_OPTS,
                     state="readonly", width=7).pack(side="left", padx=4)
        self.prio_filter.trace_add("write", lambda *_: self._apply_filter())

        tk.Label(ff, text="Status:", font=(FONT, 9), fg=TEXT_LT,
                 bg=CARD_BG).pack(side="left", padx=(8, 2))
        self.stat_filter = tk.StringVar(value="All")
        ttk.Combobox(ff, textvariable=self.stat_filter,
                     values=["All"] + STATUS_OPTS,
                     state="readonly", width=9).pack(side="left", padx=4)
        self.stat_filter.trace_add("write", lambda *_: self._apply_filter())

        tk.Label(ff, text="🔍", font=(FONT, 10), bg=CARD_BG).pack(side="left", padx=(8, 2))
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._apply_filter())
        tk.Entry(ff, textvariable=self.search_var, font=(FONT, 9),
                 width=14, relief="solid", bd=1).pack(side="left")

        # Table
        table_frame = tk.Frame(self, bg=MAIN_BG)
        table_frame.pack(fill="both", expand=True, padx=24, pady=(8, 16))

        style = ttk.Style()
        style.configure("Co.Treeview", font=(FONT, 9), rowheight=26)
        style.configure("Co.Treeview.Heading", font=(FONT, 9, "bold"))

        cols = [c[0] for c in COLUMNS]
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings",
                                  style="Co.Treeview", selectmode="browse")

        for key, label, width, stretch in COLUMNS:
            self.tree.heading(key, text=label,
                              command=lambda k=key: self._sort_by(k))
            self.tree.column(key, width=width, minwidth=30, stretch=stretch)

        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        vsb.pack(side="right", fill="y")
        hsb.pack(side="bottom", fill="x")
        self.tree.pack(fill="both", expand=True)

        # Colour tags per tier
        for tier, (color, _) in TIER_COLORS.items():
            self.tree.tag_configure(f"tier{tier}", foreground=color)
        self.tree.tag_configure("applied", background="#E8F5E9")
        self.tree.tag_configure("interviewing", background="#FFF9C4")
        self.tree.tag_configure("pass", background="#E3F2FD")

        self.count_var = tk.StringVar(value="")
        tk.Label(self, textvariable=self.count_var, font=(FONT, 8),
                 fg=TEXT_LT, bg=MAIN_BG).pack(anchor="e", padx=28, pady=(0, 4))

    # ── Data ──────────────────────────────────────────────────────────────
    def refresh(self):
        self._companies = db.get_all_companies()
        self._apply_filter()

    def _apply_filter(self):
        tier_f = self.tier_filter.get()
        prio_f = self.prio_filter.get()
        stat_f = self.stat_filter.get()
        search = self.search_var.get().lower()

        filtered = [c for c in self._companies if
                    (tier_f == "All" or str(c["tier"]) == tier_f) and
                    (prio_f == "All" or c["priority"] == prio_f) and
                    (stat_f == "All" or c["status"] == stat_f) and
                    (not search or search in c["name"].lower() or
                     search in (c["skills_required"] or "").lower())]

        self.tree.delete(*self.tree.get_children())
        for c in filtered:
            vals = tuple(c.get(k, "") for k, *_ in COLUMNS)
            tags = [f"tier{c['tier']}"]
            if c["status"] == "Applied":     tags.append("applied")
            elif c["status"] == "Interviewing": tags.append("interviewing")
            elif c["status"] == "Pass":      tags.append("pass")
            self.tree.insert("", "end", iid=str(c["id"]), values=vals, tags=tags)

        self.count_var.set(f"{len(filtered)} companies")

    def _get_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Select", "Please select a company first.")
            return None
        cid = int(sel[0])
        return next((c for c in self._companies if c["id"] == cid), None)

    def _open_url(self):
        c = self._get_selected()
        if c and c.get("apply_url"):
            webbrowser.open(c["apply_url"])

    def _mark_applied(self):
        c = self._get_selected()
        if not c:
            return
        db.update_company(c["id"], {"status": "Applied"})
        if self.tracker:
            self.tracker.add_from_company(c["name"], c["role"], c.get("apply_url", ""))
        self.refresh()
        messagebox.showinfo("Added", f"{c['name']} marked as Applied and added to Job Tracker!")

    def _add_company(self):
        AddCompanyDialog(self, on_save=lambda d: (db.add_company(d), self.refresh()))

    def _sort_by(self, col):
        rows = [(self.tree.set(k, col), k) for k in self.tree.get_children("")]
        rows.sort()
        for i, (_, k) in enumerate(rows):
            self.tree.move(k, "", i)


class AddCompanyDialog(tk.Toplevel):
    def __init__(self, parent, on_save=None):
        super().__init__(parent)
        self.on_save = on_save
        self.title("Add Company")
        self.geometry("440x460")
        self.configure(bg=CARD_BG)
        self.grab_set()
        self._build()

    def _build(self):
        f = tk.Frame(self, bg=CARD_BG, padx=20, pady=16)
        f.pack(fill="both", expand=True)
        f.columnconfigure(1, weight=1)

        fields = {}

        def row(label, key, r, default=""):
            tk.Label(f, text=label, font=(FONT, 9), fg=TEXT_LT,
                     bg=CARD_BG).grid(row=r, column=0, sticky="w", pady=3, padx=(0, 10))
            v = tk.StringVar(value=default)
            tk.Entry(f, textvariable=v, font=(FONT, 10), relief="solid",
                     bd=1).grid(row=r, column=1, sticky="ew", pady=3)
            fields[key] = v

        def combo_row(label, key, vals, r, default=""):
            tk.Label(f, text=label, font=(FONT, 9), fg=TEXT_LT,
                     bg=CARD_BG).grid(row=r, column=0, sticky="w", pady=3, padx=(0, 10))
            v = tk.StringVar(value=default)
            ttk.Combobox(f, textvariable=v, values=vals, state="readonly",
                         font=(FONT, 10)).grid(row=r, column=1, sticky="ew", pady=3)
            fields[key] = v

        row("Company Name*", "name", 0)
        combo_row("Tier", "tier", ["1", "2", "3", "4", "5"], 1, "3")
        row("Role", "role", 2)
        row("Salary Range", "salary_range", 3)
        row("Location", "location", 4)
        row("Apply URL", "apply_url", 5)
        combo_row("Difficulty", "difficulty", ["Easy", "Easy-Medium", "Medium", "Medium-Hard", "Hard", "Very Hard"], 6, "Medium")
        row("Skills Required", "skills_required", 7)
        combo_row("Priority", "priority", PRIORITY_OPTS, 8, "Medium")

        tk.Button(f, text="Save", font=(FONT, 10, "bold"),
                  fg="white", bg=ACCENT, relief="flat",
                  padx=20, pady=6, cursor="hand2",
                  command=lambda: self._save(fields)).grid(
                      row=9, column=0, columnspan=2, pady=16)

    def _save(self, fields):
        data = {k: v.get() for k, v in fields.items()}
        try:
            data["tier"] = int(data.get("tier", 3))
        except:
            data["tier"] = 3
        if not data.get("name"):
            messagebox.showerror("Validation", "Company name required.")
            return
        if self.on_save:
            self.on_save(data)
        self.destroy()
