"""
JobHunt Pro - Dashboard Module
Shows live statistics, progress bar, and weekly chart.
"""

import tkinter as tk
from tkinter import ttk
from datetime import date
import database as db

try:
    import matplotlib
    matplotlib.use("TkAgg")
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False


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


class StatCard(tk.Frame):
    """A single dashboard stat card."""

    def __init__(self, parent, title, value, subtitle="", color=ACCENT, **kw):
        super().__init__(parent, bg=CARD_BG, relief="flat",
                         highlightthickness=1, highlightbackground="#E0E0E0", **kw)
        self.config(padx=16, pady=14)

        # Colour stripe on left
        stripe = tk.Frame(self, bg=color, width=5)
        stripe.pack(side="left", fill="y")

        body = tk.Frame(self, bg=CARD_BG)
        body.pack(side="left", fill="both", expand=True, padx=(12, 0))

        self.val_var = tk.StringVar(value=str(value))
        self.sub_var = tk.StringVar(value=subtitle)

        tk.Label(body, text=title, font=(FONT, 9), fg=TEXT_LT,
                 bg=CARD_BG, anchor="w").pack(anchor="w")
        tk.Label(body, textvariable=self.val_var, font=(FONT, 22, "bold"),
                 fg=TEXT_DK, bg=CARD_BG, anchor="w").pack(anchor="w")
        if subtitle:
            tk.Label(body, textvariable=self.sub_var, font=(FONT, 8),
                     fg=TEXT_LT, bg=CARD_BG, anchor="w").pack(anchor="w")

    def update_value(self, value, subtitle=None):
        self.val_var.set(str(value))
        if subtitle is not None:
            self.sub_var.set(subtitle)


