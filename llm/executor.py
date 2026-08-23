import sqlite3
import pandas as pd


def execute_query(sql: str) -> pd.DataFrame:
    """
    Execute an approved SQL SELECT query
    and return the results as a DataFrame.
    """

    connection = sqlite3.connect("database/company.db")

    try:
        results = pd.read_sql_query(sql, connection)
        return results

    finally:
        connection.close()