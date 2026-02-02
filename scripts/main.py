from db.schema import create_all_tables
from db.connection import get_db_connection
from .data_loader import get_dataset_path
from .transform import transform_all
from .load import load_all
from .business_questions import execute_business_questions
from pathlib import Path
import os
import argparse

# Define paths
raw_data_path = get_dataset_path()
transformed_data_path = os.getenv('TRANSFORMED_PATH')



def run_pipeline(run_questions: bool = False):
    

    # Cria diretório se não existir
    try:
        os.makedirs(transformed_data_path, exist_ok=True)
        print(f"Diretório {transformed_data_path} criado ou já existe.")
    except Exception as e:
        print(f"Erro ao criar o diretório {transformed_data_path}: {e}")
    
    #Aplica transformações
    try:
        print("Iniciando transformação dos dados...")
        transform_all(raw_data_path, transformed_data_path)
    except Exception as e:
        print(f"Erro ao transformar os dados: {e}")  
    
    # Define as tabelas do banco de dados
    try:
        create_all_tables()
    except Exception as e:
        print(f"Erro ao criar tabelas: {e}")
    
    try:
        print("Iniciando carregamento dos dados...")
        load_all(transformed_data_path)
    except Exception as e:
        print(f"Erro ao carregar os dados: {e}")
        
    
        
def parse_arg():
    parser = argparse.ArgumentParser(description="Roda o pipeline de ETL, armazena no banco de dados e gera tabela analítica.")
    parser.add_argument('--questions', action='store_true', help="Executa as perguntas de negócio após o pipeline.")
    return parser.parse_args() 

if __name__ == "__main__":
    args = parse_arg()
    if args.questions:
        results = execute_business_questions()
        for key, values in results.items():
            if values is None:
                print(f"===='{key}'=====")
                print("Nenhum dado retornado.")
                continue
            print(f"===='{key}'=====")
            print(f"Caminho do CSV: {values['csv_path']}")
            print(f"Quantidade de linhas: {values['row_count']}")
    else:
        run_pipeline(run_questions=args.questions)
        print("Pipeline concluído com sucesso.")
    
    