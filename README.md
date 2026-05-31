# 🍽️ 微信小程序点餐系统

一个基于微信小程序 + Python Flask + MySQL 的完整在线点餐解决方案，支持菜品浏览、购物车、订单管理、评价系统和模拟支付等功能。

## ✨ 功能特点

- 🍜 **菜品管理**：展示菜品列表、分类筛选、菜品详情
- 🛒 **购物车**：添加/删除商品、修改数量、实时计算总价
- 📦 **订单系统**：创建订单、订单列表、订单状态跟踪
- 💳 **模拟支付**：开发环境一键支付（可扩展微信支付）
- ⭐ **评价系统**：星级评分、点赞/踩、最新/最热排序
- 👤 **用户中心**：收货地址管理、个人设置、登录/登出
- 📱 **响应式设计**：适配各种手机屏幕

## 🏗️ 技术架构
┌─────────────────────────────────────────────────────────┐
│ 微信小程序前端 │
│ (原生框架 + WXML + WXSS) │
└─────────────────────────────────────────────────────────┘
│
▼
┌─────────────────────────────────────────────────────────┐
│ Python Flask 后端 │
│ (RESTful API + 业务逻辑层) │
└─────────────────────────────────────────────────────────┘
│
▼
┌─────────────────────────────────────────────────────────┐
│ MySQL 数据库 │
│ (用户/菜品/订单/评价) │
└─────────────────────────────────────────────────────────┘
## 📁 项目结构
order-food-miniprogram/
├── miniprogram/ # 微信小程序前端
│ ├── pages/ # 页面文件
│ │ ├── index/ # 点餐首页
│ │ ├── cart/ # 购物车
│ │ ├── order/ # 订单列表
│ │ ├── mine/ # 个人中心
│ │ ├── address/ # 地址管理
│ │ ├── setting/ # 设置
│ │ └── review/ # 评价系统
│ ├── utils/ # 工具函数
│ ├── images/ # 图片资源
│ ├── app.js # 小程序入口
│ ├── app.json # 小程序配置
│ └── app.wxss # 全局样式
│
├── server-python/ # Python后端
│ ├── api/ # API接口
│ │ ├── food.py # 菜品接口
│ │ ├── cart.py # 购物车接口
│ │ ├── order.py # 订单接口
│ │ ├── pay.py # 支付接口
│ │ └── review.py # 评价接口
│ ├── db/ # 数据库连接
│ ├── utils/ # 工具函数
│ ├── app.py # Flask主程序
│ └── requirements.txt # Python依赖
│
├── sql/ # SQL脚本
│ └── init.sql # 数据库初始化
│
├── .gitignore # Git忽略文件
└── README.md # 项目文档


## 🚀 快速开始

### 环境要求

- Python 3.8+
- MySQL 5.7+
- 微信开发者工具



```bash
git clone https://github.com/SimpleConfident/order-food-miniprogram.git
cd order-food-miniprogram

# 登录MySQL
mysql -u root -p

# 执行SQL脚本
source sql/init.sql

# 登录MySQL
mysql -u root -p

# 执行SQL脚本
source sql/init.sql

cd server-python
pip install -r requirements.txt

cd server-python
pip install -r requirements.txt

db_config = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': '',
    'database': 'order_food',
    'charset': 'utf8mb4'
}

python app.py

✅ 数据库连接成功！
 * Running on http://127.0.0.1:5000

 📱 主要功能说明
点餐功能
浏览菜品列表

按分类筛选

添加到购物车

购物车管理
修改商品数量

删除商品

提交订单

订单管理
查看订单列表

模拟支付（开发环境）

确认收货

取消订单

评价系统
1-5星评分

文字评价

点赞/踩功能

按最新/最热排序

🔧 API接口文档
模块	接口	方法	说明
菜品	/api/food/list	GET	获取菜品列表
购物车	/api/cart/list	GET	获取购物车
购物车	/api/cart/add	POST	添加商品
购物车	/api/cart/update	POST	更新数量
购物车	/api/cart/remove	POST	删除商品
订单	/api/order/create	POST	创建订单
订单	/api/order/list	GET	订单列表
订单	/api/order/update_status	POST	更新状态
支付	/api/pay/mock_success	POST	模拟支付
评价	/api/review/create	POST	发表评价
评价	/api/review/list	GET	评价列表

⭐ 如果这个项目对你有帮助，欢迎 Star！

text

## 快速上传命令（一键执行）

在项目根目录创建 `upload.bat`（Windows）或 `upload.sh`（Mac/Linux）：

### Windows `upload.bat`

```batch
@echo off
echo 正在上传到 GitHub...

git add .
git commit -m "更新代码 %date% %time%"
git push

echo 上传完成！
pause