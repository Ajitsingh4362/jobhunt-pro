"""
JobHunt Pro - Skill Manager Module
My skills, gap analyzer, and learning roadmap.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import re
import database as db

MAIN_BG = "#F4F6F9"
CARD_BG = "#FFFFFF"
ACCENT  = "#2196F3"
GREEN   = "#4CAF50"
YELLOW  = "#FFC107"
RED     = "#F44336"
ORANGE  = "#FF9800"
PURPLE  = "#9C27B0"
TEXT_DK = "#1A1A2E"
TEXT_LT = "#666666"
FONT    = "Segoe UI"

LEVEL_COLORS = {
    "Expert":       ("#1B5E20", "#E8F5E9"),
    "Intermediate": ("#E65100", "#FFF3E0"),
    "Beginner":     ("#B71C1C", "#FFEBEE"),
}

ROADMAP = [
    (0, "Now (0 days)",    ["BeautifulSoup", "Requests", "GitHub Portfolio", "Basic SQL", "Git/GitHub"],
     ["ScrapeHero", "Datahut", "PromptCloud", "Grepsr"], "₹4-10 LPA"),
    (1, "45 Days",         ["FastAPI", "PostgreSQL", "Docker", "Selenium", "Scrapy", "Redis"],
     ["Zyte", "Dataweave", "BrowserStack", "EXL", "WNS"], "₹8-18 LPA"),
    (2, "3 Months",        ["Apache Airflow", "Apache Spark Basics", "Apache Kafka Basics", "AWS S3/EC2", "Pandas Advanced"],
     ["Accenture", "Genpact", "Naukri", "Policybazaar", "Cars24"], "₹12-25 LPA"),
    (3, "6 Months",        ["System Design Fundamentals", "DSA Medium Problems", "AWS Hands-on", "Kubernetes Basics", "CI/CD Pipelines"],
     ["Meesho", "CRED", "Freshworks", "Sigmoid", "Atlan"], "₹15-35 LPA"),
    (4, "12 Months",       ["DSA Hard Problems", "FAANG Interview Prep", "Distributed Systems", "Machine Learning Basics", "Leadership/Mentoring"],
     ["Google", "Amazon", "Microsoft", "Flipkart", "Swiggy"], "₹25-80 LPA"),
]

# Common tech keywords for gap analysis
TECH_KEYWORDS = [
    "python", "java", "javascript", "typescript", "go", "rust", "scala", "ruby", "c++", "c#",
    "django", "flask", "fastapi", "spring", "react", "angular", "vue", "node.js", "express",
    "sql", "postgresql", "mysql", "mongodb", "redis", "elasticsearch", "cassandra", "sqlite",
    "docker", "kubernetes", "aws", "azure", "gcp", "terraform", "ansible", "jenkins", "ci/cd",
    "spark", "hadoop", "kafka", "airflow", "flink", "storm", "hive", "presto", "dbt",
    "scrapy", "beautifulsoup", "selenium", "playwright", "puppeteer", "requests",
    "pandas", "numpy", "scikit-learn", "tensorflow", "pytorch", "machine learning", "deep learning",
    "rest api", "graphql", "grpc", "microservices", "system design", "dsa", "data structures",
    "git", "linux", "bash", "power bi", "tableau", "excel", "data engineering", "etl",
]


class SkillManagerModule(tk.Frame):

    def __init__(self, parent, **kw):
        super().__init__(parent, bg=MAIN_BG, **kw)
        self._skills = []
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        hdr = tk.Frame(self, bg=MAIN_BG)
        hdr.pack(fill="x", padx=24, pady=(20, 10))
        tk.Label(hdr, text="Skill Manager", font=(FONT, 18, "bold"),
                 fg=TEXT_DK, bg=MAIN_BG).pack(side="left")

        # Three sub-tabs
        self.nb = ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True, padx=24, pady=(0, 16))

        self.skills_tab = tk.Frame(self.nb, bg=MAIN_BG)
        self.gap_tab    = tk.Frame(self.nb, bg=MAIN_BG)
        self.road_tab   = tk.Frame(self.nb, bg=MAIN_BG)

        self.nb.add(self.skills_tab, text="  My Skills  ")
        self.nb.add(self.gap_tab,    text="  Gap Analyzer  ")
        self.nb.add(self.road_tab,   text="  Learning Roadmap  ")

        self._build_skills_tab()
        self._build_gap_tab()
        self._build_roadmap_tab()

    # ── MY SKILLS ─────────────────────────────────────────────────────────
    def _build_skills_tab(self):
        p = self.skills_tab

        # Add skill form
        form = tk.Frame(p, bg=CARD_BG, relief="flat",
                        highlightthickness=1, highlightbackground="#E0E0E0",
                        padx=16, pady=12)
        form.pack(fill="x", padx=0, pady=(12, 8))

        tk.Label(form, text="Add Skill", font=(FONT, 11, "bold"),
                 fg=TEXT_DK, bg=CARD_BG).pack(anchor="w", pady=(0, 8))

        row = tk.Frame(form, bg=CARD_BG)
        row.pack(fill="x")

        tk.Label(row, text="Name:", font=(FONT, 9), fg=TEXT_LT,
                 bg=CARD_BG).pack(side="left")
        self.skill_name_var = tk.StringVar()
        tk.Entry(row, textvariable=self.skill_name_var, font=(FONT, 10),
                 width=18, relief="solid", bd=1).pack(side="left", padx=6)

        tk.Label(row, text="Level:", font=(FONT, 9), fg=TEXT_LT,
                 bg=CARD_BG).pack(side="left", padx=(8, 2))
        self.skill_level_var = tk.StringVar(value="Beginner")
        ttk.Combobox(row, textvariable=self.skill_level_var,
                     values=list(LEVEL_COLORS.keys()), state="readonly",
                     width=12).pack(side="left", padx=6)

        tk.Label(row, text="Years:", font=(FONT, 9), fg=TEXT_LT,
                 bg=CARD_BG).pack(side="left", padx=(8, 2))
        self.skill_yrs_var = tk.StringVar(value="0")
        tk.Entry(row, textvariable=self.skill_yrs_var, font=(FONT, 10),
                 width=5, relief="solid", bd=1).pack(side="left", padx=6)

        tk.Button(row, text="Add", font=(FONT, 9, "bold"),
                  fg="white", bg=ACCENT, relief="flat",
                  padx=12, pady=4, cursor="hand2",
                  command=self._add_skill).pack(side="left", padx=8)
        tk.Button(row, text="Delete Selected", font=(FONT, 9),
                  fg="white", bg=RED, relief="flat",
                  padx=12, pady=4, cursor="hand2",
                  command=self._delete_skill).pack(side="left")

        # Skills canvas (tags display)
        sk_frame = tk.Frame(p, bg=CARD_BG, relief="flat",
                            highlightthickness=1, highlightbackground="#E0E0E0")
        sk_frame.pack(fill="both", expand=True, pady=(0, 8))
        tk.Label(sk_frame, text="My Skills", font=(FONT, 11, "bold"),
                 fg=TEXT_DK, bg=CARD_BG, padx=16, pady=8).pack(anchor="w")

        self.skills_list_frame = tk.Frame(sk_frame, bg=CARD_BG)
        self.skills_list_frame.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        # Listbox for selection
        self.skill_listbox = tk.Listbox(self.skills_list_frame, font=(FONT, 9),
                                         height=6, selectmode="single",
                                         relief="solid", bd=1)
        vsb = ttk.Scrollbar(self.skills_list_frame, orient="vertical",
                             command=self.skill_listbox.yview)
        self.skill_listbox.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        self.skill_listbox.pack(fill="both", expand=True)

        # Tag cloud
        self.tag_frame = tk.Frame(sk_frame, bg=CARD_BG)
        self.tag_frame.pack(fill="x", padx=12, pady=(0, 12))

    def _render_skill_tags(self):
        for w in self.tag_frame.winfo_children():
            w.destroy()
        row_f = None
        for i, s in enumerate(self._skills):
            if i % 6 == 0:
                row_f = tk.Frame(self.tag_frame, bg=CARD_BG)
                row_f.pack(anchor="w", pady=2)
            fg, bg = LEVEL_COLORS.get(s["level"], ("#333", "#EEE"))
            tk.Label(row_f, text=f" {s['name']} ({s['level'][:3]}) ",
                     font=(FONT, 8, "bold"), fg=fg, bg=bg,
                     relief="flat", padx=6, pady=3,
                     cursor="hand2").pack(side="left", padx=2)

    def _add_skill(self):
        name = self.skill_name_var.get().strip()
        if not name:
            messagebox.showwarning("Input", "Enter skill name.")
            return
        try:
            yrs = float(self.skill_yrs_var.get() or 0)
        except:
            yrs = 0
        db.add_skill(name, self.skill_level_var.get(), yrs)
        self.skill_name_var.set("")
        self.refresh()

    def _delete_skill(self):
        sel = self.skill_listbox.curselection()
        if not sel:
            messagebox.showinfo("Select", "Select a skill from the list.")
            return
        idx = sel[0]
        if idx < len(self._skills):
            sk = self._skills[idx]
            db.delete_skill(sk["id"])
            self.refresh()

    def refresh(self):
        self._skills = db.get_all_skills()
        self.skill_listbox.delete(0, "end")
        for s in self._skills:
            self.skill_listbox.insert("end", f"{s['name']} — {s['level']} ({s['years_exp']}y)")
        self._render_skill_tags()
        self._refresh_roadmap()

    # ── GAP ANALYZER ──────────────────────────────────────────────────────
    def _build_gap_tab(self):
        p = self.gap_tab

        left = tk.Frame(p, bg=MAIN_BG)
        left.pack(fill="both", expand=True, padx=0, pady=12)

        jd_frame = tk.Frame(left, bg=CARD_BG, relief="flat",
                            highlightthickness=1, highlightbackground="#E0E0E0",
                            padx=14, pady=12)
        jd_frame.pack(fill="x")

        tk.Label(jd_frame, text="Paste Job Description",
                 font=(FONT, 11, "bold"), fg=TEXT_DK, bg=CARD_BG).pack(anchor="w")
        self.jd_text = tk.Text(jd_frame, height=10, font=(FONT, 9),
                                relief="solid", bd=1, wrap="word")
        self.jd_text.pack(fill="x", pady=(6, 0))

        tk.Button(jd_frame, text="🔍 Analyze Skill Gap",
                  font=(FONT, 10, "bold"),
                  fg="white", bg=ACCENT, relief="flat",
                  padx=16, pady=7, cursor="hand2",
                  command=self._analyze_gap).pack(pady=8)

        # Results
        res_frame = tk.Frame(left, bg=CARD_BG, relief="flat",
                             highlightthickness=1, highlightbackground="#E0E0E0",
                             padx=14, pady=12)
        res_frame.pack(fill="both", expand=True, pady=(0, 0))

        tk.Label(res_frame, text="Analysis Results",
                 font=(FONT, 11, "bold"), fg=TEXT_DK, bg=CARD_BG).pack(anchor="w")

        self.gap_result_text = tk.Text(res_frame, height=14, font=(FONT, 9),
                                        relief="flat", bd=0, wrap="word",
                                        state="disabled", bg=CARD_BG)
        self.gap_result_text.pack(fill="both", expand=True, pady=(6, 0))

        # Configure text tags
        self.gap_result_text.tag_configure("header", font=(FONT, 10, "bold"), foreground=TEXT_DK)
        self.gap_result_text.tag_configure("have", foreground=GREEN)
        self.gap_result_text.tag_configure("missing", foreground=RED)
        self.gap_result_text.tag_configure("score", font=(FONT, 12, "bold"), foreground=ACCENT)
        self.gap_result_text.tag_configure("rec", foreground=ORANGE)

    def _analyze_gap(self):
        jd = self.jd_text.get("1.0", "end-1c").lower()
        if len(jd) < 50:
            messagebox.showwarning("Input", "Paste a longer job description (50+ chars).")
            return

        my_skills = {s["name"].lower() for s in self._skills}

        # Extract skills from JD
        found_in_jd = []
        for kw in TECH_KEYWORDS:
            # Match whole word
            if re.search(r'\b' + re.escape(kw) + r'\b', jd):
                found_in_jd.append(kw)

        # Also extract capitalised tokens
        extra_tokens = re.findall(r'\b[A-Z][a-zA-Z0-9.+#]+\b', self.jd_text.get("1.0", "end-1c"))
        for t in extra_tokens:
            tl = t.lower()
            if len(t) >= 3 and tl not in found_in_jd:
                found_in_jd.append(tl)

        have = [k for k in found_in_jd if k in my_skills]
        missing = [k for k in found_in_jd if k not in my_skills]

        total = len(found_in_jd) or 1
        score = round(len(have) / total * 100)

        # Write results
        t = self.gap_result_text
        t.configure(state="normal")
        t.delete("1.0", "end")

        t.insert("end", f"Match Score: {score}%\n\n", "score")

        t.insert("end", f"✅ Skills You HAVE ({len(have)}):\n", "header")
        for sk in sorted(have):
            t.insert("end", f"   ✓ {sk}\n", "have")

        t.insert("end", f"\n❌ Skills You're MISSING ({len(missing)}):\n", "header")
        for sk in sorted(missing):
            t.insert("end", f"   ✗ {sk}\n", "missing")

        # Recommendations
        priority_missing = [sk for sk in missing if sk in [
            "python", "sql", "docker", "aws", "spark", "kafka", "airflow",
            "scrapy", "fastapi", "postgresql", "redis", "kubernetes", "dbt"
        ]]
        if priority_missing:
            t.insert("end", "\n📚 Priority Skills to Learn Next:\n", "header")
            for sk in priority_missing[:5]:
                t.insert("end", f"   → {sk}\n", "rec")

        t.configure(state="disabled")

    # ── ROADMAP ────────────────────────────────────────────────────────────
    def _build_roadmap_tab(self):
        p = self.road_tab
        canvas = tk.Canvas(p, bg=MAIN_BG, highlightthickness=0)
        vsb = ttk.Scrollbar(p, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(fill="both", expand=True)

        self.road_inner = tk.Frame(canvas, bg=MAIN_BG)
        self.road_window = canvas.create_window((0, 0), window=self.road_inner, anchor="nw")

        def _configure(e):
            canvas.configure(scrollregion=canvas.bbox("all"))
            canvas.itemconfig(self.road_window, width=canvas.winfo_width())

        self.road_inner.bind("<Configure>", _configure)
        canvas.bind("<Configure>", _configure)
        self.road_canvas = canvas

        self.road_check_vars = {}  # (phase, skill) -> BooleanVar
        self.road_phase_frames = []

    def _refresh_roadmap(self):
        for w in self.road_inner.winfo_children():
            w.destroy()

        progress_data = db.get_roadmap()
        learned = {(r["phase"], r["skill_name"]): r["learned"] for r in progress_data}

        phase_colors = [GREEN, ACCENT, ORANGE, PURPLE, RED]

        for phase, title, skills, companies, salary in ROADMAP:
            color = phase_colors[phase % len(phase_colors)]
            total = len(skills)
            done = sum(1 for s in skills if learned.get((phase, s), 0))
            pct = round(done / total * 100) if total else 0

            # Phase card
            card = tk.Frame(self.road_inner, bg=CARD_BG, relief="flat",
                            highlightthickness=1, highlightbackground="#E0E0E0")
            card.pack(fill="x", padx=0, pady=6)

            # Header bar
            hdr = tk.Frame(card, bg=color, padx=14, pady=8)
            hdr.pack(fill="x")
            tk.Label(hdr, text=f"Phase {phase}: {title}",
                     font=(FONT, 11, "bold"), fg="white", bg=color).pack(side="left")
            tk.Label(hdr, text=f"{pct}% complete  |  Unlocks: {salary}",
                     font=(FONT, 9), fg="white", bg=color).pack(side="right")

            body = tk.Frame(card, bg=CARD_BG, padx=14, pady=8)
            body.pack(fill="x")

            # Progress bar
            pb_frame = tk.Frame(body, bg="#E0E0E0", height=8)
            pb_frame.pack(fill="x", pady=(0, 8))
            if pct:
                pb_fill = tk.Frame(pb_frame, bg=color, height=8,
                                   width=int(400 * pct / 100))
                pb_fill.place(x=0, y=0, relwidth=pct / 100)

            # Skills with checkboxes
            sk_row = tk.Frame(body, bg=CARD_BG)
            sk_row.pack(fill="x")
            for i, sk in enumerate(skills):
                v = tk.BooleanVar(value=bool(learned.get((phase, sk), 0)))
                self.road_check_vars[(phase, sk)] = v
                cell = tk.Frame(sk_row, bg=CARD_BG)
                cell.grid(row=i // 3, column=i % 3, sticky="w", padx=4, pady=2)
                cb = tk.Checkbutton(cell, text=sk, variable=v, font=(FONT, 9),
                                     bg=CARD_BG, activebackground=CARD_BG,
                                     fg=GREEN if v.get() else TEXT_DK,
                                     command=lambda p=phase, s=sk, var=v: self._toggle_skill(p, s, var))
                cb.pack(side="left")
            for col in range(3):
                sk_row.columnconfigure(col, weight=1)

            # Companies unlocked
            co_label = "  |  ".join(companies)
            tk.Label(body, text=f"🏢 Companies unlocked: {co_label}",
                     font=(FONT, 8), fg=TEXT_LT, bg=CARD_BG).pack(anchor="w", pady=(6, 0))

    def _toggle_skill(self, phase, skill_name, var):
        db.toggle_roadmap_skill(phase, skill_name, var.get())
        # Refresh just the roadmap
        self._refresh_roadmap()
