import hashlib
import hmac
import html
import os
import re
import sqlite3
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (ApplicationBuilder, CommandHandler, CallbackQueryHandler,
                          MessageHandler, ContextTypes, filters)

# ================== SETTINGS (edit these) ==================
TOKEN = os.getenv("BOT_TOKEN", "9281724526:AAGH6UATAw14hco1K-_VUi-1OAn9whS97RU")
ADMIN_IDS = [8565823278]            # your Telegram user ID (get it from @userinfobot)
ADMIN_PASSWORD = "bobmarley#123"     # first-time password. You can change it inside the panel.
FORCE_RESET_PASSWORD = False       # set True once if you forget the password, then set back to False

# Defaults only. After first run you edit these from the admin panel.
DEFAULT_PRICE = 2000
DEFAULT_PAYMENT_ACCOUNTS = (
    "Telebirr: 09XXXXXXXX (Your Name)\n"
    "CBE: 1000XXXXXXXXX (Your Name)"
)

SESSION_MINUTES = 60               # admin login expires after this much inactivity
MAX_FAILS = 5                      # wrong passwords allowed before lockout
LOCK_MINUTES = 10
MAX_JOBS_SHOWN = 15                # max jobs sent per tap/search (avoids Telegram flood limits)
DB_FILE = "bot.db"
FREE_PERCENT = 35                  # share of jobs free users can see
from jobs_data import JOBS, JOBS_SEED_VERSION   # the real job list
# ===========================================================

