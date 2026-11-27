import os
import sqlite3

DB_PATH = os.path.join(os.getenv("DATA_DIR") or os.path.dirname(os.path.abspath(__file__)), "data.db")

SEED_JOBS = [
    ("Frontend dasturchi", "TechUz", "Toshkent", "800–1500$", "IT,Masofaviy"),
    ("Marketing menejer", "BrandLab", "Samarqand", "500–900$", "Marketing"),
    ("Buxgalter", "Finans Plus", "Toshkent", "400–700$", "Moliya"),
    ("Savdo menejeri", "MegaTrade", "Buxoro", "350–800$", "Savdo"),
    ("Grafik dizayner", "Pixel Studio", "Toshkent", "450–900$", "Dizayn,Masofaviy"),
    ("Call-markaz operatori", "ConnectUz", "Andijon", "250–450$", "Xizmat"),
]


def conn():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c


def init():
    with conn() as c:
        c.executescript(
            """
            CREATE TABLE IF NOT EXISTS users(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id INTEGER UNIQUE NOT NULL,
                name TEXT,
                login TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created TEXT DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS jobs(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                company TEXT NOT NULL,
                city TEXT NOT NULL,
                salary TEXT,
                tags TEXT DEFAULT ''
            );
            CREATE TABLE IF NOT EXISTS applications(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                job_id INTEGER NOT NULL,
                created TEXT DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(user_id, job_id)
            );
            """
        )
        if c.execute("SELECT COUNT(*) FROM jobs").fetchone()[0] == 0:
            c.executemany(
                "INSERT INTO jobs(title,company,city,salary,tags) VALUES(?,?,?,?,?)",
                SEED_JOBS,
            )


def get_user_by_tg(tg_id):
    with conn() as c:
        return c.execute("SELECT * FROM users WHERE telegram_id=?", (tg_id,)).fetchone()


def get_user_by_login(login):
    with conn() as c:
        return c.execute("SELECT * FROM users WHERE login=?", (login,)).fetchone()


def get_user(user_id):
    with conn() as c:
        return c.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()


def create_user(tg_id, name, login, password_hash):
    with conn() as c:
        c.execute(
            "INSERT INTO users(telegram_id,name,login,password_hash) VALUES(?,?,?,?)",
            (tg_id, name, login, password_hash),
        )


def set_password(tg_id, password_hash):
    with conn() as c:
        c.execute("UPDATE users SET password_hash=? WHERE telegram_id=?", (password_hash, tg_id))


def list_jobs():
    with conn() as c:
        rows = c.execute("SELECT * FROM jobs ORDER BY id DESC").fetchall()
    return [dict(r) for r in rows]


def add_job(title, company, city, salary, tags):
    with conn() as c:
        c.execute(
            "INSERT INTO jobs(title,company,city,salary,tags) VALUES(?,?,?,?,?)",
            (title, company, city, salary, tags),
        )


def apply_job(user_id, job_id):
    """True qaytarsa yangi ariza, False qaytarsa avval yuborilgan."""
    with conn() as c:
        if not c.execute("SELECT 1 FROM jobs WHERE id=?", (job_id,)).fetchone():
            return None
        try:
            c.execute("INSERT INTO applications(user_id,job_id) VALUES(?,?)", (user_id, job_id))
            return True
        except sqlite3.IntegrityError:
            return False


def applied_ids(user_id):
    with conn() as c:
        rows = c.execute("SELECT job_id FROM applications WHERE user_id=?", (user_id,)).fetchall()
    return [r["job_id"] for r in rows]


def stats():
    with conn() as c:
        return {
            "jobs": c.execute("SELECT COUNT(*) FROM jobs").fetchone()[0],
            "companies": c.execute("SELECT COUNT(DISTINCT company) FROM jobs").fetchone()[0],
            "users": c.execute("SELECT COUNT(*) FROM users").fetchone()[0],
        }
