import os
import re
import asyncio
import random
import sqlite3
from datetime import datetime

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

BOT_NAME = "FDexeCCkiller"
STARTING_CREDITS = 50
DEMO_USD_TO_INR = 96
DB_PATH = "fdexecckiller.db"  # Fixed nstration rate; not a live FX quote.

#-only format:
# /kill 5144750015203074|12/26|143
#
# The three fields are NEVER validated, authorized, sent to a gateway,
# stored in history, or used for a real transaction. They are accepted
# only to reproduce the visual format of a fictional cybersecurity 

users = {}


def usd_to_inr(amount):
    return int(amount) * DEMO_USD_TO_INR


def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            telegram_id INTEGER PRIMARY KEY,
            credits INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS operations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            telegram_id INTEGER NOT NULL,
            operation_id TEXT NOT NULL,
            result TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    return conn


def user_data(user_id):
    now = datetime.now().isoformat(timespec="seconds")
    conn = db()
    row = conn.execute(
        "SELECT credits FROM users WHERE telegram_id = ?",
        (user_id,),
    ).fetchone()

    if row is None:
        conn.execute(
            "INSERT INTO users (telegram_id, credits, created_at, updated_at) "
            "VALUES (?, 0, ?, ?)",
            (user_id, now, now),
        )
        conn.commit()
        credits = 0
    else:
        credits = row["credits"]

    conn.close()
    return {"credits": credits}


def set_credits(user_id, credits):
    conn = db()
    conn.execute(
        "UPDATE users SET credits = ?, updated_at = ? WHERE telegram_id = ?",
        (credits, datetime.now().isoformat(timespec="seconds"), user_id),
    )
    conn.commit()
    conn.close()


def add_history(user_id, operation_id, result):
    conn = db()
    conn.execute(
        "INSERT INTO operations "
        "(telegram_id, operation_id, result, created_at) VALUES (?, ?, ?, ?)",
        (user_id, operation_id, result, datetime.now().strftime("%H:%M:%S")),
    )
    conn.commit()
    conn.close()


def get_history(user_id):
    conn = db()
    rows = conn.execute(
        "SELECT operation_id, result, created_at "
        "FROM operations WHERE telegram_id = ? "
        "ORDER BY id DESC LIMIT 10",
        (user_id,),
    ).fetchall()
    conn.close()
    return rows


def operation_count(user_id):
    conn = db()
    row = conn.execute(
        "SELECT COUNT(*) AS count FROM operations WHERE telegram_id = ?",
        (user_id,),
    ).fetchone()
    conn.close()
    return row["count"]


def user_data(user_id):
    now = datetime.now().isoformat(timespec="seconds")
    conn = db()
    row = conn.execute(
        "SELECT credits FROM users WHERE telegram_id = ?",
        (user_id,),
    ).fetchone()

    if row is None:
        conn.execute(
            "INSERT INTO users (telegram_id, credits, created_at, updated_at) "
            "VALUES (?, ?, ?, ?)",
            (user_id, STARTING_CREDITS, now, now),
        )
        conn.commit()
        credits = STARTING_CREDITS
    else:
        credits = row["credits"]

    conn.close()
    return {"credits": credits}


def set_credits(user_id, credits):
    conn = db()
    conn.execute(
        "UPDATE users SET credits = ?, updated_at = ? WHERE telegram_id = ?",
        (credits, datetime.now().isoformat(timespec="seconds"), user_id),
    )
    conn.commit()
    conn.close()


def add_history(user_id, operation_id, result):
    conn = db()
    conn.execute(
        "INSERT INTO operations "
        "(telegram_id, operation_id, result, created_at) VALUES (?, ?, ?, ?)",
        (user_id, operation_id, result, datetime.now().strftime("%H:%M:%S")),
    )
    conn.commit()
    conn.close()


def get_history(user_id):
    conn = db()
    rows = conn.execute(
        "SELECT operation_id, result, created_at "
        "FROM operations WHERE telegram_id = ? "
        "ORDER BY id DESC LIMIT 10",
        (user_id,),
    ).fetchall()
    conn.close()
    return rows


