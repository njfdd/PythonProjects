from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)  # 开发期用 False，能看到过程
    page = browser.new_page()
    # page.goto("https://quotes.toscrape.com/js/")
    page.goto("https://www.baidu.com", timeout=60000)
    page.wait_for_load_state("networkidle")
    print(page.title())
    page.screenshot(path="test.png")
    #browser.close()
    input("按回车键关闭浏览器...") 