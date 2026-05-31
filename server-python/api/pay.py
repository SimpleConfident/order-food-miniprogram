from flask import Blueprint, request
from db.mysql import get_db
from utils.response import success, error
import datetime
import time

bp = Blueprint('pay', __name__, url_prefix='/api/pay')


@bp.route('/mock_success', methods=['POST'])
def mock_pay_success():
    """模拟支付成功"""
    data = request.get_json()
    print(f"收到支付请求: {data}")
    
    if not data:
        return error('请求数据为空')
    
    order_no = data.get('order_no')
    user_id = data.get('user_id', 1)
    
    if not order_no:
        return error('订单号不能为空')
    
    conn = None
    cursor = None
    try:
        conn = get_db()
        if not conn:
            return error('数据库连接失败')
        
        cursor = conn.cursor()
        
        # 查询订单
        cursor.execute(
            'SELECT id, status, total_price FROM orders WHERE order_no = %s AND user_id = %s',
            (order_no, user_id)
        )
        order = cursor.fetchone()
        
        if not order:
            return error('订单不存在')
        
        if order['status'] != 0:
            return error(f'订单状态不正确，当前状态: {order["status"]}，只有待支付(0)的订单才能支付')
        
        # 更新订单状态为配送中(2)
        cursor.execute(
            'UPDATE orders SET status = 2, pay_time = %s WHERE order_no = %s AND user_id = %s',
            (datetime.datetime.now(), order_no, user_id)
        )
        
        conn.commit()
        
        print(f"✅ 订单 {order_no} 支付成功，状态更新为2")
        
        return success({
            'order_no': order_no,
            'old_status': 0,
            'new_status': 2,
            'message': '支付成功'
        }, msg='支付成功')
        
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"❌ 支付失败: {str(e)}")
        return error(f'操作失败: {str(e)}')
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


@bp.route('/create', methods=['POST'])
def create_payment():
    """创建支付"""
    data = request.get_json()
    order_no = data.get('order_no') if data else None
    
    if not order_no:
        return error('订单号不能为空')
    
    return success({
        'pay_params': {
            'timeStamp': str(int(time.time())),
            'nonceStr': 'mock_' + str(int(time.time())),
            'package': 'prepay_id=mock',
            'signType': 'MD5',
            'paySign': 'mock_sign'
        },
        'order_no': order_no,
        'is_mock': True
    })


@bp.route('/query', methods=['GET'])
def query_payment():
    """查询支付状态"""
    order_no = request.args.get('order_no')
    user_id = request.args.get('user_id', 1)
    
    conn = None
    cursor = None
    try:
        conn = get_db()
        if not conn:
            return error('数据库连接失败')
        
        cursor = conn.cursor()
        
        cursor.execute(
            'SELECT status, total_price, order_no FROM orders WHERE order_no = %s AND user_id = %s',
            (order_no, user_id)
        )
        order = cursor.fetchone()
        
        if order:
            return success({
                'status': order['status'],
                'is_paid': order['status'] >= 1,
                'order_no': order['order_no'],
                'total_price': order['total_price']
            })
        else:
            return error('订单不存在')
    except Exception as e:
        return error(f'查询失败: {str(e)}')
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()