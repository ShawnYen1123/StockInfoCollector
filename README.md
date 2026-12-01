# StockInfoCollector

自動抓取臺灣證券交易所（TWSE）三大法人買賣超資料，整理成個股籌碼排行，並透過 Telegram 傳送日報與週報。

## 功能

- **法人籌碼日報**：列出外資與投信買超、賣超排行各 Top 5，以及外資與投信同步買超個股。
- **法人週賣超報告**：列出外資與投信週賣超 Top 10，以及外資與投信同步賣超個股。
- **Gemini 報告摘要**：設定 Gemini API key 後，為日報與週報附上繁體中文摘要；未設定或 API 暫時失敗時，仍會傳送原報告。
- **Telegram 推播**：以 HTML 格式將整理後的報告傳送至指定聊天對象。
- **個股篩選與單位轉換**：保留四位數純數字股票代號，並將股數換算為張數（1 張 = 1,000 股）。

## 專案檔案

| 檔案 | 說明 |
| --- | --- |
| `mainDay.py` | 執行法人籌碼日報流程 |
| `mainWeek.py` | 執行法人週賣超報告流程 |
| `twseDay.py` | 抓取 TWSE T86 三大法人買賣超日報 |
| `twseWeek.py` | 抓取 TWSE TWT54U 三大法人買賣超週報 |
| `analyzerDay.py` | 清理日報資料並產生分析訊息 |
| `analyzerWeek.py` | 清理週報資料並產生分析訊息 |
| `gemini_summary.py` | 呼叫 Gemini 為日報與週報產生摘要 |
| `notifier.py` | 將報告傳送至 Telegram |
| `requirements.txt` | Python 套件清單 |
| `.github/workflows/daily-report.yml` | GitHub Actions 日報 workflow |
| `.github/workflows/weekly-report.yml` | GitHub Actions 週報 workflow |

## 環境需求

- Python
- Telegram Bot Token
- Telegram Chat ID
- Gemini API key（選用；免費方案可能會使用提交內容改善 Google 產品）

## 安裝

在專案目錄中建立並啟用虛擬環境：

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Telegram 設定

本機執行時，可在專案根目錄建立 `.env` 檔案：

```env
TELEGRAM_BOT_TOKEN=你的_Telegram_Bot_Token
TELEGRAM_CHAT_ID=你的_Telegram_Chat_ID
GEMINI_API_KEY=你的_Gemini_API_Key
# 選用；預設使用 gemini-3.5-flash-lite
GEMINI_MODEL=gemini-3.5-flash-lite
```

請勿將 `.env` 或真實憑證提交至 Git；`.env` 已列入 `.gitignore`。
Gemini API key 可在 [Google AI Studio](https://aistudio.google.com/apikey) 建立。免費方案有用量限制，且提交內容可能用於改善 Google 產品；請勿傳送機密資料。

## 本機執行

執行法人籌碼日報：

```powershell
python mainDay.py
```

執行法人週賣超報告：

```powershell
python mainWeek.py
```

## 使用 GitHub Actions 與 cron.org

專案提供兩個透過 `workflow_dispatch` 啟動的 GitHub Actions workflow。排程由 cron.org 負責，GitHub Actions 不會自行定時執行。

執行日報 workflow 時，可在 **Run workflow** 表單填入 `report_date`（`YYYYMMDD`，例如 `20261127`）測試指定交易日；留空則使用台灣當日日期。請選擇證交所有資料的開市日，假日或尚未公布資料的日期不會產生日報。

### 1. 推送 workflow 到 GitHub

將專案及 `.github/workflows/daily-report.yml`、`.github/workflows/weekly-report.yml` 推送到 GitHub repository 的預設分支（以下範例使用 `main`）。在 GitHub 上確認 Actions 已啟用。

### 2. 設定 Telegram Secrets

在 GitHub repository 開啟 **Settings → Secrets and variables → Actions → New repository secret**，新增以下 secrets：

- `TELEGRAM_BOT_TOKEN`：Telegram Bot Token
- `TELEGRAM_CHAT_ID`：接收報告的 Chat ID
- `GEMINI_API_KEY`：Gemini API key（選用；未設定時仍會推送不含 AI 摘要的報告）

Workflow 會將 Secrets 傳給程式，不需要在 GitHub Actions 使用 `.env` 檔案。

### 3. 建立 GitHub API Token

在 GitHub 建立一個 fine-grained personal access token，僅授權此 repository，並給予 **Actions: Read and write** 權限。此 token 用來讓 cron.org 呼叫 workflow dispatch API；請妥善保管並定期輪替。

### 4. 在 cron.org 建立日報排程

新增一個 HTTP(S) 工作，設定：

- **排程時區**：`Asia/Taipei`
- **Cron expression**：`20 20 * * *`（每天 20:20）
- **Method**：`POST`
- **URL**：`https://api.github.com/repos/OWNER/REPO/actions/workflows/daily-report.yml/dispatches`
- **Headers**：
  - `Accept: application/vnd.github+json`
  - **Authorization**：選擇 Bearer 認證方式，並在憑證欄位填入 GitHub Token。
  - `X-GitHub-Api-Version: 2022-11-28`
  - `Content-Type: application/json`
- **Request body**：

```json
{"ref":"main"}
```

將 `OWNER/REPO` 替換為你的 GitHub 帳號或組織名稱與 repository 名稱。

### 5. 建立週報排程

再新增一個 HTTP(S) 工作，使用以下設定：

- **排程時區**：`Asia/Taipei`
- **Cron expression**：`20 9 * * 6`（每週六 09:20）
- **Method**：`POST`
- **URL**：`https://api.github.com/repos/OWNER/REPO/actions/workflows/weekly-report.yml/dispatches`
- **Headers 與 Request body**：與日報相同

cron.org 的 HTTP header 設定欄位請用來保存 GitHub Token；不要把 Token 放在 URL、Request body 或 repository 檔案中。

### 6. 測試 workflow

在 GitHub repository 開啟 **Actions**，分別選擇日報與週報 workflow，使用 **Run workflow** 手動執行。確認工作成功且 Telegram 收到訊息後，再測試或啟用 cron.org 排程。非交易日或證交所尚未發布資料時，程式會依現有邏輯停止，不推送報告。

### 401 Unauthorized 排錯

若 cron.org 測試畫面顯示 `401 Unauthorized`，表示請求已送到 GitHub，但 Authorization 認證資訊遺失或無效：

1. 確認 cron.org 的 Authorization 設定。若使用 Bearer 認證欄位，只填 GitHub Token；若手動填寫 Header，值需為 `Bearer <GitHub Token>`。
2. 確認不要填成 `Bearer Bearer <Token>`，也不要在 Token 前後留下空白或換行。
3. 確認 token 未過期，且對此 repository 有存取權；fine-grained PAT 需授予 **Actions: Read and write** 權限。
4. 確認 Request URL 的 `OWNER/REPO` 是正確的 repository，Request body 使用 `{"ref":"main"}`。
5. 如仍出現 401，重新建立 token 並更新 cron.org 的憑證欄位。

GitHub API 無認證時預期會回傳 401；這不代表 workflow 本身損壞。workflow 已確認為 active，並可透過 GitHub Actions 頁面的 **Run workflow** 直接測試。

## 資料來源

- 日報：TWSE T86 三大法人買賣超日報
- 週報：TWSE TWT54U 三大法人買賣超週報