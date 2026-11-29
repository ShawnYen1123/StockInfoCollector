import requests
import pandas as pd

def fetch_weekly_chip() -> pd.DataFrame:
    """
    抓取證交所三大法人買賣超【週報】(TWT54U) 最新可用資料。
    """
    url = "https://www.twse.com.tw/rwd/zh/fund/TWT54U"
    params = {
        "selectType": "ALLBUT0999",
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
    title = data.get("title", f"{data.get('date', '本週')} 當週")
    df["title_week"] = title
    return df