def operation_count(user_id):
    conn = db()
    row = conn.execute(
        "SELECT COUNT(*) AS count FROM operations WHERE telegram_id = ?",
        (user_id,),
    ).fetchone()
    conn.close()
    return row["count"]

def menu():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("⚡ KILL", callback_data="kill"),
            InlineKeyboardButton("💳 CREDITS", callback_data="credits"),
        ],
        [
            InlineKeyboardButton("💰 PLANS", callback_data="plans"),
            InlineKeyboardButton("💳 PAYMENT", callback_data="payment"),
        ],
        [
            InlineKeyboardButton("📜 HISTORY", callback_data="history"),
        ],
        [
            InlineKeyboardButton("❓ HELP", callback_data="help"),
            InlineKeyboardButton("ℹ️ ABOUT", callback_data="about"),
        ],
    ])


def plans_text():
    return """<b>FrontDoor exe CC Killer</b>
━━━━━━━━━━━━━━━━━━━━━━━
<b>CURATED PLANS FOR SERIOUS OPERATORS</b>

▸ <b>STANDARD CREDIT PLANS</b>
◆ $10    → 50 credits     · 7 days
◆ $20    → 100 credits    · 8 days
◆ $30    → 150 credits    · 10 days
◆ $40    → 200 credits    · 12 days

▸ <b>UNLIMITED ACCESS PLANS</b>
◆ $60    → unlimited       · 10 days
◆ $115   → unlimited       · 20 days
◆ $150   → unlimited       · 30 days
◆ $220   → unlimited       · 45 days
◆ $280   → unlimited       · 60 days

▸ <b>NON-EXPIRY CREDIT PLANS</b>
◆ $100   → 300 credits     · no expiry
◆ $150   → 450 credits     · no expiry
◆ $200   → 600 credits     · no expiry
◆ $250   → 750 credits     · no expiry
◆ $300   → 900 credits     · no expiry
◆ $350   → 1,050 credits   · no expiry
◆ $400   → 1,200 credits   · no expiry
◆ $450   → 1,350 credits   · no expiry
◆ $500   → 1,500 credits   · no expiry

▸ <b>MEMBER BENEFITS</b>
✓ Instant activation
✓ Secure payment workflow
✓ 24/7 priority support
✓ Confidential & verified service

Note: 1 credit = 1 operation
━━━━━━━━━━━━━━━━━━━━━━━

"""


def help_text():
    return """<b>FDexeCCkiller · HELP</b>
━━━━━━━━━━━━━━━━━━━━━━━

<b>Commands</b>

/start — Main panel
/kill — Run simulated operation
/credits — Credit balance
/balance — Account balance
/plans — Membership plans
/history — Operation history
/status — Engine status
/about — About

<b>Command format</b>

<code>/kill 5144750015203074|12/26|143</code>

"""


def about_text():
    return """<b>ℹ️ ABOUT FDexeCCkiller</b>
━━━━━━━━━━━━━━━━━━━━━━━

This is a cc killer.
Contact Owner : @frontdoorexe
━━━━━━━━━━━━━━━━━━━━━━━"""


def credits_text(user_id):
    u = user_data(user_id)
    return f"""<b>💳 CREDIT WALLET</b>
━━━━━━━━━━━━━━━━━━━━━━━
Available: <b>{u["credits"]}</b>
Cost per operation: <b>1 credit</b>
Plan: <b>STANDARD</b>
━━━━━━━━━━━━━━━━━━━━━━━"""


def history_text(user_id):
    rows = get_history(user_id)

    if not rows:
        return """<b>📜 OPERATION HISTORY</b>
━━━━━━━━━━━━━━━━━━━━━━━
No operations performed yet."""

    lines = [
        "<b>📜 OPERATION HISTORY</b>",
        "━━━━━━━━━━━━━━━━━━━━━━━",
    ]

    for item in rows:
        lines.append(
            f'• <code>{item["operation_id"]}</code> | '
            f'{item["result"]} | {item["created_at"]}'
        )

    return "\n".join(lines)


