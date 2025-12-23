import paho.mqtt.client as mqtt
import json
import time

# MQTT核心配置（与采集客户端一致）
BROKER_HOST = "localhost"
BROKER_PORT = 1883
TOPIC_SENSOR = "campus/plant/sensor"    # 订阅传感器数据主题
TOPIC_CONTROL = "campus/plant/control"  # 发布控制指令主题
SOIL_HUMIDITY_LOW = 30.0  # 灌溉启动阈值（土壤湿度低于30%启动）
SOIL_HUMIDITY_HIGH = 70.0 # 灌溉停止阈值（土壤湿度高于70%停止）

# 接收到传感器数据后的回调函数（核心逻辑）
def on_message(client, userdata, msg):
    # 判断消息来自传感器主题
    if msg.topic == TOPIC_SENSOR:
        # 解析JSON格式的传感器数据
        sensor_data = json.loads(msg.payload.decode())
        soil_humidity = sensor_data["soil_humidity"]  # 提取土壤湿度
        control_cmd = {"irrigation": "off", "status": "normal"}  # 初始化控制指令
        
        # 根据土壤湿度判断是否灌溉
        if soil_humidity < SOIL_HUMIDITY_LOW:
            control_cmd["irrigation"] = "on"
            control_cmd["status"] = "irrigating"
            print(f"土壤湿度{soil_humidity}% < 阈值{SOIL_HUMIDITY_LOW}%，启动灌溉")
        elif soil_humidity > SOIL_HUMIDITY_HIGH:
            control_cmd["irrigation"] = "off"
            control_cmd["status"] = "stop_irrigate"
            print(f"土壤湿度{soil_humidity}% > 阈值{SOIL_HUMIDITY_HIGH}%，停止灌溉")
        else:
            print(f"土壤湿度{soil_humidity}%，无需灌溉")
        
        # 发布控制指令到执行器主题
        client.publish(TOPIC_CONTROL, json.dumps(control_cmd), qos=1)

# 初始化MQTT客户端
client = mqtt.Client()
client.on_message = on_message  # 绑定消息回调函数
client.connect(BROKER_HOST, BROKER_PORT, keepalive=60)  # 连接Broker
client.subscribe(TOPIC_SENSOR, qos=1)  # 订阅传感器主题，QoS等级1

# 保持连接并持续处理消息（循环阻塞）
print("控制服务端已启动，等待传感器数据...（按Ctrl+C停止）")
client.loop_forever()