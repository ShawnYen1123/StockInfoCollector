import pandas as pd

def clean_and_normalize(df: pd.DataFrame) -> pd.DataFrame:
    cols = df.columns
    code_col = [c for c in cols if "證券代號" in c][0]
    name_col = [c for c in cols if "證券名稱" in c][0]
    foreign_col = [c for c in cols if "外陸資買賣超" in c][0]
    trust_col = [c for c in cols if "投信買賣超" in c][0]
    total_col = [c for c in cols if "三大法人買賣超" in c][0]

    df_clean = df[[code_col, name_col, foreign_col, trust_col, total_col]].copy()
    df_clean.columns = ["code", "name", "foreign", "trust", "total"]

    # 排除 00 開頭 ETF 及權證，只保留 4 碼純個股
    df_clean["code"] = df_clean["code"].astype(str).str.strip()
    df_clean["name"] = df_clean["name"].astype(str).str.strip()
    df_clean = df_clean[
        (df_clean["code"].str.len() == 4) & 
        (df_clean["code"].str.isdigit()) & 
        (~df_clean["code"].str.startswith("00"))
    ]

    # 清除逗號轉為張數 (除以 1000)
    for col in ["foreign", "trust", "total"]:
        df_clean[col] = (
            df_clean[col].astype(str).str.replace(",", "").astype(int) // 1000
        )

    return df_clean

def analyze_weekly_selling(df: pd.DataFrame) -> str:
    """產出週賣超重點報告"""
    if df.empty:
        return "⚠️ 本週無交易數據或未發布。"

    title_week = df["title_week"].iloc[0]
    data = clean_and_normalize(df)

    # 1. 外資週賣超 Top 10 (數值由小到大排，負得越多在越前面)
    foreign_sell = data.sort_values(by="foreign", ascending=True).head(10)

    # 2. 投信週賣超 Top 10
    trust_sell = data.sort_values(by="trust", ascending=True).head(10)

    # 3. 外資與投信「同步週賣超」重災區
    sync_sell = data[(data["foreign"] < 0) & (data["trust"] < 0)].sort_values(
        by="total", ascending=True
    ).head(10)

    lines = [
        f"🚨 <b>【台股法人【週賣超】警示週報】</b>",
        f"📅 統計區間: {title_week}",
        "─────────────────────",
        "🩸 <b>外資週賣超 Top 10：</b>"
    ]
    for _, r in foreign_sell.iterrows():
        lines.append(f"• <code>{r['code']}</code> {r['name']}: {r['foreign']:,} 張")

    lines.append("\n🩸 <b>投信週賣超 Top 10：</b>")
    for _, r in trust_sell.iterrows():
        lines.append(f"• <code>{r['code']}</code> {r['name']}: {r['trust']:,} 張")

    if not sync_sell.empty:
        lines.append("\n⚠️ <b>雙法人聯手提款 (外資+投信同步賣)：</b>")
        for _, r in sync_sell.iterrows():
            lines.append(f"• <code>{r['code']}</code> {r['name']} (外: {r['foreign']:,} / 投: {r['trust']:,} / 合計: {r['total']:,} 張)")

    return "\n".join(lines)