def payment_menu():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🇮🇳 UPI", callback_data="pay_upi"),
            InlineKeyboardButton("₿ Crypto", callback_data="pay_crypto"),
        ],
        [
            InlineKeyboardButton("⬅️ Back", callback_data="back_home"),
        ],
    ])


def payment_text():
    return """<b>💰 PREMIUM ACTIVATION</b>
━━━━━━━━━━━━━━━━━━━━━━━

Select a payment method:

🇮🇳 <b>UPI</b>
₿ <b>Cryptocurrency</b> 




━━━━━━━━━━━━━━━━━━━━━━━"""


def upi__text():
    return """<b>🇮🇳 UPI PAYMENT </b>
━━━━━━━━━━━━━━━━━━━━━━━

Plan: <b>Premium</b>
Amount: <b>₹499</b>

UPI ID:
<code>extrafrontdron@fam</code>

QR Status: <b>NOT GENERATED</b>
Payment Status: 🟡 Waiting

"""

def crypto__text():
    return """<b>₿ CRYPTO PAYMENT </b>
━━━━━━━━━━━━━━━━━━━━━━━

Plan: <b>Premium</b>
Amount: <b>0.00 BTC</b>

Wallet:

BTC (BSC / BEP-20) & USDT (BSC / BEP-20) : 
<code>0xd0c3da6d5a0132d2369f47e93a848c1e97cb0860</code>

LTC : <code> LQCSf18wZELNRLGFaaYnRMrm1WLYZbW54W </code>

Network: <b>ONLY</b>
Payment Status: 🟡 Waiting

⚠️ <b>SCAM-AWARENESS DEMO</b>

Fake services may display a wallet address,
claim that payment unlocks an account, and
pressure victims into sending cryptocurrency.

<b>Do NOT send cryptocurrency.</b>
This address is intentionally not a real wallet.
No blockchain transaction is monitored or processed."""

async def payment_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        payment_text(),
        parse_mode="HTML",
        reply_markup=payment_menu(),
    )


def plan_menu():
    plans = [
        ("$10 · 50 credits", "10"), ("$20 · 100 credits", "20"),
        ("$30 · 150 credits", "30"), ("$40 · 200 credits", "40"),
        ("$60 · Unlimited", "60"), ("$115 · Unlimited", "115"),
        ("$150 · Unlimited", "150"), ("$220 · Unlimited", "220"),
        ("$280 · Unlimited", "280"), ("$100 · 300 credits", "100"),
        ("$150 · 450 credits", "150"), ("$200 · 600 credits", "200"),
        ("$250 · 750 credits", "250"), ("$300 · 900 credits", "300"),
        ("$350 · 1,050 credits", "350"), ("$400 · 1,200 credits", "400"),
        ("$450 · 1,350 credits", "450"), ("$500 · 1,500 credits", "500"),
    ]
    rows = []
    for i in range(0, len(plans), 2):
        rows.append([
            InlineKeyboardButton(label, callback_data=f"plan:{amount}")
            for label, amount in plans[i:i+2]
        ])
    rows.append([InlineKeyboardButton("⬅️ Back", callback_data="back_home")])
    return InlineKeyboardMarkup(rows)


def plan_list_text():
    return """<b>FrontDoor exe CC Killer</b>
━━━━━━━━━━━━━━━━━━━━━━━
<b>SELECT A PLAN</b>

◆ $10  → 50 credits
◆ $20  → 100 credits
◆ $30  → 150 credits
◆ $40  → 200 credits
◆ $60  → unlimited
◆ $115 → unlimited
◆ $150 → unlimited
◆ $220 → unlimited
◆ $280 → unlimited
◆ $100 → 300 credits · no expiry
◆ $150 → 450 credits · no expiry
◆ $200 → 600 credits · no expiry
◆ $250 → 750 credits · no expiry
◆ $300 → 900 credits · no expiry
◆ $350 → 1,050 credits · no expiry
◆ $400 → 1,200 credits · no expiry
◆ $450 → 1,350 credits · no expiry
◆ $500 → 1,500 credits · no expiry

👇 <b>Click a plan below</b>

"""


