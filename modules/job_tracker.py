"""
JobHunt Pro - Job Tracker Module
Full CRUD table for tracking job applications.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date
import database as db

# ── Colours ──────────────────────────────────────────────────────────────────
NAV_BG   = "#1E3A5F"
MAIN_BG  = "#F4F6F9"
CARD_BG  = "#FFFFFF"
ACCENT   = "#2196F3"
GREEN    = "#4CAF50"
YELLOW   = "#FFC107"
RED      = "#F44336"
ORANGE   = "#FF9800"
TEXT_DK  = "#1A1A2E"
TEXT_LT  = "#666666"
FONT     = "Segoe UI"

STATUS_COLORS = {
    "Not Applied":     ("#E3F2FD", "#1565C0"),
    "Applied":         ("#E8F5E9", "#2E7D32"),
    "Screening Call":  ("#FFF9C4", "#F57F17"),
    "Technical Round": ("#FFF3E0", "#E65100"),
    "HR Round":        ("#F3E5F5", "#6A1B9A"),
    "Offer":           ("#E8F5E9", "#1B5E20"),
    "Rejected":        ("#FFEBEE", "#B71C1C"),
    "On Hold":         ("#ECEFF1", "#37474F"),
}

STATUSES = list(STATUS_COLORS.keys())

COLUMNS = [
    ("id",                "#",               40,  False),
    ("company_name",      "Company",         140, True),
    ("role",              "Role",            130, True),
    ("platform",          "Platform",         90, True),
    ("applied_date",      "Applied",          90, True),
    ("jd_match_percent",  "JD Match%",        75, True),
    ("resume_sent",       "Resume",           60, True),
    ("cover_letter",      "Cover Letter",     80, True),
    ("status",            "Status",          120, True),
    ("follow_up_date",    "Follow-up",        90, True),
    ("recruiter_contact", "Recruiter",       120, True),
    ("salary_range",      "Salary",           90, True),
    ("notes",             "Notes",           160, True),
]


class JobDialog(tk.Toplevel):
    """Add / Edit job dialog."""

    def __init__(self, parent, job=None, on_save=None):
        super().__init__(parent)
        self.job = job or {}
        self.on_save = on_save
        self.title("Edit Job" if job else "Add New Job")
        self.resizable(True, True)
        self.geometry("560x620")
        self.configure(bg=CARD_BG)
        self.grab_set()
        self._build()

    def _row(self, parent, label, widget_fn, row):
        tk.Label(parent, text=label, font=(FONT, 9), fg=TEXT_LT,
                 bg=CARD_BG, anchor="w").grid(row=row, column=0, sticky="w",
                                               padx=(0, 10), pady=4)
        w = widget_fn(parent)
        w.grid(row=row, column=1, sticky="ew", pady=4)
        return w

    def _build(self):
        self.columnconfigure(0, weight=1)

        main = tk.Frame(self, bg=CARD_BG, padx=20, pady=16)
        main.pack(fill="both", expand=True)
        main.columnconfigure(1, weight=1)

        j = self.job
        fields = {}

        def entry(key, default=""):
            def make(p):
                v = tk.StringVar(value=j.get(key, default))
                e = tk.Entry(p, textvariable=v, font=(FONT, 10),
                             relief="solid", bd=1)
                fields[key] = v
                return e
            return make

        def combo(key, values, default=""):
            def make(p):
                v = tk.StringVar(value=j.get(key, default))
                c = ttk.Combobox(p, textvariable=v, values=values,
                                 state="readonly", font=(FONT, 10))
                fields[key] = v
                return c
            return make

        def check(key):
            def make(p):
                v = tk.BooleanVar(value=bool(j.get(key, 0)))
                c = tk.Checkbutton(p, variable=v, bg=CARD_BG,
                                   activebackground=CARD_BG)
                fields[key] = v
                return c
            return make

        row = 0
        self._row(main, "Company Name*", entry("company_name"), row); row += 1
        self._row(main, "Role*", entry("role"), row); row += 1
        self._row(main, "Platform", entry("platform"), row); row += 1
        self._row(main, "Apply URL", entry("apply_url"), row); row += 1
        self._row(main, "Applied Date", entry("applied_date", date.today().isoformat()), row); row += 1
        self._row(main, "Follow-up Date", entry("follow_up_date"), row); row += 1
        self._row(main, "JD Match %", entry("jd_match_percent", "0"), row); row += 1
        self._row(main, "Salary Range", entry("salary_range"), row); row += 1
        self._row(main, "Recruiter Contact", entry("recruiter_contact"), row); row += 1
        self._row(main, "Status", combo("status", STATUSES, "Applied"), row); row += 1
        self._row(main, "Resume Sent", check("resume_sent"), row); row += 1
        self._row(main, "Cover Letter", check("cover_letter"), row); row += 1

        tk.Label(main, text="Notes", font=(FONT, 9), fg=TEXT_LT,
                 bg=CARD_BG, anchor="w").grid(row=row, column=0, sticky="nw", pady=4)
        notes_text = tk.Text(main, height=4, font=(FONT, 10), relief="solid", bd=1)
        notes_text.insert("1.0", j.get("notes", ""))
        notes_text.grid(row=row, column=1, sticky="ew", pady=4)
        row += 1

        # Buttons
        btn_row = tk.Frame(main, bg=CARD_BG)
        btn_row.grid(row=row, column=0, columnspan=2, pady=(12, 0))
        tk.Button(btn_row, text="Save", font=(FONT, 10, "bold"),
                  fg="white", bg=ACCENT, relief="flat",
                  padx=20, pady=6, cursor="hand2",
                  command=lambda: self._save(fields, notes_text)).pack(side="left", padx=6)
        tk.Button(btn_row, text="Cancel", font=(FONT, 10),
                  fg=TEXT_LT, bg="#EEEEEE", relief="flat",
                  padx=20, pady=6, cursor="hand2",
                  command=self.destroy).pack(side="left")

        self.fields = fields

    def _save(self, fields, notes_widget):
        data = {k: v.get() for k, v in fields.items()}
        data["notes"] = notes_widget.get("1.0", "end-1c")
        # Convert booleans
        for bk in ("resume_sent", "cover_letter"):
            data[bk] = 1 if data.get(bk) else 0
        try:
            data["jd_match_percent"] = int(data.get("jd_match_percent", 0))
        except:
            data["jd_match_percent"] = 0

        if not data.get("company_name") or not data.get("role"):
            messagebox.showerror("Validation", "Company Name and Role are required.")
            return

        if self.on_save:
            self.on_save(data)
        self.destroy()


class JobTrackerModule(tk.Frame):
    """Job Tracker with full CRUD, colour coding, search, export."""

    def __init__(self, parent, **kw):
        super().__init__(parent, bg=MAIN_BG, **kw)
        self._jobs = []
        self._build_ui()
        self.refresh()

    # ── UI construction ────────────────────────────────────────────────────
    def _build_ui(self):
        # Header
        hdr = tk.Frame(self, bg=MAIN_BG)
        hdr.pack(fill="x", padx=24, pady=(20, 10))
        tk.Label(hdr, text="Job Tracker", font=(FONT, 18, "bold"),
                 fg=TEXT_DK, bg=MAIN_BG).pack(side="left")

        self.alert_label = tk.Label(hdr, text="", font=(FONT, 9, "bold"),
                                    fg="white", bg=RED, padx=8, pady=2)

        # Toolbar
        toolbar = tk.Frame(self, bg=CARD_BG, pady=8)
        toolbar.pack(fill="x", padx=24)

        tk.Button(toolbar, text="＋ Add Job", font=(FONT, 9, "bold"),
                  fg="white", bg=ACCENT, relief="flat",
                  padx=12, pady=5, cursor="hand2",
                  command=self._add_job).pack(side="left", padx=(8, 4))
        tk.Button(toolbar, text="✎ Edit", font=(FONT, 9),
                  fg=TEXT_DK, bg="#EEEEEE", relief="flat",
                  padx=12, pady=5, cursor="hand2",
                  command=self._edit_selected).pack(side="left", padx=4)
        tk.Button(toolbar, text="✕ Delete", font=(FONT, 9),
                  fg="white", bg=RED, relief="flat",
                  padx=12, pady=5, cursor="hand2",
                  command=self._delete_selected).pack(side="left", padx=4)
        tk.Button(toolbar, text="📥 Export Excel", font=(FONT, 9),
                  fg=TEXT_DK, bg="#EEEEEE", relief="flat",
                  padx=12, pady=5, cursor="hand2",
                  command=self._export_excel).pack(side="left", padx=4)
        tk.Button(toolbar, text="📤 Import Excel", font=(FONT, 9),
                  fg=TEXT_DK, bg="#EEEEEE", relief="flat",
                  padx=12, pady=5, cursor="hand2",
                  command=self._import_excel).pack(side="left", padx=4)

        # Search / filter bar
        sf = tk.Frame(toolbar, bg=CARD_BG)
        sf.pack(side="right", padx=8)
        tk.Label(sf, text="🔍", font=(FONT, 11), bg=CARD_BG).pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._apply_filter())
        tk.Entry(sf, textvariable=self.search_var, font=(FONT, 9),
                 width=18, relief="solid", bd=1).pack(side="left", padx=4)

        tk.Label(sf, text="Status:", font=(FONT, 9), fg=TEXT_LT,
                 bg=CARD_BG).pack(side="left", padx=(8, 2))
        self.filter_status = tk.StringVar(value="All")
        ttk.Combobox(sf, textvariable=self.filter_status,
                     values=["All"] + STATUSES, state="readonly",
                     width=14, font=(FONT, 9)).pack(side="left")
        self.filter_status.trace_add("write", lambda *_: self._apply_filter())

        # Table
        table_frame = tk.Frame(self, bg=MAIN_BG)
        table_frame.pack(fill="both", expand=True, padx=24, pady=(8, 16))

        style = ttk.Style()
        style.configure("Jobs.Treeview", font=(FONT, 9), rowheight=26)
        style.configure("Jobs.Treeview.Heading", font=(FONT, 9, "bold"))

        cols = [c[0] for c in COLUMNS]
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings",
                                  style="Jobs.Treeview", selectmode="browse")

        for key, label, width, stretch in COLUMNS:
            self.tree.heading(key, text=label,
                              command=lambda k=key: self._sort_by(k))
            self.tree.column(key, width=width, minwidth=40,
                              stretch=stretch)

        vsb = ttk.Scrollbar(table_frame, orient="vertical",
                             command=self.tree.yview)
        hsb = ttk.Scrollbar(table_frame, orient="horizontal",
                             command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        vsb.pack(side="right", fill="y")
        hsb.pack(side="bottom", fill="x")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", lambda e: self._edit_selected())

        # Row colour tags
        for status, (bg, fg) in STATUS_COLORS.items():
            self.tree.tag_configure(status.replace(" ", "_"), background=bg, foreground=fg)

        # Status bar
        self.status_var = tk.StringVar(value="0 jobs")
        tk.Label(self, textvariable=self.status_var, font=(FONT, 8),
                 fg=TEXT_LT, bg=MAIN_BG).pack(anchor="e", padx=28, pady=(0, 4))

    # ── Data helpers ───────────────────────────────────────────────────────
    def refresh(self, *_):
        self._jobs = db.get_all_jobs()
        self._apply_filter()
        self._check_followup_alerts()

    def _apply_filter(self):
        search = self.search_var.get().lower()
        status_f = self.filter_status.get()

        filtered = [j for j in self._jobs if
                    (search in j["company_name"].lower() or
                     search in j["role"].lower() or
                     search in j["platform"].lower()) and
                    (status_f == "All" or j["status"] == status_f)]

        self.tree.delete(*self.tree.get_children())
        for j in filtered:
            vals = (
                j["id"], j["company_name"], j["role"], j["platform"],
                j["applied_date"], j["jd_match_percent"],
                "✓" if j["resume_sent"] else "–",
                "✓" if j["cover_letter"] else "–",
                j["status"],
                j["follow_up_date"] or "–",
                j["recruiter_contact"] or "–",
                j["salary_range"] or "–",
                (j["notes"] or "")[:50],
            )
            tag = j["status"].replace(" ", "_")
            self.tree.insert("", "end", iid=str(j["id"]), values=vals, tags=(tag,))

        self.status_var.set(f"{len(filtered)} jobs")

    def _check_followup_alerts(self):
        alerts = db.get_followup_alerts()
        if alerts:
            self.alert_label.config(
                text=f"  🔔 {len(alerts)} follow-up(s) due!  ")
            self.alert_label.pack(side="right", padx=8)
        else:
            self.alert_label.pack_forget()

    def _get_selected_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Select", "Please select a row first.")
            return None
        return int(sel[0])

    def _add_job(self):
        JobDialog(self, on_save=lambda data: (db.add_job(data), self.refresh()))

    def _edit_selected(self):
        jid = self._get_selected_id()
        if jid is None:
            return
        job = next((j for j in self._jobs if j["id"] == jid), None)
        if job:
            JobDialog(self, job=job,
                      on_save=lambda data: (db.update_job(jid, data), self.refresh()))

    def _delete_selected(self):
        jid = self._get_selected_id()
        if jid is None:
            return
        if messagebox.askyesno("Delete", "Delete this job entry?"):
            db.delete_job(jid)
            self.refresh()

    def _sort_by(self, col):
        rows = [(self.tree.set(k, col), k) for k in self.tree.get_children("")]
        rows.sort()
        for idx, (_, k) in enumerate(rows):
            self.tree.move(k, "", idx)

    def _export_excel(self):
        try:
            import openpyxl
        except ImportError:
            messagebox.showerror("Missing", "openpyxl not installed. Run: pip install openpyxl")
            return
        path = filedialog.asksaveasfilename(defaultextension=".xlsx",
                                             filetypes=[("Excel", "*.xlsx")])
        if not path:
            return
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Jobs"
        headers = [c[1] for c in COLUMNS]
        ws.append(headers)
        for j in self._jobs:
            ws.append([j.get(c[0], "") for c in COLUMNS])
        wb.save(path)
        messagebox.showinfo("Exported", f"Saved to {path}")

    def _import_excel(self):
        try:
            import openpyxl
        except ImportError:
            messagebox.showerror("Missing", "openpyxl not installed.")
            return
        path = filedialog.askopenfilename(filetypes=[("Excel", "*.xlsx")])
        if not path:
            return
        wb = openpyxl.load_workbook(path)
        ws = wb.active
        rows = list(ws.iter_rows(values_only=True))
        if not rows:
            return
        # Map column headers
        header = [str(h).lower().replace(" ", "_") if h else "" for h in rows[0]]
        count = 0
        for row in rows[1:]:
            data = {header[i]: str(v or "") for i, v in enumerate(row) if i < len(header)}
            if data.get("company") or data.get("company_name"):
                data.setdefault("company_name", data.get("company", ""))
                db.add_job(data)
                count += 1
        self.refresh()
        messagebox.showinfo("Imported", f"Imported {count} jobs.")

    def add_from_company(self, company_name, role, url=""):
        """Called from Company Target List to quickly add a job."""
        data = {
            "company_name": company_name,
            "role": role,
            "apply_url": url,
            "applied_date": date.today().isoformat(),
            "status": "Applied",
        }
        db.add_job(data)
        self.refresh()
