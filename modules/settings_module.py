"""
JobHunt Pro - Settings Module
User profile, goals, notifications, theme, data management.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
import database as db

MAIN_BG = "#F4F6F9"
CARD_BG = "#FFFFFF"
ACCENT  = "#2196F3"
GREEN   = "#4CAF50"
RED     = "#F44336"
TEXT_DK = "#1A1A2E"
TEXT_LT = "#666666"
FONT    = "Segoe UI"


class SettingsModule(tk.Frame):

    def __init__(self, parent, on_theme_change=None, **kw):
        super().__init__(parent, bg=MAIN_BG, **kw)
        self.on_theme_change = on_theme_change
        self._settings = {}
        self._vars = {}
        self._build_ui()
        self._load_settings()

    def _build_ui(self):
        hdr = tk.Frame(self, bg=MAIN_BG)
        hdr.pack(fill="x", padx=24, pady=(20, 10))
        tk.Label(hdr, text="Settings", font=(FONT, 18, "bold"),
                 fg=TEXT_DK, bg=MAIN_BG).pack(side="left")

        canvas = tk.Canvas(self, bg=MAIN_BG, highlightthickness=0)
        vsb = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(fill="both", expand=True, padx=24, pady=(0, 16))

        self.inner = tk.Frame(canvas, bg=MAIN_BG)
        win = canvas.create_window((0, 0), window=self.inner, anchor="nw")

        def _configure(e):
            canvas.configure(scrollregion=canvas.bbox("all"))
            canvas.itemconfig(win, width=canvas.winfo_width())

        self.inner.bind("<Configure>", _configure)
        canvas.bind("<Configure>", _configure)

        self._build_profile_section()
        self._build_goals_section()
        self._build_notifications_section()
        self._build_theme_section()
        self._build_data_section()
        self._build_about_section()

        # Save button
        save_frame = tk.Frame(self.inner, bg=MAIN_BG)
        save_frame.pack(fill="x", pady=12)
        tk.Button(save_frame, text="💾 Save All Settings",
                  font=(FONT, 11, "bold"), fg="white", bg=ACCENT,
                  relief="flat", padx=20, pady=8, cursor="hand2",
                  command=self._save_settings).pack(side="left")

    def _section(self, title):
        card = tk.Frame(self.inner, bg=CARD_BG, relief="flat",
                        highlightthickness=1, highlightbackground="#E0E0E0",
                        padx=20, pady=16)
        card.pack(fill="x", pady=(0, 10))
        tk.Label(card, text=title, font=(FONT, 11, "bold"),
                 fg=ACCENT, bg=CARD_BG).pack(anchor="w", pady=(0, 10))
        return card

    def _field(self, parent, label, key, row=None, is_password=False):
        f = tk.Frame(parent, bg=CARD_BG)
        f.pack(fill="x", pady=3)
        tk.Label(f, text=label, font=(FONT, 9), fg=TEXT_LT,
                 bg=CARD_BG, width=22, anchor="w").pack(side="left")
        v = tk.StringVar()
        show = "*" if is_password else ""
        tk.Entry(f, textvariable=v, font=(FONT, 10), width=30,
                 relief="solid", bd=1, show=show).pack(side="left")
        self._vars[key] = v
        return v

    def _build_profile_section(self):
        s = self._section("👤 User Profile")
        self._field(s, "Full Name:", "user_name")
        self._field(s, "Email:", "user_email")
        self._field(s, "Phone:", "user_phone")
        self._field(s, "Location:", "user_location")
        self._field(s, "LinkedIn URL:", "linkedin_url")

    def _build_goals_section(self):
        s = self._section("🎯 Job Search Goals")
        self._field(s, "Daily Application Target:", "daily_target")
        self._field(s, "Weekly Target:", "weekly_target")
        self._field(s, "Target Salary (LPA):", "target_salary")
        self._field(s, "Target Role:", "target_role")

    def _build_notifications_section(self):
        s = self._section("🔔 Notifications")
        notif_keys = [
            ("notifications_enabled", "Enable Notifications"),
            ("notify_followup",        "Follow-up Alerts"),
            ("notify_daily_reminder",  "Daily Application Reminder (10 AM)"),
            ("notify_weekly_summary",  "Weekly Summary (Sunday)"),
            ("notify_interview",       "Interview Reminder (24h before)"),
        ]
        for key, label in notif_keys:
            f = tk.Frame(s, bg=CARD_BG)
            f.pack(fill="x", pady=3)
            v = tk.BooleanVar(value=True)
            tk.Checkbutton(f, text=label, variable=v, font=(FONT, 9),
                           bg=CARD_BG, activebackground=CARD_BG,
                           fg=TEXT_DK).pack(side="left")
            self._vars[key] = v

    def _build_theme_section(self):
        s = self._section("🎨 Appearance")
        f = tk.Frame(s, bg=CARD_BG)
        f.pack(fill="x", pady=3)
        tk.Label(f, text="Theme:", font=(FONT, 9), fg=TEXT_LT,
                 bg=CARD_BG, width=22, anchor="w").pack(side="left")
        v = tk.StringVar(value="light")
        ttk.Combobox(f, textvariable=v, values=["light", "dark"],
                     state="readonly", width=12).pack(side="left")
        self._vars["theme"] = v
        tk.Button(f, text="Apply Theme", font=(FONT, 9),
                  fg="white", bg=ACCENT, relief="flat", padx=10, pady=3,
                  cursor="hand2",
                  command=lambda: self.on_theme_change and self.on_theme_change(v.get())).pack(
                      side="left", padx=10)

    def _build_data_section(self):
        s = self._section("💾 Data Management")
        row = tk.Frame(s, bg=CARD_BG)
        row.pack(fill="x", pady=4)

        btns = [
            ("Export All to Excel", GREEN, self._export_all),
            ("Import from Excel",   ACCENT, self._import_all),
            ("Backup to JSON",      "#607D8B", self._backup_json),
            ("Clear All Data",      RED, self._clear_data),
        ]
        for label, color, cmd in btns:
            tk.Button(row, text=label, font=(FONT, 9), fg="white",
                      bg=color, relief="flat", padx=10, pady=5,
                      cursor="hand2", command=cmd).pack(side="left", padx=(0, 6))

        # API Key
        self._field(s, "Anthropic API Key:", "anthropic_api_key", is_password=True)
        tk.Label(s, text="Optional: Used for AI-powered features",
                 font=(FONT, 8), fg=TEXT_LT, bg=CARD_BG).pack(anchor="w")

    def _build_about_section(self):
        s = self._section("ℹ️ About")
        about_lines = [
            ("App Name:", "JobHunt Pro"),
            ("Version:", "1.0.0"),
            ("Purpose:", "Smart Job Search Manager for Python/Data Engineers"),
            ("Database:", "Local SQLite (all data stays on your computer)"),
            ("Author:", "JobHunt Pro Team"),
        ]
        for label, value in about_lines:
            f = tk.Frame(s, bg=CARD_BG)
            f.pack(fill="x", pady=2)
            tk.Label(f, text=label, font=(FONT, 9, "bold"), fg=TEXT_LT,
                     bg=CARD_BG, width=12, anchor="w").pack(side="left")
            tk.Label(f, text=value, font=(FONT, 9), fg=TEXT_DK,
                     bg=CARD_BG).pack(side="left")

    def _load_settings(self):
        self._settings = db.get_all_settings()
        for key, var in self._vars.items():
            val = self._settings.get(key, "")
            if isinstance(var, tk.BooleanVar):
                var.set(val == "1" or val is True)
            else:
                var.set(val)

    def _save_settings(self):
        for key, var in self._vars.items():
            if isinstance(var, tk.BooleanVar):
                db.set_setting(key, "1" if var.get() else "0")
            else:
                db.set_setting(key, var.get())
        messagebox.showinfo("Saved", "Settings saved successfully!")

    def _export_all(self):
        try:
            import openpyxl
        except ImportError:
            messagebox.showerror("Missing", "pip install openpyxl")
            return
        path = filedialog.asksaveasfilename(defaultextension=".xlsx",
                                             filetypes=[("Excel", "*.xlsx")])
        if not path:
            return
        wb = openpyxl.Workbook()

        # Jobs sheet
        ws1 = wb.active
        ws1.title = "Jobs"
        jobs = db.get_all_jobs()
        if jobs:
            ws1.append(list(jobs[0].keys()))
            for j in jobs:
                ws1.append(list(j.values()))

        # Companies sheet
        ws2 = wb.create_sheet("Companies")
        companies = db.get_all_companies()
        if companies:
            ws2.append(list(companies[0].keys()))
            for c in companies:
                ws2.append(list(c.values()))

        wb.save(path)
        messagebox.showinfo("Exported", f"All data exported to {path}")

    def _import_all(self):
        messagebox.showinfo("Import", "Use the Job Tracker's Import button to import jobs.")

    def _backup_json(self):
        path = filedialog.asksaveasfilename(defaultextension=".json",
                                             filetypes=[("JSON", "*.json")])
        if not path:
            return
        data = {
            "jobs": db.get_all_jobs(),
            "companies": db.get_all_companies(),
            "skills": db.get_all_skills(),
            "settings": db.get_all_settings(),
        }
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, default=str)
        messagebox.showinfo("Backup", f"Backup saved to {path}")

    def _clear_data(self):
        if messagebox.askyesno("⚠️ Warning",
                               "This will DELETE ALL jobs, companies, and skills.\n"
                               "Settings will be kept. Are you sure?",
                               icon="warning"):
            conn = db.get_connection()
            conn.execute("DELETE FROM jobs")
            conn.execute("DELETE FROM skills")
            conn.commit()
            conn.close()
            messagebox.showinfo("Done", "Job and skill data cleared.")