def checkout_menu(amount):
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🇮🇳 UPI", callback_data=f"upi:{amount}"),
            InlineKeyboardButton("₿ Crypto", callback_data=f"crypto:{amount}"),
        ],
        [InlineKeyboardButton("⬅️ Choose another plan", callback_data="plans")],
    ])


def checkout_text(amount):
    return f"""<b>💳 CHECKOUT </b>
━━━━━━━━━━━━━━━━━━━━━━━
Selected plan: <b>${amount}</b>
Amount due: <b>${amount}</b>

<b>Select payment method:</b>

🇮🇳 UPI
₿ Crypto

"""


async def payment_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        plan_list_text(),
        parse_mode="HTML",
        reply_markup=plan_menu(),
    )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_data(update.effective_user.id)

    text = f"""<b>{BOT_NAME}</b>
━━━━━━━━━━━━━━━━━━━━━━━
<b>PREMIUM OPERATIONS PANEL</b>

Status: 🟢 Online
Engine: 🟢 Ready
Queue: 🟢 Ready

Use:

<code>/kill 5144750015203074|12/26|143</code>


━━━━━━━━━━━━━━━━━━━━━━━"""

    await update.message.reply_text(
        text,
        parse_mode="HTML",
        reply_markup=menu(),
    )


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        help_text(),
        parse_mode="HTML",
        reply_markup=menu(),
    )


async def plans_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        plan_list_text(),
        parse_mode="HTML",
        reply_markup=plan_menu(),
    )

async def credits_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        credits_text(update.effective_user.id),
        parse_mode="HTML",
        reply_markup=menu(),
    )


async def balance_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = user_data(update.effective_user.id)

    text = f"""<b>ACCOUNT BALANCE</b>
━━━━━━━━━━━━━━━━━━━━━━━
Credits: <b>{u["credits"]}</b>
Operations: <b>{operation_count(update.effective_user.id)}</b>
Plan: <b>STANDARD DEMO</b>
Status: 🟢 Active
━━━━━━━━━━━━━━━━━━━━━━━"""

    await update.message.reply_text(
        text,
        parse_mode="HTML",
        reply_markup=menu(),
    )


async def status_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = f"""<b>{BOT_NAME} · SYSTEM STATUS</b>
━━━━━━━━━━━━━━━━━━━━━━━
Core engine:       🟢 ONLINE
Process engine: 🟢 ONLINE
Operation queue:   🟢 READY
Payment gateway:   🔴 DISABLED
Card validation:   🔴 DISABLED
External targets:  🔴 DISABLED
Database:          🟢 LOCAL MEMORY

Mode: <b></b>
━━━━━━━━━━━━━━━━━━━━━━━"""

    await update.message.reply_text(
        text,
        parse_mode="HTML",
        reply_markup=menu(),
    )


async def history_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        history_text(update.effective_user.id),
        parse_mode="HTML",
        reply_markup=menu(),
    )


def parse__command(raw):
    """
    Only checks the visual shape required for the 
    Values are deliberately NOT validated as payment credentials.
    """
    parts = raw.split("|")

    if len(parts) != 3:
        return False

    number, expiry, cvv = parts

    # Loose visual-format checks only.
    # No Luhn/BIN/issuer/CVV validation.
    if not re.fullmatch(r"\d{13,19}", number):
        return False

    if not re.fullmatch(r"\d{2}/\d{2}", expiry):
        return False

    if not re.fullmatch(r"\d{3,4}", cvv):
        return False

    return True


