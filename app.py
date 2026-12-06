import hashlib
import io
import os
import random
import smtplib
import string
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path
import pandas as pd
import streamlit as st

try:
    import psycopg2
    HAS_PSYCOPG2 = True
except Exception:
    HAS_PSYCOPG2 = False

try:
    import pyodbc
    HAS_PYODBC = True
except Exception:
    HAS_PYODBC = False

try:
    import barcode
    from barcode.writer import ImageWriter
    HAS_BARCODE_LIB = True
except Exception:
    HAS_BARCODE_LIB = False

try:
    from PIL import Image, ImageDraw
    HAS_PIL = True
except Exception:
    HAS_PIL = False

SENDER_EMAIL = st.secrets.get("SENDER_EMAIL", "ali60802006@gmail.com")
APP_PASSWORD = st.secrets.get("APP_PASSWORD", "owuyxkcntknqpjjy")

BRANCHES = [
    "مستودع الرياض - لبن",
    "مستودع الرياض - المهدية",
    "الإدارة العامة - الرياض",
]

BASE_DIR = Path(__file__).parent
IMAGES_DIR = BASE_DIR / "product_images"
BARCODES_DIR = BASE_DIR / "product_barcodes"
IMAGES_DIR.mkdir(exist_ok=True)
BARCODES_DIR.mkdir(exist_ok=True)

st.set_page_config(
    page_title="شركة الرياض للمستودعات والخدمات اللوجستية",
    page_icon="🚚",
    layout="wide",
)