class DashboardModule(tk.Frame):
    """Main Dashboard screen."""

    def __init__(self, parent, **kw):
        super().__init__(parent, bg=MAIN_BG, **kw)
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        # ── Header ───────────────────────────────────────────────────────────
        hdr = tk.Frame(self, bg=MAIN_BG)
        hdr.pack(fill="x", padx=24, pady=(20, 0))
        tk.Label(hdr, text="Dashboard", font=(FONT, 18, "bold"),
                 fg=TEXT_DK, bg=MAIN_BG).pack(side="left")
        tk.Label(hdr, text=f"Today: {date.today().strftime('%b %d, %Y')}",
                 font=(FONT, 10), fg=TEXT_LT, bg=MAIN_BG).pack(side="right")

        # ── Stat cards grid ──────────────────────────────────────────────────
        self.cards_frame = tk.Frame(self, bg=MAIN_BG)
        self.cards_frame.pack(fill="x", padx=24, pady=14)

        card_specs = [
            ("total",    "Total Applied",     "0", "",          ACCENT),
            ("progress", "In Progress",       "0", "",          ORANGE),
            ("offers",   "Offers Received",   "0", "",          GREEN),
            ("rejected", "Rejected",          "0", "",          RED),
            ("rate",     "Success Rate",      "0%","",          "#9C27B0"),
            ("days",     "Days Active",       "0", "",          "#00BCD4"),
            ("today",    "Applied Today",     "0", "",          "#FF5722"),
            ("platform", "Top Platform",      "–", "",          "#607D8B"),
        ]

        self.stat_cards = {}
        cols = 4
        for i, (key, title, val, sub, color) in enumerate(card_specs):
            card = StatCard(self.cards_frame, title, val, sub, color)
            card.grid(row=i // cols, column=i % cols,
                      sticky="nsew", padx=6, pady=6)
            self.stat_cards[key] = card

        for c in range(cols):
            self.cards_frame.columnconfigure(c, weight=1)

        # ── Progress bar section ─────────────────────────────────────────────
        prog_frame = tk.Frame(self, bg=CARD_BG, relief="flat",
                              highlightthickness=1, highlightbackground="#E0E0E0")
        prog_frame.pack(fill="x", padx=24, pady=(0, 12))
        prog_frame.config(padx=20, pady=14)

        tk.Label(prog_frame, text="Job Search Progress",
                 font=(FONT, 11, "bold"), fg=TEXT_DK, bg=CARD_BG).pack(anchor="w")

        self.prog_label = tk.Label(prog_frame, text="0%",
                                   font=(FONT, 9), fg=TEXT_LT, bg=CARD_BG)
        self.prog_label.pack(anchor="e")

        self.prog_canvas = tk.Canvas(prog_frame, height=20, bg="#E0E0E0",
                                     highlightthickness=0)
        self.prog_canvas.pack(fill="x", pady=(4, 0))
        self.prog_canvas.bind("<Configure>", lambda e: self._draw_progress(self._last_pct))
        self._last_pct = 0

        tk.Label(prog_frame,
                 text="Formula: (Offers×50 + InProgress×20 + Applied×5) / Target",
                 font=(FONT, 8), fg=TEXT_LT, bg=CARD_BG).pack(anchor="w", pady=(4, 0))

        # ── Chart + platform ─────────────────────────────────────────────────
        bottom = tk.Frame(self, bg=MAIN_BG)
        bottom.pack(fill="both", expand=True, padx=24, pady=(0, 16))
        bottom.columnconfigure(0, weight=3)
        bottom.columnconfigure(1, weight=1)

        # Chart frame
        chart_frame = tk.Frame(bottom, bg=CARD_BG, relief="flat",
                                highlightthickness=1, highlightbackground="#E0E0E0")
        chart_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        tk.Label(chart_frame, text="Applications This Week",
                 font=(FONT, 11, "bold"), fg=TEXT_DK, bg=CARD_BG,
                 padx=16, pady=10).pack(anchor="w")

        self.chart_container = tk.Frame(chart_frame, bg=CARD_BG)
        self.chart_container.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        # Platform panel
        self.plat_frame = tk.Frame(bottom, bg=CARD_BG, relief="flat",
                                   highlightthickness=1, highlightbackground="#E0E0E0")
        self.plat_frame.grid(row=0, column=1, sticky="nsew")

        tk.Label(self.plat_frame, text="Platform Stats",
                 font=(FONT, 11, "bold"), fg=TEXT_DK, bg=CARD_BG,
                 padx=16, pady=10).pack(anchor="w")

        self.plat_list = tk.Frame(self.plat_frame, bg=CARD_BG)
        self.plat_list.pack(fill="both", expand=True, padx=12)

        # Refresh button
        btn_frame = tk.Frame(self, bg=MAIN_BG)
        btn_frame.pack(fill="x", padx=24, pady=(0, 8))
        tk.Button(btn_frame, text="⟳  Refresh Dashboard",
                  font=(FONT, 9), fg="white", bg=ACCENT,
                  activebackground="#1976D2", relief="flat",
                  padx=14, pady=6, cursor="hand2",
                  command=self.refresh).pack(side="right")

    def _draw_progress(self, pct):
        self._last_pct = pct
        self.prog_canvas.update_idletasks()
        w = self.prog_canvas.winfo_width()
        h = 20
        self.prog_canvas.delete("all")
        self.prog_canvas.create_rectangle(0, 0, w, h, fill="#E0E0E0", outline="")
        color = GREEN if pct >= 60 else (YELLOW if pct >= 30 else RED)
        bar_w = max(0, int(w * pct / 100))
        if bar_w:
            self.prog_canvas.create_rectangle(0, 0, bar_w, h, fill=color, outline="")

    def _build_chart(self, weekly_data):
        # Destroy old chart
        for w in self.chart_container.winfo_children():
            w.destroy()

        labels = [d[0][-5:] for d in weekly_data]  # MM-DD
        values = [d[1] for d in weekly_data]

        if HAS_MATPLOTLIB:
            fig = Figure(figsize=(5.5, 2.4), dpi=90, facecolor=CARD_BG)
            ax = fig.add_subplot(111)
            ax.set_facecolor(CARD_BG)
            bars = ax.bar(labels, values, color=ACCENT, width=0.5, zorder=2)
            ax.set_xlabel("")
            ax.set_ylabel("Applications", fontsize=8)
            ax.tick_params(labelsize=8)
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
            ax.grid(axis="y", alpha=0.3, zorder=0)
            for bar, val in zip(bars, values):
                if val:
                    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.05,
                            str(val), ha="center", va="bottom", fontsize=8)
            fig.tight_layout()
            canvas = FigureCanvasTkAgg(fig, master=self.chart_container)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)
        else:
            # Fallback text chart
            max_v = max(values) if any(values) else 1
            for label, val in zip(labels, values):
                row = tk.Frame(self.chart_container, bg=CARD_BG)
                row.pack(fill="x", pady=2)
                tk.Label(row, text=label, font=(FONT, 8), fg=TEXT_LT,
                         bg=CARD_BG, width=6).pack(side="left")
                bar_w = max(2, int(200 * val / max_v)) if max_v else 2
                tk.Frame(row, bg=ACCENT, height=16, width=bar_w).pack(side="left")
                tk.Label(row, text=f" {val}", font=(FONT, 8), fg=TEXT_DK,
                         bg=CARD_BG).pack(side="left")

    def _build_platform_list(self, platforms):
        for w in self.plat_list.winfo_children():
            w.destroy()
        if not platforms:
            tk.Label(self.plat_list, text="No data yet",
                     font=(FONT, 9), fg=TEXT_LT, bg=CARD_BG).pack(pady=8)
            return
        colors = [ACCENT, GREEN, ORANGE, "#9C27B0", "#00BCD4"]
        for i, (name, cnt) in enumerate(platforms):
            row = tk.Frame(self.plat_list, bg=CARD_BG)
            row.pack(fill="x", pady=4)
            dot = tk.Label(row, text="●", font=(FONT, 12),
                           fg=colors[i % len(colors)], bg=CARD_BG)
            dot.pack(side="left")
            tk.Label(row, text=name, font=(FONT, 9), fg=TEXT_DK,
                     bg=CARD_BG).pack(side="left", padx=4)
            tk.Label(row, text=str(cnt), font=(FONT, 9, "bold"),
                     fg=TEXT_DK, bg=CARD_BG).pack(side="right")

    def refresh(self):
        stats = db.get_dashboard_stats()
        daily = stats.get("daily_target", 5)

        self.stat_cards["total"].update_value(stats["total"])
        self.stat_cards["progress"].update_value(stats["in_progress"])
        self.stat_cards["offers"].update_value(stats["offers"])
        self.stat_cards["rejected"].update_value(stats["rejected"])
        self.stat_cards["rate"].update_value(f"{stats['success_rate']}%")
        self.stat_cards["days"].update_value(stats["days_active"], "days since start")
        self.stat_cards["today"].update_value(
            f"{stats['applied_today']}/{daily}",
            "daily target")
        top_plat = stats["platforms"][0][0] if stats["platforms"] else "–"
        self.stat_cards["platform"].update_value(top_plat)

        # Progress bar
        target_score = 500  # arbitrary target
        progress_score = (stats["offers"] * 50 + stats["in_progress"] * 20 + stats["total"] * 5)
        pct = min(100, round(progress_score / target_score * 100, 1))
        self._draw_progress(pct)
        self.prog_label.config(text=f"{pct}%")

        self._build_chart(stats["weekly"])
        self._build_platform_list(stats["platforms"])