def masked_target(raw):
    number, expiry, cvv = raw.split("|")

    # Only create a visual representation; don't retain the input.
    return (
        number[:6] + "*" * max(0, len(number) - 10) + number[-4:]
        + "|"
        + expiry
        + "|"
        + "*" * len(cvv)
    )


async def kill_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = user_data(update.effective_user.id)

    if not context.args:
        await update.message.reply_text(
            """<b>⚡ KILLER ENGINE</b>
━━━━━━━━━━━━━━━━━━━━━━━

Usage:

<code>/kill 5144750015203074|12/26|143</code>

Format:
<code>NUMBER|MM/YY|CVV</code>

""",
            parse_mode="HTML",
            reply_markup=menu(),
        )
        return

    raw = " ".join(context.args).strip()

    if not parse__command(raw):
        await update.message.reply_text(
            """🛑 <b>INVALID FORMAT</b>

Use:

<code>/kill 5144750015203074|12/26|143</code>

Required format:
<code>NUMBER|MM/YY|CVV</code>""",
            parse_mode="HTML",
        )
        return

    if u["credits"] < 1:
        await update.message.reply_text(
            "❌ Insufficient credits.",
            parse_mode="HTML",
        )
        return

    # Mask immediately. The original input is not stored in history.
    target = masked_target(raw)

    # Consume one local credit.
    u["credits"] -= 1
    set_credits(update.effective_user.id, u["credits"])

    operation_id = f"FDX-{random.randint(10000, 99999)}"

    message = await update.message.reply_text(
        f"""<b>⚡ {BOT_NAME} · KILLER ENGINE</b>
━━━━━━━━━━━━━━━━━━━━━━━
Target: <code>{target}</code>
Operation: <code>#{operation_id}</code>

<code>[░░░░░░░░░░] 0%</code>

Initializing engine...""",
        parse_mode="HTML",
    )

    stages = [
        (10, "Loading operation modules..."),
        (25, "Connecting to processor..."),
        (40, "Initializing authorization process..."),
        (55, "Running transaction process..."),
        (70, "Analyzing  response..."),
        (85, "Finalizing operation..."),
        (100, "Operation complete."),
    ]

    for percent, stage in stages:
        await asyncio.sleep(0.65)

        filled = percent // 10
        bar = "█" * filled + "░" * (10 - filled)

        await message.edit_text(
            f"""<b>⚡ {BOT_NAME} · KILLER ENGINE</b>
━━━━━━━━━━━━━━━━━━━━━━━
Target: <code>{target}</code>
Operation: <code>#{operation_id}</code>

<code>[{bar}] {percent}%</code>

{stage}""",
            parse_mode="HTML",
        )

    result = random.choice([
        "CARD KILLED",
        "CARD KILLED",
    ])

    now = datetime.now().strftime("%H:%M:%S")

    # History contains ONLY the generated operation ID/result/time.
    # No card number, expiry, or CVV is stored.
    add_history(update.effective_user.id, operation_id, result)

    await message.edit_text(
        f"""<b>⚡ {BOT_NAME} · OPERATION RESULT</b>
━━━━━━━━━━━━━━━━━━━━━━━
Target: <code>{target}</code>
Operation: <code>#{operation_id}</code>

STATUS: <b>{result}</b>

Credits used: <b>1</b>
Remaining: <b>{u["credits"]}</b>

━━━━━━━━━━━━━━━━━━━━━━━

No transaction was attempted.
No payment gateway was contacted.
━━━━━━━━━━━━━━━━━━━━━━━""",
        parse_mode="HTML",
        reply_markup=menu(),
    )


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query

    # IMPORTANT: callback queries use query.message, not update.message.
    await query.answer()

    uid = query.from_user.id

    if query.data == "kill":
        await query.message.reply_text(
            """<b>⚡ KILLER ENGINE</b>
━━━━━━━━━━━━━━━━━━━━━━━

Run:

<code>/kill 5144750015203074|12/26|143</code>

""",
            parse_mode="HTML",
        )

    elif query.data == "credits":
        await query.message.reply_text(
            credits_text(uid),
            parse_mode="HTML",
            reply_markup=menu(),
        )

    elif query.data == "plans":
        await query.message.reply_text(
            plans_text(),
            parse_mode="HTML",
            reply_markup=menu(),
        )

    elif query.data == "plans":
        await query.message.reply_text(
            plan_list_text(),
            parse_mode="HTML",
            reply_markup=plan_menu(),
        )

    elif query.data == "payment":
        await query.message.reply_text(
            plan_list_text(),
            parse_mode="HTML",
            reply_markup=plan_menu(),
        )

    elif query.data.startswith("paid:"):
        _, method, amount = query.data.split(":", 2)

        method_label = "UPI" if method == "upi" else "CRYPTO"
        inr = usd_to_inr(amount) if method == "upi" else None
        display_amount = (
            f"₹{inr:,}" if method == "upi"
            else f"${amount}"
        )

        verify_message = await query.message.reply_text(
            f"""<b>🔎 PAYMENT VERIFICATION </b>
━━━━━━━━━━━━━━━━━━━━━━━
Method: <b>{method_label}</b>
Amount: <b>{display_amount}</b>

<code>[░░░░░░░░░░] 0%</code>
Checking payment status...""",
            parse_mode="HTML",
        )

        stages = [
            (20, "Locating simulated payment..."),
            (45, "Checking simulated transaction ID..."),
            (70, "Confirming simulated amount..."),
            (90, "Finalizing simulated verification..."),
            (100, "Verification complete."),
        ]

        for percent, stage in stages:
            await asyncio.sleep(0.75)
            filled = percent // 10
            bar = "█" * filled + "░" * (10 - filled)

            await verify_message.edit_text(
                f"""<b>🔎 PAYMENT VERIFICATION </b>
━━━━━━━━━━━━━━━━━━━━━━━
Method: <b>{method_label}</b>
Amount: <b>${amount}</b>

<code>[{bar}] {percent}%</code>
{stage}""",
                parse_mode="HTML",
            )

        # No real payment is checked. Credits are granted purely by the
        # local process after the fake verification sequence.
        u = user_data(uid)

        try:
            credit_amount = int(amount)
        except ValueError:
            credit_amount = 0

        #nstration-only credit mapping.
        credit_map = {
            10: 50, 20: 100, 30: 150, 40: 200,
            60: 999999, 115: 999999, 150: 999999,
            220: 999999, 280: 999999,
            100: 300, 200: 600, 250: 750,
            300: 900, 350: 1050, 400: 1200,
            450: 1350, 500: 1500,
        }

        added = credit_map.get(credit_amount, 0)

        # Add the purchased plan to this exact Telegram user's
        # existing persistent balance.
        if added >= 999999:
            new_credits = 999999
            balance_text = "UNLIMITED"
            added_text = "UNLIMITED"
        else:
            new_credits = u["credits"] + added
            balance_text = str(new_credits)
            added_text = str(added)

        set_credits(uid, new_credits)


        await verify_message.edit_text(
            f"""<b>✅ PAYMENT VERIFIED · </b>
━━━━━━━━━━━━━━━━━━━━━━━
Method: <b>{method_label}</b>
Amount: <b>${amount}</b>

Payment status: <b>PAID</b>
Credits added: <b>{added_text}</b>
New balance: <b>{balance_text}</b>

━━━━━━━━━━━━━━━━━━━━━━━

━━━━━━━━━━━━━━━━━━━━━━━""",
            parse_mode="HTML",
            reply_markup=menu(),
        )

    elif query.data.startswith("plan:"):
        amount = query.data.split(":", 1)[1]
        await query.message.reply_text(
            checkout_text(amount),
            parse_mode="HTML",
            reply_markup=checkout_menu(amount),
        )

    elif query.data.startswith("upi:"):
        amount = query.data.split(":", 1)[1]
        inr = usd_to_inr(amount)
        await query.message.reply_text(
            f"""<b>🇮🇳 UPI CHECKOUT </b>
━━━━━━━━━━━━━━━━━━━━━━━
Selected plan: <b>${amount}</b>
Amount due: <b>₹{inr:,}</b>

Conversion Rate:
<b>$1 = ₹{DEMO_USD_TO_INR}</b>

UPI ID:
<code>extrafrontdron@fam</code>

Payment status: 🟡 Waiting

When starting the payment process, press <b>PAID</b>
after making the payment.""",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("✅ PAID ", callback_data=f"paid:upi:{amount}")],
                [InlineKeyboardButton("⬅️ Back", callback_data=f"plan:{amount}")],
            ]),
        )

    elif query.data.startswith("crypto:"):
        amount = query.data.split(":", 1)[1]
        await query.message.reply_text(
            f"""<b>₿ CRYPTO CHECKOUT </b>
━━━━━━━━━━━━━━━━━━━━━━━
Selected plan: <b>${amount}</b>
Amount: <b>${amount}</b>

Wallet:

BTC (BSC / BEP-20) & USDT (BSC / BEP-20) : <code> 0xd0c3da6d5a0132d2369f47e93a848c1e97cb0860
</code>

LTC : <code> LQCSf18wZELNRLGFaaYnRMrm1WLYZbW54W </code>

Payment status: 🟡 Waiting

When starting the payment process, press <b>PAID</b>
after making the payment.""",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("✅ PAID ", callback_data=f"paid:crypto:{amount}")],
                [InlineKeyboardButton("⬅️ Back", callback_data=f"plan:{amount}")],
            ]),
        )

    elif query.data == "back_home":
        await query.message.reply_text(
        """<b>FDexeCCkiller</b>
━━━━━━━━━━━━━━━━━━━━━━━
<b>PREMIUM OPERATIONS PANEL</b>

Status: 🟢 Online
Engine: 🟢 Ready
Queue: 🟢 Ready

Use /kill to start an operation.
━━━━━━━━━━━━━━━━━━━━━━━""",
        parse_mode="HTML",
        reply_markup=menu(),
    )

    elif query.data == "history":
        await query.message.reply_text(
            history_text(uid),
            parse_mode="HTML",
            reply_markup=menu(),
        )

    elif query.data == "help":
        await query.message.reply_text(
            help_text(),
            parse_mode="HTML",
            reply_markup=menu(),
        )

    elif query.data == "payment":
        await query.message.reply_text(
            payment_text(),
            parse_mode="HTML",
            reply_markup=payment_menu(),
        )

    elif query.data == "pay_upi":
        await query.message.reply_text(
            upi__text(),
            parse_mode="HTML",
            reply_markup=payment_menu(),
        )

    elif query.data == "pay_crypto":
        await query.message.reply_text(
            crypto__text(),
            parse_mode="HTML",
            reply_markup=payment_menu(),
        )

    elif query.data == "back_home":
        await query.message.reply_text(
            welcome_text(),
            parse_mode="HTML",
            reply_markup=menu(),
        )

    elif query.data == "about":
        await query.message.reply_text(
            about_text(),
            parse_mode="HTML",
            reply_markup=menu(),
        )


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    print(f"Update error: {context.error!r}")


def main():
    token = os.getenv("BOT_TOKEN")

    if not token:
        raise RuntimeError(
            "BOT_TOKEN environment variable is missing."
        )

    app = Application.builder().token(token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("plans", plans_cmd))
    app.add_handler(CommandHandler("credits", credits_cmd))
    app.add_handler(CommandHandler("balance", balance_cmd))
    app.add_handler(CommandHandler("status", status_cmd))
    app.add_handler(CommandHandler("history", history_cmd))
    app.add_handler(CommandHandler("kill", kill_cmd))
    app.add_handler(CommandHandler("payment", payment_cmd))
    app.add_handler(CommandHandler("payment", payment_cmd))

    app.add_handler(CallbackQueryHandler(button_handler))

    app.add_error_handler(error_handler)

    db().close()
    print(f"{BOT_NAME} is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