TEXTS = {
    "en": {
        "welcome": "👋 Welcome to <b>Ethiopia Jobs Bot</b>!\n\nPick a category below, or type a keyword like <i>bank</i>, <i>driver</i> or <i>engineer</i> to search.\n\n🆓 Free: 35% of the jobs\n💎 Subscribe: all jobs + salaries + locations + we apply for you",
        "all_jobs": "📋 All jobs",
        "change_lang": "🌐 Change language",
        "no_jobs": "No jobs found. Try another keyword or category.",
        "apply": "📩 Apply through us",
        "salary": "💰 Salary",
        "salary_locked": "🔒 Subscribers only",
        "location": "📍 Location",
        "subscribe": "💎 Subscribe – see all jobs",
        "next": "➡️ Show more jobs",
        "more": "Showing {n} of {total} jobs.",
        "locked": "🔒 {n} more jobs here are for subscribers only.\nSubscribe once to see ALL jobs with their salaries and locations, and we will apply for you.",
        "pay_info": "💎 <b>Subscribe once – lifetime access for {price} birr</b>\n\nWhat you get:\n✅ See <b>all</b> jobs – free users see only 35%\n✅ See the <b>salary and location</b> of every job\n✅ We apply for you – send your education papers and we submit your application\n✅ New jobs added all the time, forever\n\nPayment options:\n{accounts}\n\nAfter paying, tap the button below and send a screenshot of your payment.",
        "i_paid": "📸 I've paid – send screenshot",
        "send_shot": "Please send your payment screenshot (as a photo) now.",
        "shot_received": "✅ Screenshot received. Please wait while we verify your payment.",
        "pending": "⏳ Your payment is still being verified. Please wait.",
        "approved": "🎉 Payment confirmed! You can now see all jobs with salaries and locations and apply through us, forever.",
        "rejected": "❌ We couldn't confirm your payment. Please send a clear, correct screenshot.",
        "need_photo": "Please send a photo (screenshot) of your payment.",
        "apply_intro": "📎 <b>Applying for: {title}</b>\n\nSend your <b>education documents</b> (photos or PDF), your CV if you have one, and your <b>phone number</b> as a text message.\nWhen you have sent everything, tap the button below. We will apply for you and message you here.",
        "apply_done_btn": "✅ I've sent everything",
        "apply_cancel": "❌ Cancel",
        "apply_got": "📥 Received ({n}). Send more, or tap “I've sent everything”.",
        "apply_empty": "Please send at least one document first.",
        "apply_sent": "✅ Your documents reached us. We will apply for you and message you here.",
        "apply_cancelled": "Cancelled.",
        "applied_notice": "🎉 We have submitted your application for <b>{title}</b> ({company}). Good luck!",
    },
    "am": {
        "welcome": "👋 እንኳን ወደ <b>Ethiopia Jobs Bot</b> በደህና መጡ!\n\nምድብ ይምረጡ ወይም ቁልፍ ቃል ይጻፉ (ለምሳሌ፦ <i>bank</i>, <i>driver</i>)።\n\n🆓 ነፃ፦ 35% ስራዎች\n💎 ሲመዘገቡ፦ ሁሉም ስራዎች + ደመወዝ + አካባቢ + እኛ እናመለክትልዎታለን",
        "all_jobs": "📋 ሁሉም ስራዎች",
        "change_lang": "🌐 ቋንቋ ቀይር",
        "no_jobs": "ምንም ስራ አልተገኘም። ሌላ ቁልፍ ቃል ወይም ምድብ ይሞክሩ።",
        "apply": "📩 በእኛ በኩል ያመልክቱ",
        "salary": "💰 ደመወዝ",
        "salary_locked": "🔒 ለተመዝጋቢዎች ብቻ",
        "location": "📍 አካባቢ",
        "subscribe": "💎 ይመዝገቡ – ሁሉንም ስራዎች ይመልከቱ",
        "next": "➡️ ተጨማሪ ስራዎች አሳይ",
        "more": "ከ{total} ስራዎች {n} ይታያሉ።",
        "locked": "🔒 በዚህ ዝርዝር ውስጥ ተጨማሪ {n} ስራዎች ለተመዝጋቢዎች ብቻ ናቸው።\nአንድ ጊዜ ይመዝገቡ፣ ሁሉንም ስራዎች ከደመወዛቸውና ከአካባቢያቸው ጋር ይመልከቱ፣ እኛም እናመለክትልዎታለን።",
        "pay_info": "💎 <b>አንድ ጊዜ ይመዝገቡ – የዕድሜ ልክ አገልግሎት በ{price} ብር</b>\n\nየሚያገኙት፦\n✅ <b>ሁሉንም</b> ስራዎች ማየት – ነፃ ተጠቃሚዎች 35% ብቻ ያያሉ\n✅ የእያንዳንዱን ስራ <b>ደመወዝና አካባቢ</b> ማየት\n✅ እኛ እናመለክትልዎታለን – የትምህርት ማስረጃዎን ይላኩ፣ ማመልከቻዎን እኛ እናስገባለን\n✅ አዳዲስ ስራዎች ሁልጊዜ ይጨመራሉ\n\nየክፍያ አማራጮች፦\n{accounts}\n\nከከፈሉ በኋላ ከታች ያለውን ቁልፍ ተጭነው የክፍያውን ስክሪንሾት ይላኩ።",
        "i_paid": "📸 ከፍያለሁ – ስክሪንሾት ላክ",
        "send_shot": "እባክዎ የክፍያውን ስክሪንሾት (ፎቶ) አሁን ይላኩ።",
        "shot_received": "✅ ስክሪንሾቱ ደርሶናል። ክፍያዎ እስኪረጋገጥ ድረስ ይጠብቁ።",
        "pending": "⏳ ክፍያዎ በመረጋገጥ ላይ ነው። እባክዎ ይጠብቁ።",
        "approved": "🎉 ክፍያዎ ተረጋግጧል! አሁን ሁሉንም ስራዎች ከደመወዝና ከአካባቢ ጋር ማየት እና በእኛ በኩል ማመልከት ይችላሉ።",
        "rejected": "❌ ክፍያዎን ማረጋገጥ አልተቻለም። እባክዎ ግልጽና ትክክለኛ ስክሪንሾት ይላኩ።",
        "need_photo": "እባክዎ የክፍያውን ፎቶ (ስክሪንሾት) ይላኩ።",
        "apply_intro": "📎 <b>የሚያመለክቱት ለ፦ {title}</b>\n\n<b>የትምህርት ማስረጃዎችዎን</b> (ፎቶ ወይም PDF)፣ ካለዎት ሲቪ፣ እና <b>ስልክ ቁጥርዎን</b> በጽሑፍ ይላኩ።\nሁሉንም ከላኩ በኋላ ከታች ያለውን ቁልፍ ይጫኑ። እኛ እናመለክትልዎታለን፣ እዚሁ እናሳውቅዎታለን።",
        "apply_done_btn": "✅ ሁሉንም ልኬያለሁ",
        "apply_cancel": "❌ ሰርዝ",
        "apply_got": "📥 ደርሷል ({n})። ተጨማሪ ይላኩ ወይም “ሁሉንም ልኬያለሁ” ይጫኑ።",
        "apply_empty": "እባክዎ መጀመሪያ ቢያንስ አንድ ሰነድ ይላኩ።",
        "apply_sent": "✅ ሰነዶችዎ ደርሰውናል። እናመለክትልዎታለን፣ እዚሁ እናሳውቅዎታለን።",
        "apply_cancelled": "ተሰርዟል።",
        "applied_notice": "🎉 ለ<b>{title}</b> ({company}) ማመልከቻዎን አስገብተናል። መልካም ዕድል!",
    },
    "om": {
        "welcome": "👋 Baga nagaan gara <b>Ethiopia Jobs Bot</b> dhufte!\n\nGosa filadhu ykn jecha barbaaddu barreessi (fkn: <i>bank</i>, <i>driver</i>).\n\n🆓 Bilisaan: hojiiwwan 35%\n💎 Yeroo galmaa'tu: hojiiwwan hunda + mindaa + iddoo + nuti siif iyyanna",
        "all_jobs": "📋 Hojiiwwan hunda",
        "change_lang": "🌐 Afaan jijjiiri",
        "no_jobs": "Hojiin hin argamne. Jecha biraa ykn gosa biraa yaali.",
        "apply": "📩 Karaa keenyaan iyyadhu",
        "salary": "💰 Mindaa",
        "salary_locked": "🔒 Miseensota qofaaf",
        "location": "📍 Iddoo",
        "subscribe": "💎 Galmaa'i – hojiiwwan hunda ilaali",
        "next": "➡️ Hojiiwwan dabalataa agarsiisi",
        "more": "Hojiiwwan {total} keessaa {n} agarsiifamaniiru.",
        "locked": "🔒 Tarreeffama kana keessatti hojiiwwan {n} dabalataa miseensota qofaaf.\nSi'a tokko galmaa'i, hojiiwwan hunda mindaa fi iddoo isaanii wajjin ilaali, nuti siif iyyanna.",
        "pay_info": "💎 <b>Si'a tokko galmaa'i – tajaajila umurii guutuu Birr {price}</b>\n\nWaan argattu:\n✅ Hojiiwwan <b>hunda</b> ilaaluu – fayyadamtoonni bilisaa 35% qofa ilaalu\n✅ <b>Mindaa fi iddoo</b> hojii hunda ilaaluu\n✅ Nuti siif iyyanna – ragaa barnootaa kee ergi, iyyannoo kee nuti galchina\n✅ Hojiiwwan haaraan yeroo hunda dabalamu\n\nMala kaffaltii:\n{accounts}\n\nErga kaffaltee booda, button armaan gadii cuqaasiitii screenshot kaffaltii ergi.",
        "i_paid": "📸 Kaffaleera – screenshot ergi",
        "send_shot": "Maaloo screenshot (suuraa) kaffaltii amma ergi.",
        "shot_received": "✅ Screenshot argadheerra. Hanga kaffaltiin kee mirkanaa'utti eegi.",
        "pending": "⏳ Kaffaltiin kee mirkaneeffamaa jira. Maaloo eegi.",
        "approved": "🎉 Kaffaltiin kee mirkanaa'eera! Amma hojiiwwan hunda mindaa fi iddoo wajjin ilaaluu fi karaa keenyaan iyyachuu dandeessa.",
        "rejected": "❌ Kaffaltiin kee mirkaneeffachuu hin dandeenye. Maaloo screenshot ifaa fi sirrii ergi.",
        "need_photo": "Maaloo suuraa (screenshot) kaffaltii ergi.",
        "apply_intro": "📎 <b>Iyyannoo: {title}</b>\n\n<b>Ragaalee barnootaa kee</b> (suuraa ykn PDF), CV yoo qabaatte, fi <b>lakkoofsa bilbilaa kee</b> barreeffamaan ergi.\nHunda erguun booda button armaan gadii cuqaasi. Nuti siif iyyanna, asuma si beeksifna.",
        "apply_done_btn": "✅ Hunda ergeera",
        "apply_cancel": "❌ Haqi",
        "apply_got": "📥 Argameera ({n}). Dabalataa ergi, ykn “Hunda ergeera” cuqaasi.",
        "apply_empty": "Maaloo duraan xiqqaate ragaa tokko ergi.",
        "apply_sent": "✅ Ragaaleen kee nu bira ga'eera. Siif iyyannee asuma si beeksifna.",
        "apply_cancelled": "Haqameera.",
        "applied_notice": "🎉 Iyyannoo kee <b>{title}</b> ({company}) tiif galchineerra. Milkaa'ina!",
    },
}


