# 实验3 MySQL 数据存储（pymysql 爬虫入库）

大数据采集与处理 · 实验3：安装 MySQL 与 pymysql，创建数据库 `spider` 和表 `info`，并用 Python 把两个案例的爬取结果写入 MySQL。

## 环境

- 操作系统：Windows 11，Python 3.14.4
- 数据库：MySQL Community Server 8.4.9（本地 127.0.0.1:3306）
- 依赖库：pymysql、cryptography、requests、beautifulsoup4、lxml

```bash
pip install -r requirements.txt
```

## MySQL 启动说明

本机 MySQL 以非管理员方式手动启动（没有安装 Windows 服务）：

```powershell
& "C:\Program Files\MySQL\MySQL Server 8.4\bin\mysqld.exe" `
  --datadir="C:\Users\<用户名>\mysql-data" `
  --basedir="C:\Program Files\MySQL\MySQL Server 8.4" `
  --port=3306 --bind-address=127.0.0.1 `
  --character-set-server=utf8mb4 --collation-server=utf8mb4_unicode_ci
```

若数据目录尚未初始化，先执行：

```powershell
& "C:\Program Files\MySQL\MySQL Server 8.4\bin\mysqld.exe" `
  --initialize-insecure `
  --basedir="C:\Program Files\MySQL\MySQL Server 8.4" `
  --datadir="C:\Users\<用户名>\mysql-data"
```

默认账号为 `root`，空密码（`--initialize-insecure`），仅监听本机 127.0.0.1。

## 运行顺序

```bash
python init_db.py              # 创建数据库 spider、表 info，并插入 3 条数据
python case1_douban_books.py   # 案例1：豆瓣图书 -> spider.douban_books（40 条）
python case2_anjuke_houses.py  # 案例2：安居客二手房 -> spider.anjuke_houses（60 条）
```

## 文件说明

| 文件 | 说明 |
| --- | --- |
| `db_config.py` | 数据库连接配置（host/port/user/password/charset，库名 `spider`） |
| `init_db.py` | 创建数据库 `spider`、建表 `info` 并用 Python 插入数据 |
| `case1_douban_books.py` | 案例1：请求 `http://www.bspider.top/doubanbook/`，BeautifulSoup 解析图书列表，写入 `douban_books` |
| `case2_anjuke_houses.py` | 案例2：请求 `http://www.bspider.top/anjuke/`，BeautifulSoup 解析二手房卡片，写入 `anjuke_houses` |
| `schema.sql` | 数据库与表的建表语句 |
| `douban_books.csv` / `anjuke_houses.csv` | 爬取结果导出（utf-8-sig，方便直接查看） |

## 数据库表结构

- **spider.info**：`id, name, age, city` —— 实验要求(2)的示例表。
- **spider.douban_books**：`id, title, author, publisher, pubdate, rating, detail, cover, book_url` —— 案例1 共 40 条。
- **spider.anjuke_houses**：`id, title, layout, area, orientation, floor, build_year, community, address, total_price, unit_price, house_url` —— 案例2 共 60 条。

## 说明

- 两个爬虫每次运行会先 `TRUNCATE` 再写入，避免重复数据。
- 安居客页面有访问验证，脚本已设置浏览器 User-Agent 应对，并在被拦截时抛出异常提示。
- 字符编码统一使用 `utf8mb4`，网页用 `r.apparent_encoding` 自动识别。
