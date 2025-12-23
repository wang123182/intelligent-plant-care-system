from flask import Flask, render_template, jsonify
import paho.mqtt.client as mqtt
import json
from threading import Thread  # 多线程：同时运行Web服务和MQTT订阅

# 初始化Flask应用（Web服务核心）
app = Flask(__name__)

# 全局变量：存储实时数据（供前端访问）
realtime_data = {
    "soil_humidity": 0.0,
    "air_temp": 0.0,
    "air_humidity": 0.0,
    "light_intensity": 0.0,
    "irrigation_status": "off",
    "device_status": "normal"
}

# MQTT消息回调函数：更新实时数据
def on_message(client, userdata, msg):
    global realtime_data  # 声明使用全局变量
    # 接收传感器数据并更新
    if msg.topic == "campus/plant/sensor":
        sensor_data = json.loads(msg.payload.decode())
        realtime_data.update(sensor_data)  # 覆盖更新传感器数据
    # 接收控制指令并更新状态
    elif msg.topic == "campus/plant/control":
        control_data = json.loads(msg.payload.decode())
        realtime_data["irrigation_status"] = control_data["irrigation"]
        realtime_data["device_status"] = control_data["status"]

# MQTT订阅线程（独立于Web服务，避免阻塞）
def mqtt_subscribe():
    client = mqtt.Client()
    client.on_message = on_message  # 绑定回调函数
    client.connect("localhost", 1883, 60)  # 连接Broker
    # 同时订阅传感器和控制主题
    client.subscribe(["campus/plant/sensor", "campus/plant/control"], qos=1)
    client.loop_forever()  # 持续监听消息

# Web路由：首页（可视化界面）
@app.route('/')
def index():
    # 渲染前端页面，并传递初始实时数据
    return render_template('index.html', data=realtime_data)

# Web接口：提供实时数据（供前端AJAX定时请求）
@app.route('/api/realtime_data')
def get_realtime_data():
    return jsonify(realtime_data)  # 返回JSON格式数据

# Web接口：手动控制灌溉（前端按钮调用）
@app.route('/api/control/<action>')
def control_irrigation(action):
    global realtime_data
    # 创建临时MQTT客户端，发布控制指令
    client = mqtt.Client()
    client.connect("localhost", 1883, 60)
    if action == "on":
        # 发布“启动灌溉”指令
        client.publish("campus/plant/control", json.dumps({"irrigation": "on", "status": "manual_irrigating"}))
        realtime_data["irrigation_status"] = "on"
        return jsonify({"status": "success", "msg": "手动灌溉已启动"})
    elif action == "off":
        # 发布“停止灌溉”指令
        client.publish("campus/plant/control", json.dumps({"irrigation": "off", "status": "manual_stop"}))
        realtime_data["irrigation_status"] = "off"
        return jsonify({"status": "success", "msg": "手动灌溉已停止"})
    else:
        return jsonify({"status": "error", "msg": "无效指令！仅支持on/off"})

# 程序入口（运行Web服务）
if __name__ == '__main__':
    # 启动MQTT订阅线程（守护线程，Web服务停止时自动结束）
    mqtt_thread = Thread(target=mqtt_subscribe, daemon=True)
    mqtt_thread.start()
    # 启动Flask Web服务：host=0.0.0.0允许局域网访问，port=5000为端口
    app.run(host='0.0.0.0', port=5000, debug=True)