NEW = {
 "en": ("👋 Welcome! Browse UN jobs in Ethiopia by city, or type a keyword.", "ℹ️ About the UN & us", "📤 Apply", "Deadline",
        "📎 <b>Applying for: {title}</b>\nSend your education documents, CV and phone number, then tap Apply.",
        "💾 Your documents are saved. Subscribe to submit; we send them to our team once payment is confirmed.",
        "💎 <b>Subscribe: {price} birr</b>\nWe help you submit your applications.\nWe are not the UN. The UN charges no application fee; this fee is for our service only.\n\n{accounts}\n\nAfter paying, tap below and send a screenshot."),
 "am": ("👋 እንኳን ደህና መጡ! የUN ስራዎችን በከተማ ይመልከቱ ወይም ቁልፍ ቃል ይጻፉ።", "ℹ️ ስለ UN እና ስለ እኛ", "📤 አመልክት", "የማብቂያ ቀን",
        "📎 <b>የሚያመለክቱት ለ፦ {title}</b>\nየትምህርት ማስረጃ፣ ሲቪ እና ስልክ ቁጥር ይላኩ፣ ከዚያ አመልክት ይጫኑ።",
        "💾 ሰነዶችዎ ተቀምጠዋል። ለማስገባት ይመዝገቡ፤ ክፍያ ሲረጋገጥ ለቡድናችን ይላካሉ።",
        "💎 <b>ምዝገባ፦ {price} ብር</b>\nማመልከቻዎን ለማስገባት እንረዳለን።\nእኛ UN አይደለንም። UN የማመልከቻ ክፍያ አይጠይቅም፤ ክፍያው ለአገልግሎታችን ብቻ ነው።\n\n{accounts}\n\nከከፈሉ በኋላ ስክሪንሾት ይላኩ።"),
 "om": ("👋 Baga nagaan dhufte! Hojiiwwan UN magaalaadhaan ilaali ykn jecha barreessi.", "ℹ️ Waa'ee UN fi keenya", "📤 Iyyadhu", "Guyyaa dhumaa",
        "📎 <b>Iyyannoo: {title}</b>\nRagaa barnootaa, CV fi lakkoofsa bilbilaa ergi, achiis Iyyadhu cuqaasi.",
        "💾 Ragaaleen kee olkaa'amaniiru. Galchuuf galmaa'i; kaffaltiin yeroo mirkanaa'u garee keenyaaf ergama.",
        "💎 <b>Galmee: Birr {price}</b>\nIyyannoo galchuuf si gargaarra.\nNuti UN miti. UN kaffaltii iyyannoo hin gaafatu; kaffaltiin kun tajaajila keenya qofaaf.\n\n{accounts}\n\nErga kaffaltee booda screenshot ergi."),
}
for code, v in NEW.items():
    TEXTS[code].update(zip(("welcome", "about", "apply_done_btn", "deadline", "apply_intro", "saved", "pay_info"), v))
TEXTS["en"]["approved"] = "🎉 Payment confirmed! Your saved applications have been sent to our team."
TEXTS["am"]["approved"] = "🎉 ክፍያዎ ተረጋግጧል! የተቀመጡ ማመልከቻዎችዎ ለቡድናችን ተልከዋል።"
TEXTS["om"]["approved"] = "🎉 Kaffaltiin mirkanaa'eera! Iyyannoon kee garee keenyaaf ergameera."

PAY = {"en": "💎 <b>Subscription: {price} birr</b>\n\n{accounts}\n\nAfter paying, tap below and send a screenshot.",
       "am": "💎 <b>ምዝገባ፦ {price} ብር</b>\n\n{accounts}\n\nከከፈሉ በኋላ ከታች ይጫኑ እና ስክሪንሾት ይላኩ።",
       "om": "💎 <b>Galmee: Birr {price}</b>\n\n{accounts}\n\nErga kaffaltee booda armaan gadii cuqaasi, screenshot ergi."}
SAVED = {"en": "📄 Your documents were sent to us for review. Payment is reviewed separately.",
         "am": "📄 ሰነዶችዎ ለግምገማ ተልከዋል። ክፍያ ለብቻው ይገመገማል።",
         "om": "📄 Ragaaleen kee ilaalamuuf nuuf ergamaniiru. Kaffaltiin adda ilaalama."}
DOC_OK = {"en": "✅ Your documents for <b>{title}</b> were approved.",
          "am": "✅ ለ <b>{title}</b> ያቀረቧቸው ሰነዶች ጸድቀዋል።",
          "om": "✅ Ragaaleen kee <b>{title}</b> eeyyamameera."}
DOC_BAD = {"en": "❌ Your documents for <b>{title}</b> were rejected. Please apply again with correct documents.",
           "am": "❌ ለ <b>{title}</b> ያቀረቧቸው ሰነዶች ውድቅ ሆነዋል። ትክክለኛ ሰነዶችን ይዘው እንደገና ያመልክቱ።",
           "om": "❌ Ragaaleen kee <b>{title}</b> fudhatama dhaban. Ragaa sirrii ta'een deebi'ii iyyadhu."}
for code in PAY:
    TEXTS[code]["pay_info"] = PAY[code]
    TEXTS[code]["saved"] = SAVED[code]

DEFAULT_ABOUT_UN = ("The United Nations is an international organization founded in 1945.\n"
    "UNHCR: refugees. UNICEF: children. UNDP: development. ECA: UN Economic Commission for Africa. UNV: UN Volunteers.\n"
    "The UN does not charge any fee at any stage of recruitment.")
DEFAULT_ABOUT_US = ("We are an independent service, not part of the UN. The UN charges no fee for applying; "
    "your subscription pays for our help: checking your documents and submitting your applications.")


# ------------------------- database -------------------------
# If DATABASE_URL is set (Neon/Postgres) data is stored there and survives restarts.
# Without it the bot uses the local bot.db file (fine for testing on your own computer).
DATABASE_URL = os.getenv("DATABASE_URL", "")
USE_PG = bool(DATABASE_URL)
PK = "SERIAL PRIMARY KEY" if USE_PG else "INTEGER PRIMARY KEY AUTOINCREMENT"
BIG = "BIGINT" if USE_PG else "INTEGER"   # Telegram IDs are bigger than a normal 32-bit integer


class Row(dict):
    """Row usable by name (row["id"]) and by position (row[0])."""
    def __getitem__(self, k):
        if isinstance(k, int):
            return list(self.values())[k]
        return super().__getitem__(k)


if USE_PG:
    from psycopg_pool import ConnectionPool

    def _row_factory(cursor):
        names = [col.name for col in cursor.description] if cursor.description else []
        return lambda values: Row(zip(names, values))

    _pool = ConnectionPool(DATABASE_URL, min_size=1, max_size=4, max_idle=20, open=True,
                           check=ConnectionPool.check_connection, kwargs={"row_factory": _row_factory})

    class _PGConn:
        def __enter__(self):
            self._cm = _pool.connection()
            self._conn = self._cm.__enter__()
            return self

        def __exit__(self, *exc):
            return self._cm.__exit__(*exc)

        def execute(self, sql, params=()):
            return self._conn.execute(sql.replace("?", "%s"), params)

        def executemany(self, sql, seq):
            cur = self._conn.cursor()
            cur.executemany(sql.replace("?", "%s"), seq)
            return cur

    def db():
        return _PGConn()
else:
    def db():
        conn = sqlite3.connect(DB_FILE)
        conn.row_factory = sqlite3.Row
        return conn


def insert_id(c, sql, params):
    if USE_PG:
        return c.execute(sql + " RETURNING id", params).fetchone()["id"]
    return c.execute(sql, params).lastrowid


def get_setting(key, default=None):
    with db() as c:
        r = c.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
    return r["value"] if r else default


def set_setting(key, value):
    with db() as c:
        c.execute("INSERT INTO settings(key, value) VALUES(?,?) "
                  "ON CONFLICT(key) DO UPDATE SET value=excluded.value", (key, str(value)))


def get_price():
    try:
        return int(get_setting("price", DEFAULT_PRICE))
    except ValueError:
        return DEFAULT_PRICE


def get_accounts():
    return get_setting("payment_accounts", DEFAULT_PAYMENT_ACCOUNTS)


