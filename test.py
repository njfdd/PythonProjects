import argparse
import csv
import datetime
import os
import re
import time

import requests

# 分页 URL 模板：真实站点请改成它的翻页规则，例如
# "https://example.com/list_{page}.html" 或 "https://example.com/news?p={page}"
URL_TEMPLATE = "https://example.com/?page={page}"
DELAY_SECONDS = 2


def fetch_title(url: str) -> str:
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
    }
    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status()
    response.encoding = response.apparent_encoding or response.encoding

    match = re.search(r"<title[^>]*>(.*?)</title>", response.text, re.I | re.S)
    if not match:
        raise ValueError(f"{url} 页面中没有找到 <title> 标签")
    return match.group(1).strip()


def save_to_csv(rows: list[list[str]]) -> str:
    filename = f"{datetime.date.today().isoformat()}.csv"
    is_new_file = not os.path.exists(filename) or os.path.getsize(filename) == 0

    # utf-8-sig 让 Excel 直接打开不乱码；追加写入便于同一天多次运行
    with open(filename, "a", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        if is_new_file:
            writer.writerow(["标题", "链接", "抓取时间"])
        writer.writerows(rows)

    return filename


def crawl(start_page: int, end_page: int) -> None:
    total = end_page - start_page + 1
    rows: list[list[str]] = []

    for index, page in enumerate(range(start_page, end_page + 1), start=1):
        url = URL_TEMPLATE.format(page=page)
        print(f"[{index}/{total}] 第 {page} 页：{url}")

        try:
            title = fetch_title(url)
        except requests.RequestException as exc:
            # 单页失败不影响后续页面
            print(f"  请求失败，已跳过：{exc}")
        except ValueError as exc:
            print(f"  解析失败，已跳过：{exc}")
        else:
            rows.append([title, url, datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
            print(f"  网页标题：{title}")

        # 最后一页之后不再等待
        if page < end_page:
            time.sleep(DELAY_SECONDS)

    if rows:
        try:
            print(f"已写入：{save_to_csv(rows)}（{len(rows)} 条）")
        except OSError as exc:
            print(f"写入 CSV 失败：{exc}（若该文件正在 Excel 中打开，请先关闭后重试）")

    print(f"抓取完成：共 {total} 页，成功 {len(rows)} 页，失败 {total - len(rows)} 页")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="批量抓取网页标题和链接并保存为 CSV")
    parser.add_argument("-s", "--start", type=int, default=1, help="起始页码，默认 1")
    parser.add_argument("-e", "--end", type=int, default=3, help="结束页码，默认 3")
    args = parser.parse_args()

    if args.start < 1 or args.end < args.start:
        parser.error("页码不合法：需要满足 1 <= 起始页码 <= 结束页码")
    return args


def main() -> None:
    args = parse_args()
    crawl(args.start, args.end)


if __name__ == "__main__":
    main()
