# -*- coding: utf-8 -*-
"""实验3 任务（2）：创建数据库 spider 和表 info，并用 Python 向表中插入数据。"""
import pymysql

from db_config import DATABASE, DB_CONFIG


def init_database():
    # 先不指定数据库连接，创建数据库
    conn = pymysql.connect(**DB_CONFIG)
    cur = conn.cursor()
    cur.execute(
        "CREATE DATABASE IF NOT EXISTS `%s` DEFAULT CHARACTER SET utf8mb4 "
        "COLLATE utf8mb4_unicode_ci" % DATABASE
    )
    conn.commit()
    cur.close()
    conn.close()

    # 再连接到 spider 库，创建 info 表并插入数据
    cfg = dict(DB_CONFIG, database=DATABASE)
    conn = pymysql.connect(**cfg)
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS info (
            id    INT PRIMARY KEY AUTO_INCREMENT,
            name  VARCHAR(50) NOT NULL,
            age   INT,
            city  VARCHAR(50)
        ) DEFAULT CHARSET=utf8mb4
        """
    )
    cur.execute("TRUNCATE TABLE info")
    rows = [
        ("吴林轩", 20, "江苏 淮安"),
        ("张三", 22, "北京"),
        ("李四", 21, "上海"),
    ]
    cur.executemany("INSERT INTO info (name, age, city) VALUES (%s, %s, %s)", rows)
    conn.commit()

    cur.execute("SELECT * FROM info")
    result = cur.fetchall()
    cur.close()
    conn.close()
    return result


if __name__ == "__main__":
    data = init_database()
    print("数据库 spider 与表 info 创建成功，info 表现有 %d 条数据：" % len(data))
    for row in data:
        print(row)
