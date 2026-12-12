"""
Модуль для работы с маршрутами
"""

from db.connection import get_connection, close_connection
from db.media import get_point_media
from db.points import get_points


def create_routes(user_id, city, title, short_description):
    """
    Создание маршрута пользователем
    :param user_id: id пользователя
    :param city: Город по которому проложен маршрут экскурсии
    :param title: Название маршрута
    :param short_description: Краткое описание маршрута
    :return: route_id, None
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor()
        sql = """
            INSERT INTO routes (user_id, city, title, short_description)
            VALUES (%(user_id)s, %(city)s, %(title)s, %(short_description)s)
        """
        cursor.execute(sql, {
            "user_id": user_id,
            "city": city,
            "title": title,
            "short_description": short_description
        })

        connection.commit()
        return cursor.lastrowid
    except Exception as e:
        print(f"Ошибка уникальности: {e}")
        return None
    finally:
        if cursor:
            cursor.close()
        close_connection(connection)


def get_route(route_id):
    """
    Получение краткой информации о маршруте
    :param route_id: id маршрута
    :return: {route_id, r.city, r.title, r.short_description, r.created_at, author}, None
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)
        sql = """
            SELECT r.id, r.city, r.title, r.short_description, r.created_at, u.username AS author
            FROM routes r
            JOIN users u ON r.user_id = u.id
            WHERE r.id = %(route_id)s
        """
        cursor.execute(sql, {"route_id": route_id})

        return cursor.fetchone()
    except Exception as e:
        print(f"Ошибка при получении информации о маршруте: {e}")
        return None
    finally:
        if cursor:
            cursor.close()
        close_connection(connection)


def get_route_full(route_id):
    """
    Получение полной информации о маршруте с точками и медиа.
    :param route_id: id маршрута
    :return: словарь с маршрутом, точками и медиа или None
    """
    route = get_route(route_id)
    if route is None:
        return None

    points = get_points(route_id)  # функция из db/points.py

    for point in points:
        point['media'] = get_point_media(point['id'])  # функция из db/media.py

    route['points'] = points
    return route


def get_all_routes():
    """
    Получение всех маршрутов
    :return: [{route_id, r.city, r.title, r.short_description, r.created_at, author}], []
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)
        sql = """
            SELECT r.id, r.city, r.title, r.short_description, r.created_at, u.username AS author
            FROM routes r
            JOIN users u ON r.user_id = u.id
            ORDER BY r.created_at DESC
        """
        cursor.execute(sql)
        return cursor.fetchall()
    except Exception as e:
        print(f"Ошибка при получении маршрутов: {e}")
        return []
    finally:
        if cursor:
            cursor.close()
        close_connection(connection)


def get_user_routes(user_id):
    """
    Получение всех маршрутов пользователя по его id
    :param user_id: id пользователя
    :return: [{route_id, r.city, r.title, r.short_description, r.created_at, author}], []
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)
        sql = """
            SELECT r.id, r.city, r.title, r.short_description, r.created_at, u.username AS author
            FROM routes r
            JOIN users u ON r.user_id = u.id
            WHERE r.user_id = %(user_id)s
        """
        cursor.execute(sql, {"user_id": user_id})
        return cursor.fetchall()
    except Exception as e:
        print(f"Ошибка при получении маршрутов пользователя: {e}")
        return []
    finally:
        if cursor:
            cursor.close()
        close_connection(connection)


def update_route(route_id, title, short_description):
    """
    Изменение названия и краткого описания маршрута по id маршрута
    :param route_id: id маршрута
    :param title: название маршрута
    :param short_description: краткое описание маршрута
    :return: True/False
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor()
        sql = """
            UPDATE routes
            SET title = %(title)s, short_description = %(short_description)s
            WHERE id = %(route_id)s
        """
        cursor.execute(sql, {
            "title": title,
            "short_description": short_description,
            "route_id": route_id
        })

        connection.commit()
        return cursor.rowcount > 0
    except Exception as e:
        print(f"Ошибка при изменении названия и описания маршрута: {e}")
        return False
    finally:
        if cursor:
            cursor.close()
        close_connection(connection)


def delete_route(route_id):
    """
    Удаление маршрута по id маршрута
    :param route_id: id маршрута
    :return: True/False
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor()
        sql = """
            DELETE FROM routes
            WHERE id = %(route_id)s
        """
        cursor.execute(sql, {"route_id": route_id})

        connection.commit()
        return cursor.rowcount > 0
    except Exception as e:
        print(f"Ошибка при удалении маршрута: {e}")
        return False
    finally:
        if cursor:
            cursor.close()
        close_connection(connection)


def search_routes(city=None, query=None):
    """
    Поиск маршрутов по городу и описанию
    :param city: Название города по которому проложен маршрут
    :param query: Описание маршрута
    :return: [{route_id, r.city, r.title, r.short_description, r.created_at, author}], []
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)
        params = {}
        sql = """
            SELECT r.id, r.city, r.title, r.short_description, r.created_at, u.username AS author
            FROM routes r
            JOIN users u ON r.user_id = u.id
        """
        if city and query:
            sql += " WHERE r.city LIKE %(city)s AND r.short_description LIKE %(query)s"
            params["city"] = f"%{city}%"
            params["query"] = f"%{query}%"
        elif city:
            sql += " WHERE r.city LIKE %(city)s"
            params["city"] = f"%{city}%"
        elif query:
            sql += " WHERE r.short_description LIKE %(query)s"
            params["query"] = f"%{query}%"

        sql += " ORDER BY r.created_at DESC"

        cursor.execute(sql, params)
        return cursor.fetchall()
    except Exception as e:
        print(f"Ошибка при поиске маршрутов по городу и описанию: {e}")
        return []
    finally:
        if cursor:
            cursor.close()
        close_connection(connection)


def get_route_owner(route_id):
    """
    Получить ID владельца маршрута.
    :param route_id: id маршрута
    :return: user_id, None
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor()
        sql = """
            SELECT user_id FROM routes
            WHERE id = %(route_id)s
        """
        cursor.execute(sql, {"route_id": route_id})
        result = cursor.fetchone()
        return result[0] if result else None
    except Exception as e:
        print(f"Ошибка при получении владельца маршрута: {e}")
        return None
    finally:
        if cursor:
            cursor.close()
        close_connection(connection)


def update_route_full(route_id, title, city, short_description):
    """
    Полное обновление маршрута (название, город, описание).
    :param route_id: id маршрута
    :param title: новое название
    :param city: новый город
    :param short_description: новое описание
    :return: True/False
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor()
        sql = """
            UPDATE routes
            SET title = %(title)s, city = %(city)s, short_description = %(short_description)s
            WHERE id = %(route_id)s
        """
        cursor.execute(sql, {
            "title": title,
            "city": city,
            "short_description": short_description,
            "route_id": route_id
        })
        connection.commit()
        return True
    except Exception as e:
        print(f"Ошибка при обновлении маршрута: {e}")
        return False
    finally:
        if cursor:
            cursor.close()
        close_connection(connection)