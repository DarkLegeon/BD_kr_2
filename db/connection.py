from mysql.connector import pooling
import dotenv

config = dotenv.dotenv_values()

# Создаём пул соединений
connection_pool = pooling.MySQLConnectionPool(
    pool_name="excursions_pool",
    pool_size=5,
    host=config["MARIADB_HOST"],
    user=config["MARIADB_USER"],
    password=config["MARIADB_PASSWORD"],
    database=config["MARIADB_DATABASE"]
)

def get_connection():
    """Получить соединение из пула"""
    return connection_pool.get_connection()

def close_connection(connection):
    """Вернуть соединение в пул"""
    connection.close()