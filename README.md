# JobHunt Pro — Smart Job Search Manager

> A professional Windows desktop application for tracking, managing, and accelerating your job search journey.

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.10+-brightgreen)
![License](https://img.shields.io/badge/license-MIT-green)

---

## 📋 Features

| Module | Description |
|--------|-------------|
| 🏠 **Dashboard** | Live stats: applications, offers, success rate, weekly chart |
| 📋 **Job Tracker** | Full CRUD table with status colour-coding and follow-up alerts |
| 🏢 **Company Targets** | 85 pre-loaded companies across 5 tiers with quick-apply |
| 🎓 **Skill Manager** | My skills, gap analyzer, and learning roadmap |
| 🔍 **Job Search** | Opens 20+ job platforms with one click |
| 📄 **Resume Tailor** | Keyword matching, ATS scoring, version management |
| 🎤 **Interview Prep** | 50 Q&A bank, flashcard mode, salary scripts |
| ⚙️ **Settings** | Profile, goals, notifications, data export/import |

---

## 🚀 Quick Start

### Option A: Run from Source (Python)

**1. Install Python 3.10+**
Download from https://www.python.org/downloads/

**2. Clone / Extract the project**
```
JobHuntPro/
├── main.py
├── database.py
├── icon_generator.py
├── requirements.txt
├── build.spec
├── assets/
│   ├── jobhunt.ico
│   └── jobhunt.png
├── data/
│   └── jobhunt.db  (auto-created on first run)
└── modules/
    ├── dashboard.py
    ├── job_tracker.py
    ├── company_targets.py
    ├── skill_manager.py
    ├── job_search.py
    ├── resume_tailor.py
    ├── interview_prep.py
    └── settings_module.py
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Generate the app icon**
```bash
python icon_generator.py
```

**5. Run the app**
```bash
python main.py
```

---

### Option B: Build .exe for Windows

**1. Install PyInstaller**
```bash
pip install pyinstaller
```

**2. Generate the icon first**
```bash
python icon_generator.py
```

**3. Build the executable**
```bash
pyinstaller build.spec
```

**4. Find your .exe**
```
dist/JobHuntPro.exe
```

The `.exe` is fully standalone — no Python needed on the target machine.

---

## 🗂️ Module Guide

### Dashboard
- View live stats in card form
- Progress bar shows your search momentum
- Weekly bar chart of applications submitted
- Platform performance breakdown

### Job Tracker
- Add jobs with **Ctrl+N** or the ＋ Add button
- Colour-coded rows: 🟢 Offer, 🔴 Rejected, 🟡 In Progress, 🔵 Applied
- **Follow-up Alerts**: Red badge appears when follow-up dates are due
- Export all data to Excel with one click
- Filter by status, platform, or company name

### Company Target List
- 85 companies pre-loaded across 5 tiers:
  - **Tier 1** – Dream companies (Google, Amazon, etc.)
  - **Tier 2** – Stretch targets (Meesho, CRED, etc.)
  - **Tier 3** – Reachable now (Accenture, Naukri, etc.)
  - **Tier 4** – Scraping specialists (ScrapeHero, Zyte, etc.)
  - **Tier 5** – Remote/Global (Arc.dev, Toptal, etc.)
- Click **Mark Applied** to auto-add to Job Tracker
- Click **Open URL** to go directly to careers page

### Skill Manager
**My Skills Tab**:
- Add skills with level (Beginner/Intermediate/Expert) and years of experience
- Colour-coded tags: 🟢 Expert, 🟡 Intermediate, 🔴 Beginner

**Gap Analyzer Tab**:
- Paste any Job Description
- Get instant analysis: skills you HAVE ✅ and skills you're MISSING ❌
- Match % score and recommendations

**Learning Roadmap Tab**:
- 5-phase roadmap from Day 0 to 12+ months
- Check off skills as you learn them
- See which companies you unlock at each phase

### Job Search Engine
- Set keywords, location, experience filter
- Select which platforms to search (20+)
- Click **Open Search URLs** → opens all selected platforms in browser
- Use **Quick Add** to immediately save interesting jobs to your Tracker

### Resume Tailor
- Load your base resume (TXT or PDF)
- Paste a job description
- Get: keyword match score, missing keywords, ATS score estimate, tailored summary
- Save multiple resume versions per company

### Interview Prep
**Question Bank**:
- 50 pre-loaded questions: Technical, Behavioral, System Design, Salary Negotiation
- Write and save your answers
- Track status: Not Started / Need Practice / Prepared
- Self-rate 1-5 stars

**Practice Mode**:
- Random flashcard mode with 2-minute timer
- Show/hide sample answers

**Salary Scripts**:
- Pre-written scripts for 5 scenarios
- Tips for each negotiation situation

### Settings
- Set your name, email, LinkedIn URL
- Configure daily/weekly application targets
- Toggle notification types
- Export all data to Excel
- Backup everything to JSON
- Enter Anthropic API key for AI features

---

## ⌨️ Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+N` | Go to Job Tracker |
| `Ctrl+F` | Go to Job Search |
| `Ctrl+,` | Open Settings |
| `F5`     | Refresh current module |
| `Ctrl+?` | Show all shortcuts |

---

## 💾 Data Storage

All data is stored **100% locally** in:
```
JobHuntPro/data/jobhunt.db  (SQLite database)
```

- No account required
- No internet required (except for opening job search URLs)
- Your data never leaves your computer

---

## 🔧 Troubleshooting

**App won't start:**
```bash
pip install --upgrade tkinter matplotlib openpyxl Pillow
python main.py
```

**No icon showing:**
```bash
python icon_generator.py
```

**Excel export fails:**
```bash
pip install openpyxl
```

**Chart not showing:**
```bash
pip install matplotlib
```

**Database errors:**
Delete `data/jobhunt.db` and restart — it will be recreated fresh.

---

## 📁 Project Structure

```
JobHuntPro/
├── main.py                    ← Entry point + main window
├── database.py                ← SQLite operations + seed data
├── icon_generator.py          ← Generates .ico file
├── requirements.txt           ← Python dependencies
├── build.spec                 ← PyInstaller build config
├── README.md                  ← This file
├── assets/
│   ├── jobhunt.ico            ← App icon (generated)
│   └── jobhunt.png            ← PNG version
├── data/
│   └── jobhunt.db             ← SQLite database (auto-created)
└── modules/
    ├── dashboard.py           ← Dashboard module
    ├── job_tracker.py         ← Job Tracker CRUD
    ├── company_targets.py     ← Company Target List
    ├── skill_manager.py       ← Skills + Gap Analyzer
    ├── job_search.py          ← Job Search Engine
    ├── resume_tailor.py       ← Resume analysis + versions
    ├── interview_prep.py      ← Q&A bank + flashcards
    └── settings_module.py     ← Settings panel
```

---

## 🤝 Credits

Built with:
- **Python 3.10+**
- **Tkinter** (standard library)
- **SQLite** (standard library)
- **Matplotlib** for charts
- **Pillow** for icon generation
- **openpyxl** for Excel import/export

---

*JobHunt Pro v1.0.0 — Good luck with your job search! 🚀*
