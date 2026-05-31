from flask import Flask, jsonify
from flask_cors import CORS
from api import cart, food, order, pay, review
from db.mysql import init_db_pool, test_connection

app = Flask(__name__)
CORS(app)

# 初始化数据库连接池
init_db_pool()
test_connection()

# 注册蓝图
app.register_blueprint(cart.bp)
app.register_blueprint(food.bp)
app.register_blueprint(order.bp)
app.register_blueprint(pay.bp)
app.register_blueprint(review.bp)

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'ok', 'message': 'Python服务运行正常'})

@app.route('/', methods=['GET'])
def index():
    return jsonify({
        'message': '点单系统 API 服务',
        'version': '1.0',
        'endpoints': [
            '/health - 健康检查',
            '/api/food/list - 菜品列表',
            '/api/food/categories - 菜品分类',
            '/api/cart/list - 购物车列表',
            '/api/order/list - 订单列表'
        ]
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)