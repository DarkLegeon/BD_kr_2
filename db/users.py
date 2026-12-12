"""
Модуль для работы с пользователями
"""

from db.connection import get_connection, close_connection
from db.utils import hash_password, check_password
from mysql.connector import errors


def check_username_exist(username):
    """
    Проверяем есть ли пользователь с таким именем в базе
    :param username: Имя пользователя
    :return: True если найден, False если нет
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor()
        sql = """
            SELECT id FROM users
            WHERE username = %(username)s
        """
        cursor.execute(sql, {"username": username})

        return cursor.fetchone() is not None
    finally:
        if cursor:
            cursor.close()
        close_connection(connection)


def check_email_exist(email):
    """
    Проверяем есть ли пользователь с таким адресом почты в базе
    :param email: Адрес почты пользователя
    :return: True если найден, False если нет
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor()
        sql = """
            SELECT id FROM users
            WHERE email = %(email)s
        """
        cursor.execute(sql, {"email": email})

        return cursor.fetchone() is not None
    finally:
        if cursor:
            cursor.close()
        close_connection(connection)


def register_user(username, email, password):
    """
    Регистрация пользователя:
    Добавление пользователя в базу зарегистрированных пользователей с логином, почтой и хэшем пароля
    :param username: логин, email: почта, password: пароль
    :return: userId, None
    """
    cursor = None

    # if check_username_exist(username):
    #     print(f"Логин '{username}' уже занят")
    #     return None
    #
    # if check_email_exist(email):
    #     print(f"Адрес почты '{email}' уже занят")
    #     return None

    connection = get_connection()
    try:
        cursor = connection.cursor()

        password_hash = hash_password(password)

        sql = """
            INSERT INTO users (username, email, password_hash)
            VALUES (%(username)s, %(email)s, %(password_hash)s)
        """
        cursor.execute(sql, {
            "username": username,
            "email": email,
            "password_hash": password_hash
        })

        connection.commit()
        return cursor.lastrowid  # возвращаем ID нового пользователя

    except errors.IntegrityError as e:
        print(f"Ошибка уникальности: {e}")
        return None

    except Exception as e:
        print(f"Ошибка при регистрации: {e}")
        return None

    finally:
        if cursor:
            cursor.close()
        close_connection(connection)


def login_user(username, password):
    """
    Авторизация пользователя:
    Проверяем есть ли пользователь с таким именем и хэшем пароля в базе
    :param username: логин
    :param password: пароль
    :return: userId, None
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)

        sql = """
            SELECT id, password_hash FROM users
            WHERE username = %(username)s
        """
        cursor.execute(sql, {"username": username})
        user = cursor.fetchone()

        if user is None:
            return None

        if check_password(password, user['password_hash']):
            return user['id']
        else:
            return None

    except Exception as e:
        print(f"Ошибка при авторизации: {e}")
        return None

    finally:
        if cursor:
            cursor.close()
        close_connection(connection)


def get_user(user_id):
    """
    Получения информации о пользователе по user_id
    :param user_id: id пользователя в базе
    :return: {user_id, username, email, created_at}, None
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)

        sql = """
            SELECT id, username, email, created_at FROM users
            WHERE id = %(user_id)s
        """
        cursor.execute(sql, {"user_id": user_id})
        user = cursor.fetchone()

        return user

    except Exception as e:
        print(f"Ошибка при получении данных пользователя: {e}")
        return None

    finally:
        if cursor:
            cursor.close()
        close_connection(connection)


def get_user_by_username(username):
    """
    Поиск пользователя по логину
    :param username: логин пользователя в базе
    :return: {user_id, username, email, created_at}, None
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)

        sql = """
            SELECT id, username, email, created_at FROM users
            WHERE username = %(username)s
        """
        cursor.execute(sql, {"username": username})
        user = cursor.fetchone()

        return user

    except Exception as e:
        print(f"Ошибка при получении данных пользователя: {e}")
        return None

    finally:
        if cursor:
            cursor.close()
        close_connection(connection)