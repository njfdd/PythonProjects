from playwright.sync_api import sync_playwright
import csv

# 1. 准备一个列表，用来存放我们抓到的数据
captured_data = []

# 2. 定义响应监听函数
def handle_response(response):
    # 过滤条件：只关心包含 api/quotes 的接口，且状态码为 200
    if "api/quotes" in response.url and response.status == 200:
        print(f"🌐 捕获到核心接口: {response.url}")
        
        # 尝试获取 JSON 数据
        try:
            data = response.json()
            # 解析 JSON 里的 quotes 列表
            for quote in data.get("quotes", []):
                captured_data.append({
                    "作者": quote.get("author", {}).get("name", "未知"),
                    "名言": quote.get("text", "")
                })
        except Exception as e:
            print(f"解析失败: {e}")

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()
    
    # 3. 绑定监听器
    page.on("response", handle_response)
    
    # 4. 访问带有 API 接口的页面
    page.goto("https://quotes.toscrape.com/api/quotes?page=1", timeout=90000)
    
    # 5. 等待页面加载完毕
    page.wait_for_load_state("networkidle")
    
    # 6. 将抓取到的数据写入本地 CSV 文件
    if captured_data:
        # 使用 utf-8-sig 编码，确保你用本地表格软件打开时中文不乱码
        with open("quotes_data.csv", "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=["作者", "名言"])
            writer.writeheader()
            writer.writerows(captured_data)
        print(f"\n✅ 成功抓取 {len(captured_data)} 条名言，已保存为本地文件 quotes_data.csv！")
    else:
        print("\n⚠️ 没有捕获到数据。")

    input("按回车键关闭浏览器...")
    browser.close()