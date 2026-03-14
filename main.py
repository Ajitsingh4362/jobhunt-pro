"""
JobHunt Pro - Main Application Window
Sidebar navigation + module container.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
import sys
import os
import threading

# Add parent dir to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import database as db
from modules.dashboard      import DashboardModule
from modules.job_tracker    import JobTrackerModule
from modules.company_targets import CompanyTargetModule
from modules.skill_manager  import SkillManagerModule
from modules.job_search     import JobSearchModule
from modules.resume_tailor  import ResumeTailorModule
from modules.interview_prep import InterviewPrepModule
from modules.settings_module import SettingsModule

# ── Colours ──────────────────────────────────────────────────────────────────
NAV_BG     = "#1E3A5F"
NAV_HOVER  = "#2C4F7A"
NAV_ACTIVE = "#2563AB"
MAIN_BG    = "#F4F6F9"
CARD_BG    = "#FFFFFF"
ACCENT     = "#2196F3"
GREEN      = "#4CAF50"
RED        = "#F44336"
YELLOW     = "#FFC107"
TEXT_DK    = "#1A1A2E"
TEXT_LT    = "#AAAAAA"
FONT       = "Segoe UI"

NAV_ITEMS = [
    ("dashboard",     "🏠", "Dashboard"),
    ("tracker",       "📋", "Job Tracker"),
    ("companies",     "🏢", "Companies"),
    ("skills",        "🎓", "Skills"),
    ("search",        "🔍", "Job Search"),
    ("resume",        "📄", "Resume Tailor"),
    ("interview",     "🎤", "Interview Prep"),
    ("settings",      "⚙️", "Settings"),
]


class NavButton(tk.Frame):
    """Single sidebar navigation item."""

    def __init__(self, parent, icon, label, key, command, **kw):
        super().__init__(parent, bg=NAV_BG, cursor="hand2", **kw)
        self.key = key
        self._active = False
        self.config(padx=0, pady=0)

        self.icon_lbl = tk.Label(self, text=icon, font=(FONT, 14),
                                  fg="white", bg=NAV_BG, padx=12, pady=10)
        self.icon_lbl.pack(side="left")

        self.text_lbl = tk.Label(self, text=label, font=(FONT, 10),
                                  fg=TEXT_LT, bg=NAV_BG, anchor="w")
        self.text_lbl.pack(side="left", fill="x", expand=True)

        self.badge = tk.Label(self, text="", font=(FONT, 7, "bold"),
                               fg="white", bg=RED, padx=4, pady=1)

        for w in (self, self.icon_lbl, self.text_lbl):
            w.bind("<Button-1>", lambda e, cmd=command: cmd())
            w.bind("<Enter>", self._hover)
            w.bind("<Leave>", self._leave)

    def _hover(self, e=None):
        if not self._active:
            for w in (self, self.icon_lbl, self.text_lbl):
                w.config(bg=NAV_HOVER)

    def _leave(self, e=None):
        if not self._active:
            for w in (self, self.icon_lbl, self.text_lbl):
                w.config(bg=NAV_BG)

    def set_active(self, active: bool):
        self._active = active
        bg = NAV_ACTIVE if active else NAV_BG
        fg = "white" if active else TEXT_LT
        for w in (self, self.icon_lbl, self.text_lbl):
            w.config(bg=bg)
        self.text_lbl.config(fg=fg, font=(FONT, 10, "bold") if active else (FONT, 10))

    def show_badge(self, count: int):
        if count:
            self.badge.config(text=str(count))
            self.badge.pack(side="right", padx=8)
        else:
            self.badge.pack_forget()


class MainApp(tk.Tk):
    """Main JobHunt Pro application."""

    def __init__(self):
        super().__init__()
        self.title("JobHunt Pro — Smart Job Search Manager")
        self.geometry("1200x750")
        self.minsize(1000, 650)

        # Set icon if available
        try:
            ico = os.path.join(os.path.dirname(__file__), "assets", "jobhunt.ico")
            if os.path.exists(ico):
                self.iconbitmap(ico)
        except Exception:
            pass

        db.initialize_database()
        self._active_module = None
        self._nav_buttons = {}
        self._modules = {}

        self._build_layout()
        self._build_sidebar()
        self._build_header()
        self._build_content()
        self._build_statusbar()
        self._bind_shortcuts()
        self.navigate("dashboard")
        self._start_alert_checker()

    # ── Layout ──────────────────────────────────────────────────────────────
    def _build_layout(self):
        self.rowconfigure(0, weight=0)    # header
        self.rowconfigure(1, weight=1)    # main area
        self.rowconfigure(2, weight=0)    # statusbar
        self.columnconfigure(0, weight=0) # sidebar
        self.columnconfigure(1, weight=1) # content

        self.configure(bg=MAIN_BG)

    def _build_header(self):
        hdr = tk.Frame(self, bg=NAV_BG, height=52)
        hdr.grid(row=0, column=0, columnspan=2, sticky="ew")
        hdr.grid_propagate(False)

        # App name
        tk.Label(hdr, text=" ⚡ JobHunt Pro",
                 font=(FONT, 13, "bold"), fg="white", bg=NAV_BG,
                 padx=16).pack(side="left", pady=10)

        tk.Label(hdr, text="v1.0.0", font=(FONT, 8), fg=TEXT_LT,
                 bg=NAV_BG).pack(side="left")

        # Right side: username + notification bell
        self.notif_btn = tk.Label(hdr, text="🔔", font=(FONT, 14),
                                   fg="white", bg=NAV_BG, padx=12,
                                   cursor="hand2")
        self.notif_btn.pack(side="right", pady=10)
        self.notif_btn.bind("<Button-1>", self._show_notifications)

        self.user_label = tk.Label(hdr, text="", font=(FONT, 9),
                                    fg=TEXT_LT, bg=NAV_BG, padx=8)
        self.user_label.pack(side="right")
        self._refresh_user_label()

        tk.Label(hdr, text=f"📅 {date.today().strftime('%b %d, %Y')}",
                 font=(FONT, 9), fg=TEXT_LT, bg=NAV_BG, padx=12).pack(side="right")

    def _refresh_user_label(self):
        name = db.get_setting("user_name", "Job Seeker")
        self.user_label.config(text=f"👤 {name}")

    def _build_sidebar(self):
        sidebar = tk.Frame(self, bg=NAV_BG, width=200)
        sidebar.grid(row=1, column=0, sticky="nsw", rowspan=2)
        sidebar.grid_propagate(False)

        # Search stats strip at bottom
        self._side_stats = tk.Label(sidebar, text="",
                                     font=(FONT, 8), fg=TEXT_LT, bg=NAV_BG,
                                     padx=12, pady=6)

        for key, icon, label in NAV_ITEMS:
            btn = NavButton(sidebar, icon, label, key,
                            command=lambda k=key: self.navigate(k))
            btn.pack(fill="x")
            self._nav_buttons[key] = btn

        self._side_stats.pack(side="bottom", fill="x")
        self._refresh_sidebar_stats()

    def _refresh_sidebar_stats(self):
        try:
            stats = db.get_dashboard_stats()
            self._side_stats.config(
                text=f"Applied: {stats['total']}  Offers: {stats['offers']}")
        except:
            pass

    def _build_content(self):
        self.content = tk.Frame(self, bg=MAIN_BG)
        self.content.grid(row=1, column=1, sticky="nsew")
        self.content.rowconfigure(0, weight=1)
        self.content.columnconfigure(0, weight=1)

    def _build_statusbar(self):
        bar = tk.Frame(self, bg="#DDDDDD", height=22)
        bar.grid(row=2, column=1, sticky="ew")
        bar.grid_propagate(False)
        self.status_var = tk.StringVar(value="Ready")
        tk.Label(bar, textvariable=self.status_var, font=(FONT, 8),
                 fg="#555", bg="#DDDDDD", anchor="w", padx=12).pack(side="left", fill="y")
        self.clock_var = tk.StringVar()
        tk.Label(bar, textvariable=self.clock_var, font=(FONT, 8),
                 fg="#555", bg="#DDDDDD", padx=12).pack(side="right", fill="y")
        self._tick_clock()

    def _tick_clock(self):
        from datetime import datetime
        self.clock_var.set(datetime.now().strftime("%H:%M:%S"))
        self.after(1000, self._tick_clock)

    # ── Navigation ──────────────────────────────────────────────────────────
    def navigate(self, key: str):
        # Deactivate old
        if self._active_module:
            for k, btn in self._nav_buttons.items():
                btn.set_active(False)
            for w in self.content.winfo_children():
                w.pack_forget()

        # Activate new
        self._nav_buttons[key].set_active(True)
        self._active_module = key

        # Create module if not cached
        if key not in self._modules:
            self._modules[key] = self._create_module(key)

        mod = self._modules[key]
        mod.pack(fill="both", expand=True)

        # Refresh certain modules on navigation
        if hasattr(mod, "refresh") and key in ("dashboard", "tracker"):
            try:
                mod.refresh()
            except:
                pass

        self._refresh_sidebar_stats()
        self.status_var.set(f"Module: {key.title().replace('_', ' ')}  |  Press Ctrl+? for shortcuts")

    def _create_module(self, key: str):
        tracker = self._modules.get("tracker")

        if key == "dashboard":
            return DashboardModule(self.content)
        elif key == "tracker":
            mod = JobTrackerModule(self.content)
            return mod
        elif key == "companies":
            if "tracker" not in self._modules:
                self._modules["tracker"] = JobTrackerModule(self.content)
            return CompanyTargetModule(self.content,
                                        tracker_module=self._modules["tracker"])
        elif key == "skills":
            return SkillManagerModule(self.content)
        elif key == "search":
            if "tracker" not in self._modules:
                self._modules["tracker"] = JobTrackerModule(self.content)
            return JobSearchModule(self.content,
                                    tracker_module=self._modules["tracker"])
        elif key == "resume":
            return ResumeTailorModule(self.content)
        elif key == "interview":
            return InterviewPrepModule(self.content)
        elif key == "settings":
            return SettingsModule(self.content,
                                   on_theme_change=self._apply_theme)
        else:
            f = tk.Frame(self.content, bg=MAIN_BG)
            tk.Label(f, text=f"Module: {key}", font=(FONT, 18), fg=TEXT_DK,
                     bg=MAIN_BG).pack(expand=True)
            return f

    # ── Keyboard shortcuts ──────────────────────────────────────────────────
    def _bind_shortcuts(self):
        self.bind("<Control-n>", lambda e: self.navigate("tracker"))
        self.bind("<Control-f>", lambda e: self.navigate("search"))
        self.bind("<F5>",        lambda e: self._refresh_current())
        self.bind("<Control-comma>", lambda e: self.navigate("settings"))
        self.bind("<Control-question>", self._show_shortcuts)

    def _refresh_current(self):
        mod = self._modules.get(self._active_module)
        if mod and hasattr(mod, "refresh"):
            mod.refresh()

    def _show_shortcuts(self, e=None):
        messagebox.showinfo("Keyboard Shortcuts",
            "Ctrl+N  →  Job Tracker (new entry)\n"
            "Ctrl+F  →  Job Search\n"
            "Ctrl+,  →  Settings\n"
            "F5      →  Refresh current module\n"
            "Ctrl+?  →  This help dialog")

    # ── Notifications ────────────────────────────────────────────────────────
    def _start_alert_checker(self):
        """Check for follow-up alerts every 5 minutes."""
        self._check_alerts()
        self.after(300_000, self._start_alert_checker)

    def _check_alerts(self):
        try:
            alerts = db.get_followup_alerts()
            count = len(alerts)
            self._nav_buttons["tracker"].show_badge(count)
            if count:
                self.notif_btn.config(text=f"🔔 ({count})")
            else:
                self.notif_btn.config(text="🔔")
        except:
            pass

    def _show_notifications(self, e=None):
        alerts = db.get_followup_alerts()
        if not alerts:
            messagebox.showinfo("🔔 Notifications", "No pending follow-ups. You're all caught up!")
            return
        lines = [f"• {a['company_name']} — {a['role']} (due: {a['follow_up_date']})"
                 for a in alerts[:15]]
        messagebox.showwarning("🔔 Follow-ups Due",
                               f"{len(alerts)} application(s) need follow-up:\n\n" +
                               "\n".join(lines))

    def _apply_theme(self, theme: str):
        db.set_setting("theme", theme)
        messagebox.showinfo("Theme",
                            f"Theme set to '{theme}'.\nRestart the app to apply fully.")


def main():
    app = MainApp()
    app.mainloop()


if __name__ == "__main__":
    main()
