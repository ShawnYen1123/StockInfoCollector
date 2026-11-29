import os

from twseDay import fetch_t86
from analyzerDay import analyze_t86
from gemini_summary import append_gemini_summary
from notifier import send_telegram

def main():
    print("🚀 [Step 1] 抓取證交所 T86 資料中...")
    report_date = os.getenv("REPORT_DATE") or None
    raw_df = fetch_t86(report_date)

    if raw_df.empty:
        print("ℹ️ 無交易資料，終止任務。")
        return

    print("🔍 [Step 2] 分析籌碼指標...")
    report_message = append_gemini_summary(analyze_t86(raw_df))

    print("📢 [Step 3] 推播到 Telegram...")
    send_telegram(report_message)
    print("🏁 全部流程執行完畢！")

if __name__ == "__main__":
    main()