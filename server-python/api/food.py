from flask import Blueprint, request
from db.mysql import get_db
from utils.response import success, error

bp = Blueprint('food', __name__, url_prefix='/api/food')


@bp.route('/list', methods=['GET'])
def get_food_list():
    """获取菜品列表"""
    category = request.args.get('category')
    conn = None
    cursor = None
    try:
        conn = get_db()
        if not conn:
            return error('数据库连接失败')
        
        cursor = conn.cursor()
        
        if category:
            sql = 'SELECT * FROM food WHERE category = %s AND status = 1 ORDER BY id'
            cursor.execute(sql, (category,))
        else:
            sql = 'SELECT * FROM food WHERE status = 1 ORDER BY id'
            cursor.execute(sql)
        
        foods = cursor.fetchall()
        
        # 确保每个菜品都有图片
        for food in foods:
            if not food.get('image') or food['image'] == '':
                food['image'] = '/images/food/default.jpg'
        
        return success(foods)
    except Exception as e:
        print(f"查询失败: {e}")
        return error(f'查询失败: {str(e)}')
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


@bp.route('/detail/<int:food_id>', methods=['GET'])
def get_food_detail(food_id):
    """获取菜品详情"""
    conn = None
    cursor = None
    try:
        conn = get_db()
        if not conn:
            return error('数据库连接失败')
        
        cursor = conn.cursor()
        sql = 'SELECT * FROM food WHERE id = %s AND status = 1'
        cursor.execute(sql, (food_id,))
        food = cursor.fetchone()
        
        if food:
            if not food.get('image') or food['image'] == '':
                food['image'] = '/images/food/default.jpg'
            return success(food)
        else:
            return error('菜品不存在', 404)
    except Exception as e:
        return error(f'查询失败: {str(e)}')
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


@bp.route('/categories', methods=['GET'])
def get_categories():
    """获取菜品分类"""
    conn = None
    cursor = None
    try:
        conn = get_db()
        if not conn:
            return error('数据库连接失败')
        
        cursor = conn.cursor()
        sql = 'SELECT DISTINCT category FROM food WHERE status = 1 AND category IS NOT NULL AND category != "" ORDER BY category'
        cursor.execute(sql)
        rows = cursor.fetchall()
        categories = [row['category'] for row in rows]
        return success(categories)
    except Exception as e:
        return error(f'查询失败: {str(e)}')
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()