def hash_pw(pw, salt):
    return hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, 100_000).hex()


def set_password(pw):
    salt = os.urandom(16)
    set_setting("pw_salt", salt.hex())
    set_setting("pw_hash", hash_pw(pw, salt))


def check_password(pw):
    salt_hex, stored = get_setting("pw_salt"), get_setting("pw_hash")
    if not salt_hex or not stored:
        return False
    return hmac.compare_digest(hash_pw(pw, bytes.fromhex(salt_hex)), stored)


def add_rows(rows):
    with db() as c:
        c.executemany("INSERT INTO jobs(category,title,company,location,type,salary,deadline,details,link,free) "
                      "VALUES(?,?,?,?,?,?,?,?,?,1)",
                      [(r[0], r[1], r[2], r[0], r[3], r[4], r[5], r[6], r[7]) for r in rows])


def seed_jobs():
    with db() as c:
        c.execute("DELETE FROM jobs")
    add_rows(JOBS)
    set_setting("jobs_seed", JOBS_SEED_VERSION)


def today():
    return time.strftime("%Y-%m-%d", time.gmtime(time.time() + 3 * 3600))   # Ethiopia time


def init_db():
    with db() as c:
        c.execute(f"""CREATE TABLE IF NOT EXISTS users(
            user_id {BIG} PRIMARY KEY, lang TEXT DEFAULT 'en', paid INTEGER DEFAULT 0)""")
        c.execute(f"""CREATE TABLE IF NOT EXISTS jobs(
            id {PK}, category TEXT, title TEXT, company TEXT,
            location TEXT, type TEXT, deadline TEXT, link TEXT,
            salary TEXT, details TEXT, free INTEGER DEFAULT 0)""")
        c.execute(f"""CREATE TABLE IF NOT EXISTS payments(
            id {PK}, user_id {BIG}, status TEXT DEFAULT 'pending',
            amount INTEGER DEFAULT 0)""")
        c.execute(f"""CREATE TABLE IF NOT EXISTS applications(
            id {PK}, user_id {BIG}, job_id INTEGER, status TEXT DEFAULT 'sent')""")
        c.execute("CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT)")
        upgrades = ["ALTER TABLE payments ADD COLUMN amount INTEGER DEFAULT 0",
                    "ALTER TABLE jobs ADD COLUMN salary TEXT",
                    "ALTER TABLE jobs ADD COLUMN details TEXT",
                    "ALTER TABLE jobs ADD COLUMN free INTEGER DEFAULT 0"]
        for sql in upgrades:   # upgrade databases created by older versions
            if USE_PG:
                c.execute(sql.replace("ADD COLUMN", "ADD COLUMN IF NOT EXISTS"))
            else:
                try:
                    c.execute(sql)
                except sqlite3.OperationalError:
                    pass
    with db() as c:
        c.execute(f"CREATE TABLE IF NOT EXISTS docs(id {PK}, file_id TEXT, kind TEXT, caption TEXT)")
        c.execute(f"CREATE TABLE IF NOT EXISTS docreview(id {PK}, user_id {BIG}, job_id INTEGER, msgs TEXT, status TEXT)")
        c.execute(f"CREATE TABLE IF NOT EXISTS waiting(id {PK}, user_id {BIG}, job_id INTEGER, msgs TEXT)")
    if get_setting("jobs_seed") != JOBS_SEED_VERSION:
        seed_jobs()
    if FORCE_RESET_PASSWORD or get_setting("pw_hash") is None:
        set_password(ADMIN_PASSWORD)


_LANG = {}


def lang_of(uid):
    if uid in _LANG:
        return _LANG[uid]
    with db() as c:
        r = c.execute("SELECT lang FROM users WHERE user_id=?", (uid,)).fetchone()
    if r:
        _LANG[uid] = r["lang"]
        return r["lang"]
    return "en"


def is_paid(uid):
    with db() as c:
        r = c.execute("SELECT paid FROM users WHERE user_id=?", (uid,)).fetchone()
    return bool(r and r["paid"])


def has_pending(uid):
    with db() as c:
        r = c.execute("SELECT 1 FROM payments WHERE user_id=? AND status='pending'", (uid,)).fetchone()
    return bool(r)


def t(uid, key, **kw):
    return TEXTS[lang_of(uid)][key].format(**kw)


# ------------------------- UI helpers -------------------------
def lang_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🇬🇧 English", callback_data="lang:en")],
        [InlineKeyboardButton("🇪🇹 አማርኛ", callback_data="lang:am")],
        [InlineKeyboardButton("🇪🇹 Afaan Oromoo", callback_data="lang:om")],
    ])


def main_menu(uid):
    with db() as c:
        found = c.execute("SELECT category, COUNT(*) AS n FROM jobs GROUP BY category "
                          "ORDER BY category").fetchall()
    rows = [[InlineKeyboardButton(f"📍 {r['category']} ({r['n']})", callback_data=f"cat:{r['category']}")] for r in found]
    for key, data in (("all_jobs", "cat:ALL"), ("about", "about"), ("change_lang", "chlang")):
        rows.append([InlineKeyboardButton(t(uid, key), callback_data=data)])
    return InlineKeyboardMarkup(rows)


def is_closed(j):
    return (j["deadline"] or "9999") not in ("-",) and (j["deadline"] or "9999") < today()


def job_text(uid, j, paid=False):
    e = html.escape
    text = (f"💼 <b>{e(j['title'])}</b>\n🏢 {e(j['company'])}\n{t(uid, 'location')}: {e(j['location'])}\n"
            f"🕒 {e(j['type'])}\n{t(uid, 'salary')}: {e(j['salary'] or '-')}\n⏰ {t(uid, 'deadline')}: {e(j['deadline'] or '-')}")
    if is_closed(j):
        text = "⛔ <b>CLOSED / ተዘግቷል / Cufameera</b>\n" + text
    return text + (f"\n📝 {e(j['details'])}" if j["details"] else "")


def subscribe_kb(uid):
    return InlineKeyboardMarkup([[InlineKeyboardButton(t(uid, "subscribe"), callback_data="sub")]])


def jobs_for(cat):
    with db() as c:
        rows = c.execute("SELECT * FROM jobs ORDER BY deadline").fetchall()
    rows = sorted(rows, key=lambda j: is_closed(j))   # open jobs first
    return [j for j in rows if cat == "ALL" or j["category"] == cat]


async def send_jobs(context, chat_id, uid, jobs, offset=0, cat=None):
    if not jobs:
        await context.bot.send_message(chat_id, t(uid, "no_jobs"))
        return
    paid = is_paid(uid)
    visible = list(jobs)
    locked = len(jobs) - len(visible)
    end = offset + MAX_JOBS_SHOWN
    for j in visible[offset:end]:
        btn = InlineKeyboardMarkup([[InlineKeyboardButton(t(uid, "apply"), callback_data=f"apply:{j['id']}")]])
        await context.bot.send_message(chat_id, job_text(uid, j, paid), reply_markup=btn, parse_mode="HTML")
    if end < len(visible):
        more_btn = None
        if cat is not None:
            more_btn = InlineKeyboardMarkup([[InlineKeyboardButton(t(uid, "next"), callback_data=f"pg:{cat}:{end}")]])
        await context.bot.send_message(chat_id, t(uid, "more", n=end, total=len(visible)), reply_markup=more_btn)
    elif locked:
        await context.bot.send_message(chat_id, t(uid, "locked", n=locked), reply_markup=subscribe_kb(uid))


