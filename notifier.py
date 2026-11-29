import os
import requests
from dotenv import load_dotenv  # 新增這行

load_dotenv()  # 新增這行，讓程式自動載入本地的 .env 檔案

def send_telegram(message: str) -> bool:
    """發送 HTML 格式訊息到指定的 Telegram Chat"""
    bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")

    if not bot_token or not chat_id:
        print("❌ 錯誤：未設定 TELEGRAM_BOT_TOKEN 或 TELEGRAM_CHAT_ID 環境變數")
        return False

    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": message,
        "parse_mode": "HTML"
    }

    try:
        resp = requests.post(url, json=payload, timeout=10)
        resp.raise_for_status()
        print("✅ Telegram 訊息推播成功！")
        return True
    except requests.exceptions.RequestException as exc:
        status_code = exc.response.status_code if exc.response is not None else "未取得"
        print(
            "❌ Telegram 發送失敗"
            f"（{type(exc).__name__}，HTTP {status_code}）。"
        )
        return False
