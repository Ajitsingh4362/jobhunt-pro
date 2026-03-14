"""
JobHunt Pro - Resume Tailor Module
Fixed: PDF upload working, copy text working, settings-based personalization.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import re
import os
from datetime import date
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

COMMON_JD_KEYWORDS = [
    "python", "sql", "data engineering", "etl", "pipeline", "scrapy", "selenium",
    "beautifulsoup", "requests", "pandas", "numpy", "fastapi", "django", "flask",
    "docker", "kubernetes", "aws", "azure", "gcp", "spark", "kafka", "airflow",
    "postgresql", "mysql", "mongodb", "redis", "git", "linux", "rest api", "graphql",
    "machine learning", "data science", "statistics", "visualization", "power bi",
    "tableau", "dbt", "orchestration", "cloud", "microservices", "agile", "ci/cd",
    "java", "javascript", "typescript", "golang", "rust", "scala", "ruby",
    "excel", "tableau", "looker", "metabase", "grafana", "prometheus",
    "celery", "rabbitmq", "elasticsearch", "snowflake", "bigquery", "redshift",
]


def _read_pdf(path: str) -> str:
    """Read PDF using available library — tries multiple methods."""
    # Method 1: PyMuPDF (fitz)
    try:
        import fitz
        doc = fitz.open(path)
        return "\n".join(page.get_text() for page in doc)
    except ImportError:
        pass

    # Method 2: pdfplumber
    try:
        import pdfplumber
        with pdfplumber.open(path) as pdf:
            return "\n".join(p.extract_text() or "" for p in pdf.pages)
    except ImportError:
        pass

    # Method 3: pypdf
    try:
        import pypdf
        reader = pypdf.PdfReader(path)
        return "\n".join(p.extract_text() or "" for p in reader.pages)
    except ImportError:
        pass

    # Method 4: pdfminer
    try:
        from pdfminer.high_level import extract_text
        return extract_text(path)
    except ImportError:
        pass

    return None  # none worked


class ResumeTailorModule(tk.Frame):

    def __init__(self, parent, **kw):
        super().__init__(parent, bg=MAIN_BG, **kw)
        self._base_resume = db.get_setting("base_resume", "")
        self._last_analysis = ""
        self._build_ui()
        self._load_versions()
        # Load saved base resume
        if self._base_resume:
            self.resume_text.insert("1.0", self._base_resume)

    def _build_ui(self):
        tk.Label(self, text="Resume Tailor", font=(FONT, 18, "bold"),
                 fg=TEXT_DK, bg=MAIN_BG).pack(anchor="w", padx=24, pady=(20, 10))

        self.nb = ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True, padx=24, pady=(0, 16))

        self.tailor_tab   = tk.Frame(self.nb, bg=MAIN_BG)
        self.versions_tab = tk.Frame(self.nb, bg=MAIN_BG)
        self.nb.add(self.tailor_tab,   text="  Tailor Resume  ")
        self.nb.add(self.versions_tab, text="  Saved Versions  ")

        self._build_tailor_tab()
        self._build_versions_tab()

    # ── TAILOR TAB ─────────────────────────────────────────────────────────
    def _build_tailor_tab(self):
        p = self.tailor_tab
        paned = tk.PanedWindow(p, orient="horizontal", bg=MAIN_BG, sashwidth=5)
        paned.pack(fill="both", expand=True, pady=8)

        # ── LEFT: Resume + JD input ────────────────────────────────────────
        left = tk.Frame(paned, bg=CARD_BG, relief="flat",
                        highlightthickness=1, highlightbackground="#E0E0E0",
                        padx=14, pady=14)
        paned.add(left, minsize=340)

        # Resume section
        rh = tk.Frame(left, bg=CARD_BG)
        rh.pack(fill="x", pady=(0, 4))
        tk.Label(rh, text="📄 My Resume", font=(FONT, 11, "bold"),
                 fg=TEXT_DK, bg=CARD_BG).pack(side="left")

        btn_row = tk.Frame(left, bg=CARD_BG)
        btn_row.pack(fill="x", pady=(0, 6))

        tk.Button(btn_row, text="📂 Load TXT",
                  font=(FONT, 9), fg=TEXT_DK, bg="#EEEEEE", relief="flat",
                  padx=8, pady=4, cursor="hand2",
                  command=lambda: self._load_file("txt")).pack(side="left", padx=(0, 4))

        tk.Button(btn_row, text="📕 Load PDF",
                  font=(FONT, 9), fg="white", bg="#E53935", relief="flat",
                  padx=8, pady=4, cursor="hand2",
                  command=lambda: self._load_file("pdf")).pack(side="left", padx=(0, 4))

        tk.Button(btn_row, text="💾 Save",
                  font=(FONT, 9), fg="white", bg=ACCENT, relief="flat",
                  padx=8, pady=4, cursor="hand2",
                  command=self._save_base_resume).pack(side="left", padx=(0, 4))

        tk.Button(btn_row, text="🗑 Clear",
                  font=(FONT, 9), fg=TEXT_LT, bg="#EEEEEE", relief="flat",
                  padx=8, pady=4, cursor="hand2",
                  command=lambda: (self.resume_text.delete("1.0", "end"))).pack(side="left")

        self.resume_text = tk.Text(left, height=12, font=("Courier New", 9),
                                   relief="solid", bd=1, wrap="word")
        rv = ttk.Scrollbar(left, orient="vertical", command=self.resume_text.yview)
        self.resume_text.configure(yscrollcommand=rv.set)
        rv.pack(side="right", fill="y")
        self.resume_text.pack(fill="both", expand=True)

        # JD section
        tk.Label(left, text="📋 Job Description (paste karo)",
                 font=(FONT, 10, "bold"), fg=TEXT_DK, bg=CARD_BG).pack(anchor="w", pady=(12, 4))
        self.jd_text = tk.Text(left, height=9, font=(FONT, 9),
                               relief="solid", bd=1, wrap="word")
        jv = ttk.Scrollbar(left, orient="vertical", command=self.jd_text.yview)
        self.jd_text.configure(yscrollcommand=jv.set)
        jv.pack(side="right", fill="y")
        self.jd_text.pack(fill="both", expand=True)

        # Target meta
        meta = tk.Frame(left, bg=CARD_BG)
        meta.pack(fill="x", pady=8)
        tk.Label(meta, text="Company:", font=(FONT, 9), fg=TEXT_LT, bg=CARD_BG).pack(side="left")
        self.company_var = tk.StringVar()
        tk.Entry(meta, textvariable=self.company_var, font=(FONT, 9),
                 width=14, relief="solid", bd=1).pack(side="left", padx=(4, 12))
        tk.Label(meta, text="Role:", font=(FONT, 9), fg=TEXT_LT, bg=CARD_BG).pack(side="left")
        self.role_var = tk.StringVar(value=db.get_setting("target_role", ""))
        tk.Entry(meta, textvariable=self.role_var, font=(FONT, 9),
                 width=14, relief="solid", bd=1).pack(side="left", padx=4)

        tk.Button(left, text="🎯  Analyze & Tailor Resume",
                  font=(FONT, 11, "bold"), fg="white", bg=ACCENT,
                  relief="flat", padx=12, pady=9, cursor="hand2",
                  command=self._analyze).pack(fill="x", pady=(4, 0))

        # ── RIGHT: Results ─────────────────────────────────────────────────
        right = tk.Frame(paned, bg=CARD_BG, relief="flat",
                         highlightthickness=1, highlightbackground="#E0E0E0",
                         padx=14, pady=14)
        paned.add(right, minsize=360)

        rh2 = tk.Frame(right, bg=CARD_BG)
        rh2.pack(fill="x", pady=(0, 8))
        tk.Label(rh2, text="📊 Analysis Results",
                 font=(FONT, 11, "bold"), fg=TEXT_DK, bg=CARD_BG).pack(side="left")

        # Score strip
        scores = tk.Frame(right, bg="#F8F9FA", relief="flat",
                          highlightthickness=1, highlightbackground="#E0E0E0",
                          padx=10, pady=8)
        scores.pack(fill="x", pady=(0, 8))
        tk.Label(scores, text="Match:", font=(FONT, 9), fg=TEXT_LT, bg="#F8F9FA").pack(side="left")
        self.score_label = tk.Label(scores, text="–", font=(FONT, 16, "bold"),
                                    fg=ACCENT, bg="#F8F9FA")
        self.score_label.pack(side="left", padx=6)
        tk.Label(scores, text="ATS Score:", font=(FONT, 9), fg=TEXT_LT, bg="#F8F9FA").pack(side="left", padx=(16, 4))
        self.ats_label = tk.Label(scores, text="–", font=(FONT, 16, "bold"),
                                  fg=ORANGE, bg="#F8F9FA")
        self.ats_label.pack(side="left")

        # Copy buttons
        copy_row = tk.Frame(right, bg=CARD_BG)
        copy_row.pack(fill="x", pady=(0, 6))
        tk.Button(copy_row, text="📋 Copy Full Analysis",
                  font=(FONT, 9), fg=TEXT_DK, bg="#EEEEEE", relief="flat",
                  padx=10, pady=4, cursor="hand2",
                  command=self._copy_analysis).pack(side="left", padx=(0, 6))
        tk.Button(copy_row, text="📋 Copy Tailored Summary",
                  font=(FONT, 9), fg="white", bg=ACCENT, relief="flat",
                  padx=10, pady=4, cursor="hand2",
                  command=self._copy_summary).pack(side="left")

        # Result text (selectable + copyable)
        self.result_text = tk.Text(right, font=(FONT, 9), relief="flat",
                                   bd=0, wrap="word", bg=CARD_BG,
                                   cursor="xterm")  # normal cursor = text selectable
        vsb = ttk.Scrollbar(right, orient="vertical", command=self.result_text.yview)
        self.result_text.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        self.result_text.pack(fill="both", expand=True)

        self.result_text.tag_configure("header",  font=(FONT, 10, "bold"), foreground=TEXT_DK)
        self.result_text.tag_configure("have",    foreground=GREEN)
        self.result_text.tag_configure("missing", foreground=RED)
        self.result_text.tag_configure("suggest", foreground=ORANGE)
        self.result_text.tag_configure("rewrite", foreground=ACCENT,
                                       font=(FONT, 9), lmargin1=10, lmargin2=10)
        self.result_text.tag_configure("score",   font=(FONT, 11, "bold"), foreground=ACCENT)

        # Save version button
        sv = tk.Frame(right, bg=CARD_BG)
        sv.pack(fill="x", pady=(8, 0))
        tk.Button(sv, text="💾 Save as Resume Version",
                  font=(FONT, 9, "bold"), fg="white", bg=GREEN, relief="flat",
                  padx=10, pady=5, cursor="hand2",
                  command=self._save_version).pack(side="left")

    # ── File loading ──────────────────────────────────────────────────────
    def _load_file(self, mode="txt"):
        if mode == "pdf":
            path = filedialog.askopenfilename(
                title="Select PDF Resume",
                filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")])
            if not path:
                return
            text = _read_pdf(path)
            if text is None:
                # Offer to install
                ans = messagebox.askyesno(
                    "PDF Library Needed",
                    "PDF padhne ke liye ek library chahiye.\n\n"
                    "Kya main automatically install karun?\n"
                    "(pypdf — free, 2MB)\n\n"
                    "Yes dabao — 30 seconds mein ready!")
                if ans:
                    import subprocess, sys
                    try:
                        subprocess.check_call([sys.executable, "-m", "pip", "install",
                                               "pypdf", "-q"])
                        messagebox.showinfo("Done!", "pypdf install ho gaya! Ab dobara PDF load karo.")
                    except Exception as e:
                        messagebox.showerror("Error", f"Install fail hua:\n{e}\n\n"
                                             "CMD mein chalao:\npip install pypdf")
                return
        else:
            path = filedialog.askopenfilename(
                title="Select Resume (TXT)",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
            if not path:
                return
            try:
                with open(path, "r", encoding="utf-8", errors="replace") as f:
                    text = f.read()
            except Exception as e:
                messagebox.showerror("Error", f"File read error:\n{e}")
                return

        self.resume_text.delete("1.0", "end")
        self.resume_text.insert("1.0", text)
        messagebox.showinfo("Loaded!", f"Resume load ho gaya!\n{len(text)} characters")

    def _save_base_resume(self):
        content = self.resume_text.get("1.0", "end-1c")
        if not content.strip():
            messagebox.showwarning("Empty", "Resume text khali hai!")
            return
        db.set_setting("base_resume", content)
        self._base_resume = content
        messagebox.showinfo("Saved!", "Base resume save ho gaya ✅")

    # ── Analysis ──────────────────────────────────────────────────────────
    def _analyze(self):
        resume = self.resume_text.get("1.0", "end-1c")
        jd     = self.jd_text.get("1.0", "end-1c")

        if len(resume.strip()) < 50:
            messagebox.showwarning("Resume", "Pehle apna resume paste ya load karo!")
            return
        if len(jd.strip()) < 50:
            messagebox.showwarning("JD", "Job Description paste karo (50+ characters)!")
            return

        resume_lower = resume.lower()
        jd_lower     = jd.lower()

        # Extract keywords from JD
        jd_keywords = set()
        for kw in COMMON_JD_KEYWORDS:
            if re.search(r'\b' + re.escape(kw) + r'\b', jd_lower):
                jd_keywords.add(kw)
        for tok in re.findall(r'\b[A-Z][a-zA-Z0-9.+#]{2,}\b', jd):
            jd_keywords.add(tok.lower())

        present = sorted([k for k in jd_keywords if k in resume_lower])
        missing = sorted([k for k in jd_keywords if k not in resume_lower])
        total   = len(jd_keywords) or 1
        kw_pct  = round(len(present) / total * 100)
        ats_pct = min(100, kw_pct +
                      (8  if "summary" in resume_lower else 0) +
                      (5  if "experience" in resume_lower else 0) +
                      (4  if "skills" in resume_lower else 0) +
                      (3  if "education" in resume_lower else 0))

        # Update score labels
        self.score_label.config(
            text=f"{kw_pct}%",
            fg=(GREEN if kw_pct >= 70 else YELLOW if kw_pct >= 50 else RED))
        self.ats_label.config(
            text=f"{ats_pct}%",
            fg=(GREEN if ats_pct >= 70 else YELLOW if ats_pct >= 50 else RED))

        # Build tailored summary
        company = self.company_var.get().strip() or "the company"
        role    = self.role_var.get().strip() or db.get_setting("target_role", "Developer")
        name    = db.get_setting("user_name", "")
        skills_str = ", ".join(present[:8]) if present else "Python and related technologies"

        self._tailored_summary = (
            f"{'Results-driven' if not name else name + ' is a results-driven'} "
            f"{role} with hands-on expertise in {skills_str}. "
            f"Proven track record of building scalable, production-grade solutions. "
            f"Passionate about delivering impact at {company} through data-driven engineering."
        )

        # Write results
        t = self.result_text
        t.configure(state="normal")
        t.delete("1.0", "end")
        t.insert("end", f"Keyword Match: {kw_pct}%  |  ATS Score: ~{ats_pct}%\n\n", "score")

        t.insert("end", f"✅ Skills Present in Resume ({len(present)}):\n", "header")
        for k in present:
            t.insert("end", f"   ✓ {k}\n", "have")

        t.insert("end", f"\n❌ Missing Keywords ({len(missing)}):\n", "header")
        for k in missing:
            t.insert("end", f"   ✗ {k}\n", "missing")

        t.insert("end", "\n💡 Tailored Summary (copy karo → resume mein daalo):\n", "header")
        t.insert("end", self._tailored_summary + "\n", "rewrite")

        if missing[:6]:
            t.insert("end", "\n📌 Priority Keywords to Add:\n", "header")
            priority = [k for k in missing if k in [
                "python","sql","docker","aws","spark","kafka","airflow",
                "scrapy","fastapi","postgresql","redis","kubernetes","dbt","pandas"]]
            show = priority[:6] if priority else missing[:6]
            for k in show:
                t.insert("end", f"   → {k}\n", "suggest")

        t.insert("end", "\n💼 Resume Tips:\n", "header")
        tips = []
        if kw_pct < 50:  tips.append("Match % kam hai — missing keywords resume mein add karo")
        if ats_pct < 60: tips.append("ATS score improve karo — keywords bold/normal text mein use karo")
        if "summary" not in resume_lower: tips.append("Resume mein Summary section add karo")
        if not tips:     tips.append("Resume achha hai! Apply karo 💪")
        for tip in tips:
            t.insert("end", f"   • {tip}\n", "suggest")

        self._last_analysis = t.get("1.0", "end-1c")
        t.configure(state="disabled")

    # ── Copy helpers ──────────────────────────────────────────────────────
    def _copy_analysis(self):
        if not self._last_analysis:
            messagebox.showinfo("Empty", "Pehle Analyze karo!")
            return
        self.clipboard_clear()
        self.clipboard_append(self._last_analysis)
        messagebox.showinfo("Copied! ✅", "Full analysis clipboard mein copy ho gaya!")

    def _copy_summary(self):
        summary = getattr(self, "_tailored_summary", "")
        if not summary:
            messagebox.showinfo("Empty", "Pehle Analyze karo!")
            return
        self.clipboard_clear()
        self.clipboard_append(summary)
        messagebox.showinfo("Copied! ✅", "Tailored summary clipboard mein copy ho gaya!\nResume mein paste karo.")

    def _save_version(self):
        company = self.company_var.get().strip() or "Unknown"
        role    = self.role_var.get().strip() or "Unknown"
        content = self.resume_text.get("1.0", "end-1c")
        if not content.strip():
            messagebox.showwarning("Empty", "Resume text khali hai!")
            return
        name = f"{company}_{role}_{date.today().isoformat()}"
        db.save_resume_version(name, content, company, role)
        self._load_versions()
        messagebox.showinfo("Saved!", f"Version '{name}' save ho gaya ✅")

    # ── VERSIONS TAB ──────────────────────────────────────────────────────
    def _build_versions_tab(self):
        p = self.versions_tab
        tk.Label(p, text="Saved Resume Versions",
                 font=(FONT, 13, "bold"), fg=TEXT_DK, bg=MAIN_BG).pack(anchor="w", pady=12)

        frame = tk.Frame(p, bg=CARD_BG, relief="flat",
                         highlightthickness=1, highlightbackground="#E0E0E0")
        frame.pack(fill="both", expand=True)

        cols   = ("id", "name", "company", "role", "created_at")
        labels = ("#", "Version Name", "Company", "Role", "Created")
        widths = (30, 200, 120, 120, 130)

        self.ver_tree = ttk.Treeview(frame, columns=cols, show="headings")
        for col, lbl, w in zip(cols, labels, widths):
            self.ver_tree.heading(col, text=lbl)
            self.ver_tree.column(col, width=w, minwidth=30)

        vsb = ttk.Scrollbar(frame, orient="vertical", command=self.ver_tree.yview)
        self.ver_tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        self.ver_tree.pack(fill="both", expand=True)

        btn_row = tk.Frame(p, bg=MAIN_BG)
        btn_row.pack(fill="x", pady=8)
        tk.Button(btn_row, text="👁 View", font=(FONT, 9), fg=TEXT_DK, bg="#EEEEEE",
                  relief="flat", padx=10, pady=5, cursor="hand2",
                  command=self._view_version).pack(side="left", padx=(0, 6))
        tk.Button(btn_row, text="📋 Copy Version Text", font=(FONT, 9), fg="white", bg=ACCENT,
                  relief="flat", padx=10, pady=5, cursor="hand2",
                  command=self._copy_version).pack(side="left", padx=(0, 6))
        tk.Button(btn_row, text="🗑 Delete", font=(FONT, 9), fg="white", bg=RED,
                  relief="flat", padx=10, pady=5, cursor="hand2",
                  command=self._delete_version).pack(side="left")

        self.ver_preview = tk.Text(p, height=10, font=("Courier New", 8),
                                   relief="solid", bd=1, wrap="word")
        self.ver_preview.pack(fill="x", pady=(0, 12))

    def _load_versions(self):
        try:
            self.ver_tree.delete(*self.ver_tree.get_children())
            for v in db.get_resume_versions():
                self.ver_tree.insert("", "end", iid=str(v["id"]),
                                     values=(v["id"], v["name"], v["company"],
                                             v["role"], v["created_at"][:10]))
        except Exception:
            pass

    def _get_selected_version(self):
        sel = self.ver_tree.selection()
        if not sel:
            messagebox.showinfo("Select", "Pehle ek version select karo!")
            return None
        vid = int(sel[0])
        return next((x for x in db.get_resume_versions() if x["id"] == vid), None)

    def _view_version(self):
        v = self._get_selected_version()
        if v:
            self.ver_preview.configure(state="normal")
            self.ver_preview.delete("1.0", "end")
            self.ver_preview.insert("1.0", v["content"])

    def _copy_version(self):
        v = self._get_selected_version()
        if v:
            self.clipboard_clear()
            self.clipboard_append(v["content"])
            messagebox.showinfo("Copied! ✅", "Resume version clipboard mein copy ho gaya!")

    def _delete_version(self):
        v = self._get_selected_version()
        if v and messagebox.askyesno("Delete", f"'{v['name']}' delete karo?"):
            db.delete_resume_version(v["id"])
            self._load_versions()
            self.ver_preview.configure(state="normal")
            self.ver_preview.delete("1.0", "end")
