# Teste prático – Engenharia de Dados

Pipeline de engenharia de dados em Python para o dataset público **Brazilian E‑Commerce Public Dataset by Olist**, com foco em ingestão, transformação, carga em banco relacional e modelagem analítica para responder perguntas de negócio definidas no enunciado do teste.

---

## Visão geral

O projeto implementa um pipeline **end‑to‑end** que:

- Lê múltiplos arquivos CSV da Olist (clientes, pedidos, itens, pagamentos, produtos, vendedores).
- Padroniza esquemas, trata qualidade de dados e cria colunas derivadas (ano, mês, tempo de entrega, flag de atraso).
- Persiste os dados em um banco PostgreSQL em tabelas normalizadas.
- Gera uma tabela fato `fact_sales` e dimensões (`dim_customer`, `dim_seller`, `dim_product`, etc.).
- Executa consultas SQL para responder às perguntas de negócio e exporta os resultados em CSV.

---

## Arquitetura e estrutura de pastas

Estrutura principal do repositório:

```text
.
├── data/
│   └── transformed/
│       ├── olist_customers_transformed.csv
│       ├── olist_order_items_transformed.csv
│       ├── olist_order_payments_transformed.csv
│       ├── olist_orders_transformed.csv
│       ├── olist_products_transformed.csv
│       └── olist_sellers_transformed.csv
├── db/
│   ├── __init__.py
│   ├── connection.py
│   └── schema.py
├── notebooks/
│   └── explore.ipynb
├── queries/
│   ├── faturamento_mes_ano.sql
│   ├── ticket_medio_cliente.sql
│   ├── tempo_medio_entrega_estado.sql
│   ├── top_categoria_faturamento.sql
│   └── percentual_entregas_atrasadas.sql
├── scripts/
│   ├── __init__.py
│   ├── data_loader.py
│   ├── transform.py
│   ├── load.py
│   ├── business.py
│   └── main.py
├── .env
├── requirements.txt
└── README.md
```
## Camadas lógicas:

- **Ingestão**: leitura dos CSVs transformados a partir de `data/transformed` (`data_loader.py`).
- **Transformação**: limpeza de valores nulos, remoção de duplicidades e criação de colunas derivadas (`transform.py`).
- **Persistência**: criação do esquema no PostgreSQL e carga das tabelas dimensionais e fato (`schema.py`, `load.py`).
- **Camada analítica**: consultas SQL em `queries/` executadas por `business.py`, com exportação para CSV.

---

## Modelagem de dados

### Tabelas dimensão

A partir dos CSVs de entrada foram definidas as seguintes dimensões principais:

- `dim_customer`  
  - Origem: `olist_customers_transformed.csv`.  
  - Chaves e atributos: `customer_id`, `customer_unique_id`, `customer_city`, `customer_state`.  
  - Uso: análises de faturamento e logística por cliente e por UF.

- `dim_seller`  
  - Origem: `olist_sellers_transformed.csv`.  
  - Atributos: `seller_id`, `seller_zip_code_prefix`,`seller_city`, `seller_state`.  
  - Uso: monitorar desempenho por vendedor e por região.

- `dim_product`  
  - Origem: `olist_products_transformed.csv`.  
  - Atributos: `product_id`, `product_category_name` e metadados relevantes do produto.  
  - Uso: métricas por categoria de produto (ex.: top 10 categorias por faturamento).
    
- `dim_payments`  
  - Origem: `olist_order_payments_transformed.csv`.  
  - Atributos: `order_id`, `max_payment_sequential`, `payment_types`, `max_payment_installments`, `total_payment`.  
  - Uso: monitorar faturamento.

- `dim_orders`  
  - Origem: `olist_orders_transformed.csv`.  
  - Atributos: `order_id`, `custormer_id`, `order_status` e métricas relevantes de tempo de entrega 
  - Uso: análises gerais e abastecimento da tabela fato.

### Tabela fato

- `fact_sales`  
  - Grão: uma linha por item de pedido.  
  - Chaves de ligação:  
    - `order_id`, `order_item_id`  
    - `product_id`, `seller_id`, `customer_id`  
  - Atributos temporais:  
    - `purchase_date`, `purchase_year`, `purchase_month`  
    - `delivery_date`, `estimated_delivery_date`, `delivery_time_days`  
  - Métricas principais:  
    - `total_payment` (valor pago consolidado por pedido ou por item, conforme regra adotada)  
    - `is_delayed` (flag indicando atraso de entrega com base em `delivery_date > estimated_delivery_date`).  
  - Uso: base única para todas as perguntas de negócio (faturamento, ticket médio, tempo de entrega, atraso, etc.).

---

## Pipeline de execução

### Scripts principais

- `scripts/data_loader.py`  
  - Responsável por extrair os dados brutos da plataforma do Kaggle e armazenar em cache.

- `scripts/transform.py`  
  - Aplica regras de transformação nos dados brutos antes da carga no banco (tipos, datas, colunas derivadas como `delivery_time_days` e `is_delayed`) e armazena na pasta do projeto.  

- `db/connection.py`  
  - Centraliza a criação de conexões com o PostgreSQL usando variáveis de ambiente.  

- `db/schema.py`  
  - Cria as tabelas de dimensões e a tabela `fact_sales` no banco.  

- `scripts/load.py`  
  - Carrega os DataFrames transformados para o PostgreSQL, garantindo idempotência básica (ex.: `INSERT` levando em consideração chave de conflito).  

