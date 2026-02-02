import pandas as pd
import re
import os
from .data_loader import get_dataset_path
from db.connection import get_db_connection

def title_pt(texto):
    if pd.isna(texto):
        return texto
        
    texto = texto.strip().title()
    return re.sub(r"\b(De|Da|Do|Dos|Das|E)\b", lambda m: m.group(1).lower(), texto)

def transform_customers(path, transformed_path):
    try:
        customers = pd.read_csv(f'{path}/olist_customers_dataset.csv')
    except Exception as e:
        print(f"Erro ao ler o dataset de clientes: {e}")
        return
    customers['customer_city'] = customers['customer_city'].apply(title_pt)
    customers['customer_state'] = customers['customer_state'].str.strip().str.upper()
    try:
        customers.to_csv(f'{transformed_path}/olist_customers_transformed.csv', index=False)
        return print ("Dataset de clientes transformado com sucesso.")
    except Exception as e:
        print(f"Erro ao salvar o dataset de clientes: {e}")

def transform_sellers(path, transformed_path):
    try:
        sellers = pd.read_csv(f'{path}/olist_sellers_dataset.csv')
    except Exception as e:
        print(f"Erro ao ler o dataset de vendedores: {e}")
        return
    sellers["seller_city"] = sellers["seller_city"].apply(title_pt)
    sellers["seller_state"] = sellers["seller_state"].str.strip().str.upper()
    try:
        sellers.to_csv(f'{transformed_path}/olist_sellers_transformed.csv', index=False)
        return print ("Dataset de vendedores transformado com sucesso.")
    except Exception as e:
        print(f"Erro ao salvar o dataset de vendedores: {e}")

def transform_products(path, transformed_path):
    try:
        products = pd.read_csv(f'{path}/olist_products_dataset.csv')
    except Exception as e:
        print(f"Erro ao ler o dataset de produtos: {e}")
        return
    products['flag_missing_category'] = products['product_category_name'].isna()
    try:
        products.to_csv(f'{transformed_path}/olist_products_transformed.csv', index=False)
        return print ("Dataset de produtos transformado com sucesso.")
    except Exception as e:
        print(f"Erro ao salvar o dataset de produtos: {e}")

def transform_orders(path, transformed_path):
    
    try:
        orders = pd.read_csv(f'{path}/olist_orders_dataset.csv')
    except Exception as e:
        print(f"Erro ao ler o dataset de pedidos: {e}")
        return
    orders['order_purchase_timestamp'] = pd.to_datetime(orders['order_purchase_timestamp'])
    orders['order_approved_at'] = pd.to_datetime(orders['order_approved_at'])
    orders['order_delivered_carrier_date'] = pd.to_datetime(orders['order_delivered_carrier_date'])
    orders['order_delivered_customer_date'] = pd.to_datetime(orders['order_delivered_customer_date'])
    orders['order_estimated_delivery_date'] = pd.to_datetime(orders['order_estimated_delivery_date'])
    orders['order_purchase_year'] = orders['order_purchase_timestamp'].dt.year
    mapa_mes = {
        1: "Janeiro", 2: "Fevereiro", 3: "Março", 4: "Abril",
        5: "Maio", 6: "Junho", 7: "Julho", 8: "Agosto",
        9: "Setembro", 10: "Outubro", 11: "Novembro", 12: "Dezembro"
    }
    orders['order_purchase_month'] = orders['order_purchase_timestamp'].dt.month.map(mapa_mes)
    mapa_status = {
    'delivered': 'entregue',
    'shipped': 'enviado',
    'invoiced': 'faturado',
    'processing': 'processando',
    'created': 'criado',
    'canceled': 'cancelado',
    'unavailable': 'indisponível'
    }
    orders['order_status_pt'] = orders['order_status'].map(mapa_status)
    orders['order_delivery_time'] = (orders['order_delivered_customer_date'] - orders['order_purchase_timestamp']).dt.days.astype('Int64')
    orders['order_is_delayed'] = (orders['order_delivered_customer_date'] - orders['order_estimated_delivery_date']).dt.days.astype('Int64') > 0
    orders['flag_delivery_error'] = (orders['order_status_pt'].isin(["entregue"])) & (orders['order_delivered_customer_date'].isna() | (orders['order_delivered_carrier_date'].isna()))
    try:
        orders.to_csv(f'{transformed_path}/olist_orders_transformed.csv', index=False)
        return print ("Dataset de pedidos transformado com sucesso.")
    except Exception as e:
        print(f"Erro ao salvar o dataset de pedidos: {e}")


def transform_order_payments(path, transformed_path):
    try:
        order_payments = pd.read_csv(f'{path}/olist_order_payments_dataset.csv')
        orders = pd.read_csv(f'{path}/olist_orders_dataset.csv')
    except Exception as e:
        print(f"Erro ao ler o dataset de pagamentos do pedido: {e}")
        return
    order_payments_summary = order_payments.groupby('order_id', as_index=False).agg(   
        total_payment = ('payment_value', 'sum'),
        max_payment_sequential = ('payment_sequential', 'max'),
        max_payment_installments = ('payment_installments', 'max'),
        payment_types = ('payment_type', lambda x: list(x.unique())))
    order_payments_summary['total_payment'] = order_payments_summary['total_payment'].round(2)
    order_payments_summary = order_payments_summary[order_payments_summary['order_id'].isin(orders['order_id'])]
    try:
        order_payments_summary.to_csv(f'{transformed_path}/olist_order_payments_transformed.csv', index=False)
        return print ("Dataset de pagamentos do pedido transformado com sucesso.")
    except Exception as e:
        print(f"Erro ao salvar o dataset de pagamentos do pedido: {e}")


def transform_order_items(path, transformed_path):
    try:
        order_items = pd.read_csv(f'{path}/olist_order_items_dataset.csv')
        orders = pd.read_csv(f'{path}/olist_orders_dataset.csv')
    except Exception as e:
        print(f"Erro ao ler o dataset de itens do pedido: {e}")
        return
    order_items['shipping_limit_date'] = pd.to_datetime(order_items['shipping_limit_date'])
    order_items = order_items[order_items['order_id'].isin(orders['order_id'])]
    try:
        order_items.to_csv(f'{transformed_path}/olist_order_items_transformed.csv', index=False)
        return print ("Dataset de itens do pedido transformado com sucesso.")
    except Exception as e:
        print(f"Erro ao salvar o dataset de itens do pedido: {e}")

def transform_products(path, transformed_path):
    try:
        products = pd.read_csv(f'{path}/olist_products_dataset.csv')
    except Exception as e:
        print(f"Erro ao ler o dataset de produtos: {e}")
        return
    products['flag_missing_category'] = products['product_category_name'].isna()
    try:
        products.to_csv(f'{transformed_path}/olist_products_transformed.csv', index=False)
        return print ("Dataset de produtos transformado com sucesso.")
    except Exception as e:
        print(f"Erro ao salvar o dataset de produtos: {e}")

def transform_all(path, transformed_path):
    transform_customers(path, transformed_path)
    transform_sellers(path, transformed_path)
    transform_products(path, transformed_path)
    transform_orders(path, transformed_path)
    transform_order_payments(path, transformed_path)
    transform_order_items(path, transformed_path)

if __name__ == "__main__":
    DATA_PATH = get_dataset_path()
    TRANSFORMED_PATH = os.getenv("TRANSFORMED_PATH", "./data/transformed")
    print("Iniciando transformação completa dos datasets...")
    transform_all(DATA_PATH, TRANSFORMED_PATH)
    print("Processo finalizado.")
