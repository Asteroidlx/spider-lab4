# -*- coding: utf-8 -*-
"""案例1 豆瓣图书爬取：抓取新书速递列表并存入 MySQL 数据库。"""
import csv

import pymysql
import requests
from bs4 import BeautifulSoup

from db_config import DATABASE, DB_CONFIG

URL = "http://www.bspider.top/doubanbook/"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS douban_books (
    id        INT PRIMARY KEY AUTO_INCREMENT,
    title     VARCHAR(200),
    author    VARCHAR(200),
    publisher VARCHAR(200),
    pubdate   VARCHAR(50),
    rating    VARCHAR(20),
    detail    TEXT,
    cover     VARCHAR(300),
    book_url  VARCHAR(300)
) DEFAULT CHARSET=utf8mb4
"""

INSERT_SQL = """
INSERT INTO douban_books
(title, author, publisher, pubdate, rating, detail, cover, book_url)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
"""


def get_html(url, time=10):
    """通用 GET 请求函数。"""
    try:
        r = requests.get(url, headers=HEADERS, timeout=time)
        r.encoding = r.apparent_encoding
        r.raise_for_status()
        return r.text
    except Exception as error:
        print("请求失败：", error)
        return ""


def parser(html):
    """解析图书列表，返回二维列表。"""
    soup = BeautifulSoup(html, "lxml")
    out_list = []
    for li in soup.select("ul.cover-col-4 li"):
        a = li.select_one(".detail-frame h2 a")
        if a is None:
            continue
        meta_el = li.select_one("p.color-gray")
        meta = meta_el.get_text(strip=True) if meta_el else ""
        parts = [p.strip() for p in meta.split(" / ")]
        # 元数据格式为“作者 / 出版社 / 出版时间”，部分书有多位作者/绘者，
        # 因此作者取前面所有部分，最后一段是时间、倒数第二段是出版社
        pubdate = parts[-1] if len(parts) > 0 else ""
        publisher = parts[-2] if len(parts) > 1 else ""
        author = " / ".join(parts[:-2]) if len(parts) > 2 else (parts[0] if parts else "")
        rating_el = li.select_one("p.rating .font-small")
        rating = rating_el.get_text(strip=True) if rating_el else ""
        detail_el = li.select_one("p.detail")
        detail = detail_el.get_text(strip=True) if detail_el else ""
        img = li.select_one("img")
        cover = img.get("src", "") if img else ""
        out_list.append(
            [a.get_text(strip=True), author, publisher, pubdate, rating,
             detail, cover, a.get("href", "")]
        )
    return out_list


def save_db(item_list):
    """把解析结果写入数据库，返回写入条数。"""
    conn = pymysql.connect(**dict(DB_CONFIG, database=DATABASE))
    cur = conn.cursor()
    cur.execute(CREATE_TABLE_SQL)
    cur.execute("TRUNCATE TABLE douban_books")
    cur.executemany(INSERT_SQL, item_list)
    conn.commit()
    count = cur.rowcount
    cur.close()
    conn.close()
    return count


def save_csv(item_list, path):
    """同时导出 CSV，便于不装 MySQL 时查看结果。"""
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["图书名称", "作者", "出版社", "出版日期", "评分",
                    "简介", "封面图片", "图书链接"])
        w.writerows(item_list)


def main():
    html = get_html(URL)
    if not html:
        return
    out_list = parser(html)
    print("共解析出 %d 条豆瓣图书数据" % len(out_list))
    count = save_db(out_list)
    print("已写入数据库 spider.douban_books，共 %d 条" % count)
    save_csv(out_list, "douban_books.csv")
    print("已导出 douban_books.csv")


if __name__ == "__main__":
    main()
