from flask import Blueprint, request
from db.mysql import get_db
from utils.response import success, error
import datetime
import random
import json

bp = Blueprint('order', __name__, url_prefix='/api/order')


def generate_order_no():
    """生成订单号"""
    timestamp = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
    random_num = random.randint(1000, 9999)
    return f'ORD{timestamp}{random_num}'


@bp.route('/create', methods=['POST'])
def create_order():
    """创建订单"""
    data = request.get_json()
    print(f"收到创建订单请求: {data}")
    
    if not data:
        return error('请求数据为空')
    
    user_id = data.get('user_id', 1)
    cart_ids = data.get('cart_ids', [])
    address = data.get('address', {})
    
    if not cart_ids:
        return error('请选择要购买的商品')
    
    conn = None
    cursor = None
    try:
        conn = get_db()
        if not conn:
            return error('数据库连接失败')
        
        cursor = conn.cursor()
        
        # 获取购物车项信息
        placeholders = ','.join(['%s'] * len(cart_ids))
        cart_sql = f'''
            SELECT c.id, c.food_id, c.quantity, f.name, f.price, f.image
            FROM cart c
            JOIN food f ON c.food_id = f.id
            WHERE c.id IN ({placeholders}) AND c.user_id = %s
        '''
        params = cart_ids + [user_id]
        cursor.execute(cart_sql, params)
        
        cart_items = cursor.fetchall()
        
        if not cart_items:
            return error('购物车为空')
        
        print(f"找到 {len(cart_items)} 个商品")
        
        # 计算总价
        total_price = sum(item['price'] * item['quantity'] for item in cart_items)
        
        # 生成订单号
        order_no = generate_order_no()
        
        # 插入订单
        address_json = json.dumps(address) if address else '{}'
        order_sql = '''
            INSERT INTO orders (order_no, user_id, total_price, status, address)
            VALUES (%s, %s, %s, %s, %s)
        '''
        cursor.execute(order_sql, (order_no, user_id, total_price, 0, address_json))
        order_id = cursor.lastrowid
        
        print(f"订单创建成功: {order_no}, ID: {order_id}")
        
        # 插入订单明细
        for item in cart_items:
            detail_sql = '''
                INSERT INTO order_item (order_id, food_id, name, price, quantity, image)
                VALUES (%s, %s, %s, %s, %s, %s)
            '''
            cursor.execute(detail_sql, (
                order_id, 
                item['food_id'], 
                item['name'], 
                item['price'], 
                item['quantity'], 
                item.get('image', '/images/food/default.jpg')
            ))
        
        # 清空购物车中的这些商品
        delete_sql = f'DELETE FROM cart WHERE id IN ({placeholders}) AND user_id = %s'
        cursor.execute(delete_sql, cart_ids + [user_id])
        
        conn.commit()
        
        return success({
            'order_no': order_no,
            'order_id': order_id,
            'total_price': total_price,
            'status': 0
        }, msg='订单创建成功')
        
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"创建订单失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return error(f'创建订单失败: {str(e)}')
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


@bp.route('/list', methods=['GET'])
def get_orders():
    """获取订单列表"""
    user_id = request.args.get('user_id', 1)
    
    conn = None
    cursor = None
    try:
        conn = get_db()
        if not conn:
            return error('数据库连接失败')
        
        cursor = conn.cursor()
        
        sql = 'SELECT * FROM orders WHERE user_id = %s ORDER BY create_time DESC'
        cursor.execute(sql, (user_id,))
        orders = cursor.fetchall()
        
        # 获取每个订单的详情
        for order in orders:
            detail_sql = 'SELECT * FROM order_item WHERE order_id = %s'
            cursor.execute(detail_sql, (order['id'],))
            items = cursor.fetchall()
            for item in items:
                if not item.get('image') or item['image'] == '':
                    item['image'] = '/images/food/default.jpg'
            order['items'] = items
        
        return success(orders)
    except Exception as e:
        print(f"查询订单列表失败: {str(e)}")
        return error(f'查询失败: {str(e)}')
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


@bp.route('/detail', methods=['GET'])
def get_order_detail():
    """获取订单详情"""
    order_no = request.args.get('order_no')
    user_id = request.args.get('user_id', 1)
    
    if not order_no:
        return error('订单号不能为空')
    
    conn = None
    cursor = None
    try:
        conn = get_db()
        if not conn:
            return error('数据库连接失败')
        
        cursor = conn.cursor()
        
        sql = 'SELECT * FROM orders WHERE order_no = %s AND user_id = %s'
        cursor.execute(sql, (order_no, user_id))
        order = cursor.fetchone()
        
        if not order:
            return error('订单不存在', 404)
        
        detail_sql = 'SELECT * FROM order_item WHERE order_id = %s'
        cursor.execute(detail_sql, (order['id'],))
        items = cursor.fetchall()
        for item in items:
            if not item.get('image') or item['image'] == '':
                item['image'] = '/images/food/default.jpg'
        order['items'] = items
        
        return success(order)
    except Exception as e:
        print(f"查询订单详情失败: {str(e)}")
        return error(f'查询失败: {str(e)}')
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


@bp.route('/update_status', methods=['POST'])
def update_order_status():
    """更新订单状态"""
    data = request.get_json()
    print(f"收到状态更新请求: {data}")
    
    if not data:
        return error('请求数据为空')
    
    order_no = data.get('order_no')
    status = data.get('status')
    
    if not order_no:
        return error('订单号不能为空')
    
    if status is None:
        return error('状态不能为空')
    
    conn = None
    cursor = None
    try:
        conn = get_db()
        if not conn:
            return error('数据库连接失败')
        
        cursor = conn.cursor()
        
        # 查询订单是否存在
        cursor.execute('SELECT id, status FROM orders WHERE order_no = %s', (order_no,))
        order = cursor.fetchone()
        
        if not order:
            return error('订单不存在')
        
        # 更新状态
        cursor.execute('UPDATE orders SET status = %s WHERE order_no = %s', (status, order_no))
        
        # 如果是支付成功(状态2)，记录支付时间
        if status == 2:
            cursor.execute('UPDATE orders SET pay_time = NOW() WHERE order_no = %s', (order_no,))
        
        conn.commit()
        
        print(f"订单 {order_no} 状态从 {order['status']} 更新为 {status}")
        
        return success({
            'order_no': order_no,
            'old_status': order['status'],
            'new_status': status
        }, msg='状态更新成功')
        
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"状态更新失败: {str(e)}")
        return error(f'更新失败: {str(e)}')
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()