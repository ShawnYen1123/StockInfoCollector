from datetime import datetime, timezone, timedelta
import re
import requests
import pandas as pd

def get_taipei_today() -> str:
    """取得台灣當前日期的 YYYYMMDD 字串"""
    tz_taipei = timezone(timedelta(hours=8))
    return datetime.now(tz_taipei).strftime("%Y%m%d")

def fetch_t86(date_str: str | None = None) -> pd.DataFrame:
    """
    抓取證交所 T86 三大法人買賣超日報
    :param date_str: 格式為 YYYYMMDD，若無則預設為今天
    """
    if not date_str:
        date_str = get_taipei_today()
    else:
        date_str = date_str.strip()

    if not re.fullmatch(r"\d{8}", date_str):
        raise ValueError("日期格式錯誤，請使用 YYYYMMDD，例如 20261127。")
    try:
        datetime.strptime(date_str, "%Y%m%d")
    except ValueError as exc:
        raise ValueError("日期無效，請輸入有效的 YYYYMMDD 日期。") from exc

    url = "https://www.twse.com.tw/rwd/zh/fund/T86"
    params = {
        "date": date_str,
        "selectType": "ALLBUT0999",  # 排除權證與牛熊證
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
        print(f"❌ 網路連線或請求失敗: {e}")
        return pd.DataFrame()

    # 檢查證交所狀態
    if data.get("stat") != "OK":
        print(f"⚠️ 證交所查無資料或非開盤日: {data.get('stat')}")
        return pd.DataFrame()

    fields = data.get("fields", [])
    rows = data.get("data", [])

    if not fields or not rows:
        return pd.DataFrame()

    df = pd.DataFrame(rows, columns=fields)
    df["date"] = date_str
    return df

if __name__ == "__main__":
    # 本機測試除錯用
    df = fetch_t86()
    print(f"抓取成功，共 {len(df)} 筆個股資料")
    print(df.head(3))