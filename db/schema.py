from db.connection import get_db_connection

def create_dim_customers_table():
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                        CREATE TABLE IF NOT EXISTS dim_customers (customer_id VARCHAR PRIMARY KEY,
                        customer_unique_id VARCHAR,
                        customer_zip_code_prefix INT,
                        customer_city VARCHAR,
                        customer_state VARCHAR(2));
                        """)
            print("Tabela dim_customers criada com sucesso.")
    except Exception as e:
        print(f"Erro ao criar a tabela dim_customers: {e}")

def create_dim_sellers_table():
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                       CREATE TABLE IF NOT EXISTS dim_sellers (seller_id VARCHAR PRIMARY KEY,
                       seller_zip_code_prefix INT,
                       seller_city VARCHAR,
                       seller_state VARCHAR(2));
                       """)
            print("Tabela dim_sellers criada com sucesso.")
    except Exception as e:
        print(f"Erro ao criar a tabela dim_sellers: {e}")
            
def create_dim_products_table():
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                       CREATE TABLE IF NOT EXISTS dim_products (product_id VARCHAR PRIMARY KEY,
                       product_category_name VARCHAR,
                       product_name_lenght NUMERIC,
                       product_description_lenght NUMERIC,
                       product_photos_qty NUMERIC,
                       product_weight_g NUMERIC,
                       product_length_cm NUMERIC,
                       product_height_cm NUMERIC,
                       product_width_cm NUMERIC,
                       flag_missing_category BOOLEAN);
                       """)
            print("Tabela dim_products criada com sucesso.")
    except Exception as e:
        print(f"Erro ao criar a tabela dim_products: {e}")

def create_dim_orders_table():
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                       CREATE TABLE IF NOT EXISTS dim_orders (order_id VARCHAR PRIMARY KEY,
                       customer_id VARCHAR,
                       order_status VARCHAR,
                       order_purchase_timestamp TIMESTAMP,
                       order_approved_at TIMESTAMP,
                       order_delivered_carrier_date TIMESTAMP,
                       order_delivered_customer_date TIMESTAMP,
                       order_estimated_delivery_date TIMESTAMP,
                       order_purchase_year NUMERIC,
                       order_purchase_month VARCHAR,
                       order_delivery_time NUMERIC,
                       order_is_delayed BOOLEAN,
                       flag_delivery_error BOOLEAN, 
                       CONSTRAINT fk_orders_customer FOREIGN KEY (customer_id) REFERENCES dim_customers(customer_id));
                       """)
            print("Tabela dim_orders criada com sucesso.")
    except Exception as e:
        print(f"Erro ao criar a tabela dim_orders: {e}")

        
def create_order_items_table():
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""CREATE TABLE IF NOT EXISTS order_items (order_id VARCHAR,
                       order_item_id INT, 
                       product_id VARCHAR, 
                       seller_id VARCHAR, 
                       shipping_limit_date TIMESTAMP, 
                       price NUMERIC(10,2), 
                       freight_value NUMERIC(10,2),
                       PRIMARY KEY (order_id, order_item_id),
                       CONSTRAINT fk_order_items_order FOREIGN KEY (order_id) REFERENCES dim_orders(order_id),
                       CONSTRAINT fk_order_items_product FOREIGN KEY (product_id) REFERENCES dim_products(product_id),
                       CONSTRAINT fk_order_items_seller FOREIGN KEY (seller_id) REFERENCES dim_sellers(seller_id));
                       """)
            print("Tabela order_items criada com sucesso.")
    except Exception as e:
        print(f"Erro ao criar a tabela order_items: {e}")

        
def create_dim_payments_table():
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                        CREATE TABLE IF NOT EXISTS dim_payments (order_id VARCHAR,
                        max_payment_sequential INT,
                        payment_types VARCHAR,
                        max_payment_installments INT,
                        total_payment NUMERIC(10,2),
                        PRIMARY KEY (order_id, max_payment_sequential),
                        CONSTRAINT fk_dim_payments_order FOREIGN KEY (order_id) REFERENCES dim_orders(order_id));""")
            print("Tabela dim_payments criada com sucesso.")
    except Exception as e:
        print(f"Erro ao criar a tabela dim_payments: {e}")

def create_fact_sales_table():
    try:
        with get_db_connection() as conn:
            cur = conn.cursor()
            create_fact_table_query = """
                CREATE TABLE IF NOT EXISTS fact_sales AS
                SELECT 
                    oi.order_id,
                    oi.order_item_id,
                    oi.product_id,
                    oi.seller_id,
                    o.order_status,
                    o.order_purchase_timestamp AS purchase_date,
                    o.order_purchase_year AS purchase_year,
                    o.order_purchase_month AS purchase_month,
                    o.order_delivered_customer_date AS delivery_date,
                    o.order_estimated_delivery_date AS estimated_delivery_date,
                    o.order_delivery_time AS delivery_time_days,
                    o.order_is_delayed as is_delayed,
                    dp.total_payment,
                    o.customer_id,
                    dc.customer_state
                FROM order_items oi
                INNER JOIN dim_orders o ON oi.order_id = o.order_id
                LEFT JOIN dim_customers dc ON o.customer_id = dc.customer_id
                LEFT JOIN dim_payments dp ON oi.order_id = dp.order_id;
                """    
            cur.execute(create_fact_table_query)
            print("Tabela fact_sales criada com sucesso.")
    except Exception as e:
        print(f"Erro ao criar a tabela fact_sales: {e}")
     
def create_all_tables():
    create_dim_customers_table()
    create_dim_sellers_table()
    create_dim_products_table()
    create_dim_orders_table()
    create_order_items_table()
    create_dim_payments_table()
    
    
if __name__ == "__main__":
    create_all_tables()
    create_fact_sales_table()