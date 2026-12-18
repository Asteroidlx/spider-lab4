# -*- coding: utf-8 -*-
"""案例2 安居客二手房信息爬取：抓取重庆二手房列表并存入 MySQL 数据库。"""
import csv

import pymysql
import requests
from bs4 import BeautifulSoup

from db_config import DATABASE, DB_CONFIG

URL = "http://www.bspider.top/anjuke/"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS anjuke_houses (
    id          INT PRIMARY KEY AUTO_INCREMENT,
    title       VARCHAR(300),
    layout      VARCHAR(100),
    area        VARCHAR(50),
    orientation VARCHAR(50),
    floor       VARCHAR(100),
    build_year  VARCHAR(50),
    community   VARCHAR(200),
    address     VARCHAR(300),
    total_price VARCHAR(50),
    unit_price  VARCHAR(50),
    house_url   VARCHAR(400)
) DEFAULT CHARSET=utf8mb4
"""

INSERT_SQL = """
INSERT INTO anjuke_houses
(title, layout, area, orientation, floor, build_year, community,
 address, total_price, unit_price, house_url)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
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
    """解析二手房卡片，返回二维列表。"""
    if "访问验证" in html and "div.property" not in html:
        raise RuntimeError("被安居客访问验证拦截，请更换 User-Agent 或稍后重试")
    soup = BeautifulSoup(html, "lxml")
    out_list = []
    for div in soup.select("div.property"):
        title_el = div.select_one(".property-content-title-name")
        if title_el is None:
            continue
        info = [x.get_text(" ", strip=True)
                for x in div.select(".property-content-info-text")]
        comm_el = div.select_one(".property-content-info-comm-name")
        addr_el = div.select_one(".property-content-info-comm-address")
        total_el = div.select_one(".property-price-total-num")
        total_text = div.select_one(".property-price-total-text")
        avg_el = div.select_one(".property-price-average")
        link_el = div.select_one("a.property-ex")

        total = total_el.get_text(strip=True) if total_el else ""
        unit = total_text.get_text(strip=True) if total_text else ""
        out_list.append(
            [
                title_el.get_text(strip=True),
                info[0] if len(info) > 0 else "",
                info[1] if len(info) > 1 else "",
                info[2] if len(info) > 2 else "",
                info[3] if len(info) > 3 else "",
                info[4] if len(info) > 4 else "",
                comm_el.get_text(strip=True) if comm_el else "",
                addr_el.get_text(" ", strip=True) if addr_el else "",
                total + unit,
                avg_el.get_text(strip=True) if avg_el else "",
                link_el.get("href", "") if link_el else "",
            ]
        )
    return out_list


def save_db(item_list):
    """把解析结果写入数据库，返回写入条数。"""
    conn = pymysql.connect(**dict(DB_CONFIG, database=DATABASE))
    cur = conn.cursor()
    cur.execute(CREATE_TABLE_SQL)
    cur.execute("TRUNCATE TABLE anjuke_houses")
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
        w.writerow(["标题", "户型", "面积", "朝向", "楼层", "建造年份",
                    "小区", "地址", "总价", "单价", "房源链接"])
        w.writerows(item_list)


def main():
    html = get_html(URL)
    if not html:
        return
    out_list = parser(html)
    print("共解析出 %d 条安居客二手房数据" % len(out_list))
    count = save_db(out_list)
    print("已写入数据库 spider.anjuke_houses，共 %d 条" % count)
    save_csv(out_list, "anjuke_houses.csv")
    print("已导出 anjuke_houses.csv")


if __name__ == "__main__":
    main()
