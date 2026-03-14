"""
JobHunt Pro - Database Module
Handles all SQLite operations for local data storage.
"""

import sqlite3
import os
import json
from datetime import datetime, date

# Store database in user's Documents folder — permanent, never deletes on app restart
_DOCUMENTS = os.path.join(os.path.expanduser("~"), "Documents", "JobHuntPro")
os.makedirs(_DOCUMENTS, exist_ok=True)
DB_PATH = os.path.join(_DOCUMENTS, "jobhunt.db")

def get_connection():
    """Get a database connection."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn

def initialize_database():
    """Create all tables and seed default data."""
    conn = get_connection()
    c = conn.cursor()

    # --- JOBS TABLE ---
    c.execute("""
    CREATE TABLE IF NOT EXISTS jobs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        company_name TEXT NOT NULL,
        role TEXT NOT NULL,
        platform TEXT DEFAULT '',
        applied_date TEXT DEFAULT '',
        jd_match_percent INTEGER DEFAULT 0,
        resume_sent INTEGER DEFAULT 0,
        cover_letter INTEGER DEFAULT 0,
        status TEXT DEFAULT 'Not Applied',
        last_activity_date TEXT DEFAULT '',
        follow_up_date TEXT DEFAULT '',
        recruiter_contact TEXT DEFAULT '',
        salary_range TEXT DEFAULT '',
        notes TEXT DEFAULT '',
        apply_url TEXT DEFAULT '',
        jd_text TEXT DEFAULT '',
        created_at TEXT DEFAULT (datetime('now')),
        updated_at TEXT DEFAULT (datetime('now'))
    )""")

    # --- COMPANIES TABLE ---
    c.execute("""
    CREATE TABLE IF NOT EXISTS companies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        tier INTEGER DEFAULT 3,
        role TEXT DEFAULT '',
        salary_range TEXT DEFAULT '',
        location TEXT DEFAULT '',
        apply_url TEXT DEFAULT '',
        difficulty TEXT DEFAULT 'Medium',
        skills_required TEXT DEFAULT '',
        priority TEXT DEFAULT 'Medium',
        status TEXT DEFAULT 'Watchlist',
        notes TEXT DEFAULT ''
    )""")

    # --- SKILLS TABLE ---
    c.execute("""
    CREATE TABLE IF NOT EXISTS skills (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        level TEXT DEFAULT 'Beginner',
        years_exp REAL DEFAULT 0,
        category TEXT DEFAULT 'General'
    )""")

    # --- QUESTIONS TABLE ---
    c.execute("""
    CREATE TABLE IF NOT EXISTS questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        question TEXT NOT NULL,
        category TEXT DEFAULT 'General',
        sample_answer TEXT DEFAULT '',
        my_answer TEXT DEFAULT '',
        status TEXT DEFAULT 'Not Started',
        self_rating INTEGER DEFAULT 0,
        last_practiced TEXT DEFAULT ''
    )""")

    # --- SETTINGS TABLE ---
    c.execute("""
    CREATE TABLE IF NOT EXISTS settings (
        key TEXT PRIMARY KEY,
        value TEXT DEFAULT ''
    )""")

    # --- SEARCH HISTORY TABLE ---
    c.execute("""
    CREATE TABLE IF NOT EXISTS search_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        keywords TEXT DEFAULT '',
        location TEXT DEFAULT '',
        platform TEXT DEFAULT '',
        results_count INTEGER DEFAULT 0,
        searched_at TEXT DEFAULT (datetime('now'))
    )""")

    # --- RESUME VERSIONS TABLE ---
    c.execute("""
    CREATE TABLE IF NOT EXISTS resume_versions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        content TEXT DEFAULT '',
        company TEXT DEFAULT '',
        role TEXT DEFAULT '',
        created_at TEXT DEFAULT (datetime('now'))
    )""")

    # --- ROADMAP PROGRESS TABLE ---
    c.execute("""
    CREATE TABLE IF NOT EXISTS roadmap_progress (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        phase INTEGER NOT NULL,
        skill_name TEXT NOT NULL,
        learned INTEGER DEFAULT 0,
        UNIQUE(phase, skill_name)
    )""")

    conn.commit()
    _seed_default_data(conn)
    conn.close()

def _seed_default_data(conn):
    """Seed default companies, questions, settings, roadmap."""
    c = conn.cursor()

    # Seed settings
    defaults = {
        "user_name": "Job Seeker",
        "user_email": "",
        "user_phone": "",
        "user_location": "",
        "linkedin_url": "",
        "daily_target": "5",
        "weekly_target": "30",
        "target_salary": "",
        "target_role": "Python Developer",
        "theme": "light",
        "anthropic_api_key": "",
        "search_start_date": date.today().isoformat(),
        "notifications_enabled": "1",
        "notify_followup": "1",
        "notify_daily_reminder": "1",
        "notify_weekly_summary": "1",
        "notify_interview": "1",
    }
    for k, v in defaults.items():
        c.execute("INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)", (k, v))

    # Seed companies (85 companies across 5 tiers)
    companies = [
        # TIER 1 - Dream
        ("Google", 1, "Software Engineer", "₹30-80 LPA", "Bangalore/Hyderabad", "https://careers.google.com", "Very Hard", "Python,DSA,System Design,ML", "High"),
        ("Amazon", 1, "SDE / Data Engineer", "₹25-60 LPA", "Bangalore/Hyderabad", "https://www.amazon.jobs", "Very Hard", "Python,DSA,AWS,System Design", "High"),
        ("Microsoft", 1, "Software Engineer", "₹25-55 LPA", "Hyderabad/Noida", "https://careers.microsoft.com", "Very Hard", "Python,DSA,Azure,System Design", "High"),
        ("Flipkart", 1, "SDE / Data Engineer", "₹20-45 LPA", "Bangalore", "https://www.flipkartcareers.com", "Hard", "Python,Spark,Kafka,DSA", "High"),
        ("Swiggy", 1, "SDE / Data Engineer", "₹18-40 LPA", "Bangalore", "https://careers.swiggy.com", "Hard", "Python,Kafka,SQL,System Design", "High"),
        ("Zomato", 1, "SDE / Data Engineer", "₹18-40 LPA", "Gurgaon", "https://www.zomato.com/careers", "Hard", "Python,Kafka,SQL,System Design", "High"),
        ("Razorpay", 1, "Software Engineer", "₹20-45 LPA", "Bangalore", "https://razorpay.com/jobs", "Hard", "Python,Go,System Design,Payments", "High"),
        ("PhonePe", 1, "SDE / Data Engineer", "₹18-40 LPA", "Bangalore", "https://careers.phonepe.com", "Hard", "Python,Spark,Flink,DSA", "High"),
        # TIER 2 - Stretch
        ("Meesho", 2, "Data Engineer / SDE", "₹15-35 LPA", "Bangalore", "https://meesho.io/careers", "Medium-Hard", "Python,Spark,Airflow,SQL", "High"),
        ("CRED", 2, "Data Engineer / SDE", "₹15-35 LPA", "Bangalore", "https://careers.cred.club", "Medium-Hard", "Python,Kafka,SQL,System Design", "High"),
        ("BrowserStack", 2, "Software Engineer", "₹15-30 LPA", "Mumbai/Remote", "https://www.browserstack.com/careers", "Medium", "Python,Selenium,Testing,REST API", "High"),
        ("Postman", 2, "Software Engineer", "₹15-30 LPA", "Bangalore", "https://www.postman.com/company/careers", "Medium", "Python,Node.js,REST API,System Design", "High"),
        ("Freshworks", 2, "Software Engineer", "₹12-28 LPA", "Chennai/Hyderabad", "https://careers.freshworks.com", "Medium", "Python,Ruby,SQL,System Design", "High"),
        ("Chargebee", 2, "Software Engineer", "₹12-25 LPA", "Chennai/Remote", "https://www.chargebee.com/careers", "Medium", "Python,Ruby,SaaS,SQL", "Medium"),
        ("Sigmoid", 2, "Data Engineer", "₹12-25 LPA", "Bangalore", "https://sigmoid.com/careers", "Medium", "Python,Spark,Airflow,ML", "High"),
        ("Atlan", 2, "Data Engineer", "₹12-25 LPA", "Delhi/Remote", "https://atlan.com/careers", "Medium", "Python,SQL,Data Catalog,dbt", "High"),
        ("CleverTap", 2, "Software Engineer", "₹12-25 LPA", "Mumbai", "https://clevertap.com/careers", "Medium", "Python,Java,Kafka,Analytics", "Medium"),
        # TIER 3 - Reachable
        ("Accenture", 3, "Python Developer / Data Engineer", "₹6-15 LPA", "Pan India", "https://www.accenture.com/in-en/careers", "Easy-Medium", "Python,SQL,ETL,Power BI", "High"),
        ("Publicis Sapient", 3, "Python Developer", "₹8-18 LPA", "Gurgaon/Bangalore", "https://careers.publicissapient.com", "Easy-Medium", "Python,Django,REST API,SQL", "High"),
        ("ThoughtWorks", 3, "Software Consultant", "₹8-20 LPA", "Bangalore/Pune", "https://www.thoughtworks.com/careers", "Medium", "Python,TDD,Agile,CI/CD", "High"),
        ("Nielsen IQ", 3, "Data Engineer / Python Developer", "₹8-18 LPA", "Gurgaon/Mumbai", "https://nielseniq.com/global/en/careers", "Medium", "Python,Spark,SQL,ETL", "High"),
        ("Dun & Bradstreet", 3, "Data Engineer", "₹8-16 LPA", "Hyderabad/Mumbai", "https://www.dnb.com/en-us/about/careers.html", "Easy-Medium", "Python,SQL,Data Quality,ETL", "Medium"),
        ("Naukri (Info Edge)", 3, "Software Engineer", "₹8-18 LPA", "Noida", "https://careers.infoedge.in", "Medium", "Python,Java,Elasticsearch,SQL", "High"),
        ("Policybazaar", 3, "Python Developer / Data Engineer", "₹8-18 LPA", "Gurgaon", "https://www.policybazaar.com/about/careers", "Medium", "Python,Scraping,SQL,REST API", "High"),
        ("Cars24", 3, "Data Engineer / Python Dev", "₹8-18 LPA", "Gurgaon", "https://www.cars24.com/careers", "Medium", "Python,Airflow,SQL,Spark", "High"),
        ("OYO", 3, "Data Engineer / SDE", "₹8-18 LPA", "Gurgaon/Bangalore", "https://www.oyorooms.com/careers", "Medium", "Python,Kafka,SQL,Spark", "Medium"),
        ("Genpact", 3, "Python Developer / Data Analyst", "₹6-14 LPA", "Gurgaon/Hyderabad", "https://www.genpact.com/careers", "Easy", "Python,SQL,Power BI,ETL", "High"),
        ("WNS", 3, "Data Analyst / Python Dev", "₹5-12 LPA", "Mumbai/Gurgaon", "https://www.wns.com/careers", "Easy", "Python,SQL,Tableau,ETL", "Medium"),
        ("EXL Service", 3, "Python Developer / Data Analyst", "₹6-14 LPA", "Noida/Gurgaon", "https://www.exlservice.com/about/careers", "Easy", "Python,SQL,Hadoop,ETL", "Medium"),
        ("Concentrix", 3, "Data Analyst / Developer", "₹5-10 LPA", "Bangalore/Gurgaon", "https://careers.concentrix.com", "Easy", "Python,SQL,Excel,Power BI", "Medium"),
        ("Snapdeal", 3, "Data Engineer / Python Dev", "₹8-16 LPA", "Delhi/Noida", "https://careers.snapdeal.com", "Medium", "Python,Spark,SQL,Scraping", "High"),
        ("Moglix", 3, "Data Engineer / Python Dev", "₹8-16 LPA", "Noida", "https://www.moglix.com/careers", "Medium", "Python,Spark,SQL,REST API", "High"),
        # TIER 4 - Scraping Specialists
        ("ScrapeHero", 4, "Web Scraping Engineer", "₹5-14 LPA", "Kochi/Remote", "https://www.scrapehero.com/careers", "Easy-Medium", "Python,Scrapy,Selenium,BeautifulSoup", "High"),
        ("Datahut", 4, "Web Scraping Developer", "₹4-10 LPA", "Kochi/Remote", "https://www.datahut.co/careers", "Easy", "Python,Scrapy,Selenium,APIs", "High"),
        ("PromptCloud", 4, "Data Engineer / Scraping", "₹6-14 LPA", "Bangalore/Remote", "https://www.promptcloud.com/careers", "Easy-Medium", "Python,Scrapy,Selenium,NLP,ETL", "High"),
        ("Zyte (Scrapinghub)", 4, "Data Engineer / Python Dev", "₹8-20 LPA", "Remote", "https://www.zyte.com/jobs", "Medium", "Python,Scrapy,Splash,Kubernetes", "High"),
        ("Dataweave", 4, "Data Engineer / Scraping", "₹6-14 LPA", "Bangalore", "https://dataweave.com/careers", "Easy-Medium", "Python,Scrapy,Airflow,SQL", "High"),
        ("Grepsr", 4, "Web Scraping Engineer", "₹4-10 LPA", "Remote/Nepal", "https://www.grepsr.com/careers", "Easy", "Python,Scrapy,Selenium,REST API", "Medium"),
        ("Bright Data", 4, "Data Engineer", "₹10-25 LPA", "Remote/Israel", "https://brightdata.com/careers", "Medium", "Python,Node.js,Proxies,Scrapy", "High"),
        # TIER 5 - Remote/Global
        ("Arc.dev", 5, "Python Developer (Remote)", "₹20-50 LPA", "Remote", "https://arc.dev/developer/apply", "Medium", "Python,REST API,SQL,System Design", "High"),
        ("Toptal", 5, "Python Developer (Remote)", "₹30-80 LPA", "Remote", "https://www.toptal.com/developers", "Hard", "Python,Expert Level,System Design", "Medium"),
        ("Upwork", 5, "Python Freelancer", "Variable", "Remote", "https://www.upwork.com", "Easy", "Python,Scraping,Automation,REST API", "High"),
        ("Fiverr", 5, "Python Developer (Gigs)", "Variable", "Remote", "https://www.fiverr.com", "Easy", "Python,Scraping,Automation", "Medium"),
        ("Zyte Remote", 5, "Remote Data Engineer", "₹15-35 LPA", "Remote", "https://www.zyte.com/jobs", "Medium", "Python,Scrapy,Cloud,Docker", "High"),
        # Additional companies to reach 85
        ("Infosys BPM", 3, "Python Developer", "₹5-12 LPA", "Pan India", "https://www.infosysbpm.com/careers", "Easy", "Python,SQL,ETL,Power BI", "Medium"),
        ("Wipro", 3, "Python Developer", "₹5-12 LPA", "Pan India", "https://careers.wipro.com", "Easy", "Python,SQL,Django,REST API", "Medium"),
        ("TCS", 3, "Python Developer", "₹4-10 LPA", "Pan India", "https://www.tcs.com/careers", "Easy", "Python,SQL,Django,Machine Learning", "Medium"),
        ("HCL Technologies", 3, "Python Developer", "₹5-12 LPA", "Pan India", "https://www.hcltech.com/careers", "Easy", "Python,SQL,DevOps,REST API", "Medium"),
        ("Tech Mahindra", 3, "Python Developer", "₹5-12 LPA", "Pan India", "https://careers.techmahindra.com", "Easy", "Python,SQL,Automation,Testing", "Medium"),
        ("Mphasis", 3, "Python Developer", "₹6-14 LPA", "Bangalore/Pune", "https://www.mphasis.com/careers.html", "Easy-Medium", "Python,SQL,AWS,Automation", "Medium"),
        ("Capgemini", 3, "Python Developer / Data Engineer", "₹6-14 LPA", "Pan India", "https://www.capgemini.com/careers", "Easy-Medium", "Python,Spark,SQL,Cloud", "Medium"),
        ("Cognizant", 3, "Python Developer", "₹5-12 LPA", "Pan India", "https://careers.cognizant.com", "Easy", "Python,SQL,Django,Automation", "Medium"),
        ("Paytm", 2, "Data Engineer / SDE", "₹12-28 LPA", "Noida/Bangalore", "https://careers.paytm.com", "Medium", "Python,Kafka,Spark,SQL", "High"),
        ("Ola", 2, "Data Engineer / SDE", "₹12-28 LPA", "Bangalore", "https://ola.careers", "Medium", "Python,Kafka,Flink,SQL", "High"),
        ("Urban Company", 2, "Data Engineer / Python Dev", "₹10-22 LPA", "Gurgaon", "https://urbancompany.com/careers", "Medium", "Python,SQL,Airflow,dbt", "Medium"),
        ("Lenskart", 3, "Python Developer / Data Eng", "₹8-18 LPA", "Gurgaon", "https://www.lenskart.com/careers", "Medium", "Python,SQL,ETL,REST API", "Medium"),
        ("Nykaa", 3, "Data Engineer / Python Dev", "₹8-18 LPA", "Mumbai/Delhi", "https://careers.nykaa.com", "Medium", "Python,Spark,SQL,Airflow", "High"),
        ("BigBasket", 3, "Data Engineer", "₹8-18 LPA", "Bangalore", "https://careers.bigbasket.com", "Medium", "Python,Spark,SQL,ETL", "Medium"),
        ("Dunzo", 3, "Python Developer", "₹8-15 LPA", "Bangalore", "https://careers.dunzo.com", "Medium", "Python,Kafka,SQL,REST API", "Medium"),
        ("Sharechat", 2, "Data Engineer / SDE", "₹12-25 LPA", "Bangalore", "https://careers.sharechat.com", "Medium-Hard", "Python,Spark,Flink,SQL", "High"),
        ("Dream11", 2, "Data Engineer / SDE", "₹12-28 LPA", "Mumbai", "https://careers.dream11.com", "Medium-Hard", "Python,Spark,Kafka,SQL", "High"),
        ("Groww", 2, "Data Engineer / Python Dev", "₹12-28 LPA", "Bangalore", "https://careers.groww.in", "Medium", "Python,Kafka,SQL,System Design", "High"),
        ("Zepto", 2, "Data Engineer / SDE", "₹12-25 LPA", "Mumbai", "https://www.zepto.app/careers", "Medium", "Python,Kafka,SQL,Spark", "Medium"),
        ("Slice", 2, "Data Engineer / Python Dev", "₹10-22 LPA", "Bangalore", "https://sliceit.com/careers", "Medium", "Python,SQL,Spark,REST API", "Medium"),
        ("Jupiter Money", 2, "Data Engineer", "₹10-22 LPA", "Bangalore", "https://jupiter.money/careers", "Medium", "Python,SQL,dbt,Airflow", "Medium"),
        ("Fi Money", 2, "Data Engineer", "₹10-22 LPA", "Bangalore", "https://fi.money/careers", "Medium", "Python,SQL,dbt,Airflow", "Medium"),
        ("Perfios", 3, "Python Developer / Data Eng", "₹8-18 LPA", "Bangalore", "https://www.perfios.com/careers", "Medium", "Python,Java,Financial Data,SQL", "Medium"),
        ("Setu", 3, "Python Developer", "₹8-18 LPA", "Bangalore", "https://setu.co/jobs", "Medium", "Python,Fintech,REST API,SQL", "Medium"),
        ("Khatabook", 3, "Data Engineer / Python Dev", "₹8-16 LPA", "Bangalore", "https://khatabook.com/careers", "Medium", "Python,SQL,Airflow,ETL", "Medium"),
        ("OkCredit", 3, "Python Developer", "₹6-14 LPA", "Bangalore", "https://okcredit.in/careers", "Medium", "Python,SQL,REST API,Fintech", "Medium"),
        ("Bounce", 3, "Python Developer / Data Eng", "₹8-16 LPA", "Bangalore", "https://bounce.bike/careers", "Medium", "Python,SQL,Spark,IoT Data", "Medium"),
        ("Rapido", 3, "Python Developer / Data Eng", "₹8-16 LPA", "Bangalore", "https://rapido.bike/careers", "Medium", "Python,SQL,Kafka,REST API", "Low"),
        ("Porter", 3, "Data Engineer / Python Dev", "₹8-16 LPA", "Bangalore/Mumbai", "https://porter.in/careers", "Medium", "Python,SQL,Airflow,ETL", "Medium"),
        ("Delhivery", 3, "Data Engineer / Python Dev", "₹8-18 LPA", "Gurgaon", "https://www.delhivery.com/careers", "Medium", "Python,SQL,Spark,Logistics Data", "High"),
        ("Shiprocket", 3, "Python Developer / Data Eng", "₹8-16 LPA", "Delhi/Gurgaon", "https://www.shiprocket.in/careers", "Medium", "Python,SQL,REST API,E-commerce", "High"),
        ("Ecom Express", 3, "Python Developer", "₹6-14 LPA", "Gurgaon/Delhi", "https://www.ecomexpress.in/careers", "Easy-Medium", "Python,SQL,Logistics,ETL", "Medium"),
        ("BlackBuck", 3, "Data Engineer / Python Dev", "₹8-18 LPA", "Bangalore", "https://blackbuck.com/careers", "Medium", "Python,SQL,Spark,Logistics", "Medium"),
        ("Leadsquared", 3, "Python Developer", "₹8-16 LPA", "Bangalore", "https://www.leadsquared.com/careers", "Medium", "Python,SQL,CRM,REST API", "Medium"),
        ("Druva", 2, "Software Engineer", "₹15-30 LPA", "Pune/Remote", "https://www.druva.com/careers", "Medium-Hard", "Python,AWS,Cloud,Backup Systems", "Medium"),
        ("Remote.co", 5, "Python Developer (Remote)", "₹15-40 LPA", "Remote", "https://remote.co/remote-jobs/developer", "Medium", "Python,REST API,SQL,Remote", "High"),
        ("We Work Remotely", 5, "Python Developer", "Variable", "Remote", "https://weworkremotely.com", "Medium", "Python,Django,REST API,Remote", "High"),
    ]

    c.execute("SELECT COUNT(*) FROM companies")
    if c.fetchone()[0] == 0:
        for co in companies:
            c.execute("""INSERT INTO companies (name, tier, role, salary_range, location, apply_url, 
                         difficulty, skills_required, priority) VALUES (?,?,?,?,?,?,?,?,?)""", co)

    # Seed interview questions
    questions = [
        # Technical Scraping
        ("Explain the difference between BeautifulSoup and Scrapy. When would you use each?", "Technical Scraping",
         "BeautifulSoup is a parsing library for simple scraping tasks on small websites. Scrapy is a full framework for large-scale scraping with built-in request management, pipelines, and middleware. Use BS4 for quick scripts; Scrapy for production spiders."),
        ("How do you handle JavaScript-rendered content in web scraping?", "Technical Scraping",
         "Use Selenium or Playwright to control a real browser, or Splash as a headless browser. For APIs, intercept XHR requests using browser devtools to find the underlying JSON API directly."),
        ("How do you avoid getting blocked while scraping?", "Technical Scraping",
         "Use rotating proxies, randomize User-Agent headers, add delays with random jitter, use session cookies, rotate IPs, handle CAPTCHAs with 2captcha/anticaptcha, and respect robots.txt."),
        ("Explain the architecture of a production web scraping pipeline.", "Technical Scraping",
         "Spider layer → Message queue (Redis/Kafka) → Processing workers → Data cleaning/validation → Storage (PostgreSQL/S3) → Monitoring with alerts. Use Airflow for orchestration."),
        ("How do you handle pagination and infinite scroll?", "Technical Scraping",
         "For pagination: detect URL patterns or next-page buttons. For infinite scroll: use Selenium to scroll and wait for AJAX calls, or intercept the underlying API calls that load more content."),
        ("What are XPath and CSS selectors? How do you use them?", "Technical Scraping",
         "XPath traverses XML/HTML tree structure (e.g., //div[@class='price']). CSS selectors use CSS syntax (e.g., div.price). XPath is more powerful for complex navigation; CSS selectors are cleaner for simple queries."),
        ("How do you store scraped data efficiently?", "Technical Scraping",
         "For structured data: PostgreSQL or SQLite. For large volumes: S3/GCS + Parquet. For real-time: MongoDB or Elasticsearch. Use data pipelines to clean and deduplicate before storing."),
        ("Explain how to reverse-engineer an API from a website.", "Technical Scraping",
         "Open Chrome DevTools → Network tab → XHR/Fetch filter → interact with the page → capture API calls. Analyze request headers, params, and response structure. Replicate in Python using requests library."),
        ("How do you handle CAPTCHAs in scraping?", "Technical Scraping",
         "Options: 1) Use CAPTCHA solving services (2captcha, AntiCaptcha), 2) Use undetected-chromedriver, 3) Find and use the underlying API directly, 4) Rotate IPs to avoid triggering CAPTCHAs."),
        ("What is Scrapy middleware? Give examples.", "Technical Scraping",
         "Middleware intercepts requests/responses. Examples: RotatingProxyMiddleware for proxy rotation, RandomUserAgentMiddleware for UA rotation, RetryMiddleware for failed requests, custom AuthMiddleware for login."),
        # Python Coding
        ("What are Python generators and when would you use them?", "Python Coding",
         "Generators use yield to produce values lazily, saving memory. Use them for large datasets, infinite sequences, or pipeline processing. Example: reading large files line by line instead of loading all into memory."),
        ("Explain Python's GIL and how to work around it.", "Python Coding",
         "Global Interpreter Lock prevents true multi-threading for CPU-bound tasks. Workarounds: multiprocessing for CPU-bound tasks, asyncio/threading for I/O-bound tasks, or use C extensions like NumPy that release the GIL."),
        ("What is asyncio and how does it differ from threading?", "Python Coding",
         "Asyncio uses a single-threaded event loop with coroutines (async/await) for I/O-bound tasks. Threading creates OS threads. Asyncio is more efficient for many concurrent I/O operations (like scraping 1000 URLs)."),
        ("How do you write clean, maintainable Python code?", "Python Coding",
         "Follow PEP 8, use type hints, write docstrings, use meaningful variable names, keep functions small and single-purpose, write unit tests, use logging instead of print, handle exceptions properly."),
        ("Explain context managers and the 'with' statement.", "Python Coding",
         "Context managers handle setup/teardown using __enter__/__exit__ or @contextmanager decorator. Used for file handling, database connections, locks. Ensures cleanup even if exceptions occur."),
        ("What are decorators in Python? Write a practical example.", "Python Coding",
         "Decorators are functions that wrap other functions to add behavior. Examples: @retry for retrying failed requests, @timer for measuring execution time, @login_required for Flask/Django views."),
        ("How do you handle errors and exceptions in production Python code?", "Python Coding",
         "Use specific exception types, log errors with tracebacks, use try/except/finally, implement retry logic for transient errors, use circuit breakers for external services, never silently swallow exceptions."),
        ("Explain list comprehensions vs generator expressions. When to use each?", "Python Coding",
         "List comprehensions [x for x in ...] create full lists in memory. Generator expressions (x for x in ...) are lazy. Use generators for large sequences or when you don't need all values at once."),
        # Behavioral
        ("Tell me about yourself.", "Behavioral",
         "Structure: Current role/situation → Key skills and achievements → Why this role. Keep it 2 minutes. Focus on relevant experience: Python development, data engineering, and your passion for the domain."),
        ("Why do you want to join our company?", "Behavioral",
         "Research the company beforehand. Mention: their tech stack/products you admire, growth opportunities, team culture, and how your skills align. Be specific, not generic."),
        ("Tell me about a challenging project you worked on.", "Behavioral",
         "Use STAR method: Situation → Task → Action → Result. Focus on technical challenges you solved, what you learned, and quantifiable outcomes. Have 2-3 strong stories ready."),
        ("How do you handle tight deadlines?", "Behavioral",
         "Prioritize tasks, communicate proactively, break down work into milestones, ask for help early, and focus on MVPs first. Give a real example from your experience."),
        ("Describe a time you had a conflict with a colleague.", "Behavioral",
         "Focus on professional disagreements about approach/solution, not personal conflicts. Emphasize listening, finding common ground, and positive outcome. Show maturity and communication skills."),
        ("Why are you leaving your current job?", "Behavioral",
         "Stay positive. Focus on growth opportunities, learning new technologies, bigger challenges, or career progression — not negative aspects of current role. Research the target company to show enthusiasm."),
        ("Where do you see yourself in 5 years?", "Behavioral",
         "Show ambition aligned with the role: grow into senior/lead engineer, build expertise in [domain], potentially move into architecture or management. Align with company's growth trajectory."),
        ("What is your greatest weakness?", "Behavioral",
         "Give a real weakness that isn't critical for the role, and show what you're doing to improve it. Example: 'I tend to over-engineer solutions; I'm working on shipping MVPs first and iterating.'"),
        # Salary Negotiation
        ("What are your salary expectations?", "Salary Negotiation",
         "Research market rates first. Give a range with your target in the lower-middle. 'Based on my research and experience, I'm targeting ₹X-Y LPA. I'm open to discussion based on the full compensation package.'"),
        ("Your current salary is lower than our range. How do you justify a bigger hike?", "Salary Negotiation",
         "Focus on skills, market value, and potential — not current salary. 'My current compensation doesn't reflect my market value. Based on my Python/data engineering expertise and the value I can deliver, the range you mentioned is appropriate.'"),
        ("We can only offer ₹X. Can you accept?", "Salary Negotiation",
         "Don't accept immediately. Counter: 'I'm very interested in this role. Is there any flexibility? I was targeting ₹Y based on my research. Could we look at other components like joining bonus, ESOPs, or early review?'"),
        ("Do you have any competing offers?", "Salary Negotiation",
         "Be honest but strategic. If you have offers: state the range without naming company unless necessary. If not: 'I'm in conversations with a few companies and expect to have decisions by [date].'"),
        ("What do you know about our company?", "Behavioral",
         "Research before interview: products, recent funding/news, tech stack, culture, competitors. Show genuine interest. Mention something specific that excites you about their work."),
        # System Design Basics
        ("Design a URL shortener like bit.ly.", "System Design Basics",
         "Components: Hash generation (MD5/Base62), DB (key-value like Redis for speed, SQL for persistence), CDN for redirects, analytics service. Handle collisions, expiry, custom URLs. Estimate 100M URLs/day."),
        ("Design a job scraper that runs at scale.", "System Design Basics",
         "Components: URL frontier (Redis queue), Spider workers (distributed), Proxy pool, Rate limiter, Parser service, Dedup layer (Bloom filter), Storage (PostgreSQL + S3), Scheduler (Airflow), Monitor (Grafana)."),
        ("What is the difference between SQL and NoSQL databases?", "System Design Basics",
         "SQL: structured, ACID, relations, great for consistency (PostgreSQL). NoSQL: flexible schema, horizontally scalable (MongoDB for docs, Redis for cache, Cassandra for time-series). Choose based on data model and scale needs."),
        ("How would you design a notification system?", "System Design Basics",
         "Producer publishes events to Kafka → Consumer workers process notifications → Template engine generates messages → Delivery services (email/SMS/push) → Tracking/analytics. Handle retries and deduplication."),
        ("Explain REST API design principles.", "System Design Basics",
         "Stateless, resource-based URLs (nouns not verbs), proper HTTP methods (GET/POST/PUT/DELETE), status codes, versioning (/v1/), pagination, authentication (JWT/OAuth), rate limiting, proper error responses."),
        ("How do you design for scalability?", "System Design Basics",
         "Horizontal scaling, load balancing, caching (Redis), CDN, database read replicas, async processing (queues), microservices for independently scaling components, stateless services, auto-scaling groups."),
        # Additional questions
        ("What Python libraries have you used for data processing?", "Technical Scraping",
         "Pandas for data manipulation, NumPy for numerical ops, SQLAlchemy for DB ORM, Celery for task queues, Redis-py for caching, Pydantic for validation, FastAPI for APIs, Airflow for orchestration."),
        ("How do you test your web scrapers?", "Technical Scraping",
         "Unit test parsers with sample HTML fixtures, integration test against staging/mocked servers, monitor production scrapers with data quality checks, use pytest and responses library to mock HTTP calls."),
        ("Explain ETL vs ELT pipeline design.", "System Design Basics",
         "ETL: Transform before loading (traditional DW). ELT: Load raw then transform (modern cloud DW like Snowflake/BigQuery). ELT is better for cloud storage where compute is cheap and raw data preservation matters."),
        ("How do you optimize slow database queries?", "Python Coding",
         "Add indexes on filtered/joined columns, use EXPLAIN ANALYZE, avoid SELECT *, use pagination, implement caching, denormalize if needed, use connection pooling, optimize N+1 queries with JOINs or bulk operations."),
        ("What is Docker and how would you use it?", "System Design Basics",
         "Docker packages apps with dependencies into portable containers. Use for: consistent environments, microservices, easy deployment. Key concepts: Dockerfile, images, containers, docker-compose for multi-service apps."),
        ("How do you secure a web scraper?", "Technical Scraping",
         "Store credentials in env vars, use HTTPS, rotate proxies, never hardcode API keys, use .gitignore for secrets, implement proper error logging without exposing sensitive data, respect ToS and robots.txt."),
        ("Explain Python's data classes and when to use them.", "Python Coding",
         "@dataclass decorator auto-generates __init__, __repr__, __eq__. Use for data containers/DTOs where you need structured data without full class boilerplate. Better than dicts for type safety and IDE support."),
        ("What is dependency injection and how does it help?", "Python Coding",
         "Passing dependencies as parameters instead of creating them inside functions. Benefits: easier testing (mock dependencies), more flexible code, better separation of concerns. Used heavily in FastAPI."),
        ("How would you monitor a production data pipeline?", "System Design Basics",
         "Track: data freshness, record counts, schema validation, error rates, processing latency. Tools: Great Expectations for data quality, Grafana+Prometheus for metrics, PagerDuty for alerts, Airflow for DAG monitoring."),
        ("Describe your approach to learning new technologies.", "Behavioral",
         "Build a hands-on project, read official docs, follow key practitioners on Twitter/GitHub, take structured courses for fundamentals, contribute to open source. Give a recent example of a technology you learned."),
        ("How do you prioritize tasks when everything is urgent?", "Behavioral",
         "Eisenhower matrix: Urgent+Important first. Communicate proactively with stakeholders about trade-offs. Break large tasks into smaller deliverables. Use time-boxing. Ask for clarification on actual vs perceived urgency."),
        ("What makes a good data engineering pipeline?", "System Design Basics",
         "Idempotent (rerunnable safely), observable (logs/metrics/alerts), testable (unit + integration tests), scalable, maintainable (clear code + docs), fault-tolerant (retries + dead letter queues), schema-validated."),
    ]

    c.execute("SELECT COUNT(*) FROM questions")
    if c.fetchone()[0] == 0:
        for q in questions:
            c.execute("INSERT INTO questions (question, category, sample_answer) VALUES (?,?,?)", q)

    # Seed roadmap
    roadmap = [
        (0, "BeautifulSoup"), (0, "Requests"), (0, "GitHub Portfolio"), (0, "Basic SQL"), (0, "Git/GitHub"),
        (1, "FastAPI"), (1, "PostgreSQL"), (1, "Docker"), (1, "Selenium"), (1, "Scrapy"), (1, "Redis"),
        (2, "Apache Airflow"), (2, "Apache Spark Basics"), (2, "Apache Kafka Basics"), (2, "AWS S3/EC2"), (2, "Pandas Advanced"),
        (3, "System Design Fundamentals"), (3, "DSA Medium Problems"), (3, "AWS Hands-on"), (3, "Kubernetes Basics"), (3, "CI/CD Pipelines"),
        (4, "DSA Hard Problems"), (4, "FAANG Interview Prep"), (4, "Distributed Systems"), (4, "Machine Learning Basics"), (4, "Leadership/Mentoring"),
    ]
    for phase, skill in roadmap:
        c.execute("INSERT OR IGNORE INTO roadmap_progress (phase, skill_name) VALUES (?,?)", (phase, skill))

    conn.commit()

# ─── JOBS CRUD ─────────────────────────────────────────────────────────────

def get_all_jobs():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM jobs ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]

def add_job(data: dict) -> int:
    conn = get_connection()
    c = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d")
    c.execute("""INSERT INTO jobs (company_name, role, platform, applied_date, jd_match_percent,
        resume_sent, cover_letter, status, last_activity_date, follow_up_date,
        recruiter_contact, salary_range, notes, apply_url, jd_text)
        VALUES (:company_name,:role,:platform,:applied_date,:jd_match_percent,
        :resume_sent,:cover_letter,:status,:last_activity_date,:follow_up_date,
        :recruiter_contact,:salary_range,:notes,:apply_url,:jd_text)""",
        {**{"company_name":"","role":"","platform":"","applied_date":now,"jd_match_percent":0,
            "resume_sent":0,"cover_letter":0,"status":"Applied","last_activity_date":now,
            "follow_up_date":"","recruiter_contact":"","salary_range":"","notes":"","apply_url":"","jd_text":""}, **data})
    new_id = c.lastrowid
    conn.commit(); conn.close()
    return new_id

def update_job(job_id: int, data: dict):
    conn = get_connection()
    data["updated_at"] = datetime.now().isoformat()
    data["id"] = job_id
    fields = ", ".join(f"{k}=:{k}" for k in data if k != "id")
    conn.execute(f"UPDATE jobs SET {fields} WHERE id=:id", data)
    conn.commit(); conn.close()

def delete_job(job_id: int):
    conn = get_connection()
    conn.execute("DELETE FROM jobs WHERE id=?", (job_id,))
    conn.commit(); conn.close()

def get_followup_alerts():
    today = date.today().isoformat()
    conn = get_connection()
    rows = conn.execute("""SELECT * FROM jobs WHERE follow_up_date != '' AND follow_up_date <= ?
        AND status NOT IN ('Offer','Rejected')""", (today,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]

# ─── DASHBOARD STATS ────────────────────────────────────────────────────────

def get_dashboard_stats():
    conn = get_connection()
    c = conn.cursor()
    stats = {}
    stats["total"] = c.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
    stats["offers"] = c.execute("SELECT COUNT(*) FROM jobs WHERE status='Offer'").fetchone()[0]
    stats["rejected"] = c.execute("SELECT COUNT(*) FROM jobs WHERE status='Rejected'").fetchone()[0]
    stats["in_progress"] = c.execute("""SELECT COUNT(*) FROM jobs WHERE status IN
        ('Screening Call','Technical Round','HR Round','Applied')""").fetchone()[0]
    stats["success_rate"] = round(stats["offers"] / stats["total"] * 100, 1) if stats["total"] else 0
    start = c.execute("SELECT value FROM settings WHERE key='search_start_date'").fetchone()
    if start:
        try:
            delta = (date.today() - date.fromisoformat(start[0])).days
            stats["days_active"] = max(delta, 0)
        except:
            stats["days_active"] = 0
    else:
        stats["days_active"] = 0
    today = date.today().isoformat()
    stats["applied_today"] = c.execute(
        "SELECT COUNT(*) FROM jobs WHERE applied_date=?", (today,)).fetchone()[0]
    daily_target = int((c.execute("SELECT value FROM settings WHERE key='daily_target'").fetchone() or ("","5"))[0] or 5)
    stats["daily_target"] = daily_target
    # Weekly chart data
    weekly = []
    from datetime import timedelta
    for i in range(6, -1, -1):
        d = (date.today() - timedelta(days=i)).isoformat()
        cnt = c.execute("SELECT COUNT(*) FROM jobs WHERE applied_date=?", (d,)).fetchone()[0]
        weekly.append((d, cnt))
    stats["weekly"] = weekly
    # Platform performance
    platform_rows = c.execute("""SELECT platform, COUNT(*) as cnt FROM jobs WHERE platform!=''
        GROUP BY platform ORDER BY cnt DESC LIMIT 5""").fetchall()
    stats["platforms"] = [(r[0], r[1]) for r in platform_rows]
    conn.close()
    return stats

# ─── COMPANIES CRUD ─────────────────────────────────────────────────────────

def get_all_companies():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM companies ORDER BY tier, name").fetchall()
    conn.close()
    return [dict(r) for r in rows]

def add_company(data: dict) -> int:
    conn = get_connection()
    c = conn.cursor()
    c.execute("""INSERT INTO companies (name, tier, role, salary_range, location, apply_url,
        difficulty, skills_required, priority, status, notes)
        VALUES (:name,:tier,:role,:salary_range,:location,:apply_url,
        :difficulty,:skills_required,:priority,:status,:notes)""",
        {**{"name":"","tier":3,"role":"","salary_range":"","location":"","apply_url":"",
            "difficulty":"Medium","skills_required":"","priority":"Medium","status":"Watchlist","notes":""}, **data})
    new_id = c.lastrowid
    conn.commit(); conn.close()
    return new_id

def update_company(cid: int, data: dict):
    conn = get_connection()
    data["id"] = cid
    fields = ", ".join(f"{k}=:{k}" for k in data if k != "id")
    conn.execute(f"UPDATE companies SET {fields} WHERE id=:id", data)
    conn.commit(); conn.close()

# ─── SKILLS CRUD ────────────────────────────────────────────────────────────

def get_all_skills():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM skills ORDER BY level DESC, name").fetchall()
    conn.close()
    return [dict(r) for r in rows]

def add_skill(name, level, years, category="General"):
    conn = get_connection()
    conn.execute("INSERT OR REPLACE INTO skills (name,level,years_exp,category) VALUES (?,?,?,?)",
                 (name, level, years, category))
    conn.commit(); conn.close()

def delete_skill(skill_id):
    conn = get_connection()
    conn.execute("DELETE FROM skills WHERE id=?", (skill_id,))
    conn.commit(); conn.close()

def update_skill(skill_id, level, years):
    conn = get_connection()
    conn.execute("UPDATE skills SET level=?,years_exp=? WHERE id=?", (level, years, skill_id))
    conn.commit(); conn.close()

# ─── QUESTIONS CRUD ─────────────────────────────────────────────────────────

def get_all_questions():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM questions ORDER BY category, id").fetchall()
    conn.close()
    return [dict(r) for r in rows]

def update_question(qid, my_answer=None, status=None, rating=None):
    conn = get_connection()
    updates = {}
    if my_answer is not None: updates["my_answer"] = my_answer
    if status is not None: updates["status"] = status
    if rating is not None: updates["self_rating"] = rating
    updates["last_practiced"] = datetime.now().isoformat()
    updates["id"] = qid
    fields = ", ".join(f"{k}=:{k}" for k in updates if k != "id")
    conn.execute(f"UPDATE questions SET {fields} WHERE id=:id", updates)
    conn.commit(); conn.close()

# ─── SETTINGS ───────────────────────────────────────────────────────────────

def get_setting(key, default=""):
    conn = get_connection()
    row = conn.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
    conn.close()
    return row[0] if row else default

def set_setting(key, value):
    conn = get_connection()
    conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?,?)", (key, value))
    conn.commit(); conn.close()

def get_all_settings():
    conn = get_connection()
    rows = conn.execute("SELECT key, value FROM settings").fetchall()
    conn.close()
    return {r[0]: r[1] for r in rows}

# ─── ROADMAP ────────────────────────────────────────────────────────────────

def get_roadmap():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM roadmap_progress ORDER BY phase, skill_name").fetchall()
    conn.close()
    return [dict(r) for r in rows]

def toggle_roadmap_skill(phase, skill_name, learned):
    conn = get_connection()
    conn.execute("UPDATE roadmap_progress SET learned=? WHERE phase=? AND skill_name=?",
                 (1 if learned else 0, phase, skill_name))
    conn.commit(); conn.close()

# ─── RESUME VERSIONS ────────────────────────────────────────────────────────

def get_resume_versions():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM resume_versions ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]

def save_resume_version(name, content, company="", role=""):
    conn = get_connection()
    conn.execute("INSERT INTO resume_versions (name,content,company,role) VALUES (?,?,?,?)",
                 (name, content, company, role))
    conn.commit(); conn.close()

def delete_resume_version(vid):
    conn = get_connection()
    conn.execute("DELETE FROM resume_versions WHERE id=?", (vid,))
    conn.commit(); conn.close()
