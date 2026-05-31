def success(data=None, msg='success'):
    """成功响应"""
    return {
        'code': 0,
        'msg': msg,
        'data': data
    }

def error(msg='error', code=1, data=None):
    """错误响应"""
    return {
        'code': code,
        'msg': msg,
        'data': data
    }