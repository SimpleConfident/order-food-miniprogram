# server-python/config/wxpay_config.py

# 微信支付配置（需要从微信支付商户平台获取）
WXPAY_CONFIG = {
    'appid': 'wx08202de75d555f39',  # 小程序AppID
    'mch_id': '',                    # 商户号（需要申请）
    'api_key': '',                   # API密钥
    'cert_path': './cert/apiclient_cert.pem',  # 证书路径
    'key_path': './cert/apiclient_key.pem',
    'notify_url': 'https://yourdomain.com/api/pay/notify',  # 支付回调地址
    'trade_type': 'JSAPI'
}

# 开发环境配置（测试用，不真实扣款）
DEBUG_PAY = True  # 开发时设为True，跳过真实支付