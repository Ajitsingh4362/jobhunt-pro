"""
JobHunt Pro - Interview Prep Module
Q&A bank, flashcard mode, salary negotiation scripts.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import random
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

STATUS_COLORS = {
    "Prepared":     GREEN,
    "Need Practice": YELLOW,
    "Not Started":  RED,
}

SALARY_SCRIPTS = [
    {
        "scenario": "Expected Salary?",
        "script": (
            "\"Based on my research of the market and my experience with Python, "
            "data engineering, and web scraping, I'm targeting a range of ₹X–Y LPA. "
            "That said, I'm open to discussion once I understand the full compensation "
            "package including benefits, ESOPs, and growth potential.\""
        ),
        "tips": [
            "Always give a range, not a single number",
            "Research market rates on Glassdoor / LinkedIn / Levels.fyi",
            "Never mention current salary as justification",
            "Ask about total compensation (base + bonus + ESOPs)",
        ]
    },
    {
        "scenario": "Counter Offer / Negotiation",
        "script": (
            "\"Thank you for the offer — I'm genuinely excited about this role. "
            "Based on my research and the skills I bring, I was hoping we could get to ₹X. "
            "Is there any flexibility there? I'm also open to discussing joining bonuses "
            "or an accelerated review if the base isn't flexible.\""
        ),
        "tips": [
            "Always counter — first offers are rarely best offers",
            "Get competing data (other offers, market rates)",
            "Be specific with numbers, not vague",
            "Counter via call, not email — easier to negotiate",
        ]
    },
    {
        "scenario": "Multiple Offers",
        "script": (
            "\"I do have another offer on the table that I need to respond to by [date]. "
            "I want to be transparent — your role is my top preference for [specific reason]. "
            "Is it possible to expedite the process or let me know your best offer?\""
        ),
        "tips": [
            "Leverage competing offers ethically — don't bluff",
            "Specify your preferred company (flattery + urgency)",
            "Give a real deadline when possible",
            "Don't reveal the exact competing number unless asked",
        ]
    },
    {
        "scenario": "HR Round — Salary Discussion",
        "script": (
            "\"Before we discuss numbers, could you share the budgeted range for this role? "
            "I want to make sure we're aligned before going deeper. "
            "If we're in the same ballpark, I'm very interested in moving forward.\""
        ),
        "tips": [
            "Try to get them to name a number first",
            "Research the company's pay band if possible",
            "Delay salary discussion until you have an offer",
            "Highlight achievements that justify premium pay",
        ]
    },
    {
        "scenario": "Handling Low-Ball Offer",
        "script": (
            "\"I appreciate the offer and I'm very excited about this opportunity. "
            "However, this is below my current expectations based on market data. "
            "Based on my [X years] experience in [specific skills], I believe ₹Y is fair. "
            "Can we revisit this?\""
        ),
        "tips": [
            "Stay calm and professional — never emotional",
            "Have data to back your ask",
            "Express enthusiasm even while countering",
            "Ask for time to consider if caught off-guard",
        ]
    },
]

CATEGORIES = [
    "All",
    "Technical Scraping",
    "Python Coding",
    "Behavioral",
    "Salary Negotiation",
    "System Design Basics",
]


class InterviewPrepModule(tk.Frame):

    def __init__(self, parent, **kw):
        super().__init__(parent, bg=MAIN_BG, **kw)
        self._questions = []
        self._current_q = None
        self._practice_idx = 0
        self._practice_list = []
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        hdr = tk.Frame(self, bg=MAIN_BG)
        hdr.pack(fill="x", padx=24, pady=(20, 10))
        tk.Label(hdr, text="Interview Prep", font=(FONT, 18, "bold"),
                 fg=TEXT_DK, bg=MAIN_BG).pack(side="left")

        self.nb = ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True, padx=24, pady=(0, 16))

        self.bank_tab   = tk.Frame(self.nb, bg=MAIN_BG)
        self.flash_tab  = tk.Frame(self.nb, bg=CARD_BG)
        self.salary_tab = tk.Frame(self.nb, bg=MAIN_BG)

        self.nb.add(self.bank_tab,   text="  Question Bank  ")
        self.nb.add(self.flash_tab,  text="  Practice Mode  ")
        self.nb.add(self.salary_tab, text="  Salary Scripts  ")

        self._build_bank_tab()
        self._build_flashcard_tab()
        self._build_salary_tab()

    # ── QUESTION BANK ─────────────────────────────────────────────────────
    def _build_bank_tab(self):
        p = self.bank_tab

        # Toolbar
        tb = tk.Frame(p, bg=MAIN_BG)
        tb.pack(fill="x", pady=(12, 6))

        tk.Label(tb, text="Category:", font=(FONT, 9), fg=TEXT_LT, bg=MAIN_BG).pack(side="left")
        self.cat_filter = tk.StringVar(value="All")
        ttk.Combobox(tb, textvariable=self.cat_filter, values=CATEGORIES,
                     state="readonly", width=18).pack(side="left", padx=6)
        self.cat_filter.trace_add("write", lambda *_: self._apply_filter())

        self.prog_var = tk.StringVar(value="")
        tk.Label(tb, textvariable=self.prog_var, font=(FONT, 9, "bold"),
                 fg=ACCENT, bg=MAIN_BG).pack(side="right")

        # Two-pane: list + detail
        paned = tk.PanedWindow(p, orient="horizontal", bg=MAIN_BG, sashwidth=4)
        paned.pack(fill="both", expand=True)

        list_frame = tk.Frame(paned, bg=CARD_BG, relief="flat",
                              highlightthickness=1, highlightbackground="#E0E0E0")
        detail_frame = tk.Frame(paned, bg=CARD_BG, relief="flat",
                                highlightthickness=1, highlightbackground="#E0E0E0",
                                padx=14, pady=14)

        paned.add(list_frame, minsize=280)
        paned.add(detail_frame, minsize=420)

        # Question list
        self.q_listbox = tk.Listbox(list_frame, font=(FONT, 9), selectmode="single",
                                     relief="flat", bd=0, activestyle="none",
                                     highlightthickness=0)
        vsb = ttk.Scrollbar(list_frame, orient="vertical", command=self.q_listbox.yview)
        self.q_listbox.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        self.q_listbox.pack(fill="both", expand=True, padx=4)
        self.q_listbox.bind("<<ListboxSelect>>", self._on_question_select)

        # Detail panel
        tk.Label(detail_frame, text="Question",
                 font=(FONT, 10, "bold"), fg=TEXT_DK, bg=CARD_BG).pack(anchor="w")
        self.q_label = tk.Label(detail_frame, text="Select a question →",
                                font=(FONT, 10), fg=TEXT_DK, bg=CARD_BG,
                                wraplength=380, justify="left", anchor="w")
        self.q_label.pack(anchor="w", pady=(4, 12))

        # Category + status
        meta = tk.Frame(detail_frame, bg=CARD_BG)
        meta.pack(fill="x", pady=(0, 8))
        self.q_cat_label = tk.Label(meta, text="", font=(FONT, 8), fg=ACCENT, bg=CARD_BG)
        self.q_cat_label.pack(side="left")
        self.q_status_var = tk.StringVar(value="Not Started")
        ttk.Combobox(meta, textvariable=self.q_status_var,
                     values=list(STATUS_COLORS.keys()),
                     state="readonly", width=13).pack(side="right")
        tk.Label(meta, text="Status:", font=(FONT, 9), fg=TEXT_LT,
                 bg=CARD_BG).pack(side="right", padx=4)

        # Star rating
        star_row = tk.Frame(detail_frame, bg=CARD_BG)
        star_row.pack(fill="x", pady=4)
        tk.Label(star_row, text="Self Rating:", font=(FONT, 9), fg=TEXT_LT,
                 bg=CARD_BG).pack(side="left")
        self.star_var = tk.IntVar(value=0)
        for i in range(1, 6):
            tk.Radiobutton(star_row, text="★", variable=self.star_var, value=i,
                           font=(FONT, 12), fg=YELLOW, bg=CARD_BG,
                           activebackground=CARD_BG, indicatoron=0,
                           relief="flat", padx=2).pack(side="left")

        tk.Label(detail_frame, text="My Answer:",
                 font=(FONT, 10, "bold"), fg=TEXT_DK, bg=CARD_BG).pack(anchor="w", pady=(8, 2))
        self.my_ans_text = tk.Text(detail_frame, height=6, font=(FONT, 9),
                                   relief="solid", bd=1, wrap="word")
        self.my_ans_text.pack(fill="x")

        tk.Label(detail_frame, text="Sample Best Answer:",
                 font=(FONT, 10, "bold"), fg=GREEN, bg=CARD_BG).pack(anchor="w", pady=(10, 2))
        self.sample_text = tk.Text(detail_frame, height=6, font=(FONT, 9),
                                   relief="flat", bd=0, wrap="word",
                                   state="disabled", bg="#F1F8E9")
        vsb2 = ttk.Scrollbar(detail_frame, orient="vertical", command=self.sample_text.yview)
        self.sample_text.configure(yscrollcommand=vsb2.set)
        vsb2.pack(side="right", fill="y")
        self.sample_text.pack(fill="x")

        tk.Button(detail_frame, text="💾 Save Answer & Status",
                  font=(FONT, 9, "bold"), fg="white", bg=ACCENT, relief="flat",
                  padx=12, pady=6, cursor="hand2",
                  command=self._save_answer).pack(pady=8)

    def _apply_filter(self):
        cat = self.cat_filter.get()
        self.q_listbox.delete(0, "end")
        self._filtered = [q for q in self._questions if cat == "All" or q["category"] == cat]
        for q in self._filtered:
            status_icon = {"Prepared": "✅", "Need Practice": "⚠️", "Not Started": "○"}.get(q["status"], "○")
            self.q_listbox.insert("end", f"  {status_icon} {q['question'][:55]}...")

        prepared = sum(1 for q in self._questions if q["status"] == "Prepared")
        self.prog_var.set(f"Progress: {prepared}/{len(self._questions)} prepared")

    def _on_question_select(self, e):
        sel = self.q_listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        if idx >= len(self._filtered):
            return
        q = self._filtered[idx]
        self._current_q = q
        self.q_label.config(text=q["question"])
        self.q_cat_label.config(text=f"[{q['category']}]")
        self.q_status_var.set(q["status"] or "Not Started")
        self.star_var.set(q["self_rating"] or 0)
        self.my_ans_text.delete("1.0", "end")
        self.my_ans_text.insert("1.0", q["my_answer"] or "")
        self.sample_text.configure(state="normal")
        self.sample_text.delete("1.0", "end")
        self.sample_text.insert("1.0", q["sample_answer"] or "")
        self.sample_text.configure(state="disabled")

    def _save_answer(self):
        if not self._current_q:
            return
        db.update_question(
            self._current_q["id"],
            my_answer=self.my_ans_text.get("1.0", "end-1c"),
            status=self.q_status_var.get(),
            rating=self.star_var.get()
        )
        self.refresh()
        messagebox.showinfo("Saved", "Answer and status saved!")

    # ── FLASHCARD MODE ────────────────────────────────────────────────────
    def _build_flashcard_tab(self):
        p = self.flash_tab
        p.configure(padx=20, pady=20)

        hdr = tk.Frame(p, bg=CARD_BG)
        hdr.pack(fill="x")
        tk.Label(hdr, text="🎴 Flashcard Practice Mode",
                 font=(FONT, 13, "bold"), fg=TEXT_DK, bg=CARD_BG).pack(side="left")

        self.flash_prog = tk.Label(hdr, text="", font=(FONT, 10), fg=ACCENT, bg=CARD_BG)
        self.flash_prog.pack(side="right")

        # Timer
        timer_row = tk.Frame(p, bg=CARD_BG)
        timer_row.pack(fill="x", pady=8)
        tk.Label(timer_row, text="⏱ Time Remaining:", font=(FONT, 9), fg=TEXT_LT,
                 bg=CARD_BG).pack(side="left")
        self.timer_label = tk.Label(timer_row, text="2:00", font=(FONT, 12, "bold"),
                                     fg=ORANGE, bg=CARD_BG)
        self.timer_label.pack(side="left", padx=8)

        # Question card
        self.flash_card = tk.Frame(p, bg="#E3F2FD", relief="flat",
                                    highlightthickness=1, highlightbackground=ACCENT,
                                    padx=20, pady=20)
        self.flash_card.pack(fill="x", pady=8)
        self.flash_q_label = tk.Label(self.flash_card, text="Press 'Start' to begin!",
                                       font=(FONT, 12), fg=TEXT_DK, bg="#E3F2FD",
                                       wraplength=500, justify="center")
        self.flash_q_label.pack()
        self.flash_cat_label = tk.Label(self.flash_card, text="",
                                         font=(FONT, 9), fg=ACCENT, bg="#E3F2FD")
        self.flash_cat_label.pack()

        # Answer area
        tk.Label(p, text="Your Answer:", font=(FONT, 10, "bold"), fg=TEXT_DK,
                 bg=CARD_BG).pack(anchor="w", pady=(8, 2))
        self.flash_ans = tk.Text(p, height=5, font=(FONT, 9), relief="solid", bd=1)
        self.flash_ans.pack(fill="x")

        # Sample answer toggle
        self.show_ans_var = tk.BooleanVar(value=False)
        tk.Checkbutton(p, text="Show sample answer", variable=self.show_ans_var,
                        font=(FONT, 9), bg=CARD_BG, activebackground=CARD_BG,
                        command=self._toggle_sample).pack(anchor="w", pady=4)
        self.flash_sample = tk.Label(p, text="", font=(FONT, 9, "italic"),
                                      fg=TEXT_LT, bg=CARD_BG, wraplength=500,
                                      justify="left", anchor="w")

        # Buttons
        btn_row = tk.Frame(p, bg=CARD_BG)
        btn_row.pack(fill="x", pady=8)
        tk.Button(btn_row, text="▶ Start", font=(FONT, 10, "bold"),
                  fg="white", bg=GREEN, relief="flat", padx=14, pady=6,
                  cursor="hand2", command=self._start_practice).pack(side="left", padx=(0, 6))
        tk.Button(btn_row, text="⏭ Next", font=(FONT, 10),
                  fg="white", bg=ACCENT, relief="flat", padx=14, pady=6,
                  cursor="hand2", command=self._next_flash).pack(side="left", padx=6)
        tk.Button(btn_row, text="💾 Save & Next", font=(FONT, 10),
                  fg="white", bg=ORANGE, relief="flat", padx=14, pady=6,
                  cursor="hand2", command=self._save_flash_and_next).pack(side="left", padx=6)

        self._timer_running = False
        self._timer_seconds = 120

    def _start_practice(self):
        self._practice_list = self._questions.copy()
        random.shuffle(self._practice_list)
        self._practice_idx = 0
        self._show_flash()

    def _show_flash(self):
        if not self._practice_list:
            messagebox.showinfo("Empty", "No questions. Add questions first.")
            return
        if self._practice_idx >= len(self._practice_list):
            self._practice_idx = 0
        q = self._practice_list[self._practice_idx]
        self._current_flash = q
        self.flash_q_label.config(text=q["question"])
        self.flash_cat_label.config(text=f"[{q['category']}]")
        self.flash_ans.delete("1.0", "end")
        self.flash_sample.config(text="")
        self.show_ans_var.set(False)
        self.flash_prog.config(text=f"{self._practice_idx + 1}/{len(self._practice_list)}")
        self._reset_timer()

    def _toggle_sample(self):
        if self.show_ans_var.get() and hasattr(self, "_current_flash"):
            self.flash_sample.config(text=self._current_flash.get("sample_answer", ""))
            self.flash_sample.pack(fill="x", pady=(0, 8))
        else:
            self.flash_sample.pack_forget()

    def _reset_timer(self):
        self._timer_running = True
        self._timer_seconds = 120
        self._tick_timer()

    def _tick_timer(self):
        if not self._timer_running:
            return
        m, s = divmod(self._timer_seconds, 60)
        self.timer_label.config(text=f"{m}:{s:02d}",
                                fg=RED if self._timer_seconds <= 30 else ORANGE)
        if self._timer_seconds > 0:
            self._timer_seconds -= 1
            self.after(1000, self._tick_timer)
        else:
            self.timer_label.config(text="⏰ Time!", fg=RED)

    def _next_flash(self):
        self._timer_running = False
        self._practice_idx += 1
        self._show_flash()

    def _save_flash_and_next(self):
        if hasattr(self, "_current_flash"):
            db.update_question(
                self._current_flash["id"],
                my_answer=self.flash_ans.get("1.0", "end-1c"),
                status="Prepared",
                rating=4
            )
        self._next_flash()

    # ── SALARY SCRIPTS ─────────────────────────────────────────────────────
    def _build_salary_tab(self):
        p = self.salary_tab

        tk.Label(p, text="Salary Negotiation Scripts",
                 font=(FONT, 13, "bold"), fg=TEXT_DK, bg=MAIN_BG,
                 pady=12).pack(anchor="w")

        canvas = tk.Canvas(p, bg=MAIN_BG, highlightthickness=0)
        vsb = ttk.Scrollbar(p, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(fill="both", expand=True)

        inner = tk.Frame(canvas, bg=MAIN_BG)
        win = canvas.create_window((0, 0), window=inner, anchor="nw")

        def _configure(e):
            canvas.configure(scrollregion=canvas.bbox("all"))
            canvas.itemconfig(win, width=canvas.winfo_width())

        inner.bind("<Configure>", _configure)
        canvas.bind("<Configure>", _configure)

        for script in SALARY_SCRIPTS:
            card = tk.Frame(inner, bg=CARD_BG, relief="flat",
                            highlightthickness=1, highlightbackground="#E0E0E0",
                            padx=16, pady=12)
            card.pack(fill="x", pady=6)

            # Header
            hdr = tk.Frame(card, bg=CARD_BG)
            hdr.pack(fill="x")
            tk.Label(hdr, text=f"💬 {script['scenario']}",
                     font=(FONT, 11, "bold"), fg=TEXT_DK, bg=CARD_BG).pack(side="left")

            # Script
            tk.Label(card, text="Script:", font=(FONT, 9, "bold"),
                     fg=ACCENT, bg=CARD_BG).pack(anchor="w", pady=(8, 2))
            script_label = tk.Label(card, text=script["script"],
                                    font=(FONT, 9, "italic"), fg=TEXT_DK, bg="#F8F9FA",
                                    wraplength=650, justify="left", anchor="w",
                                    padx=10, pady=8)
            script_label.pack(fill="x")

            # Tips
            tk.Label(card, text="💡 Tips:", font=(FONT, 9, "bold"),
                     fg=GREEN, bg=CARD_BG).pack(anchor="w", pady=(8, 2))
            for tip in script["tips"]:
                tk.Label(card, text=f"  • {tip}", font=(FONT, 8), fg=TEXT_LT,
                         bg=CARD_BG, anchor="w").pack(fill="x")

    # ── Refresh ───────────────────────────────────────────────────────────
    def refresh(self):
        self._questions = db.get_all_questions()
        self._filtered  = self._questions[:]
        self._apply_filter()
