import psycopg2
import time
import random
from faker import Faker

# Khởi tạo Faker để tạo dữ liệu giả
fake = Faker()

# Cấu hình kết nối tới Postgres
db_config = {
    "host": "localhost",
    "database": "ecommerce",
    "user": "user",
    "password": "password",
    "port": "5432"
}

def generate_order():
    """Tạo một đơn hàng giả và chèn vào database"""
    try:
        conn = psycopg2.connect(**db_config)
        cur = conn.cursor()
        
        customer_name = fake.name()
        product_name = random.choice(["Laptop", "iPhone 15", "Mechanical Keyboard", "Monitor 4K", "Sony Headphone"])
        price = round(random.uniform(100, 2000), 2)
        
        sql = "INSERT INTO orders (customer_name, product_name, price) VALUES (%s, %s, %s)"
        cur.execute(sql, (customer_name, product_name, price))
        
        conn.commit()
        print(f" [x] Created order: {customer_name} bought {product_name} for ${price}")
        
        cur.close()
        conn.close()
    except Exception as e:
        print(f" [!] Error: {e}")

if __name__ == "__main__":
    print("--- Starting Order Generator (Press Ctrl+C to stop) ---")
    while True:
        generate_order()
        time.sleep(2)  # Cứ 2 giây tạo 1 đơn hàng mới
