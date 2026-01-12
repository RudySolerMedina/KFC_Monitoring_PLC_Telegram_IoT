import paho.mqtt.client as mqtt
import requests
from datetime import datetime

TOKEN = "xxxxx"
CHAT_ID = "xxxxx"
BROKER = "xxxx"
PORT = 1883

# Add restaurants here
restaurants = ["wb_Nevinnomyssk", "wb_Nevinnomyssk2", "wb_Nevinnomyssk3"]

status = {}


def send_telegram(text, restaurant=""):
    """Send simple Telegram message"""
    if restaurant:
        text = f"🏪 {restaurant}\n\n{text}"
    else:
        text = f"🤖 KFC Monitor\n{text}"

    try:
        requests.post(
            f"https://api.telegram.org/bot{TOKEN}/sendMessage",
            data={"chat_id": CHAT_ID, "text": text, "parse_mode": "HTML"},
            timeout=5
        )
    except:
        pass


# ✅ CORREGIDO para paho-mqtt 2.0+
def on_connect(client, userdata, flags, rc, properties):
    if rc == 0:
        # Subscribe to all restaurants
        for r in restaurants:
            client.subscribe(f"/client/{r}/bridge_status")

        # Startup message WITH BROKER INFO
        start_msg = f"🚀 MQTT Monitor Started\n" \
                    f"📊 Monitoring: {len(restaurants)} Restaurants\n" \
                    f"📡 Broker: {BROKER}:{PORT}\n"
        send_telegram(start_msg)


def on_message(client, userdata, msg):
    topic = msg.topic
    payload = msg.payload.decode().lower()
    time_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Get restaurant name
    r = topic.split("/")[2]

    # Check status
    if "connect" in payload or payload == "1":
        new = 1
        msg_text = f"✅ Initial Status\n📊 Status: CONNECTED\n🕐 Time: {time_now}"
    elif "disconnect" in payload or payload == "0":
        new = 0
        msg_text = f"❌ Status Changed\n📊 Status: DISCONNECTED\n🕐 Time: {time_now}"
    else:
        return

    # Send message if status changed
    if r not in status or status[r] != new:
        status[r] = new
        send_telegram(msg_text, r)
        print(f"{time_now} {r}: {'CONNECTED' if new == 1 else 'DISCONNECTED'}")


# ✅ IMPORTANTE: Usar CallbackAPIVersion.VERSION2
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message
client.connect(BROKER, PORT, 60)

print(f"🤖 KFC Monitor running for {len(restaurants)} restaurants")
print(f"📡 Broker: {BROKER}:{PORT}")
print("✅ Using paho-mqtt version 2.1.0 (no warnings)")
client.loop_forever()