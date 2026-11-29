import html
import pandas as pd


def pick_col(columns, keyword, exclude=()):
    """找到包含 keyword 且不包含排除字詞的欄位。"""
    matches = [
        c for c in columns
        if keyword in str(c) and not any(x in str(c) for x in exclude)
    ]
    if not matches:
        raise ValueError(f"找不到欄位：{keyword}")
    return matches[0]


def to_number(series):
    """處理逗號、空值及非數字內容。"""
    return pd.to_numeric(
        series.astype(str).str.replace(",", "", regex=False).str.strip(),
        errors="coerce"
    ).fillna(0)


def clean_and_normalize(df: pd.DataFrame) -> pd.DataFrame:
    cols = df.columns

    code_col = pick_col(cols, "證券代號")
    name_col = pick_col(cols, "證券名稱")
    foreign_col = pick_col(cols, "外陸資買賣超股數")
    trust_col = pick_col(cols, "投信買賣超股數")
    total_col = pick_col(cols, "三大法人買賣超股數")

    # 避免誤抓「自行買賣」或「避險」的子欄位
    dealer_col = pick_col(
        cols,
        "自營商買賣超股數",
        exclude=("自行買賣", "避險")
    )

    out = df[[code_col, name_col, foreign_col, trust_col, dealer_col, total_col]].copy()
    out.columns = ["code", "name", "foreign", "trust", "dealer", "total"]

    out["code"] = out["code"].astype(str).str.strip()
    out["name"] = out["name"].astype(str).str.strip()

    # 沿用原本條件；若要涵蓋其他代號格式，建議改用商品類別資料篩選
    out = out[
        out["code"].str.fullmatch(r"\d{4}", na=False)
        & ~out["code"].str.startswith("00")
    ].copy()

    # API 數字單位為股；轉成張，保留小數以免負數被向下取整
    for col in ["foreign", "trust", "dealer", "total"]:
        out[col] = to_number(out[col]) / 1000

    return out


def format_lots(value):
    """格式化張數：整數不顯示小數，非整數顯示一位小數。"""
    value = float(value)
    return f"{value:,.0f}" if value.is_integer() else f"{value:,.1f}"


def analyze_weekly_selling(df: pd.DataFrame, top_n: int = 10) -> str:
    if df.empty:
        return "⚠️ 本週無交易數據或未發布。"

    title_week = (
        str(df["title_week"].iloc[0])
        if "title_week" in df.columns
        else "週報日期未提供"
    )

    data = clean_and_normalize(df)
    if data.empty:
        return "⚠️ 清理後沒有符合篩選條件的資料。"

    foreign = data["foreign"]
    trust = data["trust"]
    dealer = data["dealer"]
    total = data["total"]

    # 市場廣度：以三大法人合計的正負家數統計
    sell_count = int((total < 0).sum())
    buy_count = int((total > 0).sum())
    flat_count = int((total == 0).sum())

    # 各分類排行
    foreign_sell = data[data["foreign"] < 0].nsmallest(top_n, "foreign")
    trust_sell = data[data["trust"] < 0].nsmallest(top_n, "trust")
    total_sell = data[data["total"] < 0].nsmallest(top_n, "total")
    total_buy = data[data["total"] > 0].nlargest(top_n, "total")

    # 外資、投信都賣超
    foreign_trust_sell = data[(foreign < 0) & (trust < 0)].nsmallest(top_n, "total")

    # 外資、投信、自營商三方都賣超
    all_three_sell = data[
        (foreign < 0) & (trust < 0) & (dealer < 0)
    ].nsmallest(top_n, "total")

    # 外資與投信方向相反
    split_view = data[
        ((foreign < 0) & (trust > 0)) | ((foreign > 0) & (trust < 0))
    ].copy()
    split_view["disagreement"] = (foreign - trust).abs()
    split_view = split_view.nlargest(top_n, "disagreement")

    def render_rows(frame, value_cols, absolute=False):
        if frame.empty:
            return ["• 無符合標的"]
        lines = []
        for _, row in frame.iterrows():
            code = html.escape(str(row["code"]))
            name = html.escape(str(row["name"]))
            details = " / ".join(
                f"{label} {format_lots(abs(row[col]) if absolute else row[col])} 張"
                for label, col in value_cols
            )
            lines.append(f"• <code>{code}</code> {name}：{details}")
        return lines

    lines = [
        "📊 <b>【台股法人週報觀察】</b>",
        f"📅 統計區間：{html.escape(title_week)}",
        "─────────────────────",
        f"市場廣度（三大法人合計）：買超 {buy_count} 檔／賣超 {sell_count} 檔／持平 {flat_count} 檔",
        "",
        "🩸 <b>三大法人合計賣超 Top：</b>",
        *render_rows(total_sell, [("合計", "total")], absolute=True),
        "",
        "🟢 <b>三大法人合計買超 Top：</b>",
        *render_rows(total_buy, [("合計", "total")]),
        "",
        "🌍 <b>外資賣超 Top：</b>",
        *render_rows(foreign_sell, [("外資", "foreign")], absolute=True),
        "",
        "🏦 <b>投信賣超 Top：</b>",
        *render_rows(trust_sell, [("投信", "trust")], absolute=True),
        "",
        "⚠️ <b>外資與投信同步賣超：</b>",
        *render_rows(
            foreign_trust_sell,
            [("外資", "foreign"), ("投信", "trust"), ("合計", "total")]
        ),
        "",
        "🚨 <b>外資、投信、自營商三方同步賣超：</b>",
        *render_rows(
            all_three_sell,
            [
                ("外資", "foreign"),
                ("投信", "trust"),
                ("自營商", "dealer"),
                ("合計", "total"),
            ]
        ),
        "",
        "↔️ <b>外資與投信方向相反（分歧觀察）：</b>",
        *render_rows(
            split_view,
            [("外資", "foreign"), ("投信", "trust"), ("合計", "total")]
        ),
    ]

    lines.extend([
        "",
        "ℹ️ 法人週買賣超是單週籌碼資料，不代表未來股價方向；"
        "建議再搭配成交量、股價趨勢、估值與公司基本面判讀。"
    ])

    return "\n".join(lines)
