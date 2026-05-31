# server-python/api/review.py
from flask import Blueprint, request, jsonify
from db.mysql import get_db
import json

bp = Blueprint('review', __name__, url_prefix='/api/review')


@bp.route('/create', methods=['POST'])
def create_review():
    """创建评价"""
    try:
        data = request.get_json()
        print(f"收到评价请求: {data}")
        
        if not data:
            return jsonify({'code': 1, 'msg': '请求数据为空'})
        
        order_no = data.get('order_id')
        food_id = data.get('food_id')
        user_id = data.get('user_id', 1)
        rating = data.get('rating')
        content = data.get('content')
        
        print(f"参数: order_no={order_no}, food_id={food_id}, user_id={user_id}, rating={rating}")
        
        if not order_no:
            return jsonify({'code': 1, 'msg': '订单号不能为空'})
        
        if not food_id:
            return jsonify({'code': 1, 'msg': '菜品ID不能为空'})
        
        if not rating or rating < 1 or rating > 5:
            return jsonify({'code': 1, 'msg': '评分必须在1-5之间'})
        
        if not content or not content.strip():
            return jsonify({'code': 1, 'msg': '评价内容不能为空'})
        
        conn = get_db()
        cursor = conn.cursor()
        
        # 根据订单号查询订单ID
        cursor.execute('SELECT id FROM orders WHERE order_no = %s', (order_no,))
        order = cursor.fetchone()
        
        print(f"查询订单结果: {order}")
        
        if not order:
            cursor.close()
            conn.close()
            return jsonify({'code': 1, 'msg': f'订单不存在: {order_no}'})
        
        order_id = order['id']
        
        # 检查是否已评价
        cursor.execute(
            'SELECT id FROM review WHERE order_id = %s AND food_id = %s AND user_id = %s',
            (order_id, food_id, user_id)
        )
        existing = cursor.fetchone()
        
        if existing:
            cursor.close()
            conn.close()
            return jsonify({'code': 1, 'msg': '您已经评价过这道菜了'})
        
        # 插入评价
        cursor.execute("""
            INSERT INTO review (order_id, food_id, user_id, rating, content)
            VALUES (%s, %s, %s, %s, %s)
        """, (order_id, food_id, user_id, rating, content))
        
        conn.commit()
        review_id = cursor.lastrowid
        
        cursor.close()
        conn.close()
        
        print(f"评价成功: review_id={review_id}")
        
        return jsonify({'code': 0, 'msg': '评价成功', 'data': {'review_id': review_id}})
        
    except Exception as e:
        print(f"评价失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'code': 1, 'msg': f'评价失败: {str(e)}'})


@bp.route('/list', methods=['GET'])
def get_reviews():
    """获取评价列表"""
    try:
        food_id = request.args.get('food_id')
        sort_by = request.args.get('sort_by', 'latest')
        page = int(request.args.get('page', 1))
        page_size = int(request.args.get('page_size', 10))
        offset = (page - 1) * page_size
        
        conn = get_db()
        cursor = conn.cursor()
        
        where_sql = "WHERE r.status = 1"
        params = []
        
        if food_id:
            where_sql += " AND r.food_id = %s"
            params.append(food_id)
        
        if sort_by == 'hottest':
            order_sql = "ORDER BY r.like_count DESC, r.create_time DESC"
        else:
            order_sql = "ORDER BY r.create_time DESC"
        
        sql = f"""
            SELECT r.*, u.nickname, u.avatar
            FROM review r
            JOIN user u ON r.user_id = u.id
            {where_sql}
            {order_sql}
            LIMIT %s OFFSET %s
        """
        cursor.execute(sql, params + [page_size, offset])
        reviews = cursor.fetchall()
        
        for review in reviews:
            if review.get('images'):
                try:
                    review['images'] = json.loads(review['images'])
                except:
                    review['images'] = []
            else:
                review['images'] = []
        
        count_sql = f"SELECT COUNT(*) as total FROM review r {where_sql}"
        cursor.execute(count_sql, params)
        total = cursor.fetchone()['total']
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'code': 0,
            'msg': 'success',
            'data': {
                'list': reviews,
                'total': total,
                'page': page,
                'page_size': page_size,
                'has_more': offset + page_size < total
            }
        })
        
    except Exception as e:
        print(f"查询评价失败: {str(e)}")
        return jsonify({'code': 1, 'msg': f'查询失败: {str(e)}'})


@bp.route('/reaction', methods=['POST'])
def add_reaction():
    """添加点赞/踩"""
    try:
        data = request.get_json()
        review_id = data.get('review_id')
        user_id = data.get('user_id', 1)
        reaction_type = data.get('type')
        
        if not review_id or not reaction_type:
            return jsonify({'code': 1, 'msg': '参数不完整'})
        
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute(
            'SELECT id, type FROM review_reaction WHERE review_id = %s AND user_id = %s',
            (review_id, user_id)
        )
        existing = cursor.fetchone()
        
        if existing:
            if existing['type'] == reaction_type:
                cursor.execute(
                    'DELETE FROM review_reaction WHERE review_id = %s AND user_id = %s',
                    (review_id, user_id)
                )
                if reaction_type == 1:
                    cursor.execute('UPDATE review SET like_count = like_count - 1 WHERE id = %s', (review_id,))
                else:
                    cursor.execute('UPDATE review SET dislike_count = dislike_count - 1 WHERE id = %s', (review_id,))
            else:
                cursor.execute(
                    'UPDATE review_reaction SET type = %s WHERE review_id = %s AND user_id = %s',
                    (reaction_type, review_id, user_id)
                )
                if reaction_type == 1:
                    cursor.execute('UPDATE review SET like_count = like_count + 1, dislike_count = dislike_count - 1 WHERE id = %s', (review_id,))
                else:
                    cursor.execute('UPDATE review SET like_count = like_count - 1, dislike_count = dislike_count + 1 WHERE id = %s', (review_id,))
        else:
            cursor.execute(
                'INSERT INTO review_reaction (review_id, user_id, type) VALUES (%s, %s, %s)',
                (review_id, user_id, reaction_type)
            )
            if reaction_type == 1:
                cursor.execute('UPDATE review SET like_count = like_count + 1 WHERE id = %s', (review_id,))
            else:
                cursor.execute('UPDATE review SET dislike_count = dislike_count + 1 WHERE id = %s', (review_id,))
        
        conn.commit()
        
        cursor.execute('SELECT like_count, dislike_count FROM review WHERE id = %s', (review_id,))
        counts = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'code': 0,
            'msg': '操作成功',
            'data': {
                'like_count': counts['like_count'],
                'dislike_count': counts['dislike_count']
            }
        })
        
    except Exception as e:
        print(f"操作失败: {str(e)}")
        return jsonify({'code': 1, 'msg': f'操作失败: {str(e)}'})