# ------------------------- admin session helpers -------------------------
def is_admin(uid):
    return uid in ADMIN_IDS


def logged_in(context, uid):
    sessions = context.bot_data.setdefault("sessions", {})
    exp = sessions.get(uid)
    if exp and exp > time.time():
        sessions[uid] = time.time() + SESSION_MINUTES * 60   # sliding expiry
        return True
    sessions.pop(uid, None)
    return False


def login(context, uid):
    context.bot_data.setdefault("sessions", {})[uid] = time.time() + SESSION_MINUTES * 60


def logout(context, uid):
    context.bot_data.setdefault("sessions", {}).pop(uid, None)


def panel_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📊 Stats", callback_data="adm:stats"),
         InlineKeyboardButton("💼 Jobs", callback_data="adm:jobs")],
        [InlineKeyboardButton("ℹ️ Edit UN text", callback_data="adm:about_un"),
         InlineKeyboardButton("🤝 Edit About us", callback_data="adm:about_us")],
        [InlineKeyboardButton("📄 Add my documents", callback_data="adm:add_doc"),
         InlineKeyboardButton("🗑 Remove all documents", callback_data="adm:cleardocs")],
        [InlineKeyboardButton("💳 Payment methods", callback_data="adm:pay")],
        [InlineKeyboardButton("👥 Grant access", callback_data="adm:grant"),
         InlineKeyboardButton("🔑 Change password", callback_data="adm:pw")],
        [InlineKeyboardButton("🚪 Logout", callback_data="adm:logout")],
    ])


def back_kb(label="⬅️ Back", target="home"):
    return InlineKeyboardMarkup([[InlineKeyboardButton(label, callback_data=f"adm:{target}")]])


def cancel_kb():
    return back_kb("❌ Cancel", "home")


async def show(update, text, kb=None):
    q = update.callback_query
    if q:
        try:
            await q.edit_message_text(text, reply_markup=kb, parse_mode="HTML")
            return
        except Exception:
            await q.message.reply_text(text, reply_markup=kb, parse_mode="HTML")
    else:
        await update.message.reply_text(text, reply_markup=kb, parse_mode="HTML")


PANEL_TEXT = "🛠 <b>Admin Panel</b>\nChoose an option:"


async def admin_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if update.effective_chat.type != "private" or not is_admin(uid):
        return
    context.user_data.pop("admin_state", None)
    if logged_in(context, uid):
        await show(update, PANEL_TEXT, panel_kb())
        return
    context.user_data["admin_state"] = "await_password"
    await update.message.reply_text("🔐 Enter the admin password:")


async def on_admin_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    uid = q.from_user.id
    if not is_admin(uid):
        await q.answer("Admins only.", show_alert=True)
        return
    if not logged_in(context, uid):
        await q.answer("Session expired. Send /admin to log in.", show_alert=True)
        return
    await q.answer()
    context.user_data.pop("admin_state", None)

    parts = q.data.split(":")
    action = parts[1]

    if action == "home":
        await show(update, PANEL_TEXT, panel_kb())

    elif action == "stats":
        with db() as c:
            users = c.execute("SELECT COUNT(*) FROM users").fetchone()[0]
            paid = c.execute("SELECT COUNT(*) FROM users WHERE paid=1").fetchone()[0]
            jobs = c.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
            pending = c.execute("SELECT COUNT(*) FROM payments WHERE status='pending'").fetchone()[0]
            revenue = c.execute("SELECT COALESCE(SUM(amount),0) FROM payments WHERE status='approved'").fetchone()[0]
        await show(update,
                   f"📊 <b>Stats</b>\n\n👥 Users: {users}\n💎 Paid users: {paid}\n"
                   f"⏳ Pending payments: {pending}\n💰 Revenue: {revenue} birr\n💼 Jobs: {jobs}",
                   back_kb())

    elif action == "jobs":
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("➕ Add job", callback_data="adm:addjob")],
            [InlineKeyboardButton("🗑 Delete jobs", callback_data="adm:deljobs")],
            [InlineKeyboardButton("⬅️ Back", callback_data="adm:home")],
        ])
        await show(update, "💼 <b>Manage jobs</b>", kb)

    elif action == "addjob":
        context.user_data["admin_state"] = "add_job"
        await show(update, "Send one job per line (you can send many):\n\n<code>City | Title | Agency | Type | Salary | 2026-12-31 | Details | Link</code>\n\nUse - for empty parts.", cancel_kb())

    elif action == "deljobs":
        with db() as c:
            rows = c.execute("SELECT id,title,company FROM jobs ORDER BY id DESC LIMIT 40").fetchall()
        if not rows:
            await show(update, "No jobs to delete.", back_kb("⬅️ Back", "jobs"))
            return
        kb = [[InlineKeyboardButton(f"🗑 {r['title']} – {r['company']}"[:60], callback_data=f"adm:del:{r['id']}")]
              for r in rows]
        kb.append([InlineKeyboardButton("⬅️ Back", callback_data="adm:jobs")])
        await show(update, "Tap a job to delete it:", InlineKeyboardMarkup(kb))

    elif action == "del":
        with db() as c:
            c.execute("DELETE FROM jobs WHERE id=?", (int(parts[2]),))
            rows = c.execute("SELECT id,title,company FROM jobs ORDER BY id DESC LIMIT 40").fetchall()
        kb = [[InlineKeyboardButton(f"🗑 {r['title']} – {r['company']}"[:60], callback_data=f"adm:del:{r['id']}")]
              for r in rows]
        kb.append([InlineKeyboardButton("⬅️ Back", callback_data="adm:jobs")])
        await show(update, "✅ Deleted. Tap another to delete, or go back:", InlineKeyboardMarkup(kb))

    elif action in ("about_un", "about_us", "add_doc"):
        context.user_data["admin_state"] = action
        await show(update, "Send the file or photo (users will see it)." if action == "add_doc" else "Send the new text.", cancel_kb())

    elif action == "cleardocs":
        with db() as c:
            c.execute("DELETE FROM docs")
        await show(update, "✅ Documents removed.", back_kb())

    elif action == "pay":
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("✏️ Edit payment methods", callback_data="adm:editpay")],
            [InlineKeyboardButton("💵 Edit price", callback_data="adm:editprice")],
            [InlineKeyboardButton("⬅️ Back", callback_data="adm:home")],
        ])
        await show(update,
                   f"💳 <b>Payment settings</b>\n\n💵 Price: <b>{get_price()} birr</b>\n\n"
                   f"Payment methods users see:\n<pre>{html.escape(get_accounts())}</pre>", kb)

    elif action == "editpay":
        context.user_data["admin_state"] = "edit_payment"
        await show(update,
                   "Send the new payment methods as one message. You can use several lines, e.g.\n\n"
                   "<code>Telebirr: 0911000000 (Abebe K.)\nCBE: 1000123456789 (Abebe K.)\nAwash: 0123456789 (Abebe K.)</code>",
                   cancel_kb())

    elif action == "editprice":
        context.user_data["admin_state"] = "edit_price"
        await show(update, f"Current price: {get_price()} birr.\nSend the new price (numbers only):", cancel_kb())

    elif action == "grant":
        context.user_data["admin_state"] = "grant"
        await show(update, "Send the Telegram user ID to give free lifetime access:", cancel_kb())

    elif action == "pw":
        context.user_data["admin_state"] = "new_pw"
        await show(update, "Send the new admin password (at least 8 characters). "
                           "I'll try to delete your message afterwards.", cancel_kb())

    elif action == "logout":
        logout(context, uid)
        await show(update, "🚪 Logged out. Send /admin to log in again.")


