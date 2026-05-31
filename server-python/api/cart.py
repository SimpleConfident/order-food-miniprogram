from flask import Blueprint, request
from db.mysql import get_db
from utils.response import success, error

bp = Blueprint('cart', __name__, url_prefix='/api/cart')


@bp.route('/list', methods=['GET'])
def get_cart_list():
    """获取购物车列表"""
    user_id = request.args.get('user_id', 1)
    conn = None
    cursor = None
    try:
        conn = get_db()
        if not conn:
            return error('数据库连接失败')
        
        cursor = conn.cursor()
        sql = '''
            SELECT c.id, c.food_id, c.quantity, f.name, f.price, f.image 
            FROM cart c 
            JOIN food f ON c.food_id = f.id 
            WHERE c.user_id = %s
            ORDER BY c.create_time DESC
        '''
        cursor.execute(sql, (user_id,))
        cart_list = cursor.fetchall()
        
        for item in cart_list:
            if not item.get('image') or item['image'] == '':
                item['image'] = '/images/food/default.jpg'
        
        return success(cart_list)
    except Exception as e:
        return error(f'查询失败: {str(e)}')
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


@bp.route('/add', methods=['POST'])
def add_to_cart():
    """添加到购物车"""
    data = request.get_json()
    food_id = data.get('food_id')
    quantity = data.get('quantity', 1)
    user_id = data.get('user_id', 1)
    
    conn = None
    cursor = None
    try:
        conn = get_db()
        if not conn:
            return error('数据库连接失败')
        
        cursor = conn.cursor()
        
        # 检查是否已存在
        cursor.execute(
            'SELECT id, quantity FROM cart WHERE user_id = %s AND food_id = %s',
            (user_id, food_id)
        )
        existing = cursor.fetchone()
        
        if existing:
            # 更新数量
            cursor.execute(
                'UPDATE cart SET quantity = quantity + %s WHERE id = %s',
                (quantity, existing['id'])
            )
        else:
            # 插入新记录
            cursor.execute(
                'INSERT INTO cart (user_id, food_id, quantity) VALUES (%s, %s, %s)',
                (user_id, food_id, quantity)
            )
        
        conn.commit()
        return success(msg='添加成功')
    except Exception as e:
        if conn:
            conn.rollback()
        return error(f'添加失败: {str(e)}')
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


@bp.route('/update', methods=['POST'])
def update_cart():
    """更新购物车数量"""
    data = request.get_json()
    cart_id = data.get('cart_id')
    delta = data.get('delta', 0)
    
    conn = None
    cursor = None
    try:
        conn = get_db()
        if not conn:
            return error('数据库连接失败')
        
        cursor = conn.cursor()
        
        # 获取当前数量
        cursor.execute('SELECT quantity FROM cart WHERE id = %s', (cart_id,))
        current = cursor.fetchone()
        
        if not current:
            return error('购物车项不存在')
        
        new_quantity = current['quantity'] + delta
        
        if new_quantity <= 0:
            # 删除
            cursor.execute('DELETE FROM cart WHERE id = %s', (cart_id,))
        else:
            # 更新
            cursor.execute(
                'UPDATE cart SET quantity = %s WHERE id = %s',
                (new_quantity, cart_id)
            )
        
        conn.commit()
        return success(msg='更新成功')
    except Exception as e:
        if conn:
            conn.rollback()
        return error(f'更新失败: {str(e)}')
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


@bp.route('/remove', methods=['POST'])
def remove_from_cart():
    """从购物车删除"""
    data = request.get_json()
    cart_id = data.get('cart_id')
    
    conn = None
    cursor = None
    try:
        conn = get_db()
        if not conn:
            return error('数据库连接失败')
        
        cursor = conn.cursor()
        cursor.execute('DELETE FROM cart WHERE id = %s', (cart_id,))
        conn.commit()
        return success(msg='删除成功')
    except Exception as e:
        if conn:
            conn.rollback()
        return error(f'删除失败: {str(e)}')
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()