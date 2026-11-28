import os

import psycopg
from dotenv import load_dotenv


load_dotenv()


def get_connection():
    return psycopg.connect(
        host=os.getenv(
            "POSTGRES_HOST",
            "localhost",
        ),
        port=int(
            os.getenv(
                "POSTGRES_PORT",
                "5432",
            )
        ),
        dbname=os.getenv(
            "POSTGRES_DB",
            "rag_text_to_sql",
        ),
        user=os.getenv(
            "POSTGRES_USER",
            "postgres",
        ),
        password=os.environ["POSTGRES_PASSWORD"],
    )