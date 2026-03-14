"""
JobHunt Pro - Job Search Engine Module
Fixed: Search button always visible at top in its own row.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import webbrowser
import urllib.parse
from datetime import datetime
import database as db

MAIN_BG = "#F4F6F9"
CARD_BG = "#FFFFFF"
ACCENT  = "#2196F3"
GREEN   = "#4CAF50"
RED     = "#F44336"
ORANGE  = "#FF9800"
TEXT_DK = "#1A1A2E"
TEXT_LT = "#666666"
FONT    = "Segoe UI"

PLATFORMS = {
    "LinkedIn":         lambda kw, loc: f"https://www.linkedin.com/jobs/search/?keywords={urllib.parse.quote(kw)}&location={urllib.parse.quote(loc)}",
    "Naukri":           lambda kw, loc: f"https://www.naukri.com/{urllib.parse.quote(kw.replace(' ','-'))}-jobs-in-{urllib.parse.quote(loc.lower().replace(' ','-'))}",
    "Indeed India":     lambda kw, loc: f"https://in.indeed.com/jobs?q={urllib.parse.quote(kw)}&l={urllib.parse.quote(loc)}",
    "Glassdoor":        lambda kw, loc: f"https://www.glassdoor.co.in/Job/jobs.htm?sc.keyword={urllib.parse.quote(kw)}&locT=C&locName={urllib.parse.quote(loc)}",
    "Shine":            lambda kw, loc: f"https://www.shine.com/job-search/{urllib.parse.quote(kw.replace(' ','-'))}-jobs-in-{urllib.parse.quote(loc.lower().replace(' ','-'))}",
    "TimesJobs":        lambda kw, loc: f"https://www.timesjobs.com/candidate/job-search.html?searchType=personalizedSearch&from=submit&txtKeywords={urllib.parse.quote(kw)}&txtLocation={urllib.parse.quote(loc)}",
    "Foundit":          lambda kw, loc: f"https://www.foundit.in/srp/results?query={urllib.parse.quote(kw)}&location={urllib.parse.quote(loc)}",
    "Instahyre":        lambda kw, loc: f"https://www.instahyre.com/search-jobs/?q={urllib.parse.quote(kw)}",
    "Cutshort":         lambda kw, loc: f"https://cutshort.io/jobs?q={urllib.parse.quote(kw)}",
    "Wellfound":        lambda kw, loc: f"https://wellfound.com/jobs?q={urllib.parse.quote(kw)}",
    "Internshala":      lambda kw, loc: f"https://internshala.com/jobs/{urllib.parse.quote(kw.replace(' ','-'))}/",
    "YC Jobs":          lambda kw, loc: f"https://www.ycombinator.com/jobs?q={urllib.parse.quote(kw)}",
    "Arc.dev":          lambda kw, loc: f"https://arc.dev/remote-jobs?q={urllib.parse.quote(kw)}",
    "Remote.co":        lambda kw, loc: f"https://remote.co/remote-jobs/search/?search_keywords={urllib.parse.quote(kw)}",
    "We Work Remotely": lambda kw, loc: f"https://weworkremotely.com/remote-jobs/search?term={urllib.parse.quote(kw)}",
    "Remotive":         lambda kw, loc: f"https://remotive.com/remote-jobs?query={urllib.parse.quote(kw)}",
    "ScrapeHero":       lambda kw, loc: "https://www.scrapehero.com/careers/",
    "Zyte":             lambda kw, loc: "https://www.zyte.com/jobs/",
    "Datahut":          lambda kw, loc: "https://www.datahut.co/careers/",
    "PromptCloud":      lambda kw, loc: "https://www.promptcloud.com/careers/",
}

PLATFORM_GROUPS = {
    "India Platforms":  ["LinkedIn", "Naukri", "Indeed India", "Glassdoor", "Shine", "TimesJobs", "Foundit", "Instahyre", "Cutshort"],
    "Startup":          ["Wellfound", "Internshala", "YC Jobs"],
    "Remote / Global":  ["Arc.dev", "Remote.co", "We Work Remotely", "Remotive"],
    "Scraping Jobs":    ["ScrapeHero", "Zyte", "Datahut", "PromptCloud"],
}


class JobSearchModule(tk.Frame):

    def __init__(self, parent, tracker_module=None, **kw):
        super().__init__(parent, bg=MAIN_BG, **kw)
        self.tracker = tracker_module
        self._build_ui()
        self._load_from_settings()

    def _load_from_settings(self):
        role     = db.get_setting("target_role", "")
        location = db.get_setting("user_location", "")
        if role:     self.kw_var.set(role)
        if location: self.loc_var.set(location)

    def _build_ui(self):
        # ── Title ─────────────────────────────────────────────────────────
        tk.Label(self, text="Job Search Engine", font=(FONT, 18, "bold"),
                 fg=TEXT_DK, bg=MAIN_BG).pack(anchor="w", padx=24, pady=(16, 8))

        # ── BIG SEARCH BUTTON (ROW 1 — always visible) ───────────────────
        btn_bar = tk.Frame(self, bg="#E53935", pady=10)
        btn_bar.pack(fill="x", padx=24)

        tk.Button(btn_bar,
                  text="  SEARCH JOBS — Open All Platforms in Browser  ",
                  font=(FONT, 13, "bold"), fg="white", bg="#E53935",
                  activebackground="#B71C1C", relief="flat",
                  padx=20, pady=10, cursor="hand2",
                  command=self._open_search_urls).pack(side="left")

        self.status_var = tk.StringVar(value="")
        tk.Label(btn_bar, textvariable=self.status_var,
                 font=(FONT, 10, "bold"), fg="white", bg="#E53935",
                 padx=16).pack(side="left")

        # ── SEARCH SETTINGS (ROW 2) ───────────────────────────────────────
        settings_card = tk.Frame(self, bg=CARD_BG, relief="flat",
                                 highlightthickness=1, highlightbackground="#E0E0E0",
                                 padx=16, pady=12)
        settings_card.pack(fill="x", padx=24, pady=8)

        tk.Label(settings_card, text="Search Settings",
                 font=(FONT, 10, "bold"), fg=TEXT_DK, bg=CARD_BG).grid(
                 row=0, column=0, columnspan=6, sticky="w", pady=(0, 8))

        # Row: Keywords, Location, Experience, Date
        labels = ["Keywords:", "Location:", "Experience:", "Date Posted:"]
        for i, lbl in enumerate(labels):
            tk.Label(settings_card, text=lbl, font=(FONT, 9), fg=TEXT_LT,
                     bg=CARD_BG).grid(row=1, column=i*2, sticky="w", padx=(8 if i else 0, 2))

        self.kw_var   = tk.StringVar(value="Python web scraping")
        self.loc_var  = tk.StringVar(value="Delhi NCR")
        self.exp_var  = tk.StringVar(value="0-2 years")
        self.date_var = tk.StringVar(value="Last 7 days")
        self.exc_var  = tk.StringVar(value="senior, 10+ years")

        tk.Entry(settings_card, textvariable=self.kw_var, font=(FONT, 10),
                 width=22, relief="solid", bd=1).grid(row=1, column=1, padx=(0, 12), sticky="ew")
        tk.Entry(settings_card, textvariable=self.loc_var, font=(FONT, 10),
                 width=16, relief="solid", bd=1).grid(row=1, column=3, padx=(0, 12), sticky="ew")
        ttk.Combobox(settings_card, textvariable=self.exp_var,
                     values=["Any", "0-2 years", "2-5 years", "5+ years"],
                     state="readonly", width=11).grid(row=1, column=5, padx=(0, 12))
        ttk.Combobox(settings_card, textvariable=self.date_var,
                     values=["Any", "Last 24hrs", "Last 7 days", "Last 30 days"],
                     state="readonly", width=12).grid(row=1, column=7, padx=(0, 4))

        tk.Label(settings_card, text="Exclude:", font=(FONT, 9), fg=TEXT_LT,
                 bg=CARD_BG).grid(row=2, column=0, sticky="w", pady=(6, 0))
        tk.Entry(settings_card, textvariable=self.exc_var, font=(FONT, 9),
                 width=40, relief="solid", bd=1).grid(row=2, column=1, columnspan=5,
                 sticky="ew", pady=(6, 0), padx=(0, 12))

        tk.Button(settings_card, text="+ Add Job Manually",
                  font=(FONT, 9), fg="white", bg=GREEN, relief="flat",
                  padx=10, pady=4, cursor="hand2",
                  command=self._add_manual).grid(row=2, column=6, columnspan=2,
                  sticky="e", pady=(6, 0))

        # ── BOTTOM: Platforms + Quick Add ────────────────────────────────
        bottom = tk.Frame(self, bg=MAIN_BG)
        bottom.pack(fill="both", expand=True, padx=24, pady=(0, 16))
        bottom.columnconfigure(0, weight=1)
        bottom.columnconfigure(1, weight=2)

        # Left — Platforms
        plat_card = tk.Frame(bottom, bg=CARD_BG, relief="flat",
                             highlightthickness=1, highlightbackground="#E0E0E0")
        plat_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        ph = tk.Frame(plat_card, bg=CARD_BG)
        ph.pack(fill="x", padx=12, pady=(10, 4))
        tk.Label(ph, text="Select Platforms", font=(FONT, 10, "bold"),
                 fg=TEXT_DK, bg=CARD_BG).pack(side="left")
        tk.Button(ph, text="None", font=(FONT, 8), fg=RED, bg=CARD_BG,
                  relief="flat", cursor="hand2",
                  command=lambda: self._sel_all(False)).pack(side="right")
        tk.Label(ph, text="|", font=(FONT, 8), fg=TEXT_LT, bg=CARD_BG).pack(side="right", padx=2)
        tk.Button(ph, text="All", font=(FONT, 8), fg=ACCENT, bg=CARD_BG,
                  relief="flat", cursor="hand2",
                  command=lambda: self._sel_all(True)).pack(side="right")

        pc = tk.Canvas(plat_card, bg=CARD_BG, highlightthickness=0)
        pvsb = ttk.Scrollbar(plat_card, orient="vertical", command=pc.yview)
        pc.configure(yscrollcommand=pvsb.set)
        pvsb.pack(side="right", fill="y")
        pc.pack(fill="both", expand=True, padx=4, pady=(0, 8))
        pi = tk.Frame(pc, bg=CARD_BG)
        pc.create_window((0, 0), window=pi, anchor="nw")
        pi.bind("<Configure>", lambda e: pc.configure(scrollregion=pc.bbox("all")))

        self.plat_vars = {}
        gcols = {"India Platforms": ACCENT, "Startup": GREEN,
                 "Remote / Global": ORANGE, "Scraping Jobs": "#9C27B0"}
        for group, platforms in PLATFORM_GROUPS.items():
            tk.Label(pi, text=group, font=(FONT, 9, "bold"),
                     fg=gcols.get(group, TEXT_DK),
                     bg=CARD_BG).pack(anchor="w", pady=(8, 2), padx=8)
            for p in platforms:
                v = tk.BooleanVar(value=True)
                tk.Checkbutton(pi, text=p, variable=v, font=(FONT, 9),
                               bg=CARD_BG, activebackground=CARD_BG,
                               fg=TEXT_DK).pack(anchor="w", padx=20)
                self.plat_vars[p] = v

        # Right — Quick Add
        rc = tk.Frame(bottom, bg=CARD_BG, relief="flat",
                      highlightthickness=1, highlightbackground="#E0E0E0",
                      padx=16, pady=14)
        rc.grid(row=0, column=1, sticky="nsew")

        tk.Label(rc, text="How to Use", font=(FONT, 11, "bold"),
                 fg=TEXT_DK, bg=CARD_BG).pack(anchor="w")
        for num, txt in [
            ("1.", "Keywords aur Location bharo"),
            ("2.", "Platforms select karo (left)"),
            ("3.", "Upar laal SEARCH button dabao"),
            ("4.", "Browser mein sab sites khulegi"),
            ("5.", "Job copy karo, neeche Quick Add mein daalo"),
        ]:
            f = tk.Frame(rc, bg=CARD_BG)
            f.pack(fill="x", pady=1)
            tk.Label(f, text=num, font=(FONT, 9, "bold"), fg=ACCENT,
                     bg=CARD_BG, width=3).pack(side="left")
            tk.Label(f, text=txt, font=(FONT, 9), fg=TEXT_DK,
                     bg=CARD_BG).pack(side="left")

        tk.Frame(rc, bg="#E0E0E0", height=1).pack(fill="x", pady=10)
        tk.Label(rc, text="Quick Add Job to Tracker",
                 font=(FONT, 10, "bold"), fg=TEXT_DK, bg=CARD_BG).pack(anchor="w")

        self.qa_company = tk.StringVar()
        self.qa_role    = tk.StringVar()
        self.qa_plat    = tk.StringVar()
        self.qa_sal     = tk.StringVar()
        self.qa_url     = tk.StringVar()

        for label, var in [("Company:", self.qa_company), ("Role:", self.qa_role),
                            ("Platform:", self.qa_plat), ("Salary:", self.qa_sal)]:
            f = tk.Frame(rc, bg=CARD_BG)
            f.pack(fill="x", pady=3)
            tk.Label(f, text=label, font=(FONT, 9), fg=TEXT_LT,
                     bg=CARD_BG, width=9, anchor="w").pack(side="left")
            tk.Entry(f, textvariable=var, font=(FONT, 10),
                     relief="solid", bd=1).pack(side="left", fill="x", expand=True)

        uf = tk.Frame(rc, bg=CARD_BG)
        uf.pack(fill="x", pady=3)
        tk.Label(uf, text="Apply URL:", font=(FONT, 9), fg=TEXT_LT,
                 bg=CARD_BG, width=9, anchor="w").pack(side="left")
        tk.Entry(uf, textvariable=self.qa_url, font=(FONT, 9),
                 relief="solid", bd=1).pack(side="left", fill="x", expand=True)

        tk.Button(rc, text="Save to Job Tracker",
                  font=(FONT, 10, "bold"), fg="white", bg=GREEN,
                  relief="flat", padx=14, pady=8, cursor="hand2",
                  command=self._quick_add).pack(fill="x", pady=(10, 0))

    def _sel_all(self, val):
        for v in self.plat_vars.values():
            v.set(val)

    def _open_search_urls(self):
        kw  = self.kw_var.get().strip()
        loc = self.loc_var.get().strip()
        if not kw:
            messagebox.showwarning("Input", "Keywords field khali hai!")
            return
        selected = [p for p, v in self.plat_vars.items() if v.get()]
        if not selected:
            messagebox.showwarning("Platforms", "Kam se kam ek platform select karo!")
            return
        opened = 0
        for plat in selected:
            try:
                webbrowser.open(PLATFORMS[plat](kw, loc))
                opened += 1
            except Exception:
                pass
        self.status_var.set(f"  {opened} sites khuli!")

    def _add_manual(self):
        if self.tracker:
            self.tracker._add_job()

    def _quick_add(self):
        company = self.qa_company.get().strip()
        role    = self.qa_role.get().strip()
        if not company or not role:
            messagebox.showwarning("Input", "Company aur Role dono bharo!")
            return
        db.add_job({
            "company_name": company, "role": role,
            "platform":     self.qa_plat.get().strip(),
            "salary_range": self.qa_sal.get().strip(),
            "apply_url":    self.qa_url.get().strip(),
            "status":       "Applied",
        })
        if self.tracker:
            self.tracker.refresh()
        for v in (self.qa_company, self.qa_role, self.qa_plat, self.qa_sal, self.qa_url):
            v.set("")
        self.status_var.set(f"  {company} saved!")
        messagebox.showinfo("Saved!", f"'{company}' Job Tracker mein add ho gaya!")
