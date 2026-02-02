from pathlib import Path
from db.connection import get_db_connection
import pandas as pd

def run_sql_query(conn, path):
    sql = Path(path).read_text(encoding='utf-8')
    with conn.cursor() as cursor:
        cursor.execute(sql)
        if cursor.description:
            columns = [desc[0] for desc in cursor.description]
            rows = cursor.fetchall()
            return columns, rows
    return None, None

def execute_business_questions():
    queries = {
        "faturamento_mes_ano": "queries/faturamento_mes_ano.sql",
        "ticket_medio_cliente": "queries/ticket_medio_cliente.sql",
        "tempo_medio_entrega_estado": "queries/tempo_medio_entrega_estado.sql",
        "top_categoria_faturamento": "queries/top_categoria_faturamento.sql",
        "percentual_entregas_atrasadas": "queries/percentual_entregas_atrasadas.sql"
    }
    results = {}
    
    output_path = Path("outputs")
    output_path.mkdir(exist_ok=True)
    
    with get_db_connection() as conn:
        for key, query_path in queries.items():
            cols, rows = run_sql_query(conn, query_path)
            if not rows:
                results[key] = None
                continue
            df = pd.DataFrame.from_records(rows, columns=cols)
            csv_path = output_path / f"{key}.csv"
            df.to_csv(csv_path, index=False)
            results[key] = {
                "dataframe": df,
                "csv_path": str(csv_path),
                "row_count": len(df)
            }
    return results