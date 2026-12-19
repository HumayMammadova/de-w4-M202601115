from datetime import datetime, timedelta
import sys
sys.path.append("/opt/airflow/src")
from airflow import DAG
from airflow.operators.python import PythonOperator
from extract import extract_day
from transform import transform_day
from load import load_gold_file

ID = "M202601115"
default_args = {"owner": "student", "depends_on_past": False, "retries": 2, "retry_delay": timedelta(minutes=1)}

def extract_task(**context):
    extract_day(context["ds"])

def transform_task(**context):
    transform_day(context["ds"])

def load_task(**context):
    load_gold_file(context["ds"])

with DAG(dag_id=f"week4_{ID}", default_args=default_args, start_date=datetime(2026, 11, 1), schedule=None, catchup=False) as dag:
    extract = PythonOperator(task_id="extract", python_callable=extract_task)
    transform = PythonOperator(task_id="transform", python_callable=transform_task)
    load = PythonOperator(task_id="load", python_callable=load_task)
    extract >> transform >> load
