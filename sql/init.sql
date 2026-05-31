-- 创建数据库（如果不存在）
CREATE DATABASE IF NOT EXISTS order_food DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE order_food;

-- 创建表结构（如果之前执行过，可以先删除重建）
DROP TABLE IF EXISTS order_item;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS cart;
DROP TABLE IF EXISTS food;
DROP TABLE IF EXISTS user;

-- 用户表
CREATE TABLE `user` (
  `id` int PRIMARY KEY AUTO_INCREMENT,
  `openid` varchar(64) UNIQUE NOT NULL,
  `nickname` varchar(64),
  `avatar` varchar(255),
  `balance` decimal(10,2) DEFAULT 0.00,
  `create_time` datetime DEFAULT CURRENT_TIMESTAMP
);

-- 菜品表
CREATE TABLE `food` (
  `id` int PRIMARY KEY AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  `price` decimal(8,2) NOT NULL,
  `image` varchar(255),
  `category` varchar(50),
  `status` tinyint DEFAULT 1,
  `description` varchar(255)
);

-- 购物车表
CREATE TABLE `cart` (
  `id` int PRIMARY KEY AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `food_id` int NOT NULL,
  `quantity` int NOT NULL DEFAULT 1,
  `create_time` datetime DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (`user_id`) REFERENCES `user`(`id`),
  FOREIGN KEY (`food_id`) REFERENCES `food`(`id`),
  UNIQUE KEY `uk_user_food` (`user_id`, `food_id`)
);

-- 订单表
CREATE TABLE `orders` (
  `id` int PRIMARY KEY AUTO_INCREMENT,
  `order_no` varchar(32) UNIQUE NOT NULL,
  `user_id` int NOT NULL,
  `total_price` decimal(10,2) NOT NULL,
  `status` tinyint DEFAULT 0,
  `address` json,
  `create_time` datetime DEFAULT CURRENT_TIMESTAMP,
  `pay_time` datetime,
  FOREIGN KEY (`user_id`) REFERENCES `user`(`id`)
);

-- 订单明细表
CREATE TABLE `order_item` (
  `id` int PRIMARY KEY AUTO_INCREMENT,
  `order_id` int NOT NULL,
  `food_id` int NOT NULL,
  `name` varchar(100),
  `price` decimal(8,2),
  `quantity` int,
  FOREIGN KEY (`order_id`) REFERENCES `orders`(`id`)
);

-- 插入测试数据
INSERT INTO `user` (`openid`, `nickname`) VALUES ('test_openid_001', '测试用户');

INSERT INTO `food` (`name`, `price`, `image`, `category`, `description`) VALUES
('宫保鸡丁', 38.00, '/images/gongbao.jpg', '川菜', '麻辣鲜香，经典川菜'),
('麻婆豆腐', 22.00, '/images/mapo.jpg', '川菜', '麻辣嫩滑，下饭首选'),
('酸菜鱼', 68.00, '/images/suancaiyu.jpg', '川菜', '酸辣开胃，鱼肉鲜嫩'),
('糖醋排骨', 48.00, '/images/tangcu.jpg', '家常菜', '酸甜可口，外酥里嫩'),
('清炒时蔬', 18.00, '/images/shucai.jpg', '素菜', '新鲜时蔬，清淡健康'),
('番茄蛋汤', 15.00, '/images/fanqie.jpg', '汤类', '家常美味，营养丰富');