# server-python/services/pay_service.py
import hashlib
import time
import random
import string
import json

# 开发环境设为True，跳过真实支付（不需要商户号）
DEBUG_PAY = True

# 微信支付配置（真实支付时需要填写）
WXPAY_CONFIG = {
    'appid': 'wx08202de75d555f39',  # 小程序AppID
    'mch_id': '',                    # 商户号（真实支付时需要）
    'api_key': '',                   # API密钥（真实支付时需要）
    'cert_path': './cert/apiclient_cert.pem',
    'key_path': './cert/apiclient_key.pem',
    'notify_url': 'https://yourdomain.com/api/pay/notify',
    'trade_type': 'JSAPI'
}


class WXPayService:
    """微信支付服务"""

    @staticmethod
    def generate_nonce_str(length=32):
        """生成随机字符串"""
        return ''.join(random.choices(string.ascii_letters + string.digits, k=length))

    @staticmethod
    def generate_sign(data, key):
        """生成签名（真实支付时使用）"""
        # 排序
        sorted_data = sorted(data.items())
        # 拼接
        sign_str = '&'.join([f'{k}={v}' for k, v in sorted_data if v])
        sign_str += f'&key={key}'
        # MD5加密
        sign = hashlib.md5(sign_str.encode('utf-8')).hexdigest().upper()
        return sign

    @staticmethod
    def unified_order(order_no, total_fee, openid, description='点单订单'):
        """统一下单接口"""
        
        # 开发环境模拟支付
        if DEBUG_PAY:
            print(f"【模拟支付】订单号: {order_no}, 金额: ¥{total_fee}, 用户: {openid}")
            return {
                'success': True,
                'prepay_id': f'mock_prepay_{order_no}_{int(time.time())}',
                'nonce_str': WXPayService.generate_nonce_str(),
                'is_mock': True
            }
        
        # 真实支付（需要商户号）
        if not WXPAY_CONFIG['mch_id'] or not WXPAY_CONFIG['api_key']:
            return {
                'success': False,
                'error_msg': '请先配置微信支付商户号和API密钥'
            }
        
        import requests
        
        params = {
            'appid': WXPAY_CONFIG['appid'],
            'mch_id': WXPAY_CONFIG['mch_id'],
            'nonce_str': WXPayService.generate_nonce_str(),
            'body': description,
            'out_trade_no': order_no,
            'total_fee': int(total_fee * 100),  # 转为分
            'spbill_create_ip': '127.0.0.1',
            'notify_url': WXPAY_CONFIG['notify_url'],
            'trade_type': 'JSAPI',
            'openid': openid
        }

        # 生成签名
        params['sign'] = WXPayService.generate_sign(params, WXPAY_CONFIG['api_key'])

        # 发送请求
        url = 'https://api.mch.weixin.qq.com/pay/unifiedorder'
        try:
            response = requests.post(url, data=params, timeout=10)
            result = response.json()

            if result.get('return_code') == 'SUCCESS' and result.get('result_code') == 'SUCCESS':
                return {
                    'success': True,
                    'prepay_id': result['prepay_id'],
                    'nonce_str': params['nonce_str'],
                    'is_mock': False
                }
            else:
                return {
                    'success': False,
                    'error_msg': result.get('return_msg', '支付失败')
                }
        except Exception as e:
            return {'success': False, 'error_msg': str(e)}

    @staticmethod
    def get_pay_params(prepay_id, nonce_str):
        """获取小程序支付参数"""
        
        if DEBUG_PAY:
            # 开发环境模拟支付参数
            return {
                'timeStamp': str(int(time.time())),
                'nonceStr': nonce_str,
                'package': f'prepay_id={prepay_id}',
                'signType': 'MD5',
                'paySign': 'mock_sign_for_debug',
                'is_mock': True
            }
        
        # 真实支付参数生成
        params = {
            'appId': WXPAY_CONFIG['appid'],
            'timeStamp': str(int(time.time())),
            'nonceStr': nonce_str,
            'package': f'prepay_id={prepay_id}',
            'signType': 'MD5'
        }

        # 生成签名
        pay_sign = WXPayService.generate_sign(params, WXPAY_CONFIG['api_key'])
        params['paySign'] = pay_sign
        del params['appId']

        return params

    @staticmethod
    def is_debug_mode():
        """是否调试模式"""
        return DEBUG_PAY