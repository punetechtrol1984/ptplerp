import pyodbc

pyodbc.pooling = True

DB_CONFIG = {
    "driver": "ODBC Driver 18 for SQL Server",
    "server": "tcp:ptplerpserver.database.windows.net,1433",
    "database": "PTPLERPDB",
    "user": "ptplerpserver-admin",
    "password": "FkRMvw95fiHP8RL$",
}


def get_connection():
    conn_str = (
        f"DRIVER={{{DB_CONFIG['driver']}}};"
        f"SERVER={DB_CONFIG['server']};"
        f"DATABASE={DB_CONFIG['database']};"
        f"UID={DB_CONFIG['user']};"
        f"PWD={DB_CONFIG['password']};"
        f"Encrypt=yes;"
        f"TrustServerCertificate=no;"
        f"Connection Timeout=60;"
    )
    return pyodbc.connect(conn_str)
