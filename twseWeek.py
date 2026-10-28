from datetime import datetime, timezone, timedelta
import requests
import pandas as pd

def get_taipei_today() -> str:
    tz_taipei = timezone(timedelta(hours=8))
    return datetime.now(tz_taipei).strftime("%Y%m%d")

def fetch_weekly_chip(date_str: str = None) -> pd.DataFrame:
    """
    抓取證交所三大法人買賣超【週報】(TWT54U)
    傳入當週任何一天的日期，證交所會回傳該週截至該日的累計買賣超。
    """
    if not date_str:
        date_str = get_taipei_today()

    url = "https://www.twse.com.tw/rwd/zh/fund/TWT54U"
    params = {
        "date": date_str,
        "response": "json"
    }
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    try:
        resp = requests.get(url, params=params, headers=headers, timeout=15)
        resp.raise_for_status()
        data = resp.json()
    except Exception as e:
        print(f"❌ 連線失敗: {e}")
        return pd.DataFrame()

    if data.get("stat") != "OK":
        print(f"⚠️ 查無週報資料: {data.get('stat')}")
        return pd.DataFrame()

    fields = data.get("fields", [])
    rows = data.get("data", [])

    if not fields or not rows:
        return pd.DataFrame()

    df = pd.DataFrame(rows, columns=fields)
    # 取出證交所標題上的週區間 (例如 "113年10月21日至113年10月25日")
    title = data.get("title", f"{date_str} 當週")
    df["title_week"] = title
    return df