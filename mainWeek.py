from twseWeek import fetch_weekly_chip
from analyzerWeek import analyze_weekly_selling
from gemini_summary import append_gemini_summary
from notifier import send_telegram

def main():
    print("🚀 抓取本週法人【週報】數據中...")
    raw_df = fetch_weekly_chip()

    if raw_df.empty:
        print("ℹ️ 查無資料，終止任務。")
        return

    print("🔍 分析本週賣超排行榜...")
    report_message = append_gemini_summary(analyze_weekly_selling(raw_df))

    print("📢 發送 Telegram 每週賣超通報...")
    send_telegram(report_message)
    print("🏁 週報推播完成！")

if __name__ == "__main__":
    main()