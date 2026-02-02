from db.connection import get_db_connection
from db.schema import create_fact_sales_table
from psycopg2.extras import execute_batch
import pandas as pd




def add_to_db(path, table_name, columns, conflict_key):
    try:
        df = pd.read_csv(f'{path}')
    except Exception as e:
        print(f"Erro ao ler o dataset: {e}")
        return
    df = df.where(pd.notna(df), None)
    data = list(df[columns].itertuples(index=False, name=None))
    placeholder = ', '.join(['%s'] * len(columns))
    conflict_sql = ", ".join(conflict_key)
    query = f"""
        INSERT INTO {table_name} ({', '.join(columns)})
        VALUES ({placeholder})
        ON CONFLICT ({conflict_sql}) DO NOTHING;
        """
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            execute_batch(cursor, query, data, page_size=1000)
            conn.commit()
            print(f"Dados inseridos com sucesso na tabela {table_name}.")
    except Exception as e:
        print(f"Erro ao inserir dados na tabela {table_name}: {e}")
        
def add_customers(path):
    csv_path = f'{path}/olist_customers_transformed.csv'
    table_name = 'dim_customers'
    columns = ['customer_id', 'customer_unique_id', 'customer_zip_code_prefix', 'customer_city', 'customer_state']
    conflict_key = ['customer_id']
    add_to_db(csv_path, table_name, columns, conflict_key)
    
def add_sellers(path):
    csv_path = f'{path}/olist_sellers_transformed.csv'
    table_name = 'dim_sellers'
    columns = ['seller_id', 'seller_zip_code_prefix', 'seller_city', 'seller_state']
    conflict_key = ['seller_id']
    add_to_db(csv_path, table_name, columns, conflict_key)
    
def add_products(path):
    csv_path = f'{path}/olist_products_transformed.csv'
    table_name = 'dim_products'
    columns = ['product_id', 'product_category_name', 'product_name_lenght', 'product_description_lenght',
               'product_photos_qty', 'product_weight_g', 'product_length_cm', 'product_height_cm',
               'product_width_cm', 'flag_missing_category']
    conflict_key = ['product_id']
    add_to_db(csv_path, table_name, columns, conflict_key)

def add_orders(path):
    csv_path = f'{path}/olist_orders_transformed.csv'
    table_name = 'dim_orders'
    columns = ['order_id', 'customer_id', 'order_status', 'order_purchase_timestamp', 'order_approved_at',
               'order_delivered_carrier_date', 'order_delivered_customer_date', 'order_estimated_delivery_date',
               'order_purchase_year', 'order_purchase_month', 'order_delivery_time', 'order_is_delayed', 'flag_delivery_error']
    conflict_key = ['order_id']
    add_to_db(csv_path, table_name, columns, conflict_key)
    
def add_order_items(path):
    csv_path = f'{path}/olist_order_items_transformed.csv'
    table_name = 'order_items'
    columns = ['order_id', 'order_item_id', 'product_id', 'seller_id', 'shipping_limit_date',
               'price', 'freight_value']
    conflict_key = ['order_id', 'order_item_id']
    add_to_db(csv_path, table_name, columns, conflict_key)
    
def add_order_payments(path):
    csv_path = f'{path}/olist_order_payments_transformed.csv'
    table_name = 'dim_payments'
    columns = ['order_id', 'total_payment', 'max_payment_sequential', 'max_payment_installments', 'payment_types']
    conflict_key = ['order_id', 'max_payment_sequential']
    add_to_db(csv_path, table_name, columns, conflict_key)


def load_all(path):
    add_customers(path)
    add_sellers(path)
    add_products(path)
    add_orders(path)
    add_order_items(path)
    add_order_payments(path)
    create_fact_sales_table()
    
if __name__ == "__main__":
    data_path = 'data/transformed'
    add_customers(data_path)
    add_sellers(data_path)
    add_products(data_path)
    add_orders(data_path)
    add_order_items(data_path)
    add_order_payments(data_path)
    create_fact_sales_table()