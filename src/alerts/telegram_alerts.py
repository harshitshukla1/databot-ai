import requests
from src.config import config

def send_message(text: str):
    url = f"https://api.telegram.org/bot{config.TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": config.TELEGRAM_CHAT_ID,
        "text": text,
        "parse_mode": "Markdown"
    }
    r = requests.post(url, json=payload)
    return r.json()

def send_alert(title: str, message: str, severity: str = "INFO"):
    icons = {"INFO": "ℹ️", "WARNING": "⚠️", "ERROR": "🚨", "SUCCESS": "✅"}
    icon = icons.get(severity, "ℹ️")
    text = f"{icon} *{title}*\n\n{message}"
    return send_message(text)

def send_schema_approval_request(table: str, column: str, change: str, run_id: str):
    text = f"""🔄 *Schema Change Detected!*

📋 *Table:* `{table}`
📝 *Column:* `{column}`
🔧 *Change:* `{change}`
🆔 *ID:* `{run_id}`

Reply with:
✅ /approve_{run_id}
❌ /reject_{run_id}"""
    return send_message(text)
