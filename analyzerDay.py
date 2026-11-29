import pandas as pd

def clean_and_normalize(df: pd.DataFrame) -> pd.DataFrame:
    """清理欄位與轉換為張數"""
    # 尋找關鍵欄位名稱
    cols = df.columns
    code_col = [c for c in cols if "證券代號" in c][0]
    name_col = [c for c in cols if "證券名稱" in c][0]
    foreign_col = [c for c in cols if "外陸資買賣超股數(不含外資自營商)" in c or "外陸資買賣超" in c][0]
    trust_col = [c for c in cols if "投信買賣超" in c][0]
    total_col = [c for c in cols if "三大法人買賣超" in c][0]

    # 選取並重新命名欄位
    df_clean = df[[code_col, name_col, foreign_col, trust_col, total_col]].copy()
    df_clean.columns = ["code", "name", "foreign", "trust", "total"]

    # 排除空格與代號過濾：只保留 4 位數純個股（排除 00 開頭 ETF 及特別股）
    df_clean["code"] = df_clean["code"].astype(str).str.strip()
    df_clean["name"] = df_clean["name"].astype(str).str.strip()
    df_clean = df_clean[
        (df_clean["code"].str.len() == 4) & 
        (df_clean["code"].str.isdigit()) & 
        (~df_clean["code"].str.startswith("00"))
    ]

    # 清理逗號轉為張數 (除以 1000)
    for col in ["foreign", "trust", "total"]:
        df_clean[col] = (
            df_clean[col].astype(str).str.replace(",", "").astype(int) // 1000
        )

    return df_clean

def analyze_t86(df: pd.DataFrame) -> str:
    """分析買賣超並排版成 HTML 訊息"""
    if df.empty:
        return "⚠️ 今日無交易數據或非開盤日。"

    date_str = df["date"].iloc[0]
    data = clean_and_normalize(df)

    # 1. 外資 Top 5 買賣超
    foreign_buy = data.sort_values(by="foreign", ascending=False).head(5)
    foreign_sell = data.sort_values(by="foreign", ascending=True).head(5)

    # 2. 投信 Top 5 買賣超
    trust_buy = data.sort_values(by="trust", ascending=False).head(5)
    trust_sell = data.sort_values(by="trust", ascending=True).head(5)

    # 3. 外資與投信「同步同買」個股
    sync_buy = data[(data["foreign"] > 0) & (data["trust"] > 0)].sort_values(
        by="trust", ascending=False
    ).head(5)

    # 組裝訊息 (使用 HTML 格式，避免 Markdown 特殊符號報錯)
    lines = [
        f"📊 <b>【台股三大法人籌碼日報】</b> ({date_str})",
        "─────────────────────",
        "🟢 <b>外資買超 Top 5：</b>"
    ]
    for _, r in foreign_buy.iterrows():
        lines.append(f"• <code>{r['code']}</code> {r['name']}: +{r['foreign']:,} 張")

    lines.append("\n🔴 <b>外資賣超 Top 5：</b>")
    for _, r in foreign_sell.iterrows():
        lines.append(f"• <code>{r['code']}</code> {r['name']}: {abs(r['foreign']):,} 張")

    lines.append("\n🟢 <b>投信買超 Top 5：</b>")
    for _, r in trust_buy.iterrows():
        lines.append(f"• <code>{r['code']}</code> {r['name']}: +{r['trust']:,} 張")

    lines.append("\n🔴 <b>投信賣超 Top 5：</b>")
    for _, r in trust_sell.iterrows():
        lines.append(f"• <code>{r['code']}</code> {r['name']}: {abs(r['trust']):,} 張")

    if not sync_buy.empty:
        lines.append("\n⭐ <b>外資+投信 聯手買超：</b>")
        for _, r in sync_buy.iterrows():
            lines.append(f"• <code>{r['code']}</code> {r['name']} (外: +{r['foreign']:,} / 投: +{r['trust']:,})")

    return "\n".join(lines)