import paho.mqtt.client as mqtt
import random
import time
import json

# MQTT Broker配置（本地运行，默认地址和端口）
BROKER_HOST = "localhost"  # Broker地址（本地测试用localhost）
BROKER_PORT = 1883  # 默认端口，若被占用可修改（需同步其他文件）
TOPIC_SENSOR = "campus/plant/sensor"  # 传感器数据发布主题（前后端需一致）

# 模拟传感器数据采集（实际场景替换为硬件接口代码）
def get_sensor_data():
    # 生成模拟数据，符合实际场景范围
    data = {
        "soil_humidity": round(random.uniform(20, 85), 1),  # 土壤湿度：20%-85%
        "air_temp": round(random.uniform(15, 35), 1),       # 环境温度：15-35℃
        "air_humidity": round(random.uniform(30, 70), 1),   # 环境湿度：30%-70%
        "light_intensity": round(random.uniform(1000, 8000), 0)  # 光照强度：1000-8000lux
    }
    return data

# 连接MQTT Broker
client = mqtt.Client()  # 创建MQTT客户端实例
client.connect(BROKER_HOST, BROKER_PORT, keepalive=60)  # 连接Broker，超时时间60秒

# 循环发布传感器数据（间隔2秒，模拟实时采集）
try:
    while True:
        sensor_data = get_sensor_data()  # 获取传感器数据
        # 发布数据：主题、JSON格式数据、QoS等级1（确保消息送达）
        client.publish(TOPIC_SENSOR, json.dumps(sensor_data), qos=1)
        print(f"已发布传感器数据：{sensor_data}")  # 终端打印日志，便于调试
        time.sleep(2)  # 间隔2秒采集一次
except KeyboardInterrupt:
    # 按Ctrl+C停止程序时，断开MQTT连接
    client.disconnect()
    print("数据采集客户端已断开连接")