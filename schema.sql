-- 实验3 MySQL数据存储 数据库结构
-- 执行方式：mysql -h 127.0.0.1 -u root < schema.sql

CREATE DATABASE IF NOT EXISTS spider DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE spider;

-- 示例表：实验要求(2)中创建并用 Python 插入数据
CREATE TABLE IF NOT EXISTS info (
    id    INT PRIMARY KEY AUTO_INCREMENT,
    name  VARCHAR(50) NOT NULL,
    age   INT,
    city  VARCHAR(50)
) DEFAULT CHARSET=utf8mb4;

-- 案例1 豆瓣图书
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
) DEFAULT CHARSET=utf8mb4;

-- 案例2 安居客二手房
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
) DEFAULT CHARSET=utf8mb4;
