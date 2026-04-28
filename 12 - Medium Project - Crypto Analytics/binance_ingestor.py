import websocket
import json
from confluent_kafka import Producer
import sys

# Cấu hình Kafka
conf = {
    'bootstrap.servers': 'localhost:9092',
    'client.id': 'binance-ingestor'
}

producer = Producer(conf)
topic_name = 'binance_trades'

def delivery_report(err, msg):
    if err is not None:
        print(f' [!] Message delivery failed: {err}')
    else:
        # Không in ra quá nhiều để tránh lag terminal, chỉ in đại diện
        pass

def on_message(ws, message):
    data = json.loads(message)
    # Chuẩn hóa lại dữ liệu một chút trước khi gửi vào Kafka
    trade_data = {
        "symbol": data['s'],
        "price": float(data['p']),
        "quantity": float(data['q']),
        "trade_time": data['T'],
        "is_buyer_maker": data['m']
    }
    
    # Gửi vào Kafka
    producer.produce(
        topic_name, 
        key=trade_data['symbol'], 
        value=json.dumps(trade_data), 
        callback=delivery_report
    )
    producer.poll(0)
    print(f" [x] Sent to Kafka: {trade_data['symbol']} @ {trade_data['price']}")

def on_error(ws, error):
    print(f" [!] Error: {error}")

def on_close(ws, close_status_code, close_msg):
    print(" [###] Closed Connection [###] ")

def on_open(ws):
    print(" [+++] Connected to Binance WebSocket [+++] ")

if __name__ == "__main__":
    # Link WebSocket của Binance cho cặp BTC/USDT
    socket = "wss://stream.binance.com:9443/ws/btcusdt@trade"
    
    ws = websocket.WebSocketApp(
        socket,
        on_open=on_open,
        on_message=on_message,
        on_error=on_error,
        on_close=on_close
    )
    
    try:
        ws.run_forever()
    except KeyboardInterrupt:
        producer.flush()
        sys.exit()
