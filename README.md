# Antigravity Documentation Crawler (繁體中文文件計畫)

這是一個基於 Python 的工具，專為抓取與處理 Google Antigravity 官方文件而設計。本專案使用 Playwright 處理動態渲染頁面 (CSR)，並利用 BeautifulSoup 與 Markdownify 將內容提取、清理並轉換為 Markdown 格式，以便進行繁體中文翻譯與離線閱讀。

## 功能特色 (Features)

### 爬蟲功能 (Crawling)
- **支援動態渲染**：使用 Playwright 模擬瀏覽器行為，解決網站採用 CSR (Client-Side Rendering) 導致傳統爬蟲無法抓取內容的問題。
- **動態連結提取**：直接從渲染後的頁面導覽列 (Navigation Bar) 提取所有文件連結，不依賴可能不完整的 Sitemap。
- **自動化導航**：模擬真實使用者行為，自動遍歷所有文件頁面。

### 內容處理 (Content Processing)
- **格式轉換**：將 HTML 內容自動轉換為乾淨的 Markdown 格式。
- **內容清理**：自動移除導覽列、頁尾、腳本與樣式標籤，僅保留核心文件內容。
- **保留原始資訊**：每個轉檔後的文件均附帶原始 URL 來源與標題。

### 輸出管理 (Output Organization)
- **個別檔案**：為每個文件頁面生成獨立的 Markdown 檔案。
- **彙整文件**：自動生成一份包含所有章節的單一 Markdown 檔案 (`all_docs_*.md`)，方便搜尋與閱讀。
- **時間戳記**：所有輸出檔案均包含生成時間戳記，避免版本混淆。

## 環境設定 (Setup)

本專案使用 `uv` 進行套件管理與虛擬環境配置，確保環境乾淨且效能優異。

1. **複製專案**：
   ```bash
   git clone https://github.com/yizaiwu/Antigravity-Chinese-Docs.git
   cd Antigravity-Chinese-Docs
   ```

2. **安裝依賴** (使用 uv)：
   ```bash
   # 這將自動建立 .venv 並安裝所有必要套件 (playwright, beautifulsoup4, markdownify 等)
   uv sync
   ```

3. **安裝瀏覽器核心**：
   ```bash
   uv run playwright install chromium
   ```

## 使用方法 (Usage)

執行爬蟲程式以抓取最新文件：

```bash
uv run python src/crawler.py
```

程式將執行以下動作：
1. 啟動 Headless Chromium 瀏覽器。
2. 前往文件入口頁面，解析側邊導覽列的所有連結。
3. 依序抓取每個頁面，等待內容渲染完成。
4. 將內容轉換為 Markdown 並儲存至 `antigravity_docs/` 目錄。

## 輸出結構 (Output Structure)

```text
antigravity_docs/
├── all_docs_{timestamp}.md     # 所有文件的彙整檔 (Combined documentation)
├── {page_name}_{timestamp}.md  # 個別頁面 (Individual pages)
└── ...
```

## 客製化與擴充 (Customization)

主要邏輯位於 `src/crawler.py`：
- `AntigravityDocsCrawler` 類別：控制爬蟲行為。
- `get_urls_from_navigation` 方法：定義如何從頁面中提取連結。
- `crawl` 方法：定義單頁抓取邏輯與清理規則。

## 錯誤處理 (Error Handling)

- 爬蟲具備自動 retry 機制，若頁面載入逾時會嘗試備用抓取策略。
- 完整顯示成功與失敗的頁面數量統計。

## 更新日誌 (Changelog)

- 2025-12-09: 初始版本

## Vibe Coding 提示詞

請參考以下「PineScript V6 Documentation Crawler」的程式碼，寫一個「Google Antigravity Documentation」一樣的的網站爬蟲程式，將所有「Google Antigravity Documentation」的文章全部下載下來並轉成Markdown Code。

PineScript V6 Documentation Crawler
https://github.com/FaustoS88/PinescriptV6-docs-crawler

Google Antigravity Documentation
https://antigravity.google/docs/get-started

## 授權 (License)

本專案程式碼採用 MIT License 開源授權。
原始文件內容版權歸 Google 所有。