- `scripts/business.py`  
  - Executa os arquivos SQL de `queries/`, monta DataFrames com os resultados e exporta para a pasta `outputs/` (um CSV por pergunta de negócio).  

- `scripts/main.py`  
  - Orquestra o pipeline e expõe uma interface de linha de comando via `argparse`.  
  - Modos principais:
    - Execução completa do pipeline (ingestão → transformação → carga).
    - Execução apenas das perguntas de negócio via flag `--questions`.

### Fluxo de alto nível

1. **Ingestão**  
   - Extração dos CSVs brutos da plataforma do Kaggle.  
2. **Transformação**  
   - Conversão de tipos (datas, numéricos).  
   - Remoção de duplicidades.  
   - Tratamento de nulos em colunas críticas.  
   - Geração de colunas derivadas como ano, mês, tempo de entrega e flag de atraso.  
3. **Carga**  
   - Criação/atualização das tabelas no PostgreSQL.  
   - Inserção dos dados normalizados nas dimensões e na `fact_sales`.  
4. **Camada analítica (opcional via flag)**  
   - Execução das queries em `queries/`.  
   - Exportação de cada resultado em `outputs/<nome_da_pergunta>.csv`.

---

## Perguntas de negócio implementadas

As consultas SQL estão organizadas em arquivos separados dentro de `queries/` e respondem às seguintes questões:

1. **Faturamento total por mês e ano**  
   - Query: `faturamento_mes_ano.sql`.
   - Usa `fact_sales` e colunas de ano e mês para agrupar o faturamento.

2. **Ticket médio por cliente**  
   - Query: `ticket_medio_cliente.sql`.  
   - Agrega o valor total por cliente e calcula média de faturamento.

3. **Tempo médio de entrega por estado**  
   - Query: `tempo_medio_entrega_estado.sql`.  
   - Usa `delivery_time_days` e `customer_state`.

4. **Top 10 categorias por faturamento**  
   - Query: `top_categoria_faturamento.sql`.  
   - Join entre `fact_sales` e `dim_product` para agrupar por `product_category_name`.

5. **Percentual de pedidos entregues com atraso**  
   - Query: `percentual_entregas_atrasadas.sql`.  
   - Baseada na flag `is_delayed` filtrando apenas pedidos entregues.

---

## Como executar

### Pré‑requisitos

- Python 3.10+ instalado.  
- Banco PostgreSQL acessível (local ou remoto).  
- `virtualenv` ou equivalente para isolar dependências.

### 1. Clonar o repositório

```bash
git clone https://github.com/raulblummertz/raulblummertz-teste_pratico_ecommerce_kaggle.git
cd raulblummertz-teste_pratico_ecommerce_kaggle
```

### 2. Criar e ativar ambiente virtual

```bash
python -m venv .venv
source .venv/bin/activate      # Linux/macOS
# .venv\Scripts\activate       # Windows (PowerShell/cmd)
```

### 3. Instalar dependências

```bash
pip install -r requirements.txt
```

### 4. Configurar variáveis de ambiente
Criar um arquivo `.env` na raiz do projeto com as credenciais do banco:

```bash
DB_HOST=localhost
DB_PORT=5432
DB_NAME=olist
DB_USER=seu_usuario
DB_PASSWORD=sua_senha
```
OBS: Eu também inclui a variável TRANSFORMED_PATH, mas pode ser declarada diretamente no script sem afetar o funcionamento.

### 5. Executar o pipeline completo
A partir da raiz do projeto, com o venv ativo:
```bash
python -m scripts.main
```
Isso irá:

 - Transformar os dados conforme as regras definidas.
 - Criar/atualizar o esquema no PostgreSQL.
 - Carregar dimensões e `fact_sales`.

### 6. Executar apenas as perguntas de negócio
Assumindo que o banco já está carregado:

```bash
python -m scripts.main --questions
```

Os resultados serão salvos na pasta `outputs/` em arquivos CSV, um por pergunta.

---

## Decisões técnicas

- **Dados brutos não armazenados no projeto**: por ser extraída através de import do kagglehub, foi optado por manter os dados somente no cache da aplicação, pois não afetou o processo de transformação e carregamento final.
- **Python puro em vez de Airflow**: para manter o foco em fundamentos de engenharia de dados (ingestão, transformação, modelagem e SQL), a orquestração foi feita com scripts Python e `argparse`. A falta de aprofundamento nos fundamentos do Airflow levaram a essa decisão também.  
- **Separação entre código e SQL**: as regras de transformação de dados ficam em Python, enquanto as consultas analíticas de negócio são mantidas em arquivos `.sql` versionados em `queries/`, facilitando manutenção e testes independentes.  
- **Modelagem estrela simplificada**: foi adotada uma única tabela fato (`fact_sales`) no nível de item de pedido, ligada a dimensões de cliente, produto e vendedor, suficiente para responder ao conjunto de perguntas do teste com boa clareza.  
- **Colunas derivadas na camada de ingestão/transformação**: campos como `purchase_year`, `purchase_month`, `delivery_time_days` e `is_delayed` são calculados antes da carga, reduzindo complexidade das consultas analíticas.  
- **Execução parametrizável via linha de comando**: o uso de uma flag `--questions` permite rodar apenas o pipeline de dados ou apenas as consultas de negócio, atendendo a cenários diferentes (atualização diária de dados vs. geração pontual de relatórios).  

---

## Próximos passos

- Integração com orquestrador (Airflow/Prefect) para agendamentos e monitoramento em ambiente de produção.  