# =========================================================
# تصميم فخم بعرض كامل وحقول كتابة سوداء صافية وخط أبيض واضح
# =========================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800;900&display=swap');

    html, body, [class*="css"] {
        font-family: 'Cairo', sans-serif !important;
        direction: rtl;
    }

    header[data-testid="stHeader"] {
        background: transparent !important;
    }

    .block-container {
        max-width: 1340px !important;
        padding-top: 1.35rem !important;
        padding-bottom: 4rem !important;
    }

    .stApp {
        background:
            radial-gradient(circle at 12% 10%, rgba(245, 158, 11, 0.18), transparent 38%),
            radial-gradient(circle at 88% 85%, rgba(56, 189, 248, 0.14), transparent 42%),
            linear-gradient(180deg, #040710 0%, #070c18 100%);
        color: #f8fafc;
    }

    .lux-nav {
        background: linear-gradient(135deg, rgba(15, 23, 42, 0.92), rgba(8, 13, 25, 0.96));
        backdrop-filter: blur(20px);
        border: 1px solid rgba(245, 158, 11, 0.28);
        border-radius: 22px;
        padding: 20px 32px;
        margin-bottom: 22px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        box-shadow: 0 22px 55px rgba(0, 0, 0, 0.55);
    }

    .lux-nav-brand {
        font-size: 1.5rem;
        font-weight: 900;
        background: linear-gradient(115deg, #ffffff 15%, #fde68a 60%, #f59e0b 100%);
        background-clip: text;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .lux-nav-badge {
        padding: 8px 18px;
        border-radius: 999px;
        background: rgba(245, 158, 11, 0.14);
        border: 1px solid rgba(245, 158, 11, 0.36);
        color: #fcd34d;
        font-size: 0.88rem;
        font-weight: 800;
    }

    .hero-section {
        background: linear-gradient(145deg, rgba(15, 23, 42, 0.92), rgba(6, 10, 19, 0.97));
        border: 1px solid rgba(245, 158, 11, 0.28);
        border-radius: 30px;
        padding: 44px 36px;
        margin-bottom: 24px;
        text-align: center;
        box-shadow: 0 30px 75px rgba(0, 0, 0, 0.62), inset 0 1px 0 rgba(255, 255, 255, 0.08);
    }

    .hero-pill {
        display: inline-block;
        padding: 7px 20px;
        border-radius: 999px;
        background: rgba(245, 158, 11, 0.14);
        border: 1px solid rgba(245, 158, 11, 0.35);
        color: #fcd34d;
        font-size: 0.9rem;
        font-weight: 800;
        margin-bottom: 14px;
    }

    .hero-title {
        font-size: 2.75rem;
        font-weight: 900;
        line-height: 1.24;
        margin-bottom: 14px;
        background: linear-gradient(120deg, #ffffff 25%, #fde68a 65%, #f59e0b 100%);
        background-clip: text;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .hero-desc {
        max-width: 880px;
        margin: 0 auto;
        color: #cbd5e1;
        font-size: 1.06rem;
        line-height: 1.9;
        font-weight: 600;
    }

    .showcase-card {
        background: linear-gradient(160deg, rgba(15, 23, 42, 0.92), rgba(5, 8, 17, 0.97));
        border: 1px solid rgba(245, 158, 11, 0.22);
        border-radius: 24px;
        padding: 26px 24px;
        height: 100%;
        box-shadow: 0 20px 50px rgba(0, 0, 0, 0.48);
    }

    .showcase-icon {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        padding: 6px 14px;
        border-radius: 999px;
        background: rgba(56, 189, 248, 0.12);
        border: 1px solid rgba(56, 189, 248, 0.30);
        color: #7dd3fc;
        font-size: 0.82rem;
        font-weight: 800;
        margin-bottom: 12px;
    }

    .showcase-card h4 {
        color: #fbbf24;
        font-size: 1.22rem;
        font-weight: 900;
        margin-bottom: 10px;
    }

    .showcase-card p {
        color: #cbd5e1;
        font-size: 0.96rem;
        line-height: 1.82;
        margin: 0;
    }

    .auth-banner {
        background: linear-gradient(135deg, rgba(15, 23, 42, 0.95), rgba(8, 13, 25, 0.98));
        border: 1px solid rgba(245, 158, 11, 0.28);
        border-radius: 24px;
        padding: 28px 32px;
        margin: 16px 0 22px 0;
        box-shadow: 0 25px 65px rgba(0, 0, 0, 0.55);
    }

    .auth-banner h2 {
        margin: 0 0 8px 0;
        font-size: 1.85rem;
        font-weight: 900;
        background: linear-gradient(120deg, #ffffff 15%, #fde68a 65%, #f59e0b 100%);
        background-clip: text;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .auth-banner p {
        margin: 0;
        color: #cbd5e1;
        font-size: 1.02rem;
        line-height: 1.75;
        font-weight: 600;
    }

    .wide-form-card {
        background: linear-gradient(165deg, rgba(15, 23, 42, 0.92), rgba(5, 8, 17, 0.96));
        border: 1px solid rgba(245, 158, 11, 0.24);
        border-radius: 26px;
        padding: 30px 28px;
        margin-bottom: 18px;
        box-shadow: 0 24px 60px rgba(0, 0, 0, 0.52), inset 0 1px 0 rgba(255, 255, 255, 0.06);
    }

    .wide-badge {
        display: inline-block;
        padding: 5px 15px;
        border-radius: 999px;
        background: rgba(245, 158, 11, 0.14);
        border: 1px solid rgba(245, 158, 11, 0.35);
        color: #fcd34d;
        font-size: 0.85rem;
        font-weight: 800;
        margin-bottom: 10px;
    }

    .wide-heading {
        font-size: 1.34rem;
        font-weight: 900;
        color: #ffffff;
        margin-bottom: 16px;
    }

    .product-row-card {
        background: linear-gradient(145deg, rgba(15, 23, 42, 0.90), rgba(5, 8, 17, 0.96));
        border: 1px solid rgba(245, 158, 11, 0.20);
        border-radius: 22px;
        padding: 18px 20px;
        margin-bottom: 14px;
        box-shadow: 0 14px 36px rgba(0, 0, 0, 0.42);
    }

    .prod-title-txt {
        font-size: 1.18rem;
        font-weight: 900;
        color: #fbbf24;
        margin-bottom: 6px;
    }

    .prod-meta-txt {
        font-size: 0.95rem;
        color: #cbd5e1;
        font-weight: 700;
        line-height: 1.75;
    }

    .kpi-grid-card {
        background: linear-gradient(155deg, rgba(15, 23, 42, 0.94), rgba(6, 10, 19, 0.98));
        border: 1px solid rgba(245, 158, 11, 0.25);
        border-radius: 22px;
        padding: 22px 24px;
        box-shadow: 0 18px 44px rgba(0, 0, 0, 0.45);
    }

    .kpi-label {
        color: #94a3b8;
        font-size: 0.9rem;
        font-weight: 700;
        margin-bottom: 6px;
    }

    .kpi-value {
        font-size: 1.78rem;
        font-weight: 900;
        color: #fbbf24;
        line-height: 1.2;
    }

    .kpi-sub {
        color: #64748b;
        font-size: 0.82rem;
        font-weight: 700;
        margin-top: 6px;
    }

    div[data-baseweb="tab-list"] {
        background: rgba(15, 23, 42, 0.90) !important;
        padding: 10px !important;
        border-radius: 20px !important;
        border: 1px solid rgba(245, 158, 11, 0.22) !important;
        gap: 10px !important;
        margin-bottom: 22px !important;
    }

    button[data-baseweb="tab"] {
        border-radius: 14px !important;
        padding: 13px 22px !important;
        font-weight: 800 !important;
        font-size: 1rem !important;
        color: #94a3b8 !important;
        background: transparent !important;
    }

    button[data-baseweb="tab"][aria-selected="true"] {
        background: linear-gradient(135deg, #f59e0b, #ea580c) !important;
        color: #050811 !important;
        box-shadow: 0 10px 24px rgba(245, 158, 11, 0.30) !important;
    }

    div.stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #f59e0b 0%, #ea580c 100%) !important;
        color: #050811 !important;
        font-weight: 900 !important;
        font-size: 1.02rem !important;
        border: none !important;
        border-radius: 15px !important;
        padding: 0.88rem 1.4rem !important;
        min-height: 50px !important;
        box-shadow: 0 14px 32px rgba(245, 158, 11, 0.30) !important;
        transition: all 0.2s ease !important;
    }

    div.stButton > button {
        background: rgba(15, 23, 42, 0.90) !important;
        color: #f8fafc !important;
        border-radius: 15px !important;
        font-weight: 800 !important;
        font-size: 0.98rem !important;
        border: 1px solid rgba(255, 255, 255, 0.16) !important;
        padding: 0.86rem 1.25rem !important;
        min-height: 50px !important;
        transition: all 0.2s ease !important;
    }

    div.stButton > button:hover {
        border-color: #f59e0b !important;
        color: #fcd34d !important;
        transform: translateY(-2px);
    }

    div.stButton > button[kind="primary"]:hover {
        color: #050811 !important;
        filter: brightness(1.07);
        transform: translateY(-2px);
    }

    label[data-testid="stWidgetLabel"] p {
        font-size: 0.96rem !important;
        font-weight: 800 !important;
        color: #e2e8f0 !important;
    }

    div[data-baseweb="input"],
    div[data-baseweb="input"] > div,
    div[data-baseweb="input"] input,
    div[data-baseweb="textarea"],
    div[data-baseweb="textarea"] > div,
    div[data-baseweb="textarea"] textarea,
    div[data-baseweb="select"],
    div[data-baseweb="select"] > div {
        background-color: #05070e !important;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        caret-color: #fbbf24 !important;
    }

    div[data-baseweb="input"] > div,
    div[data-baseweb="select"] > div {
        border: 1px solid rgba(148, 163, 184, 0.28) !important;
        border-radius: 14px !important;
        min-height: 48px !important;
    }

    div[data-baseweb="textarea"] > div {
        border: 1px solid rgba(148, 163, 184, 0.28) !important;
        border-radius: 14px !important;
    }

    div[data-baseweb="input"] > div:focus-within,
    div[data-baseweb="textarea"] > div:focus-within,
    div[data-baseweb="select"] > div:focus-within {
        border-color: #f59e0b !important;
        box-shadow: 0 0 0 4px rgba(245, 158, 11, 0.18) !important;
    }

    input::placeholder, textarea::placeholder {
        color: #64748b !important;
        -webkit-text-fill-color: #64748b !important;
    }

    div[data-testid="stDialog"] div[role="dialog"] {
        background: linear-gradient(160deg, #0c1324, #060913) !important;
        border: 1px solid rgba(245, 158, 11, 0.40) !important;
        border-radius: 26px !important;
        padding: 12px !important;
        color: #f8fafc !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def is_pg() -> bool:
    return "postgres" in st.secrets and HAS_PSYCOPG2


def sql_q(query: str) -> str:
    return query.replace("?", "%s") if is_pg() else query


def connect_db():
    if is_pg():
        pg = st.secrets["postgres"]
        return psycopg2.connect(
            host=str(pg["host"]).strip(),
            port=int(pg.get("port", 5432)),
            dbname=str(pg.get("dbname", "postgres")).strip(),
            user=str(pg["user"]).strip(),
            password=str(pg["password"]).strip(),
            sslmode="require",
            connect_timeout=5,
        )
    if not HAS_PYODBC:
        raise RuntimeError("إعدادات [postgres] غير موجودة في Secrets.")
    return pyodbc.connect(
        "Driver={ODBC Driver 17 for SQL Server};"
        r"Server=DESKTOP-M8GPG6A\SQLEXPRESS;"
        "Database=SQLTeaching2005;"
        "Trusted_Connection=yes;"
        "Encrypt=yes;"
        "TrustServerCertificate=yes;",
        timeout=3,
    )


@st.cache_resource(show_spinner=False)
def init_db_once():
    ensure_schema_columns()
    return True
def read_df(query: str, params: list | None = None) -> pd.DataFrame:
    conn = connect_db()
    try:
        q = sql_q(query)
        if is_pg():
            with conn.cursor() as cur:
                cur.execute(q, params or [])
                cols = [d[0] for d in cur.description] if cur.description else []
                rows = cur.fetchall()
            return pd.DataFrame(rows, columns=cols)
        return pd.read_sql(q, conn, params=params or [])
    finally:
        conn.close()


def ensure_schema_columns():
    conn = connect_db()
    try:
        cursor = conn.cursor()
        if is_pg():
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS public.users (
                    userid SERIAL PRIMARY KEY,
                    fullname VARCHAR(150) NOT NULL,
                    email VARCHAR(150) NOT NULL UNIQUE,
                    passwordhash VARCHAR(256) NOT NULL,
                    rolename VARCHAR(50) NOT NULL DEFAULT 'Employee',
                    branchname VARCHAR(150) NOT NULL DEFAULT 'الإدارة العامة - الرياض',
                    dateofbirth DATE NULL,
                    salary DECIMAL(18,2) NOT NULL DEFAULT 0,
                    deductions DECIMAL(18,2) NOT NULL DEFAULT 0,
                    shiftstart VARCHAR(10) NOT NULL DEFAULT '08:00',
                    shiftend VARCHAR(10) NOT NULL DEFAULT '16:00',
                    graceminutes INT NOT NULL DEFAULT 15,
                    isemailverified INT NOT NULL DEFAULT 0,
                    applicationstatus VARCHAR(50) NOT NULL DEFAULT 'Pending',
                    verificationcode VARCHAR(20) NULL,
                    mustchangepassword INT NOT NULL DEFAULT 0,
                    createdat TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS public.products (
                    productid SERIAL PRIMARY KEY,
                    barcode VARCHAR(100) NULL,
                    productname VARCHAR(200) NOT NULL,
                    price DECIMAL(18,2) NOT NULL DEFAULT 0,
                    quantity INT NOT NULL DEFAULT 0,
                    branchname VARCHAR(150) NOT NULL,
                    imagepath VARCHAR(260) NULL,
                    createdat TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS public.attendance (
                    attendanceid SERIAL PRIMARY KEY,
                    userid INT NOT NULL REFERENCES public.users(userid) ON DELETE CASCADE,
                    workdate DATE NOT NULL DEFAULT CURRENT_DATE,
                    checkintime TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    checkouttime TIMESTAMP NULL,
                    status VARCHAR(50) NOT NULL DEFAULT 'Present'
                );
                CREATE TABLE IF NOT EXISTS public.auditlogs (
                    logid SERIAL PRIMARY KEY,
                    actorname VARCHAR(150) NOT NULL,
                    actoremail VARCHAR(150) NOT NULL,
                    branchname VARCHAR(150) NOT NULL,
                    actiontype VARCHAR(100) NOT NULL,
                    details TEXT NULL,
                    isread INT NOT NULL DEFAULT 0,
                    createdat TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS public.leaverequests (
                    leaveid SERIAL PRIMARY KEY,
                    userid INT NOT NULL REFERENCES public.users(userid) ON DELETE CASCADE,
                    leavetype VARCHAR(60) NOT NULL,
                    leavedate DATE NOT NULL,
                    fromtime VARCHAR(10) NULL,
                    totime VARCHAR(10) NULL,
                    reason VARCHAR(400) NULL,
                    status VARCHAR(30) NOT NULL DEFAULT 'Pending',
                    createdat TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                """
            )
        else:
            cursor.execute(
                """
                IF COL_LENGTH('dbo.Products', 'ImagePath') IS NULL
                    ALTER TABLE dbo.Products ADD ImagePath NVARCHAR(260) NULL;
                IF COL_LENGTH('dbo.Users', 'Deductions') IS NULL
                    ALTER TABLE dbo.Users ADD Deductions DECIMAL(18,2) NOT NULL DEFAULT 0;
                IF COL_LENGTH('dbo.Users', 'ShiftStart') IS NULL
                    ALTER TABLE dbo.Users ADD ShiftStart NVARCHAR(10) NOT NULL DEFAULT N'08:00';
                IF COL_LENGTH('dbo.Users', 'ShiftEnd') IS NULL
                    ALTER TABLE dbo.Users ADD ShiftEnd NVARCHAR(10) NOT NULL DEFAULT N'16:00';
                IF COL_LENGTH('dbo.Users', 'GraceMinutes') IS NULL
                    ALTER TABLE dbo.Users ADD GraceMinutes INT NOT NULL DEFAULT 15;
                """
            )
            cursor.execute(
                """
                IF OBJECT_ID('dbo.LeaveRequests', 'U') IS NULL
                BEGIN
                    CREATE TABLE dbo.LeaveRequests (
                        LeaveID INT IDENTITY(1,1) PRIMARY KEY,
                        UserID INT NOT NULL,
                        LeaveType NVARCHAR(60) NOT NULL,
                        LeaveDate DATE NOT NULL,
                        FromTime NVARCHAR(10) NULL,
                        ToTime NVARCHAR(10) NULL,
                        Reason NVARCHAR(400) NULL,
                        Status NVARCHAR(30) NOT NULL DEFAULT N'Pending',
                        CreatedAt DATETIME NOT NULL DEFAULT GETDATE()
                    );
                END
                """
            )
        conn.commit()
    finally:
        conn.close()


try:
    ensure_schema_columns()
except Exception as schema_err:
    st.warning(f"تنبيه تهيئة القاعدة: {schema_err}")


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def generate_temp_password(length: int = 8) -> str:
    chars = string.ascii_uppercase + string.digits
    return "".join(random.choices(chars, k=length))


def is_valid_email(email: str) -> bool:
    email = email.strip().lower()
    return bool(email) and "@" in email and "." in email.split("@")[-1]


def save_product_image(uploaded_file) -> str | None:
    if uploaded_file is None:
        return None
    ext = Path(uploaded_file.name).suffix.lower()
    if ext not in {".png", ".jpg", ".jpeg", ".webp"}:
        ext = ".png"
    filename = f"prod_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{random.randint(1000, 9999)}{ext}"
    full_path = IMAGES_DIR / filename
    full_path.write_bytes(uploaded_file.getbuffer())
    return str(full_path)


def generate_barcode_image_bytes(code_text: str) -> bytes | None:
    cleaned = "".join(ch for ch in str(code_text).strip() if (ch.isascii() and ch.isalnum()) or ch in {"-", "_"})
    if not cleaned:
        return None

    if HAS_BARCODE_LIB:
        try:
            code128 = barcode.get("code128", cleaned, writer=ImageWriter())
            buf = io.BytesIO()
            code128.write(buf, options={"module_height": 11.0, "font_size": 10, "text_distance": 3.0, "quiet_zone": 4.0})
            return buf.getvalue()
        except Exception:
            pass

    if HAS_PIL:
        w, h = 360, 125
        img = Image.new("RGB", (w, h), "white")
        draw = ImageDraw.Draw(img)
        x = 24
        for idx, ch in enumerate(cleaned):
            bar_w = 3 if (ord(ch) + idx) % 2 == 0 else 6
            draw.rectangle([x, 16, x + bar_w, 84], fill="black")
            x += bar_w + 4
            if x > w - 30:
                break
        draw.text((110, 94), cleaned, fill="black")
        out = io.BytesIO()
        img.save(out, format="PNG")
        return out.getvalue()

    return None


def send_email(to_email: str, subject: str, body: str) -> tuple[bool, str]:
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = SENDER_EMAIL
    msg["To"] = to_email
    msg.set_content(body)
    try:
        with smtplib.SMTP("smtp.gmail.com", 587, timeout=15) as server:
            server.ehlo()
            server.starttls()
            server.login(SENDER_EMAIL, APP_PASSWORD.replace(" ", ""))
            server.send_message(msg)
        return True, "تم إرسال الرمز إلى بريدك الإلكتروني بنجاح"
    except Exception as e:
        return False, f"تعذر إرسال البريد الإلكتروني: {e}"


def get_owner_email() -> str | None:
    conn = connect_db()
    try:
        cursor = conn.cursor()
        if is_pg():
            cursor.execute(
                """
                SELECT email
                FROM public.users
                WHERE LOWER(rolename) = 'admin' AND isemailverified = 1
                ORDER BY userid ASC
                LIMIT 1
                """
            )
        else:
            cursor.execute(
                """
                SELECT TOP 1 Email
                FROM dbo.Users
                WHERE RoleName = N'Admin' AND IsEmailVerified = 1
                ORDER BY UserID ASC
                """
            )
        row = cursor.fetchone()
        return row[0] if row else None
    finally:
        conn.close()


def log_and_notify(actor_name: str, actor_email: str, branch: str, action_type: str, details: str):
    conn = connect_db()
    try:
        cursor = conn.cursor()
        q = (
            "INSERT INTO public.auditlogs (actorname, actoremail, branchname, actiontype, details) VALUES (?, ?, ?, ?, ?)"
            if is_pg()
            else "INSERT INTO dbo.AuditLogs (ActorName, ActorEmail, BranchName, ActionType, Details) VALUES (?, ?, ?, ?, ?)"
        )
        cursor.execute(sql_q(q), (actor_name, actor_email, branch, action_type, details))
        conn.commit()
    finally:
        conn.close()

    owner_email = get_owner_email()
    if owner_email:
        send_email(
            owner_email,
            f"تنبيه الإدارة العامة ({branch}) - {action_type}",
            f"تم تسجيل حركة جديدة في النظام:\n\n"
            f"المنفذ: {actor_name} ({actor_email})\n"
            f"المستودع / الفرع: {branch}\n"
            f"نوع العملية: {action_type}\n"
            f"التفاصيل: {details}\n"
            f"الوقت: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        )


def fetch_branch_products(branch_name: str) -> pd.DataFrame:
    if is_pg():
        df = read_df(
            """
            SELECT productid AS "ProductID", barcode AS "Barcode", productname AS "ProductName",
                   price AS "Price", quantity AS "Quantity", branchname AS "BranchName",
                   imagepath AS "ImagePath", (price * quantity) AS "TotalValue"
            FROM public.products
            WHERE branchname = ?
            ORDER BY productid DESC
            """,
            [branch_name],
        )
    else:
        df = read_df(
            """
            SELECT ProductID, Barcode, ProductName, Price, Quantity, BranchName, ImagePath,
                   (CAST(Price AS DECIMAL(18,2)) * CAST(Quantity AS DECIMAL(18,2))) AS TotalValue
            FROM dbo.Products
            WHERE BranchName = ?
            ORDER BY ProductID DESC
            """,
            [branch_name],
        )
    if not df.empty:
        df["Price"] = df["Price"].astype(float)
        df["Quantity"] = df["Quantity"].astype(int)
        df["TotalValue"] = df["TotalValue"].astype(float)
    return df


def compute_shift_deadline(shift_start_str: str, grace_minutes: int) -> str:
    try:
        parts = shift_start_str.strip().split(":")
        h = int(parts[0])
        m = int(parts[1]) if len(parts) > 1 else 0
        total_min = h * 60 + m + int(grace_minutes)
        end_h = (total_min // 60) % 24
        end_m = total_min % 60
        return f"{end_h:02d}:{end_m:02d}"
    except Exception:
        return "08:15"


def is_late_checkin(shift_start_str: str, grace_minutes: int, now_dt: datetime) -> tuple[bool, int]:
    try:
        parts = shift_start_str.strip().split(":")
        h = int(parts[0])
        m = int(parts[1]) if len(parts) > 1 else 0
        start_min = h * 60 + m
        deadline_min = start_min + int(grace_minutes)
        now_min = now_dt.hour * 60 + now_dt.minute
        if now_min > deadline_min:
            return True, now_min - start_min
        return False, 0
    except Exception:
        return False, 0


for key, val in [
    ("logged_in", False),
    ("user_info", None),
    ("force_password_change", False),
    ("otp_modal_open", False),
    ("otp_modal_mode", ""),
    ("otp_target_email", ""),
]:
    if key not in st.session_state:
        st.session_state[key] = val


@st.dialog("التحقق من البريد الإلكتروني")
def otp_verification_dialog():
    mode = st.session_state["otp_modal_mode"]
    target_email = st.session_state["otp_target_email"]

    st.success(f"تم إرسال الرمز إلى بريدك الإلكتروني: {target_email}")
    st.caption("أدخل رمز التحقق المكون من 6 أرقام للمتابعة.")

    entered_email = st.text_input("البريد الإلكتروني (يمكنك تعديله إذا أخطأت)", value=target_email, key="dlg_email")
    entered_code = st.text_input("رمز التحقق (6 أرقام)", placeholder="123456", key="dlg_code")

    new_pwd_reset = ""
    if mode == "forgot":
        new_pwd_reset = st.text_input("كلمة المرور الجديدة", type="password", placeholder="4 أحرف أو أكثر", key="dlg_new_pwd")

    c1, c2 = st.columns(2)
    with c1:
        if st.button("تأكيد الرمز والمتابعة", type="primary", use_container_width=True, key="dlg_confirm"):
            clean_em = entered_email.strip().lower()
            code_val = entered_code.strip()
            if not is_valid_email(clean_em) or not code_val:
                st.error("أدخل البريد الإلكتروني ورمز التحقق.")
                return

            conn = connect_db()
            try:
                cursor = conn.cursor()
                if mode in {"owner_verify", "owner_login"}:
                    q_sel = (
                        "SELECT userid, fullname, email, branchname FROM public.users WHERE email = ? AND verificationcode = ?"
                        if is_pg()
                        else "SELECT UserID, FullName, Email, BranchName FROM dbo.Users WHERE Email = ? AND VerificationCode = ?"
                    )
                    cursor.execute(sql_q(q_sel), (clean_em, code_val))
                    u_row = cursor.fetchone()
                    if not u_row:
                        st.error("رمز التحقق غير صحيح.")
                    else:
                        q_upd = (
                            "UPDATE public.users SET isemailverified = 1, rolename = 'Admin', verificationcode = NULL WHERE userid = ?"
                            if is_pg()
                            else "UPDATE dbo.Users SET IsEmailVerified = 1, RoleName = N'Admin', VerificationCode = NULL WHERE UserID = ?"
                        )
                        cursor.execute(sql_q(q_upd), (u_row[0],))
                        conn.commit()
                        st.session_state["otp_modal_open"] = False
                        st.session_state["logged_in"] = True
                        st.session_state["force_password_change"] = False
                        st.session_state["user_info"] = {
                            "UserID": u_row[0],
                            "FullName": u_row[1],
                            "Email": u_row[2],
                            "RoleName": "Admin",
                            "BranchName": u_row[3] or "الإدارة العامة - الرياض",
                        }
                        st.rerun()

                elif mode == "emp_login":
                    q_emp = (
                        """
                        SELECT userid, fullname, email, rolename, branchname, salary, deductions,
                               shiftstart, shiftend, graceminutes, mustchangepassword
                        FROM public.users
                        WHERE email = ? AND verificationcode = ? AND applicationstatus = 'Approved'
                        """
                        if is_pg()
                        else """
                        SELECT UserID, FullName, Email, RoleName, BranchName, Salary, Deductions,
                               ShiftStart, ShiftEnd, GraceMinutes, MustChangePassword
                        FROM dbo.Users
                        WHERE Email = ? AND VerificationCode = ? AND ApplicationStatus = N'Approved'
                        """
                    )
                    cursor.execute(sql_q(q_emp), (clean_em, code_val))
                    emp = cursor.fetchone()
                    if not emp:
                        st.error("رمز التحقق غير صحيح.")
                    else:
                        q_clr = (
                            "UPDATE public.users SET verificationcode = NULL WHERE userid = ?"
                            if is_pg()
                            else "UPDATE dbo.Users SET VerificationCode = NULL WHERE UserID = ?"
                        )
                        cursor.execute(sql_q(q_clr), (emp[0],))
                        conn.commit()
                        st.session_state["otp_modal_open"] = False
                        st.session_state["logged_in"] = True
                        st.session_state["force_password_change"] = bool(emp[10])
                        st.session_state["user_info"] = {
                            "UserID": emp[0],
                            "FullName": emp[1],
                            "Email": emp[2],
                            "RoleName": emp[3],
                            "BranchName": emp[4],
                            "Salary": float(emp[5] or 0),
                            "Deductions": float(emp[6] or 0),
                            "ShiftStart": emp[7] or "08:00",
                            "ShiftEnd": emp[8] or "16:00",
                            "GraceMinutes": int(emp[9] or 15),
                        }
                        st.rerun()

                elif mode == "forgot":
                    if len(new_pwd_reset) < 4:
                        st.error("كلمة المرور الجديدة يجب أن تكون 4 أحرف أو أكثر.")
                    else:
                        q_fg = (
                            """
                            UPDATE public.users
                            SET passwordhash = ?, verificationcode = NULL, mustchangepassword = 0
                            WHERE email = ? AND verificationcode = ?
                            """
                            if is_pg()
                            else """
                            UPDATE dbo.Users
                            SET PasswordHash = ?, VerificationCode = NULL, MustChangePassword = 0
                            WHERE Email = ? AND VerificationCode = ?
                            """
                        )
                        cursor.execute(sql_q(q_fg), (hash_password(new_pwd_reset), clean_em, code_val))
                        updated = cursor.rowcount
                        conn.commit()
                        if updated > 0:
                            st.session_state["otp_modal_open"] = False
                            st.success("تم تحديث كلمة المرور بنجاح! يمكنك تسجيل الدخول الآن.")
                            st.rerun()
                        else:
                            st.error("رمز التحقق غير صحيح.")
            finally:
                conn.close()

    with c2:
        if st.button("إعادة إرسال الرمز", use_container_width=True, key="dlg_resend"):
            clean_em = entered_email.strip().lower()
            if not is_valid_email(clean_em):
                st.error("أدخل بريداً إلكترونياً صحيحاً.")
            else:
                otp = str(random.randint(100000, 999999))
                ok, msg = send_email(clean_em, "رمز التحقق الجديد - شركة الرياض للمستودعات", f"رمز التحقق الجديد الخاص بك هو: {otp}")
                if ok:
                    conn = connect_db()
                    try:
                        cursor = conn.cursor()
                        q_r = (
                            "UPDATE public.users SET verificationcode = ? WHERE email = ?"
                            if is_pg()
                            else "UPDATE dbo.Users SET VerificationCode = ? WHERE Email = ?"
                        )
                        cursor.execute(sql_q(q_r), (otp, clean_em))
                        conn.commit()
                    finally:
                        conn.close()
                    st.session_state["otp_target_email"] = clean_em
                    st.info(f"تم إرسال رمز جديد إلى {clean_em}")
                else:
                    st.error(msg)


# =========================================================
# قبل تسجيل الدخول
# =========================================================
if not st.session_state["logged_in"]:
    if st.session_state["otp_modal_open"]:
        otp_verification_dialog()

    st.markdown(
        """
        <div class="lux-nav">
            <div class="lux-nav-brand">شركة الرياض للمستودعات والخدمات اللوجستية</div>
            <div class="lux-nav-badge">الرياض • أسطول النقل والمستودعات</div>
        </div>

        <div class="hero-section">
            <div class="hero-pill">أسطول شاحنات ومستودعات ذكية في الرياض</div>
            <div class="hero-title">منصة متكاملة لإدارة المستودعات وشاحنات التوزيع وفرق العمل في الرياض</div>
            <div class="hero-desc">
                نربط مستودع لبن، مستودع المهدية، والإدارة العامة في الرياض بمنظومة تشغيلية حديثة لإدارة المخزون والباركود وصور المنتجات،
                تشغيل أسطول شاحنات التوزيع، متابعة الحضور والانصراف والاستئذان، واعتماد الموظفين والرواتب بدقة.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    sc1, sc2, sc3 = st.columns(3)
    with sc1:
        st.markdown(
            """
            <div class="showcase-card">
                <div class="showcase-icon">أسطول الشاحنات والتوزيع</div>
                <h4>شاحنات نقل وتوريد يومية</h4>
                <p>تنسيق حركة شاحنات التوريد والتوزيع بين مستودع لبن ومستودع المهدية ومنافذ التسليم داخل الرياض لضمان وصول البضائع في موعدها.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with sc2:
        st.markdown(
            """
            <div class="showcase-card">
                <div class="showcase-icon">المستودعات والباركود</div>
                <h4>جرد دقيق وصور للمنتجات</h4>
                <p>إضافة المنتجات مع صورها وتوليد باركود فوري بجانب الرمز، البحث السريع، تحديث الكميات والأسعار، ومراقبة القيمة المالية للمخزون.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with sc3:
        st.markdown(
            """
            <div class="showcase-card">
                <div class="showcase-icon">نبذة عن الشركة</div>
                <h4>تشغيل مؤسسي متكامل</h4>
                <p>منظومة متكاملة لإدارة طلبات التوظيف، تحديد المستودع والراتب والخصومات، وضبط أوقات الدوام والبصمة والاستئذان مع تنبيهات بريدية فورية.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.write("")

    tab_owner_login, tab_owner_verify, tab_emp, tab_apply, tab_forgot = st.tabs(
        [
            "تسجيل دخول المالك",
            "توثيق مالك (لأول مرة)",
            "دخول الموظف",
            "قدّم على شركتنا",
            "نسيت كلمة المرور",
        ]
    )

    with tab_owner_login:
        st.markdown(
            """
            <div class="auth-banner">
                <h2>تسجيل دخول مالك الشركة</h2>
                <p>أدخل بريدك الإلكتروني وكلمة المرور لإرسال رمز التحقق الفوري في نافذة منبثقة ثم الدخول إلى النظام.</p>
            </div>
            <div class="wide-form-card">
                <div class="wide-badge">دخول محمي برمز تحقق</div>
                <div class="wide-heading">بيانات دخول المالك</div>
            """,
            unsafe_allow_html=True,
        )
        ol_email = st.text_input("البريد الإلكتروني للمالك", placeholder="owner@gmail.com", key="ol_email")
        ol_pass = st.text_input("كلمة المرور", type="password", placeholder="••••••••", key="ol_pass")

        if st.button("تسجيل الدخول وإرسال رمز التحقق", type="primary", use_container_width=True, key="btn_ol_login"):
            clean_ol = ol_email.strip().lower()
            if not is_valid_email(clean_ol) or not ol_pass:
                st.error("يرجى إدخال البريد الإلكتروني وكلمة المرور.")
            else:
                conn = connect_db()
                try:
                    cursor = conn.cursor()
                    q_o = (
                        "SELECT userid, fullname, email, passwordhash, branchname, isemailverified FROM public.users WHERE email = ? AND LOWER(rolename) = 'admin'"
                        if is_pg()
                        else "SELECT UserID, FullName, Email, PasswordHash, BranchName, IsEmailVerified FROM dbo.Users WHERE Email = ? AND RoleName = N'Admin'"
                    )
                    cursor.execute(sql_q(q_o), (clean_ol,))
                    owner_row = cursor.fetchone()
                    if not owner_row:
                        st.error("حساب المالك غير مسجل. اختر تبويب (توثيق مالك لأول مرة).")
                    elif owner_row[3] != hash_password(ol_pass):
                        st.error("كلمة المرور غير صحيحة.")
                    elif not owner_row[5]:
                        st.warning("هذا الحساب لم يُوثّق بعد؛ انتقل لتبويب (توثيق مالك لأول مرة) لإتمام التوثيق.")
                    else:
                        otp = str(random.randint(100000, 999999))
                        q_u = (
                            "UPDATE public.users SET verificationcode = ? WHERE userid = ?"
                            if is_pg()
                            else "UPDATE dbo.Users SET VerificationCode = ? WHERE UserID = ?"
                        )
                        cursor.execute(sql_q(q_u), (otp, owner_row[0]))
                        conn.commit()
                        sent, msg_txt = send_email(
                            clean_ol,
                            "رمز تحقق تسجيل دخول المالك - شركة الرياض للمستودعات",
                            f"مرحباً {owner_row[1]}،\n\nرمز التحقق الخاص بتسجيل دخولك هو: {otp}",
                        )
                        if sent:
                            st.session_state["otp_modal_mode"] = "owner_login"
                            st.session_state["otp_target_email"] = clean_ol
                            st.session_state["otp_modal_open"] = True
                            st.rerun()
                        else:
                            st.error(msg_txt)
                finally:
                    conn.close()
        st.markdown("</div>", unsafe_allow_html=True)

    with tab_owner_verify:
        st.markdown(
            """
            <div class="auth-banner">
                <h2>توثيق حساب مالك الشركة (لأول مرة)</h2>
                <p>سجّل بياناتك وأرسل رمز التوثيق إلى Gmail؛ ستفتح نافذة منبثقة لإدخال الرمز وتأكيد الحساب.</p>
            </div>
            <div class="wide-form-card">
                <div class="wide-badge">توثيق لمرة واحدة</div>
                <div class="wide-heading">إنشاء وتوثيق حساب المالك</div>
            """,
            unsafe_allow_html=True,
        )
        ov_name = st.text_input("اسم المالك الكامل", placeholder="مثال: خالد الغامدي", key="ov_name")
        ov_email = st.text_input("البريد الإلكتروني (Gmail)", placeholder="owner@gmail.com", key="ov_email")
        ov_pass = st.text_input("كلمة المرور", type="password", placeholder="4 أحرف أو أكثر", key="ov_pass")

        if st.button("إرسال رمز التوثيق إلى الإيميل", type="primary", use_container_width=True, key="btn_ov_send"):
            clean_ov = ov_email.strip().lower()
            if not ov_name.strip() or not is_valid_email(clean_ov) or len(ov_pass) < 4:
                st.error("يرجى إدخال الاسم والإيميل وكلمة مرور لا تقل عن 4 أحرف.")
            else:
                otp = str(random.randint(100000, 999999))
                sent, msg_txt = send_email(
                    clean_ov,
                    "رمز توثيق مالك الشركة - شركة الرياض للمستودعات",
                    f"مرحباً {ov_name.strip()}،\n\nرمز توثيق حساب المالك الخاص بك هو: {otp}",
                )
                if sent:
                    conn = connect_db()
                    try:
                        cursor = conn.cursor()
                        q_ex = "SELECT userid FROM public.users WHERE email = ?" if is_pg() else "SELECT UserID FROM dbo.Users WHERE Email = ?"
                        cursor.execute(sql_q(q_ex), (clean_ov,))
                        existing = cursor.fetchone()
                        if existing:
                            q_up = (
                                """
                                UPDATE public.users
                                SET fullname = ?, passwordhash = ?, rolename = 'Admin',
                                    branchname = 'الإدارة العامة - الرياض', applicationstatus = 'Approved',
                                    verificationcode = ?
                                WHERE userid = ?
                                """
                                if is_pg()
                                else """
                                UPDATE dbo.Users
                                SET FullName = ?, PasswordHash = ?, RoleName = N'Admin',
                                    BranchName = N'الإدارة العامة - الرياض', ApplicationStatus = N'Approved',
                                    VerificationCode = ?
                                WHERE UserID = ?
                                """
                            )
                            cursor.execute(sql_q(q_up), (ov_name.strip(), hash_password(ov_pass), otp, existing[0]))
                        else:
                            q_in = (
                                """
                                INSERT INTO public.users
                                (fullname, email, passwordhash, rolename, branchname, isemailverified, applicationstatus, verificationcode)
                                VALUES (?, ?, ?, 'Admin', 'الإدارة العامة - الرياض', 0, 'Approved', ?)
                                """
                                if is_pg()
                                else """
                                INSERT INTO dbo.Users
                                (FullName, Email, PasswordHash, RoleName, BranchName, IsEmailVerified, ApplicationStatus, VerificationCode)
                                VALUES (?, ?, ?, N'Admin', N'الإدارة العامة - الرياض', 0, N'Approved', ?)
                                """
                            )
                            cursor.execute(sql_q(q_in), (ov_name.strip(), clean_ov, hash_password(ov_pass), otp))
                        conn.commit()
                    finally:
                        conn.close()

                    st.session_state["otp_modal_mode"] = "owner_verify"
                    st.session_state["otp_target_email"] = clean_ov
                    st.session_state["otp_modal_open"] = True
                    st.rerun()
                else:
                    st.error(msg_txt)
        st.markdown("</div>", unsafe_allow_html=True)

    with tab_emp:
        st.markdown(
            """
            <div class="auth-banner">
                <h2>بوابة دخول الموظفين</h2>
                <p>أدخل بريدك الإلكتروني وكلمة المرور لإرسال رمز التحقق في نافذة منبثقة ثم الدخول إلى النظام.</p>
            </div>
            <div class="wide-form-card">
                <div class="wide-badge">تحقق ثنائي للموظفين</div>
                <div class="wide-heading">تسجيل دخول الموظف</div>
            """,
            unsafe_allow_html=True,
        )
        emp_email = st.text_input("البريد الإلكتروني للموظف", placeholder="employee@gmail.com", key="emp_email")
        emp_pass = st.text_input("كلمة المرور", type="password", placeholder="••••••••", key="emp_pass")

        if st.button("تسجيل الدخول وإرسال رمز التحقق", type="primary", use_container_width=True, key="btn_emp_send"):
            clean_emp = emp_email.strip().lower()
            if not is_valid_email(clean_emp) or not emp_pass:
                st.error("يرجى إدخال البريد الإلكتروني وكلمة المرور.")
            else:
                conn = connect_db()
                try:
                    cursor = conn.cursor()
                    q_e = (
                        "SELECT userid, fullname, passwordhash, applicationstatus FROM public.users WHERE email = ? AND LOWER(rolename) = 'employee'"
                        if is_pg()
                        else "SELECT UserID, FullName, PasswordHash, ApplicationStatus FROM dbo.Users WHERE Email = ? AND RoleName = N'Employee'"
                    )
                    cursor.execute(sql_q(q_e), (clean_emp,))
                    emp = cursor.fetchone()
                    if not emp:
                        st.error("حساب الموظف غير موجود.")
                    elif emp[3] != "Approved":
                        st.warning("طلبك لا يزال قيد المراجعة أو لم يُعتمد بعد من الإدارة العامة.")
                    elif emp[2] != hash_password(emp_pass):
                        st.error("كلمة المرور غير صحيحة.")
                    else:
                        otp = str(random.randint(100000, 999999))
                        q_eu = (
                            "UPDATE public.users SET verificationcode = ? WHERE userid = ?"
                            if is_pg()
                            else "UPDATE dbo.Users SET VerificationCode = ? WHERE UserID = ?"
                        )
                        cursor.execute(sql_q(q_eu), (otp, emp[0]))
                        conn.commit()
                        sent, msg_txt = send_email(
                            clean_emp,
                            "رمز التحقق لتسجيل الدخول - شركة الرياض للمستودعات",
                            f"مرحباً {emp[1]}،\n\nرمز التحقق الخاص بتسجيل دخولك هو: {otp}",
                        )
                        if sent:
                            st.session_state["otp_modal_mode"] = "emp_login"
                            st.session_state["otp_target_email"] = clean_emp
                            st.session_state["otp_modal_open"] = True
                            st.rerun()
                        else:
                            st.error(msg_txt)
                finally:
                    conn.close()
        st.markdown("</div>", unsafe_allow_html=True)

    with tab_apply:
        st.markdown(
            """
            <div class="auth-banner">
                <h2>قدّم على شركتنا</h2>
                <p>نموذج تقديم إلكتروني متكامل للانضمام إلى فرق العمل في مستودعات الشركة بالرياض.</p>
            </div>
            <div class="wide-form-card">
                <div class="wide-badge">التوظيف الإلكتروني</div>
                <div class="wide-heading">بيانات طلب التقديم</div>
            """,
            unsafe_allow_html=True,
        )
        app_name = st.text_input("الاسم الكامل", placeholder="الاسم الثلاثي", key="app_name")
        app_email = st.text_input("البريد الإلكتروني (Gmail)", placeholder="applicant@gmail.com", key="app_email")
        app_dob = st.date_input("تاريخ الميلاد", key="app_dob")
        app_note = st.text_area("سؤال بسيط: ما هي خبرتك أو لماذا ترغب بالعمل في مستودعاتنا بالرياض؟", height=120, key="app_note")

        if st.button("إرسال طلب التقديم", type="primary", use_container_width=True, key="btn_apply"):
            clean_app = app_email.strip().lower()
            if not app_name.strip() or not is_valid_email(clean_app):
                st.error("يرجى تعبئة الاسم الكامل والبريد الإلكتروني الصحيح.")
            else:
                conn = connect_db()
                try:
                    cursor = conn.cursor()
                    q_ae = "SELECT userid FROM public.users WHERE email = ?" if is_pg() else "SELECT UserID FROM dbo.Users WHERE Email = ?"
                    cursor.execute(sql_q(q_ae), (clean_app,))
                    if cursor.fetchone():
                        st.warning("هذا البريد الإلكتروني مسجل مسبقاً.")
                    else:
                        init_pwd = generate_temp_password(8)
                        q_ai = (
                            """
                            INSERT INTO public.users
                            (fullname, email, passwordhash, rolename, branchname, dateofbirth,
                             isemailverified, applicationstatus, mustchangepassword)
                            VALUES (?, ?, ?, 'Employee', 'بانتظار التعيين', ?, 1, 'Pending', 1)
                            """
                            if is_pg()
                            else """
                            INSERT INTO dbo.Users
                            (FullName, Email, PasswordHash, RoleName, BranchName, DateOfBirth,
                             IsEmailVerified, ApplicationStatus, MustChangePassword)
                            VALUES (?, ?, ?, N'Employee', N'بانتظار التعيين', ?, 1, N'Pending', 1)
                            """
                        )
                        cursor.execute(sql_q(q_ai), (app_name.strip(), clean_app, hash_password(init_pwd), str(app_dob)))
                        conn.commit()
                        send_email(
                            clean_app,
                            "تم استلام طلب التقديم - شركة الرياض للمستودعات",
                            f"مرحباً {app_name.strip()}،\n\nتم استلام طلب التقديم الخاص بك بنجاح وهو الآن قيد المراجعة لدى إدارة الشركة في الرياض.\n"
                            f"إجابتك: {app_note.strip() or 'لا يوجد'}\n\nسيصلك إشعار القبول وكلمة المرور فور اعتماد طلبك من الإدارة.",
                        )
                        st.success("تم إرسال طلبك بنجاح! راجع بريدك الإلكتروني لتأكيد الاستلام.")
                finally:
                    conn.close()
        st.markdown("</div>", unsafe_allow_html=True)

    with tab_forgot:
        st.markdown(
            """
            <div class="auth-banner">
                <h2>استعادة كلمة المرور</h2>
                <p>أدخل بريدك الإلكتروني المسجل لإرسال رمز إعادة التعيين في نافذة منبثقة وتحديث كلمة المرور.</p>
            </div>
            <div class="wide-form-card">
                <div class="wide-badge">استعادة الحساب</div>
                <div class="wide-heading">إرسال رمز الاستعادة</div>
            """,
            unsafe_allow_html=True,
        )
        fg_email = st.text_input("البريد الإلكتروني المسجل", placeholder="user@gmail.com", key="fg_email")
        if st.button("إرسال رمز إعادة التعيين إلى الإيميل", type="primary", use_container_width=True, key="btn_fg_send"):
            clean_fg = fg_email.strip().lower()
            if not is_valid_email(clean_fg):
                st.error("يرجى إدخال بريد إلكتروني صحيح.")
            else:
                conn = connect_db()
                try:
                    cursor = conn.cursor()
                    q_f = "SELECT userid, fullname FROM public.users WHERE email = ?" if is_pg() else "SELECT UserID, FullName FROM dbo.Users WHERE Email = ?"
                    cursor.execute(sql_q(q_f), (clean_fg,))
                    u = cursor.fetchone()
                    if not u:
                        st.error("هذا البريد الإلكتروني غير مسجل.")
                    else:
                        otp = str(random.randint(100000, 999999))
                        q_fu = "UPDATE public.users SET verificationcode = ? WHERE userid = ?" if is_pg() else "UPDATE dbo.Users SET VerificationCode = ? WHERE UserID = ?"
                        cursor.execute(sql_q(q_fu), (otp, u[0]))
                        conn.commit()
                        sent, msg_txt = send_email(
                            clean_fg,
                            "رمز إعادة تعيين كلمة المرور - شركة الرياض للمستودعات",
                            f"مرحباً {u[1]}،\n\nرمز إعادة تعيين كلمة المرور الخاص بك هو: {otp}",
                        )
                        if sent:
                            st.session_state["otp_modal_mode"] = "forgot"
                            st.session_state["otp_target_email"] = clean_fg
                            st.session_state["otp_modal_open"] = True
                            st.rerun()
                        else:
                            st.error(msg_txt)
                finally:
                    conn.close()
        st.markdown("</div>", unsafe_allow_html=True)

    st.stop()


# =========================================================
# شاشة إجبارية عند أول دخول للموظف: تحديث كلمة المرور
# =========================================================
user = st.session_state["user_info"]
if st.session_state["force_password_change"]:
    st.markdown(
        f"""
        <div class="hero-section">
            <div class="hero-pill">تم قبولك في شركة الرياض للمستودعات</div>
            <div class="hero-title">حياك الله يا {user['FullName']}</div>
            <div class="hero-desc">
                تم اعتمادك في ({user.get('BranchName', 'الرياض')}) براتب ({float(user.get('Salary', 0)):,.2f} ريال).
                يرجى تحديث كلمة مرورك الآن لتأمين حسابك والانتقال إلى لوحة الموظف.
            </div>
        </div>
        <div class="wide-form-card">
            <div class="wide-badge">تحديث إلزامي لأول دخول</div>
            <div class="wide-heading">تعيين كلمة مرور جديدة</div>
        """,
        unsafe_allow_html=True,
    )
    p1 = st.text_input("كلمة المرور الجديدة", type="password", key="first_p1")
    p2 = st.text_input("تأكيد كلمة المرور الجديدة", type="password", key="first_p2")
    if st.button("حفظ كلمة المرور والدخول للنظام", type="primary", use_container_width=True, key="btn_first_pass"):
        if len(p1) < 4:
            st.error("كلمة المرور يجب أن تكون 4 أحرف أو أكثر.")
        elif p1 != p2:
            st.error("كلمتا المرور غير متطابقتين.")
        else:
            conn = connect_db()
            try:
                cursor = conn.cursor()
                q_p = (
                    "UPDATE public.users SET passwordhash = ?, mustchangepassword = 0 WHERE userid = ?"
                    if is_pg()
                    else "UPDATE dbo.Users SET PasswordHash = ?, MustChangePassword = 0 WHERE UserID = ?"
                )
                cursor.execute(sql_q(q_p), (hash_password(p1), user["UserID"]))
                conn.commit()
            finally:
                conn.close()
            st.session_state["force_password_change"] = False
            st.success("تم تحديث كلمة المرور بنجاح.")
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)
    st.stop()


# =========================================================
# لوحة النظام بعد الدخول (صفحة المدير أو صفحة الموظف)
# =========================================================
is_admin = str(user["RoleName"]).lower() == "admin"

st.markdown(
    f"""
    <div class="lux-nav">
        <div class="lux-nav-brand">{user['FullName']} — ({'القيادة التنفيذية والمستودعات' if is_admin else 'بوابة الموظف'})</div>
        <div class="lux-nav-badge">{user['Email']} • {user['BranchName']}</div>
    </div>
    """,
    unsafe_allow_html=True,
)

h_col1, h_col2, h_col3 = st.columns([3, 1, 1])
with h_col1:
    default_idx = BRANCHES.index(user["BranchName"]) if user["BranchName"] in BRANCHES else 0
    selected_branch = st.selectbox("المستودع / القسم التشغيلي النشط", BRANCHES, index=default_idx)
with h_col2:
    st.write("")
    if st.button("فحص اتصال القاعدة", use_container_width=True, key="btn_ping_db"):
        conn = connect_db()
        try:
            conn.cursor().execute("SELECT 1")
            st.toast("الاتصال بقاعدة البيانات نشط ومستقر", icon="✅")
        finally:
            conn.close()
with h_col3:
    st.write("")
    if st.button("تسجيل الخروج", use_container_width=True, key="btn_logout"):
        st.session_state["logged_in"] = False
        st.session_state["user_info"] = None
        st.rerun()


def render_executive_products(branch_name: str, allow_delete: bool):
    df_all = fetch_branch_products(branch_name)

    total_skus = len(df_all)
    total_units = int(df_all["Quantity"].sum()) if not df_all.empty else 0
    total_worth = float(df_all["TotalValue"].sum()) if not df_all.empty else 0.0
    low_stock_count = int((df_all["Quantity"] < 10).sum()) if not df_all.empty else 0

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(
            f'<div class="kpi-grid-card"><div class="kpi-label">إجمالي الأصناف المسجلة</div><div class="kpi-value">{total_skus}</div><div class="kpi-sub">{branch_name}</div></div>',
            unsafe_allow_html=True,
        )
    with k2:
        st.markdown(
            f'<div class="kpi-grid-card"><div class="kpi-label">إجمالي الوحدات بالمخزون</div><div class="kpi-value">{total_units:,}</div><div class="kpi-sub">وحدة تشغيلية</div></div>',
            unsafe_allow_html=True,
        )
    with k3:
        st.markdown(
            f'<div class="kpi-grid-card"><div class="kpi-label">القيمة المالية للمخزون</div><div class="kpi-value">{total_worth:,.2f}</div><div class="kpi-sub">ريال سعودي (SAR)</div></div>',
            unsafe_allow_html=True,
        )
    with k4:
        st.markdown(
            f'<div class="kpi-grid-card"><div class="kpi-label">أصناف قاربت على النفاد</div><div class="kpi-value">{low_stock_count}</div><div class="kpi-sub">أقل من 10 وحدات</div></div>',
            unsafe_allow_html=True,
        )

    st.write("")

    # 1. إضافة منتج جديد مع توليد باركود فوري وصورة المنتج
    st.markdown(
        """
        <div class="wide-form-card">
            <div class="wide-badge">إضافة مخزون • باركود فوري • صورة المنتج</div>
            <div class="wide-heading">إضافة منتج جديد إلى المستودع</div>
        """,
        unsafe_allow_html=True,
    )
    add_left, add_right = st.columns([2.2, 1.3])
    with add_left:
        a_r1_1, a_r1_2 = st.columns(2)
        with a_r1_1:
            add_bc = st.text_input("رمز الباركود (Barcode)", placeholder="مثال: 6281234567890", key=f"n_bc_{branch_name}")
        with a_r1_2:
            add_name = st.text_input("اسم المنتج", placeholder="أدخل اسم المنتج بوضوح", key=f"n_name_{branch_name}")

        a_r2_1, a_r2_2, a_r2_3 = st.columns([1.2, 1.2, 1.6])
        with a_r2_1:
            add_price = st.number_input("السعر (ريال)", min_value=0.0, step=0.5, key=f"n_price_{branch_name}")
        with a_r2_2:
            add_qty = st.number_input("الكمية", min_value=0, step=1, value=10, key=f"n_qty_{branch_name}")
        with a_r2_3:
            add_img = st.file_uploader("صورة المنتج", type=["png", "jpg", "jpeg", "webp"], key=f"n_img_{branch_name}")

    with add_right:
        st.markdown("**الباركود المتولد للمسح**")
        bc_bytes = generate_barcode_image_bytes(add_bc)
        if bc_bytes:
            st.image(bc_bytes, caption=f"باركود: {add_bc.strip()}", use_container_width=True)
            st.download_button(
                "تحميل صورة الباركود",
                data=bc_bytes,
                file_name=f"barcode_{add_bc.strip()}.png",
                mime="image/png",
                use_container_width=True,
                key=f"dl_new_bc_{branch_name}",
            )
        else:
            st.info("اكتب رمز الباركود على اليمين ليتولد لك الباركود هنا فوراً.")

        if add_img is not None:
            st.markdown("**معاينة صورة المنتج**")
            st.image(add_img, caption=add_name.strip() or "صورة المنتج", use_container_width=True)

    if st.button("حفظ وإضافة المنتج للمستودع", type="primary", use_container_width=True, key=f"n_btn_{branch_name}"):
        if not add_name.strip():
            st.error("يرجى إدخال اسم المنتج أولاً.")
        else:
            bc_clean = add_bc.strip() or None
            saved_img_path = save_product_image(add_img)
            if bc_clean and bc_bytes:
                (BARCODES_DIR / f"{bc_clean}.png").write_bytes(bc_bytes)

            conn = connect_db()
            try:
                cursor = conn.cursor()
                q_ins = (
                    """
                    INSERT INTO public.products (barcode, productname, price, quantity, branchname, imagepath)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """
                    if is_pg()
                    else """
                    INSERT INTO dbo.Products (Barcode, ProductName, Price, Quantity, BranchName, ImagePath)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """
                )
                cursor.execute(sql_q(q_ins), (bc_clean, add_name.strip(), float(add_price), int(add_qty), branch_name, saved_img_path))
                conn.commit()
            finally:
                conn.close()

            log_and_notify(
                user["FullName"],
                user["Email"],
                branch_name,
                "إضافة منتج",
                f"أضاف ({add_name.strip()}) باركود ({bc_clean or 'بدون'}) بكمية ({int(add_qty)}) بسعر ({float(add_price):,.2f} ريال)",
            )
            st.success(f"تمت إضافة المنتج ({add_name.strip()}) بنجاح.")
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

    # 2. البحث الفوري وعرض المنتجات مع الصورة بجانب المنتج والباركود بجانبه
    st.markdown(
        f"""
        <div class="wide-form-card">
            <div class="wide-badge">بحث فوري • صورة بجانب المنتج • باركود جاهز للمسح</div>
            <div class="wide-heading">الاستعلام عن المنتجات وعرضها — {branch_name}</div>
        """,
        unsafe_allow_html=True,
    )
    s_col1, s_col2, s_col3 = st.columns([3, 1, 1])
    with s_col1:
        search_query = st.text_input(
            "امسح الباركود أو اكتب اسم المنتج أو رقمه",
            placeholder="مثال: 628100001 أو كرتون تغليف...",
            key=f"smart_search_{branch_name}",
        )
    with s_col2:
        search_scope = st.selectbox(
            "نطاق البحث",
            ["هذا المستودع فقط", "جميع مستودعات الرياض"],
            key=f"search_scope_{branch_name}",
        )
    with s_col3:
        st.write("")
        only_low = st.checkbox("منخفض الكمية فقط", key=f"only_low_{branch_name}")

    q_clean = search_query.strip()
    if is_pg():
        if search_scope == "جميع مستودعات الرياض":
            if q_clean:
                like_p = f"%{q_clean}%"
                df_res = read_df(
                    """
                    SELECT productid AS "ProductID", barcode AS "Barcode", productname AS "ProductName",
                           price AS "Price", quantity AS "Quantity", branchname AS "BranchName",
                           imagepath AS "ImagePath", (price * quantity) AS "TotalValue"
                    FROM public.products
                    WHERE barcode = ? OR productname ILIKE ? OR CAST(productid AS TEXT) = ?
                    ORDER BY productid DESC
                    """,
                    [q_clean, like_p, q_clean],
                )
            else:
                df_res = read_df(
                    """
                    SELECT productid AS "ProductID", barcode AS "Barcode", productname AS "ProductName",
                           price AS "Price", quantity AS "Quantity", branchname AS "BranchName",
                           imagepath AS "ImagePath", (price * quantity) AS "TotalValue"
                    FROM public.products
                    ORDER BY productid DESC
                    """
                )
        else:
            if q_clean:
                like_p = f"%{q_clean}%"
                df_res = read_df(
                    """
                    SELECT productid AS "ProductID", barcode AS "Barcode", productname AS "ProductName",
                           price AS "Price", quantity AS "Quantity", branchname AS "BranchName",
                           imagepath AS "ImagePath", (price * quantity) AS "TotalValue"
                    FROM public.products
                    WHERE branchname = ? AND (barcode = ? OR productname ILIKE ? OR CAST(productid AS TEXT) = ?)
                    ORDER BY productid DESC
                    """,
                    [branch_name, q_clean, like_p, q_clean],
                )
            else:
                df_res = df_all.copy()
    else:
        if search_scope == "جميع مستودعات الرياض":
            if q_clean:
                like_p = f"%{q_clean}%"
                df_res = read_df(
                    """
                    SELECT ProductID, Barcode, ProductName, Price, Quantity, BranchName, ImagePath,
                           (CAST(Price AS DECIMAL(18,2)) * CAST(Quantity AS DECIMAL(18,2))) AS TotalValue
                    FROM dbo.Products
                    WHERE Barcode = ? OR ProductName LIKE ? OR CAST(ProductID AS NVARCHAR(50)) = ?
                    ORDER BY ProductID DESC
                    """,
                    [q_clean, like_p, q_clean],
                )
            else:
                df_res = read_df(
                    """
                    SELECT ProductID, Barcode, ProductName, Price, Quantity, BranchName, ImagePath,
                           (CAST(Price AS DECIMAL(18,2)) * CAST(Quantity AS DECIMAL(18,2))) AS TotalValue
                    FROM dbo.Products
                    ORDER BY ProductID DESC
                    """
                )
        else:
            if q_clean:
                like_p = f"%{q_clean}%"
                df_res = read_df(
                    """
                    SELECT ProductID, Barcode, ProductName, Price, Quantity, BranchName, ImagePath,
                           (CAST(Price AS DECIMAL(18,2)) * CAST(Quantity AS DECIMAL(18,2))) AS TotalValue
                    FROM dbo.Products
                    WHERE BranchName = ? AND (Barcode = ? OR ProductName LIKE ? OR CAST(ProductID AS NVARCHAR(50)) = ?)
                    ORDER BY ProductID DESC
                    """,
                    [branch_name, q_clean, like_p, q_clean],
                )
            else:
                df_res = df_all.copy()

    if not df_res.empty:
        df_res["Price"] = df_res["Price"].astype(float)
        df_res["Quantity"] = df_res["Quantity"].astype(int)
        df_res["TotalValue"] = df_res["TotalValue"].astype(float)
        if only_low:
            df_res = df_res[df_res["Quantity"] < 10]

    if not df_res.empty:
        for _, prod in df_res.iterrows():
            st.markdown('<div class="product-row-card">', unsafe_allow_html=True)
            p_img_col, p_info_col, p_bc_col = st.columns([1.1, 2.2, 1.3])
            with p_img_col:
                img_p = str(prod.get("ImagePath") or "").strip()
                if img_p and os.path.exists(img_p):
                    st.image(img_p, caption="صورة المنتج", use_container_width=True)
                else:
                    st.info("لا توجد صورة مرفقة")
            with p_info_col:
                st.markdown(
                    f"""
                    <div class="prod-title-txt">#{int(prod['ProductID'])} — {prod['ProductName']}</div>
                    <div class="prod-meta-txt">
                        المستودع: {prod['BranchName']}<br/>
                        الباركود: {prod['Barcode'] or 'غير محدد'}<br/>
                        السعر: {float(prod['Price']):,.2f} ريال | الكمية: {int(prod['Quantity'])} | الإجمالي: {float(prod['TotalValue']):,.2f} ريال
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with p_bc_col:
                bc_val = str(prod.get("Barcode") or "").strip()
                row_bc_bytes = generate_barcode_image_bytes(bc_val)
                if row_bc_bytes:
                    st.image(row_bc_bytes, caption=f"باركود للمسح: {bc_val}", use_container_width=True)
                else:
                    st.caption("لا يوجد باركود لتوليده")
            st.markdown("</div>", unsafe_allow_html=True)

        df_display = df_res.drop(columns=["ImagePath"], errors="ignore").rename(
            columns={
                "ProductID": "رقم المنتج",
                "Barcode": "الباركود",
                "ProductName": "اسم المنتج",
                "Price": "سعر الوحدة (ريال)",
                "Quantity": "الكمية المتاحة",
                "BranchName": "المستودع",
                "TotalValue": "القيمة الإجمالية (ريال)",
            }
        )
        csv_bytes = df_display.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            "تصدير نتائج الجرد والبحث (Excel / CSV)",
            data=csv_bytes,
            file_name=f"inventory_{branch_name}_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv",
            key=f"dl_csv_{branch_name}",
        )
    else:
        st.info("لا توجد منتجات مطابقة لمعايير البحث الحالية.")
    st.markdown("</div>", unsafe_allow_html=True)

    # 3. تعديل وحذف المنتجات + زر مسح الأشياء وزر مسح الكل حتى المالك
    e_col, d_col = st.columns(2 if allow_delete else [1, 0.01])
    with e_col:
        st.markdown(
            """
            <div class="wide-form-card">
                <div class="wide-badge">تحديث البيانات والصورة والباركود</div>
                <div class="wide-heading">تعديل منتج قائم</div>
            """,
            unsafe_allow_html=True,
        )
        if not df_all.empty:
            prod_options = {
                f"#{r['ProductID']} — {r['ProductName']} (كمية: {r['Quantity']} | سعر: {float(r['Price']):,.2f})": int(r["ProductID"])
                for _, r in df_all.iterrows()
            }
            chosen_label = st.selectbox("اختر المنتج لتعديله", list(prod_options.keys()), key=f"sel_edit_{branch_name}")
            chosen_id = prod_options[chosen_label]
            cur_row = df_all[df_all["ProductID"] == chosen_id].iloc[0]

            up_bc = st.text_input("رمز الباركود", value=str(cur_row.get("Barcode") or ""), key=f"up_bc_{branch_name}")
            up_name = st.text_input("اسم المنتج الجديد", value=str(cur_row["ProductName"]), key=f"up_n_{branch_name}")
            u1, u2 = st.columns(2)
            with u1:
                up_price = st.number_input("السعر الجديد (ريال)", min_value=0.0, step=0.5, value=float(cur_row["Price"]), key=f"up_p_{branch_name}")
            with u2:
                up_qty = st.number_input("الكمية الجديدة", min_value=0, step=1, value=int(cur_row["Quantity"]), key=f"up_q_{branch_name}")
            up_img = st.file_uploader("تحديث صورة المنتج (اختياري)", type=["png", "jpg", "jpeg", "webp"], key=f"up_img_{branch_name}")

            up_bc_bytes = generate_barcode_image_bytes(up_bc)
            if up_bc_bytes:
                st.image(up_bc_bytes, caption=f"معاينة الباركود: {up_bc.strip()}", width=280)

            if st.button("اعتماد التعديلات وحفظها", type="primary", use_container_width=True, key=f"up_btn_{branch_name}"):
                if not up_name.strip():
                    st.error("اسم المنتج لا يمكن أن يكون فارغاً.")
                else:
                    new_img_path = save_product_image(up_img) or cur_row.get("ImagePath")
                    bc_up_clean = up_bc.strip() or None
                    conn = connect_db()
                    try:
                        cursor = conn.cursor()
                        q_up_p = (
                            """
                            UPDATE public.products
                            SET barcode = ?, productname = ?, price = ?, quantity = ?, imagepath = ?
                            WHERE productid = ? AND branchname = ?
                            """
                            if is_pg()
                            else """
                            UPDATE dbo.Products
                            SET Barcode = ?, ProductName = ?, Price = ?, Quantity = ?, ImagePath = ?
                            WHERE ProductID = ? AND BranchName = ?
                            """
                        )
                        cursor.execute(sql_q(q_up_p), (bc_up_clean, up_name.strip(), float(up_price), int(up_qty), new_img_path, int(chosen_id), branch_name))
                        conn.commit()
                    finally:
                        conn.close()

                    log_and_notify(
                        user["FullName"],
                        user["Email"],
                        branch_name,
                        "تعديل منتج",
                        f"حدّث المنتج #{chosen_id} إلى ({up_name.strip()}) باركود ({bc_up_clean or 'بدون'}) بسعر ({float(up_price):,.2f}) وكمية ({int(up_qty)})",
                    )
                    st.success("تم تحديث بيانات المنتج بنجاح.")
                    st.rerun()
        else:
            st.info("لا توجد منتجات متاحة للتعديل في هذا المستودع.")
        st.markdown("</div>", unsafe_allow_html=True)

    if allow_delete:
        with d_col:
            st.markdown(
                """
                <div class="wide-form-card">
                    <div class="wide-badge">إدارة الحذف والمسح الشامل</div>
                    <div class="wide-heading">حذف منتج أو مسح البيانات</div>
                """,
                unsafe_allow_html=True,
            )
            if not df_all.empty:
                del_options = {
                    f"#{r['ProductID']} — {r['ProductName']} (الباركود: {r['Barcode'] or '-'})": int(r["ProductID"])
                    for _, r in df_all.iterrows()
                }
                del_label = st.selectbox("اختر المنتج المراد حذفه", list(del_options.keys()), key=f"sel_del_{branch_name}")
                del_id = del_options[del_label]
                sure_del = st.checkbox("أؤكد رغبتي في حذف هذا المنتج نهائياً", key=f"sure_del_{branch_name}_{del_id}")

                if st.button("حذف المنتج المحدد", use_container_width=True, key=f"del_btn_{branch_name}"):
                    if not sure_del:
                        st.warning("يرجى تفعيل مربع التأكيد أولاً قبل الحذف.")
                    else:
                        conn = connect_db()
                        try:
                            cursor = conn.cursor()
                            q_dp = (
                                "DELETE FROM public.products WHERE productid = ? AND branchname = ?"
                                if is_pg()
                                else "DELETE FROM dbo.Products WHERE ProductID = ? AND BranchName = ?"
                            )
                            cursor.execute(sql_q(q_dp), (int(del_id), branch_name))
                            conn.commit()
                        finally:
                            conn.close()

                        log_and_notify(
                            user["FullName"],
                            user["Email"],
                            branch_name,
                            "حذف منتج",
                            f"حذف المنتج رقم #{del_id} من {branch_name}",
                        )
                        st.success("تم حذف المنتج بنجاح.")
                        st.rerun()
            else:
                st.info("لا توجد منتجات متاحة للحذف في هذا المستودع.")

            st.divider()
            st.markdown("**خيارات المسح والتصفير**")
            sure_wipe = st.checkbox("أؤكد تنفيذ عملية المسح المختارة", key="sure_wipe_box")

            w1, w2 = st.columns(2)
            with w1:
                if st.button("مسح الأشياء (أصفار)", use_container_width=True, key="btn_wipe_items"):
                    if not sure_wipe:
                        st.warning("فعّل مربع التأكيد أولاً.")
                    else:
                        conn = connect_db()
                        try:
                            cursor = conn.cursor()
                            if is_pg():
                                cursor.execute("DELETE FROM public.attendance")
                                cursor.execute("DELETE FROM public.leaverequests")
                                cursor.execute("DELETE FROM public.products")
                                cursor.execute("DELETE FROM public.auditlogs")
                                cursor.execute("DELETE FROM public.users WHERE LOWER(rolename) <> 'admin'")
                            else:
                                cursor.execute("DELETE FROM dbo.Attendance")
                                cursor.execute("DELETE FROM dbo.LeaveRequests")
                                cursor.execute("DELETE FROM dbo.Products")
                                cursor.execute("DELETE FROM dbo.AuditLogs")
                                cursor.execute("DELETE FROM dbo.Users WHERE RoleName <> N'Admin'")
                            conn.commit()
                        finally:
                            conn.close()
                        st.success("تم مسح جميع المنتجات والسجلات وإرجاع النظام للأصفار.")
                        st.rerun()

            with w2:
                if st.button("مسح الكل حتى المالك", use_container_width=True, key="btn_wipe_all_owner"):
                    if not sure_wipe:
                        st.warning("فعّل مربع التأكيد أولاً.")
                    else:
                        conn = connect_db()
                        try:
                            cursor = conn.cursor()
                            if is_pg():
                                cursor.execute("DELETE FROM public.attendance")
                                cursor.execute("DELETE FROM public.leaverequests")
                                cursor.execute("DELETE FROM public.products")
                                cursor.execute("DELETE FROM public.auditlogs")
                                cursor.execute("DELETE FROM public.users")
                            else:
                                cursor.execute("DELETE FROM dbo.Attendance")
                                cursor.execute("DELETE FROM dbo.LeaveRequests")
                                cursor.execute("DELETE FROM dbo.Products")
                                cursor.execute("DELETE FROM dbo.AuditLogs")
                                cursor.execute("DELETE FROM dbo.Users")
                            conn.commit()
                        finally:
                            conn.close()
                        st.session_state["logged_in"] = False
                        st.session_state["user_info"] = None
                        st.session_state["force_password_change"] = False
                        st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)


def render_reports_and_charts(branch_name: str):
    st.markdown(
        f"""
        <div class="auth-banner">
            <h2>التقارير التحليلية ومقارنة المستودعات</h2>
            <p>مؤشرات الأداء المالية والكمية للمستودع النشط ({branch_name}) ومقارنة شاملة بين فروع الشركة في الرياض.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    df_branch = fetch_branch_products(branch_name)
    if not df_branch.empty:
        ch1, ch2 = st.columns(2)
        with ch1:
            st.markdown('<div class="wide-form-card"><div class="wide-badge">تحليل الكميات</div><div class="wide-heading">الكمية المتاحة لكل منتج</div>', unsafe_allow_html=True)
            st.bar_chart(df_branch.set_index("ProductName")["Quantity"])
            st.markdown("</div>", unsafe_allow_html=True)
        with ch2:
            st.markdown('<div class="wide-form-card"><div class="wide-badge">تحليل القيمة</div><div class="wide-heading">القيمة المالية للمنتجات (ريال)</div>', unsafe_allow_html=True)
            st.bar_chart(df_branch.set_index("ProductName")["TotalValue"])
            st.markdown("</div>", unsafe_allow_html=True)
    else:
        st.info("لا توجد بيانات منتجات لعرض الرسوم البيانية لهذا المستودع.")

    st.markdown(
        """
        <div class="wide-form-card">
            <div class="wide-badge">تقرير مقارنة الفروع</div>
            <div class="wide-heading">ملخص أداء مستودعات الرياض الثلاثة</div>
        """,
        unsafe_allow_html=True,
    )
    if is_pg():
        df_summary = read_df(
            """
            SELECT branchname AS "المستودع / الفرع",
                   COUNT(*) AS "عدد الأصناف",
                   COALESCE(SUM(quantity), 0) AS "إجمالي الوحدات",
                   COALESCE(SUM(price * quantity), 0) AS "القيمة الإجمالية (ريال)"
            FROM public.products
            GROUP BY branchname
            ORDER BY "القيمة الإجمالية (ريال)" DESC
            """
        )
    else:
        df_summary = read_df(
            """
            SELECT BranchName AS [المستودع / الفرع],
                   COUNT(*) AS [عدد الأصناف],
                   COALESCE(SUM(Quantity), 0) AS [إجمالي الوحدات],
                   COALESCE(SUM(CAST(Price AS DECIMAL(18,2)) * CAST(Quantity AS DECIMAL(18,2))), 0) AS [القيمة الإجمالية (ريال)]
            FROM dbo.Products
            GROUP BY BranchName
            ORDER BY [القيمة الإجمالية (ريال)] DESC
            """
        )

    if not df_summary.empty:
        df_summary["القيمة الإجمالية (ريال)"] = df_summary["القيمة الإجمالية (ريال)"].astype(float)
        st.dataframe(df_summary, use_container_width=True, hide_index=True)
        st.bar_chart(df_summary.set_index("المستودع / الفرع")["القيمة الإجمالية (ريال)"])
    else:
        st.info("لا توجد بيانات مقارنة متاحة حالياً.")
    st.markdown("</div>", unsafe_allow_html=True)


def render_employee_workspace(current_user: dict):
    conn = connect_db()
    try:
        cursor = conn.cursor()
        q_u = (
            "SELECT branchname, salary, deductions, shiftstart, shiftend, graceminutes FROM public.users WHERE userid = ?"
            if is_pg()
            else "SELECT BranchName, Salary, Deductions, ShiftStart, ShiftEnd, GraceMinutes FROM dbo.Users WHERE UserID = ?"
        )
        cursor.execute(sql_q(q_u), (current_user["UserID"],))
        fresh = cursor.fetchone()
    finally:
        conn.close()

    emp_branch = fresh[0] if fresh and fresh[0] else current_user.get("BranchName", "غير محدد")
    base_salary = float(fresh[1] or 0) if fresh else float(current_user.get("Salary", 0))
    deductions = float(fresh[2] or 0) if fresh else float(current_user.get("Deductions", 0))
    net_salary = max(0.0, base_salary - deductions)
    shift_start = fresh[3] if fresh and fresh[3] else "08:00"
    shift_end = fresh[4] if fresh and fresh[4] else "16:00"
    grace_mins = int(fresh[5] or 15) if fresh else 15
    deadline_str = compute_shift_deadline(shift_start, grace_mins)

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown(
            f'<div class="kpi-grid-card"><div class="kpi-label">المستودع المعيّن</div><div class="kpi-value" style="font-size:1.28rem;">{emp_branch}</div><div class="kpi-sub">مقر العمل الرسمي</div></div>',
            unsafe_allow_html=True,
        )
    with m2:
        st.markdown(
            f'<div class="kpi-grid-card"><div class="kpi-label">الراتب الأساسي</div><div class="kpi-value">{base_salary:,.2f}</div><div class="kpi-sub">ريال سعودي</div></div>',
            unsafe_allow_html=True,
        )
    with m3:
        st.markdown(
            f'<div class="kpi-grid-card"><div class="kpi-label">الخصومات المسجلة</div><div class="kpi-value">{deductions:,.2f}</div><div class="kpi-sub">إجمالي الخصومات</div></div>',
            unsafe_allow_html=True,
        )
    with m4:
        st.markdown(
            f'<div class="kpi-grid-card"><div class="kpi-label">صافي الراتب المستحق</div><div class="kpi-value">{net_salary:,.2f}</div><div class="kpi-sub">بعد الخصومات</div></div>',
            unsafe_allow_html=True,
        )

    st.write("")
    st.markdown(
        f"""
        <div class="wide-form-card">
            <div class="wide-badge">مؤقت الدوام والبصمة الذكية</div>
            <div class="wide-heading">جدول الدوام الرسمي: من ({shift_start}) إلى ({shift_end}) • آخر بصمة بدون تأخير: ({deadline_str})</div>
        """,
        unsafe_allow_html=True,
    )

    now_dt = datetime.now()
    late_now, mins_late = is_late_checkin(shift_start, grace_mins, now_dt)
    st.caption(
        f"الوقت الحالي: {now_dt.strftime('%H:%M:%S')} — "
        + (f"حالة الدخول الآن: متأخر عن بداية الدوام بـ ({mins_late} دقيقة)" if late_now else f"حالة الدخول الآن: ضمن الوقت المسموح للبصم حتى ({deadline_str})")
    )

    a_col1, a_col2 = st.columns(2)
    with a_col1:
        if st.button("تسجيل حضور (Check In)", type="primary", use_container_width=True, key="btn_emp_checkin"):
            conn = connect_db()
            try:
                cursor = conn.cursor()
                q_chk = (
                    "SELECT attendanceid FROM public.attendance WHERE userid = ? AND workdate = CURRENT_DATE AND checkouttime IS NULL"
                    if is_pg()
                    else "SELECT AttendanceID FROM dbo.Attendance WHERE UserID = ? AND WorkDate = CAST(GETDATE() AS DATE) AND CheckOutTime IS NULL"
                )
                cursor.execute(sql_q(q_chk), (current_user["UserID"],))
                if cursor.fetchone():
                    st.warning("لديك تسجيل حضور مفتوح اليوم بالفعل.")
                else:
                    is_late, late_d = is_late_checkin(shift_start, grace_mins, datetime.now())
                    status_val = f"Late ({late_d}m)" if is_late else "Present"
                    q_ins_a = (
                        "INSERT INTO public.attendance (userid, workdate, checkintime, status) VALUES (?, CURRENT_DATE, CURRENT_TIMESTAMP, ?)"
                        if is_pg()
                        else "INSERT INTO dbo.Attendance (UserID, WorkDate, CheckInTime, Status) VALUES (?, CAST(GETDATE() AS DATE), GETDATE(), ?)"
                    )
                    cursor.execute(sql_q(q_ins_a), (current_user["UserID"], status_val))
                    conn.commit()
                    if is_late:
                        st.warning(f"تم تسجيل حضورك — مسجّل (متأخر {late_d} دقيقة عن وقت الدوام).")
                    else:
                        st.success("تم تسجيل حضورك بنجاح ضمن الوقت المسموح.")
            finally:
                conn.close()

            log_and_notify(
                current_user["FullName"],
                current_user["Email"],
                emp_branch,
                "تسجيل حضور",
                f"سجّل الموظف {current_user['FullName']} حضوره ({'متأخر ' + str(mins_late) + ' د' if late_now else 'في الوقت'})",
            )

    with a_col2:
        if st.button("تسجيل انصراف (Check Out)", use_container_width=True, key="btn_emp_checkout"):
            conn = connect_db()
            try:
                cursor = conn.cursor()
                q_out = (
                    "UPDATE public.attendance SET checkouttime = CURRENT_TIMESTAMP WHERE userid = ? AND workdate = CURRENT_DATE AND checkouttime IS NULL"
                    if is_pg()
                    else "UPDATE dbo.Attendance SET CheckOutTime = GETDATE() WHERE UserID = ? AND WorkDate = CAST(GETDATE() AS DATE) AND CheckOutTime IS NULL"
                )
                cursor.execute(sql_q(q_out), (current_user["UserID"],))
                updated = cursor.rowcount
                conn.commit()
                if updated > 0:
                    st.success("تم تسجيل انصرافك بنجاح.")
                else:
                    st.warning("لا يوجد سجل حضور مفتوح اليوم لتسجيل انصرافه.")
            finally:
                conn.close()

            if updated > 0:
                log_and_notify(
                    current_user["FullName"],
                    current_user["Email"],
                    emp_branch,
                    "تسجيل انصراف",
                    f"سجّل الموظف {current_user['FullName']} انصرافه من الدوام",
                )

    st.divider()
    st.markdown("#### طلب استئذان")
    lv_c1, lv_c2, lv_c3 = st.columns(3)
    with lv_c1:
        lv_type = st.selectbox("نوع الاستئذان", ["خروج مبكر", "تأخر صباحي", "إجازة / ظرف طارئ"], key="lv_type")
    with lv_c2:
        lv_date = st.date_input("تاريخ الاستئذان", key="lv_date")
    with lv_c3:
        lv_time = st.text_input("الوقت المطلوب (مثال: 13:30)", value="13:30", key="lv_time")
    lv_reason = st.text_input("سبب الاستئذان", placeholder="اكتب سبباً مختصراً...", key="lv_reason")

    if st.button("إرسال طلب الاستئذان", type="primary", use_container_width=True, key="btn_send_leave"):
        conn = connect_db()
        try:
            cursor = conn.cursor()
            q_lv = (
                "INSERT INTO public.leaverequests (userid, leavetype, leavedate, fromtime, reason, status) VALUES (?, ?, ?, ?, ?, 'Pending')"
                if is_pg()
                else "INSERT INTO dbo.LeaveRequests (UserID, LeaveType, LeaveDate, FromTime, Reason, Status) VALUES (?, ?, ?, ?, ?, N'Pending')"
            )
            cursor.execute(sql_q(q_lv), (current_user["UserID"], lv_type, str(lv_date), lv_time.strip(), lv_reason.strip() or "غير محدد"))
            conn.commit()
        finally:
            conn.close()
        log_and_notify(
            current_user["FullName"],
            current_user["Email"],
            emp_branch,
            "طلب استئذان",
            f"{lv_type} بتاريخ {lv_date} الساعة {lv_time.strip()} — السبب: {lv_reason.strip() or 'غير محدد'}",
        )
        st.success("تم إرسال طلب الاستئذان وتسجيله لدى الإدارة.")

    st.divider()
    st.markdown("#### سجل الحضور والانصراف وطلبات الاستئذان الخاصة بك")
    if is_pg():
        df_att = read_df(
            """
            SELECT attendanceid AS "رقم السجل", workdate AS "التاريخ", checkintime AS "وقت الحضور",
                   checkouttime AS "وقت الانصراف", status AS "الحالة"
            FROM public.attendance
            WHERE userid = ?
            ORDER BY attendanceid DESC
            """,
            [current_user["UserID"]],
        )
        df_lv = read_df(
            """
            SELECT leaveid AS "رقم الطلب", leavetype AS "النوع", leavedate AS "التاريخ",
                   fromtime AS "الوقت", reason AS "السبب", status AS "الحالة"
            FROM public.leaverequests
            WHERE userid = ?
            ORDER BY leaveid DESC
            """,
            [current_user["UserID"]],
        )
    else:
        df_att = read_df(
            """
            SELECT AttendanceID AS [رقم السجل], WorkDate AS [التاريخ], CheckInTime AS [وقت الحضور],
                   CheckOutTime AS [وقت الانصراف], Status AS [الحالة]
            FROM dbo.Attendance
            WHERE UserID = ?
            ORDER BY AttendanceID DESC
            """,
            [current_user["UserID"]],
        )
        df_lv = read_df(
            """
            SELECT LeaveID AS [رقم الطلب], LeaveType AS [النوع], LeaveDate AS [التاريخ],
                   FromTime AS [الوقت], Reason AS [السبب], Status AS [الحالة]
            FROM dbo.LeaveRequests
            WHERE UserID = ?
            ORDER BY LeaveID DESC
            """,
            [current_user["UserID"]],
        )

    st.dataframe(df_att, use_container_width=True, hide_index=True)
    if not df_lv.empty:
        st.dataframe(df_lv, use_container_width=True, hide_index=True)
    st.markdown("</div>", unsafe_allow_html=True)


if is_admin:
    conn = connect_db()
    try:
        cursor = conn.cursor()
        if is_pg():
            cursor.execute(
                """
                SELECT logid, actorname, branchname, actiontype, details, createdat
                FROM public.auditlogs
                WHERE isread = 0
                ORDER BY logid DESC
                LIMIT 6
                """
            )
        else:
            cursor.execute(
                """
                SELECT TOP 6 LogID, ActorName, BranchName, ActionType, Details, CreatedAt
                FROM dbo.AuditLogs
                WHERE IsRead = 0
                ORDER BY LogID DESC
                """
            )
        unread_logs = cursor.fetchall()
    finally:
        conn.close()

    if unread_logs:
        with st.expander(f"مركز التنبيهات الفورية ({len(unread_logs)} عملية جديدة)", expanded=True):
            for lg in unread_logs:
                st.info(f"[{lg[5]}] **{lg[1]}** ({lg[2]}) — **{lg[3]}**: {lg[4]}")
            if st.button("تحديد جميع التنبيهات كمقروءة", type="primary", key="btn_mark_read"):
                conn = connect_db()
                try:
                    cursor = conn.cursor()
                    cursor.execute("UPDATE public.auditlogs SET isread = 1 WHERE isread = 0" if is_pg() else "UPDATE dbo.AuditLogs SET IsRead = 1 WHERE IsRead = 0")
                    conn.commit()
                    st.rerun()
                finally:
                    conn.close()

    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "المستودعات والبحث والإضافة",
            "التقارير والرسوم البيانية",
            "الحضور والانصراف والاستئذان",
            "طلبات التوظيف والموظفون",
        ]
    )

    with tab1:
        render_executive_products(selected_branch, allow_delete=True)

    with tab2:
        render_reports_and_charts(selected_branch)

    with tab3:
        st.markdown(
            """
            <div class="wide-form-card">
                <div class="wide-badge">متابعة دوام الموظفين</div>
                <div class="wide-heading">سجلات الحضور والانصراف وطلبات الاستئذان</div>
            """,
            unsafe_allow_html=True,
        )
        if is_pg():
            df_all_att = read_df(
                """
                SELECT a.attendanceid AS "رقم السجل", u.fullname AS "الموظف", u.branchname AS "المستودع",
                       a.workdate AS "التاريخ", a.checkintime AS "وقت الحضور", a.checkouttime AS "وقت الانصراف",
                       a.status AS "الحالة"
                FROM public.attendance a
                JOIN public.users u ON a.userid = u.userid
                ORDER BY a.attendanceid DESC
                """
            )
            df_all_lv = read_df(
                """
                SELECT l.leaveid AS "رقم الطلب", u.fullname AS "الموظف", u.branchname AS "المستودع",
                       l.leavetype AS "النوع", l.leavedate AS "التاريخ", l.fromtime AS "الوقت",
                       l.reason AS "السبب", l.status AS "الحالة"
                FROM public.leaverequests l
                JOIN public.users u ON l.userid = u.userid
                ORDER BY l.leaveid DESC
                """
            )
        else:
            df_all_att = read_df(
                """
                SELECT a.AttendanceID AS [رقم السجل], u.FullName AS [الموظف], u.BranchName AS [المستودع],
                       a.WorkDate AS [التاريخ], a.CheckInTime AS [وقت الحضور], a.CheckOutTime AS [وقت الانصراف],
                       a.Status AS [الحالة]
                FROM dbo.Attendance a
                JOIN dbo.Users u ON a.UserID = u.UserID
                ORDER BY a.AttendanceID DESC
                """
            )
            df_all_lv = read_df(
                """
                SELECT l.LeaveID AS [رقم الطلب], u.FullName AS [الموظف], u.BranchName AS [المستودع],
                       l.LeaveType AS [النوع], l.LeaveDate AS [التاريخ], l.FromTime AS [الوقت],
                       l.Reason AS [السبب], l.Status AS [الحالة]
                FROM dbo.LeaveRequests l
                JOIN dbo.Users u ON l.UserID = u.UserID
                ORDER BY l.LeaveID DESC
                """
            )

        st.dataframe(df_all_att, use_container_width=True, hide_index=True)
        if not df_all_lv.empty:
            st.write("")
            st.dataframe(df_all_lv, use_container_width=True, hide_index=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with tab4:
        st.markdown(
            """
            <div class="wide-form-card">
                <div class="wide-badge">الموارد البشرية والاعتماد</div>
                <div class="wide-heading">قبول طلبات التوظيف وتحديد المستودع والراتب والخصومات والدوام</div>
            """,
            unsafe_allow_html=True,
        )
        if is_pg():
            pending_rows = read_df(
                """
                SELECT userid AS "UserID", fullname AS "FullName", email AS "Email", dateofbirth AS "DateOfBirth"
                FROM public.users
                WHERE LOWER(rolename) = 'employee' AND applicationstatus = 'Pending'
                ORDER BY userid DESC
                """
            )
        else:
            pending_rows = read_df(
                """
                SELECT UserID, FullName, Email, DateOfBirth
                FROM dbo.Users
                WHERE RoleName = N'Employee' AND ApplicationStatus = N'Pending'
                ORDER BY UserID DESC
                """
            )

        if not pending_rows.empty:
            st.dataframe(pending_rows, use_container_width=True, hide_index=True)
            app_ids = pending_rows["UserID"].tolist()
            selected_app_id = st.selectbox("اختر رقم المتقدم لمراجعته", app_ids)

            a_c1, a_c2, a_c3 = st.columns(3)
            with a_c1:
                assigned_branch = st.selectbox("المستودع / القسم", BRANCHES, key="assign_branch")
            with a_c2:
                assigned_salary = st.number_input("الراتب الشهري (ريال)", min_value=1000.0, step=100.0, value=6000.0, key="assign_sal")
            with a_c3:
                assigned_ded = st.number_input("الخصومات المبدئية (ريال)", min_value=0.0, step=50.0, value=0.0, key="assign_ded")

            t_c1, t_c2, t_c3 = st.columns(3)
            with t_c1:
                shift_start_in = st.text_input("بداية الدوام (HH:MM)", value="08:00", key="shift_s_in")
            with t_c2:
                shift_end_in = st.text_input("نهاية الدوام (HH:MM)", value="16:00", key="shift_e_in")
            with t_c3:
                grace_in = st.number_input("سماح التأخير للبصم (دقيقة)", min_value=0, max_value=120, step=5, value=15, key="grace_in")

            if st.button("اعتماد الموظف وإرسال إيميل القبول وكلمة المرور", type="primary", use_container_width=True, key="btn_approve_emp"):
                temp_pass = generate_temp_password(8)
                conn = connect_db()
                try:
                    cursor = conn.cursor()
                    q_se = "SELECT fullname, email FROM public.users WHERE userid = ?" if is_pg() else "SELECT FullName, Email FROM dbo.Users WHERE UserID = ?"
                    cursor.execute(sql_q(q_se), (int(selected_app_id),))
                    emp_row = cursor.fetchone()
                    q_ap = (
                        """
                        UPDATE public.users
                        SET branchname = ?, salary = ?, deductions = ?, shiftstart = ?, shiftend = ?,
                            graceminutes = ?, passwordhash = ?, applicationstatus = 'Approved', mustchangepassword = 1
                        WHERE userid = ?
                        """
                        if is_pg()
                        else """
                        UPDATE dbo.Users
                        SET BranchName = ?, Salary = ?, Deductions = ?, ShiftStart = ?, ShiftEnd = ?,
                            GraceMinutes = ?, PasswordHash = ?, ApplicationStatus = N'Approved', MustChangePassword = 1
                        WHERE UserID = ?
                        """
                    )
                    cursor.execute(
                        sql_q(q_ap),
                        (
                            assigned_branch,
                            float(assigned_salary),
                            float(assigned_ded),
                            shift_start_in.strip() or "08:00",
                            shift_end_in.strip() or "16:00",
                            int(grace_in),
                            hash_password(temp_pass),
                            int(selected_app_id),
                        ),
                    )
                    conn.commit()
                finally:
                    conn.close()

                if emp_row:
                    send_email(
                        emp_row[1],
                        "تم قبولك في شركة الرياض للمستودعات - بيانات الدخول",
                        f"مرحباً {emp_row[0]}،\n\nيسعدنا إبلاغك بأنه تم قبول طلبك للعمل في شركة الرياض للمستودعات!\n"
                        f"المستودع / القسم: {assigned_branch}\n"
                        f"الراتب الشهري: {float(assigned_salary):,.2f} ريال\n"
                        f"الخصومات: {float(assigned_ded):,.2f} ريال\n"
                        f"أوقات الدوام: من {shift_start_in} إلى {shift_end_in} (سماح البصم {int(grace_in)} دقيقة)\n"
                        f"البريد الإلكتروني: {emp_row[1]}\n"
                        f"كلمة المرور المؤقتة: {temp_pass}\n\n"
                        "عند أول دخول لك سيُطلب منك تحديث كلمة مرورك ثم إدخال رمز التحقق المرسل لبريدك.",
                    )
                st.success("تم اعتماد الموظف وإرسال إيميل القبول وكلمة المرور المؤقتة له.")
                st.rerun()
        else:
            st.info("لا توجد طلبات توظيف معلقة حالياً.")
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown(
            """
            <div class="wide-form-card">
                <div class="wide-badge">إدارة الرواتب والخصومات</div>
                <div class="wide-heading">تعديل راتب أو خصومات موظف معتمد</div>
            """,
            unsafe_allow_html=True,
        )
        if is_pg():
            df_emp_only = read_df(
                'SELECT userid AS "UserID", fullname AS "FullName", email AS "Email", branchname AS "BranchName", salary AS "Salary", deductions AS "Deductions" FROM public.users WHERE LOWER(rolename) = \'employee\''
            )
            df_users = read_df(
                """
                SELECT userid AS "الرقم", fullname AS "الاسم الكامل", email AS "البريد الإلكتروني",
                       rolename AS "الصلاحية", branchname AS "المستودع", salary AS "الراتب",
                       deductions AS "الخصومات", shiftstart AS "بداية الدوام", shiftend AS "نهاية الدوام",
                       applicationstatus AS "الحالة"
                FROM public.users
                ORDER BY userid DESC
                """
            )
            df_logs = read_df(
                """
                SELECT logid AS "رقم العملية", actorname AS "المنفذ", actoremail AS "البريد",
                       branchname AS "المستودع", actiontype AS "نوع العملية", details AS "التفاصيل",
                       createdat AS "الوقت"
                FROM public.auditlogs
                ORDER BY logid DESC
                LIMIT 25
                """
            )
        else:
            df_emp_only = read_df(
                "SELECT UserID, FullName, Email, BranchName, Salary, Deductions FROM dbo.Users WHERE RoleName = N'Employee'"
            )
            df_users = read_df(
                """
                SELECT UserID AS [الرقم], FullName AS [الاسم الكامل], Email AS [البريد الإلكتروني],
                       RoleName AS [الصلاحية], BranchName AS [المستودع], Salary AS [الراتب],
                       Deductions AS [الخصومات], ShiftStart AS [بداية الدوام], ShiftEnd AS [نهاية الدوام],
                       ApplicationStatus AS [الحالة]
                FROM dbo.Users
                ORDER BY UserID DESC
                """
            )
            df_logs = read_df(
                """
                SELECT TOP 25 LogID AS [رقم العملية], ActorName AS [المنفذ], ActorEmail AS [البريد],
                       BranchName AS [المستودع], ActionType AS [نوع العملية], Details AS [التفاصيل],
                       CreatedAt AS [الوقت]
                FROM dbo.AuditLogs
                ORDER BY LogID DESC
                """
            )

        if not df_emp_only.empty:
            emp_map = {f"#{r['UserID']} — {r['FullName']} ({r['BranchName']})": int(r["UserID"]) for _, r in df_emp_only.iterrows()}
            sel_emp_label = st.selectbox("اختر الموظف", list(emp_map.keys()), key="upd_emp_sel")
            sel_emp_id = emp_map[sel_emp_label]
            cur_emp = df_emp_only[df_emp_only["UserID"] == sel_emp_id].iloc[0]

            ue1, ue2, ue3 = st.columns(3)
            with ue1:
                new_sal = st.number_input("الراتب الشهري (ريال)", min_value=0.0, step=100.0, value=float(cur_emp["Salary"] or 0), key="new_emp_sal")
            with ue2:
                new_ded = st.number_input("الخصومات (ريال)", min_value=0.0, step=50.0, value=float(cur_emp["Deductions"] or 0), key="new_emp_ded")
            with ue3:
                new_br = st.selectbox("المستودع", BRANCHES, index=BRANCHES.index(cur_emp["BranchName"]) if cur_emp["BranchName"] in BRANCHES else 0, key="new_emp_br")

            if st.button("حفظ تحديثات الموظف", type="primary", use_container_width=True, key="btn_save_emp_hr"):
                conn = connect_db()
                try:
                    cursor = conn.cursor()
                    q_hr = (
                        "UPDATE public.users SET salary = ?, deductions = ?, branchname = ? WHERE userid = ?"
                        if is_pg()
                        else "UPDATE dbo.Users SET Salary = ?, Deductions = ?, BranchName = ? WHERE UserID = ?"
                    )
                    cursor.execute(sql_q(q_hr), (float(new_sal), float(new_ded), new_br, int(sel_emp_id)))
                    conn.commit()
                finally:
                    conn.close()
                st.success("تم تحديث بيانات الموظف والراتب والخصومات.")
                st.rerun()

        st.write("")
        st.dataframe(df_users, use_container_width=True, hide_index=True)
        st.write("")
        st.dataframe(df_logs, use_container_width=True, hide_index=True)
        st.markdown("</div>", unsafe_allow_html=True)

else:
    emp_tab1, emp_tab2 = st.tabs(["الحضور والانصراف والاستئذان والراتب", "المنتجات والباركود"])
    with emp_tab1:
        render_employee_workspace(user)
    with emp_tab2:
        render_executive_products(selected_branch, allow_delete=False)