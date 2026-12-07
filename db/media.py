"""
Модуль для работы с медиа данными точек маршрута
"""

from db.connection import get_connection, close_connection


def add_media(point_id, media_type, content, order_number):
    """
    Добавление медиа дынных для точки маршрута
    :param point_id: id точки
    :param media_type: Тип медиа данных
    :param content: Медиа данные
    :param order_number: Порядковый номер медиа данных точки
    :return: media_id, None
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor()
        sql = """INSERT INTO point_media (point_id, media_type, content, order_number) VALUES (%s, %s, %s, %s)"""
        cursor.execute(sql, (point_id, media_type, content, order_number))

        connection.commit()
        return cursor.lastrowid
    except Exception as e:
        print(f"Ошибка при добавлении медиа дынных для точки маршрута: {e}")
        return None
    finally:
        if cursor:
            cursor.close()
        close_connection(connection)


def get_point_media(point_id):
    """
    Получение медиа дынных для точки маршрута
    :param point_id: id точки
    :return: [{media_id, point_id, media_type, m_order_number}], []
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)
        sql = """SELECT * FROM point_media WHERE point_id = %s ORDER BY order_number"""
        cursor.execute(sql, (point_id,))

        return cursor.fetchall()
    except Exception as e:
        print(f"Ошибка при получении медиа дынных для точки маршрута: {e}")
        return []
    finally:
        if cursor:
            cursor.close()
        close_connection(connection)


def delete_media(media_id):
    """
    Удаление медиа дынных для точки маршрута
    :param media_id: id медиа данных
    :return: True/False
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor()
        sql = """DELETE FROM point_media WHERE id = %s"""
        cursor.execute(sql, (media_id,))

        connection.commit()
        return cursor.rowcount > 0 # Хотя бы 1 строка была обновлена
    except Exception as e:
        print(f"Ошибка при удалении медиа дынных для точки маршрута: {e}")
        return False
    finally:
        if cursor:
            cursor.close()
        close_connection(connection)


def update_media(media_id, content):
    """
    Изменение медиа дынных для точки маршрута
    :param media_id: id медиа данных
    :param content: Медиа данные
    :return: True/False
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor()
        sql = """UPDATE point_media SET content = %s WHERE id = %s"""
        cursor.execute(sql, (content, media_id))

        connection.commit()
        return cursor.rowcount > 0 # Хотя бы 1 строка была обновлена
    except Exception as e:
        print(f"Ошибка при изменении медиа дынных для точки маршрута: {e}")
        return False
    finally:
        if cursor:
            cursor.close()
        close_connection(connection)


def update_media_content(media_id, content):
    """
    Обновление содержимого медиа (текст или путь к фото).
    :param media_id: id медиа
    :param content: новое содержимое
    :return: True/False
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor()
        sql = "UPDATE point_media SET content = %s WHERE id = %s"
        cursor.execute(sql, (content, media_id))
        connection.commit()
        return True
    except Exception as e:
        print(f"Ошибка при обновлении медиа: {e}")
        return False
    finally:
        if cursor:
            cursor.close()
        close_connection(connection)