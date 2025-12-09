import os
import time
import requests
from bs4 import BeautifulSoup
from markdownify import markdownify as md
from urllib.parse import urljoin, urlparse
from datetime import datetime
from playwright.sync_api import sync_playwright

class AntigravityDocsCrawler:
    # 使用實際的入口頁面來抓取導覽連結
    ENTRY_URL = "https://antigravity.google/docs/get-started"
    BASE_URL = "https://antigravity.google"
    OUTPUT_DIR = "antigravity_docs"
    
    def __init__(self):
        if not os.path.exists(self.OUTPUT_DIR):
            os.makedirs(self.OUTPUT_DIR)
            
    def get_urls_from_navigation(self, page):
        """從渲染後的頁面導覽列解析所有文件連結"""
        print(f"正在分析導覽列連結...")
        urls = set()
        
        try:
            # 等待導覽列載入
            page.wait_for_selector("div.docs-nav", timeout=10000)
            
            # 抓取所有連結
            links = page.locator("div.docs-nav a.page-nav-item").all()
            
            for link in links:
                href = link.get_attribute("href")
                if href:
                    # 處理相對路徑
                    full_url = urljoin(self.BASE_URL, href)
                    # 只抓取文件頁面
                    if "/docs/" in full_url:
                        urls.add(full_url)
            
            sorted_urls = sorted(list(urls))
            print(f"從導覽列共找到 {len(sorted_urls)} 個文件頁面。")
            return sorted_urls
            
        except Exception as e:
            print(f"取得導覽連結失敗: {e}")
            return []

    def crawl(self):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        combined_file_path = os.path.join(self.OUTPUT_DIR, f"all_docs_{timestamp}.md")
        
        success_count = 0
        fail_count = 0
        
        with sync_playwright() as p:
            # 啟動瀏覽器
            print("正在啟動瀏覽器...")
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(
                user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
            
            # 不需要先獲取 URL 列表，我們直接開啟入口頁面抓取 URL
            entry_page = context.new_page()
            print(f"正在前往入口頁面: {self.ENTRY_URL}")
            entry_page.goto(self.ENTRY_URL, wait_until="networkidle", timeout=60000)
            
            # 從入口頁抓取所有連結
            urls = self.get_urls_from_navigation(entry_page)
            entry_page.close()
            
            if not urls:
                print("未找到任何連結，程式結束。")
                browser.close()
                return
            
            with open(combined_file_path, "w", encoding="utf-8") as combined_file:
                combined_file.write(f"# Google Antigravity Documentation\nGenerated at: {timestamp}\n\n")
                
                for i, url in enumerate(urls):
                    print(f"[{i+1}/{len(urls)}] 正在抓取: {url}")
                    try:
                        page = context.new_page()
                        page.goto(url, wait_until="networkidle", timeout=60000)
                        
                        # 等待內容載入
                        try:
                            # 嘗試多種可能的內容容器
                            page.wait_for_selector("main, article, .devsite-article-body", timeout=5000)
                        except:
                            print(f"警告: 頁面 {url} 主內容載入逾時，嘗試直接抓取...")
                        
                        # 取得頁面標題
                        title = page.title()
                        
                        # 清理 DOM (移除導覽列等雜訊)
                        page.evaluate("""() => {
                            const selectors = ['nav', '.docs-nav', 'footer', '.header', 'script', 'style', '.cookie-banner', 'header'];
                            selectors.forEach(sel => {
                                document.querySelectorAll(sel).forEach(el => el.remove());
                            });
                        }""")
                        
                        # 取得 HTML
                        content_handle = page.locator("main")
                        if content_handle.count() > 0:
                            html_content = content_handle.inner_html()
                        else:
                            # 備用方案：如果沒有 main，嘗試抓取 body
                            html_content = page.content()
                            
                        page.close()
                        
                        # 轉換為 Markdown
                        markdown_content = md(html_content, heading_style="ATX")
                        
                        # 格式化輸出
                        page_name = url.strip('/').split('/')[-1]
                        final_content = f"# {title}\n\nSource: {url}\n\n{markdown_content}"
                        
                        # 寫入單檔
                        file_path = os.path.join(self.OUTPUT_DIR, f"{page_name}_{timestamp}.md")
                        with open(file_path, "w", encoding="utf-8") as f:
                            f.write(final_content)
                        
                        # 寫入彙整檔
                        combined_file.write(final_content)
                        combined_file.write("\n\n---\n\n")
                        
                        success_count += 1
                        time.sleep(1) 
                        
                    except Exception as e:
                        print(f"抓取失敗 {url}: {e}")
                        fail_count += 1
            
            browser.close()
        
        print(f"\n任務完成！")
        print(f"成功: {success_count}, 失敗: {fail_count}")
        print(f"輸出目錄: {self.OUTPUT_DIR}")
        print(f"彙整檔案: {combined_file_path}")

if __name__ == "__main__":
    crawler = AntigravityDocsCrawler()
    crawler.crawl()
