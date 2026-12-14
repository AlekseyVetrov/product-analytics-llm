from datetime import datetime
from airflow import DAG
from airflow.providers.standard.operators.bash import BashOperator

with DAG(
    dag_id="docker_demo_pipeline",
    start_date=datetime(2026, 1, 1),
    schedule=None,
    catchup=False,
    tags=["docker", "demo"],
) as dag:

    prepare = BashOperator(
        task_id="prepare",
        bash_command="echo 'Шаг 1: prepare выполнен'",
    )

    evaluate = BashOperator(
        task_id="evaluate",
        bash_command="echo 'Шаг 2: evaluate выполнен'",
    )

    validate = BashOperator(
        task_id="validate",
        bash_command="echo 'Шаг 3: validate (Quality Gate) пройден'",
    )

    publish = BashOperator(
        task_id="publish",
        bash_command="echo 'Шаг 4: publish выполнен'",
    )

    prepare >> evaluate >> validate >> publish