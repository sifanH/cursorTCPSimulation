from flask import Flask, request, jsonify

app = Flask(__name__)

# 定义接口：POST 请求，地址 /m1
@app.route('/wms', methods=['POST'])
def receive_message():
    """接收 Postman 发送的消息并返回响应"""
    # 1. 获取 Postman 发送的消息（兼容 JSON、表单、普通参数）
    # 优先获取 JSON 格式数据（Postman 最常用）
    if request.is_json:
        data = request.get_json()  # 解析 JSON 数据
    else:
        # 兼容表单/URL 参数格式
        data = request.form.to_dict() or request.args.to_dict()

    # 2. 打印接收到的消息（控制台可见）
    print("接收到 Postman 发送的消息：", data)

    # 3. 返回响应给 Postman（JSON 格式，更规范）
    if not data:
        return jsonify({"code": 1, "msg": "接口已收到请求，但未接收到消息内容！"}), 200
    return jsonify({
        "code": 0,
        "msg": "接口成功接收消息",
        "received_data": data
    }), 200