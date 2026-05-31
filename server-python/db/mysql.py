import pymysql
from pymysql import cursors

# 数据库配置
db_config = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': '',  # 你的MySQL密码
    'database': 'order_food',
    'charset': 'utf8mb4',
    'cursorclass': cursors.DictCursor,
    'autocommit': False,
    'connect_timeout': 10
}

def get_db():
    """获取数据库连接"""
    try:
        connection = pymysql.connect(**db_config)
        return connection
    except pymysql.Error as e:
        print(f"数据库连接失败: {e}")
        return None

def init_db_pool():
    """初始化数据库连接池（兼容性函数）"""
    print("数据库连接池初始化成功（使用PyMySQL）")
    return get_db()

def test_connection():
    """测试数据库连接"""
    try:
        conn = get_db()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
            print(f"✅ 数据库连接成功！")
            cursor.close()
            conn.close()
            return True
        return False
    except Exception as e:
        print(f"❌ 数据库连接失败: {e}")
        return False

if __name__ == '__main__':
    test_connection()