async def handle_admin_input(update: Update, context: ContextTypes.DEFAULT_TYPE, state):
    uid = update.effective_user.id
    text = update.message.text.strip()

    if state == "await_password":
        fails = context.bot_data.setdefault("fails", {})
        count, until = fails.get(uid, (0, 0))
        if until > time.time():
            mins = int((until - time.time()) // 60) + 1
            await update.message.reply_text(f"⛔ Too many attempts. Try again in {mins} min.")
            return
        try:
            await update.message.delete()   # don't leave the password in the chat
        except Exception:
            pass
        if check_password(text):
            fails.pop(uid, None)
            context.user_data.pop("admin_state", None)
            login(context, uid)
            await context.bot.send_message(uid, PANEL_TEXT, reply_markup=panel_kb(), parse_mode="HTML")
        else:
            count += 1
            if count >= MAX_FAILS:
                fails[uid] = (0, time.time() + LOCK_MINUTES * 60)
                context.user_data.pop("admin_state", None)
                await context.bot.send_message(uid, f"⛔ Too many wrong attempts. Locked for {LOCK_MINUTES} minutes.")
            else:
                fails[uid] = (count, 0)
                await context.bot.send_message(uid, f"❌ Wrong password ({MAX_FAILS - count} tries left). Try again:")
        return

    if not logged_in(context, uid):
        context.user_data.pop("admin_state", None)
        await update.message.reply_text("Session expired. Send /admin to log in.")
        return

    context.user_data.pop("admin_state", None)

    if state == "edit_payment":
        set_setting("payment_accounts", text)
        await update.message.reply_text(
            f"✅ Payment methods updated. Users will now see:\n\n<pre>{html.escape(text)}</pre>",
            reply_markup=back_kb("⬅️ Back to panel"), parse_mode="HTML")

    elif state == "edit_price":
        digits = text.replace(",", "")
        if not digits.isdigit() or int(digits) <= 0:
            context.user_data["admin_state"] = "edit_price"
            await update.message.reply_text("Please send a valid number, e.g. 2000", reply_markup=cancel_kb())
            return
        set_setting("price", int(digits))
        await update.message.reply_text(f"✅ Price updated to {int(digits)} birr.",
                                        reply_markup=back_kb("⬅️ Back to panel"))

    elif state in ("about_un", "about_us"):
        set_setting(state, text[:3500])
        await update.message.reply_text("✅ Updated.", reply_markup=back_kb())

    elif state == "add_job":
        rows = [[p.strip() for p in line.split("|")] for line in text.splitlines() if line.strip()]
        ok = [r for r in rows if len(r) == 8 and re.fullmatch(r"\d{4}-\d{2}-\d{2}", r[5])]
        add_rows(ok)
        await update.message.reply_text(f"✅ Added {len(ok)}, skipped {len(rows) - len(ok)}.", reply_markup=back_kb())

    elif state == "grant":
        if not text.isdigit():
            context.user_data["admin_state"] = "grant"
            await update.message.reply_text("Please send a numeric user ID.", reply_markup=cancel_kb())
            return
        with db() as c:
            c.execute("INSERT INTO users(user_id, paid) VALUES(?,1) "
                      "ON CONFLICT(user_id) DO UPDATE SET paid=1", (int(text),))
        await submit_ready(context, int(text))
        await update.message.reply_text(f"✅ User {text} now has lifetime access.",
                                        reply_markup=back_kb("⬅️ Back to panel"))

    elif state == "new_pw":
        try:
            await update.message.delete()
        except Exception:
            pass
        if len(text) < 8:
            context.user_data["admin_state"] = "new_pw"
            await context.bot.send_message(uid, "Password must be at least 8 characters. Try again:",
                                           reply_markup=cancel_kb())
            return
        set_password(text)
        await context.bot.send_message(uid, "✅ Password changed.", reply_markup=back_kb("⬅️ Back to panel"))


# ------------------------- user handlers -------------------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🌐 Choose your language / ቋንቋ ይምረጡ / Afaan filadhu:", reply_markup=lang_keyboard())


async def on_lang(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    code = q.data.split(":")[1]
    uid = q.from_user.id
    with db() as c:
        c.execute("INSERT INTO users(user_id, lang) VALUES(?,?) "
                  "ON CONFLICT(user_id) DO UPDATE SET lang=excluded.lang", (uid, code))
    _LANG[uid] = code
    await context.bot.send_message(uid, t(uid, "welcome"), reply_markup=main_menu(uid), parse_mode="HTML")


async def on_chlang(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    await context.bot.send_message(q.from_user.id, "🌐 Choose your language / ቋንቋ ይምረጡ / Afaan filadhu:",
                                   reply_markup=lang_keyboard())


async def on_category(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    cat = q.data.split(":", 1)[1]
    await send_jobs(context, uid, uid, jobs_for(cat), 0, cat)


async def on_page(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    cat, off = q.data.split(":", 1)[1].rsplit(":", 1)
    await send_jobs(context, uid, uid, jobs_for(cat), int(off), cat)


async def send_pitch(context, uid):
    if has_pending(uid):
        await context.bot.send_message(uid, t(uid, "pending"))
        return
    await send_about(context, uid)
    btn = InlineKeyboardMarkup([[InlineKeyboardButton(t(uid, "i_paid"), callback_data="paid")]])
    await context.bot.send_message(
        uid, t(uid, "pay_info", price=get_price(), accounts=html.escape(get_accounts())),
        reply_markup=btn, parse_mode="HTML")


async def on_subscribe(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if not is_paid(q.from_user.id):
        await send_pitch(context, q.from_user.id)


def apply_kb(uid):
    return InlineKeyboardMarkup([[
        InlineKeyboardButton(t(uid, "apply_done_btn"), callback_data="applydone"),
        InlineKeyboardButton(t(uid, "apply_cancel"), callback_data="applycancel"),
    ]])


async def on_apply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    uid = q.from_user.id
    with db() as c:
        j = c.execute("SELECT * FROM jobs WHERE id=?", (int(q.data.split(":")[1]),)).fetchone()
    if not j or is_closed(j):
        await q.answer("⛔ CLOSED / ተዘግቷል / Cufameera", show_alert=True)
        return
    await q.answer()
    context.user_data["awaiting_shot"] = False
    context.user_data["apply"] = {"job_id": j["id"], "msgs": []}
    await context.bot.send_message(uid, t(uid, "apply_intro", title=html.escape(j["title"])),
                                   reply_markup=apply_kb(uid), parse_mode="HTML")


async def send_docs(context, admin, review, header, buttons=None):
    await context.bot.send_message(admin, header)
    for mid in review["msgs"].split(","):
        await context.bot.copy_message(admin, review["user_id"], int(mid))
    if buttons:
        await context.bot.send_message(admin, "👆 Review the documents above:", reply_markup=buttons)


async def send_for_review(context, review_id):
    with db() as c:
        r = c.execute("SELECT * FROM docreview WHERE id=?", (review_id,)).fetchone()
        j = c.execute("SELECT * FROM jobs WHERE id=?", (r["job_id"],)).fetchone()
    user = await context.bot.get_chat(r["user_id"])
    header = (f"📄 Documents #{review_id} to review\n{j['title'] if j else 'Deleted job'} – {j['company'] if j else ''}\n"
              f"👤 {user.full_name} (@{user.username or '-'}) ID {r['user_id']}")
    buttons = InlineKeyboardMarkup([[InlineKeyboardButton("✅ Approve documents", callback_data=f"docok:{review_id}"),
                                     InlineKeyboardButton("❌ Reject documents", callback_data=f"docno:{review_id}")]])
    for admin in ADMIN_IDS:
        try:
            await send_docs(context, admin, r, header, buttons)
        except Exception as ex:
            print("Could not send documents to admin", admin, ex)


async def submit_ready(context, uid):
    """Documents approved AND payment approved -> tell the admin to apply."""
    if not is_paid(uid):
        return
    with db() as c:
        ready = c.execute("SELECT * FROM docreview WHERE user_id=? AND status='approved'", (uid,)).fetchall()
    user = await context.bot.get_chat(uid) if ready else None
    for r in ready:
        with db() as c:
            j = c.execute("SELECT * FROM jobs WHERE id=?", (r["job_id"],)).fetchone()
            app_id = insert_id(c, "INSERT INTO applications(user_id, job_id) VALUES(?,?)", (uid, r["job_id"]))
            c.execute("UPDATE docreview SET status='sent' WHERE id=?", (r["id"],))
        info = f"{j['title']} – {j['company']}\nDeadline: {j['deadline']}\n{j['link']}" if j else "Job was deleted"
        header = (f"🚀 READY TO APPLY #{app_id} (documents and payment approved)\n{info}\n"
                  f"👤 {user.full_name} (@{user.username or '-'}) ID {uid}")
        mark = InlineKeyboardMarkup([[InlineKeyboardButton("✅ Mark as applied", callback_data=f"appdone:{app_id}")]])
        for admin in ADMIN_IDS:
            try:
                await send_docs(context, admin, r, header, mark)
            except Exception as ex:
                print("Could not send application to admin", admin, ex)
        try:
            await context.bot.send_message(uid, t(uid, "apply_sent"))
        except Exception:
            pass


async def on_doc_decision(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    admin_id = q.from_user.id
    if not is_admin(admin_id):
        await q.answer("Admins only.", show_alert=True)
        return
    if not logged_in(context, admin_id):
        await q.answer("Please log in first: send /admin to the bot, then tap again.", show_alert=True)
        return
    action, rid = q.data.split(":")
    status = "approved" if action == "docok" else "rejected"
    with db() as c:
        r = c.execute("SELECT * FROM docreview WHERE id=?", (int(rid),)).fetchone()
        if not r or r["status"] != "pending":
            await q.answer("Already handled.", show_alert=True)
            return
        c.execute("UPDATE docreview SET status=? WHERE id=?", (status, r["id"]))
        j = c.execute("SELECT title FROM jobs WHERE id=?", (r["job_id"],)).fetchone()
    await q.answer("Done.")
    try:
        await q.edit_message_text(f"Documents #{r['id']} ➡️ {status.upper()}")
    except Exception:
        pass
    uid, title = r["user_id"], html.escape(j["title"]) if j else ""
    texts = DOC_OK if status == "approved" else DOC_BAD
    try:
        await context.bot.send_message(uid, texts[lang_of(uid)].format(title=title), parse_mode="HTML")
        if status == "approved" and not is_paid(uid):
            await send_pitch(context, uid)
    except Exception as ex:
        print("Could not notify user", ex)
    if status == "approved":
        await submit_ready(context, uid)


async def collect_application(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Remember every document/photo/text the user sends while applying."""
    uid = update.effective_user.id
    sess = context.user_data["apply"]
    if len(sess["msgs"]) < 15:
        sess["msgs"].append(update.message.message_id)
    await update.message.reply_text(t(uid, "apply_got", n=len(sess["msgs"])), reply_markup=apply_kb(uid))


async def on_apply_done(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    uid = q.from_user.id
    sess = context.user_data.get("apply")
    if not sess or not sess["msgs"]:
        await q.answer(t(uid, "apply_empty"), show_alert=True)
        return
    await q.answer()
    context.user_data.pop("apply")
    with db() as c:
        c.execute("DELETE FROM docreview WHERE user_id=? AND job_id=? AND status IN ('pending','rejected')",
                  (uid, sess["job_id"]))
        rid = insert_id(c, "INSERT INTO docreview(user_id, job_id, msgs, status) VALUES(?,?,?,'pending')",
                        (uid, sess["job_id"], ",".join(map(str, sess["msgs"]))))
    await send_for_review(context, rid)
    await context.bot.send_message(uid, t(uid, "saved"))
    if not is_paid(uid):
        await send_pitch(context, uid)


async def send_about(context, uid):
    await context.bot.send_message(uid, "🇺🇳 " + get_setting("about_un", DEFAULT_ABOUT_UN))
    await context.bot.send_message(uid, "🤝 " + get_setting("about_us", DEFAULT_ABOUT_US))
    with db() as c:
        docs = c.execute("SELECT * FROM docs ORDER BY id").fetchall()
    for d in docs:
        send = context.bot.send_photo if d["kind"] == "photo" else context.bot.send_document
        await send(uid, d["file_id"], caption=d["caption"])


async def on_about(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    await send_about(context, q.from_user.id)


async def save_doc(update, context):
    m = update.message
    if context.user_data.get("admin_state") != "add_doc" or not logged_in(context, update.effective_user.id):
        return False
    if not (m.photo or m.document):
        return False
    fid, kind = (m.photo[-1].file_id, "photo") if m.photo else (m.document.file_id, "document")
    with db() as c:
        c.execute("INSERT INTO docs(file_id, kind, caption) VALUES(?,?,?)", (fid, kind, m.caption or ""))
    await m.reply_text("✅ Saved. Send another, or go back.", reply_markup=back_kb())
    return True


async def on_apply_cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    context.user_data.pop("apply", None)
    await context.bot.send_message(q.from_user.id, t(q.from_user.id, "apply_cancelled"))


async def on_app_done(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    if not is_admin(q.from_user.id):
        await q.answer("Admins only.", show_alert=True)
        return
    app_id = int(q.data.split(":")[1])
    with db() as c:
        a = c.execute("SELECT * FROM applications WHERE id=?", (app_id,)).fetchone()
        if not a or a["status"] == "applied":
            await q.answer("Already marked.", show_alert=True)
            return
        c.execute("UPDATE applications SET status='applied' WHERE id=?", (app_id,))
        j = c.execute("SELECT title, company FROM jobs WHERE id=?", (a["job_id"],)).fetchone()
    await q.answer("Marked as applied. The user was notified.")
    try:
        await q.edit_message_text((q.message.text or "") + "\n\n✅ APPLIED")
    except Exception:
        pass
    if j:
        await context.bot.send_message(
            a["user_id"], t(a["user_id"], "applied_notice", title=html.escape(j["title"]), company=html.escape(j["company"])),
            parse_mode="HTML")


async def on_paid_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    if is_paid(uid):
        return
    context.user_data.pop("apply", None)
    context.user_data["awaiting_shot"] = True
    await context.bot.send_message(uid, t(uid, "send_shot"))


async def on_screenshot(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await save_doc(update, context):
        return
    user = update.effective_user
    uid = user.id
    if context.user_data.get("apply"):
        await collect_application(update, context)
        return
    if not context.user_data.get("awaiting_shot") or is_paid(uid):
        return

    msg = update.message
    if has_pending(uid):   # already sent one, don't create duplicate requests
        context.user_data["awaiting_shot"] = False
        await msg.reply_text(t(uid, "pending"))
        return
    price = get_price()
    with db() as c:
        pay_id = insert_id(c, "INSERT INTO payments(user_id, amount) VALUES(?,?)", (uid, price))
    context.user_data["awaiting_shot"] = False

    caption = (f"💰 New payment proof\nUser: {user.full_name}\n"
               f"Username: @{user.username or '-'}\nID: {uid}\nAmount: {price} birr")
    buttons = InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Approve", callback_data=f"approve:{pay_id}"),
        InlineKeyboardButton("❌ Reject", callback_data=f"reject:{pay_id}"),
    ]])
    for admin in ADMIN_IDS:
        try:
            if msg.photo:
                await context.bot.send_photo(admin, msg.photo[-1].file_id, caption=caption, reply_markup=buttons)
            else:
                await context.bot.send_document(admin, msg.document.file_id, caption=caption, reply_markup=buttons)
        except Exception as ex:
            print("Could not notify admin", admin, ex)

    await msg.reply_text(t(uid, "shot_received"))


async def on_wrong_media(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await save_doc(update, context):
        return
    uid = update.effective_user.id
    if context.user_data.get("apply"):
        await collect_application(update, context)
        return
    if context.user_data.get("awaiting_shot"):
        await update.message.reply_text(t(uid, "need_photo"))


async def on_decision(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    admin_id = q.from_user.id
    if not is_admin(admin_id):
        await q.answer("Admins only.", show_alert=True)
        return
    if not logged_in(context, admin_id):
        await q.answer("Please log in first: send /admin to the bot, then tap again.", show_alert=True)
        return

    action, pay_id = q.data.split(":")
    pay_id = int(pay_id)

    with db() as c:
        p = c.execute("SELECT * FROM payments WHERE id=?", (pay_id,)).fetchone()
        if not p or p["status"] != "pending":
            await q.answer("Already handled.", show_alert=True)
            return
        status = "approved" if action == "approve" else "rejected"
        c.execute("UPDATE payments SET status=? WHERE id=?", (status, pay_id))
        if status == "approved":
            c.execute("INSERT INTO users(user_id, paid) VALUES(?,1) "
                      "ON CONFLICT(user_id) DO UPDATE SET paid=1", (p["user_id"],))
    await q.answer("Done.")
    if status == "approved":
        await submit_ready(context, p["user_id"])
    try:
        await q.edit_message_caption(caption=(q.message.caption or "") + f"\n\n➡️ {status.upper()}")
    except Exception:
        pass
    try:
        await context.bot.send_message(p["user_id"], t(p["user_id"], "approved" if status == "approved" else "rejected"))
    except Exception as ex:
        print("Could not notify user", ex)


async def on_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id

    state = context.user_data.get("admin_state")
    if state and is_admin(uid):
        await handle_admin_input(update, context, state)
        return

    if context.user_data.get("apply"):
        await collect_application(update, context)
        return

    with db() as c:
        known = c.execute("SELECT 1 FROM users WHERE user_id=?", (uid,)).fetchone()
    if not known:
        await start(update, context)
        return
    word = update.message.text.strip().lower()
    jobs = [j for j in jobs_for("ALL") if word in f"{j['title']} {j['company']} {j['location']}".lower()]
    await send_jobs(context, uid, uid, jobs)


# ------------------------- run -------------------------
def keep_alive():
    """Tiny web page so Render (and a pinger like cron-job.org) can keep the bot awake."""
    port = int(os.environ.get("PORT", "0"))
    if not port:
        return

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Bot is running")

        def do_HEAD(self):
            self.send_response(200)
            self.end_headers()

        def log_message(self, *args):
            pass

    threading.Thread(target=HTTPServer(("0.0.0.0", port), Handler).serve_forever, daemon=True).start()


async def on_error(update, context):
    print("Error:", context.error)


def main():
    init_db()
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("admin", admin_cmd))

    app.add_handler(CallbackQueryHandler(on_about, pattern=r"^about$"))
    app.add_handler(CallbackQueryHandler(on_lang, pattern=r"^lang:"))
    app.add_handler(CallbackQueryHandler(on_chlang, pattern=r"^chlang$"))
    app.add_handler(CallbackQueryHandler(on_category, pattern=r"^cat:"))
    app.add_handler(CallbackQueryHandler(on_apply, pattern=r"^apply:"))
    app.add_handler(CallbackQueryHandler(on_paid_button, pattern=r"^paid$"))
    app.add_handler(CallbackQueryHandler(on_page, pattern=r"^pg:"))
    app.add_handler(CallbackQueryHandler(on_subscribe, pattern=r"^sub$"))
    app.add_handler(CallbackQueryHandler(on_apply_done, pattern=r"^applydone$"))
    app.add_handler(CallbackQueryHandler(on_apply_cancel, pattern=r"^applycancel$"))
    app.add_handler(CallbackQueryHandler(on_app_done, pattern=r"^appdone:"))
    app.add_handler(CallbackQueryHandler(on_doc_decision, pattern=r"^doc(ok|no):"))
    app.add_handler(CallbackQueryHandler(on_decision, pattern=r"^(approve|reject):"))
    app.add_handler(CallbackQueryHandler(on_admin_cb, pattern=r"^adm:"))

    app.add_handler(MessageHandler(filters.PHOTO | filters.Document.IMAGE, on_screenshot))
    app.add_handler(MessageHandler(filters.ATTACHMENT & ~filters.PHOTO & ~filters.Document.IMAGE, on_wrong_media))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))

    app.add_error_handler(on_error)
    keep_alive()
    print("Bot is running..." + (" (Postgres)" if USE_PG else " (local file database)"))
    app.run_polling()


if __name__ == "__main__":
    main()
