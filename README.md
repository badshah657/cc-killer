# FDexeCCkiller v10

Final polished cybersecurity-awareness build.

## UI

The normal interface does not display the word `DEMO`.

The only explicit disclosure is available through:

```text
ℹ️ ABOUT
```

The About page explains that the project is a cybersecurity-awareness demonstration and that no real payment/card processing occurs.

## Features

- Persistent SQLite accounts
- Separate balance per Telegram ID
- New users start at 0 credits
- Plan selection
- Persistent credit grants after the local payment-flow exercise
- UPI checkout with fixed ₹96/$1 display rate
- Crypto checkout
- Payment-status flow
- Verification animation
- Persistent operation history
- `/kill` training operation
- `/credits`
- `/balance`
- `/plans`
- `/payment`
- `/history`
- `/status`
- `/help`
- `/about`

## Database

The bot creates:

```text
fdexecckiller.db
```

Keep this file to preserve accounts and balances.

If you want to reset all existing accounts once, stop the bot and delete the database before starting v10.

## Run

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:BOT_TOKEN="YOUR_BOT_TOKEN"
.venv\Scripts\python.exe bot.py
```

The project remains a cybersecurity-awareness demonstration and does not perform real card or payment processing.
