"""
Модуль для работы с записями пользователей на маршруты
"""

from db.connection import get_connection, close_connection


def join_route(user_id, route_id, comment=None):
    """
    Запись пользователя на маршрут.
    :param user_id: id пользователя
    :param route_id: id маршрута
    :param comment: необязательный комментарий при записи
    :return: True если успешно, False если уже записан или ошибка
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor()
        sql = """
            INSERT INTO route_participants (user_id, route_id, comment)
            VALUES (%(user_id)s, %(route_id)s, %(comment)s)
        """
        cursor.execute(sql, {
            "user_id": user_id,
            "route_id": route_id,
            "comment": comment
        })
        connection.commit()
        return True
    except Exception as e:
        # Если UNIQUE constraint сработал — пользователь уже записан
        print(f"Ошибка при записи на маршрут: {e}")
        return False
    finally:
        if cursor:
            cursor.close()
        close_connection(connection)


def leave_route(user_id, route_id):
    """
    Отписка пользователя от маршрута.
    :param user_id: id пользователя
    :param route_id: id маршрута
    :return: True если успешно удалено, False если не найдено
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor()
        sql = """
            DELETE FROM route_participants
            WHERE user_id = %(user_id)s AND route_id = %(route_id)s
        """
        cursor.execute(sql, {
            "user_id": user_id,
            "route_id": route_id
        })
        connection.commit()
        return cursor.rowcount > 0
    except Exception as e:
        print(f"Ошибка при отписке от маршрута: {e}")
        return False
    finally:
        if cursor:
            cursor.close()
        close_connection(connection)


def is_user_joined(user_id, route_id):
    """
    Проверка, записан ли пользователь на маршрут.
    :param user_id: id пользователя
    :param route_id: id маршрута
    :return: True если записан, False если нет
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor()
        sql = """
            SELECT id FROM route_participants
            WHERE user_id = %(user_id)s AND route_id = %(route_id)s
        """
        cursor.execute(sql, {
            "user_id": user_id,
            "route_id": route_id
        })
        return cursor.fetchone() is not None
    except Exception as e:
        print(f"Ошибка при проверке записи на маршрут: {e}")
        return False
    finally:
        if cursor:
            cursor.close()
        close_connection(connection)


def get_user_participations(user_id):
    """
    Получить все маршруты, на которые записан пользователь.
    :param user_id: id пользователя
    :return: список словарей с информацией о маршрутах
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)
        sql = """
            SELECT r.id AS route_id, r.city, r.title, r.short_description,
                   r.created_at, u.username AS author, rp.joined_at, rp.comment
            FROM route_participants rp
            JOIN routes r ON rp.route_id = r.id
            JOIN users u ON r.user_id = u.id
            WHERE rp.user_id = %(user_id)s
            ORDER BY rp.joined_at DESC
        """
        cursor.execute(sql, {"user_id": user_id})
        return cursor.fetchall()
    except Exception as e:
        print(f"Ошибка при получении записей пользователя: {e}")
        return []
    finally:
        if cursor:
            cursor.close()
        close_connection(connection)


def get_route_participants(route_id):
    """
    Получить всех участников маршрута.
    :param route_id: id маршрута
    :return: список словарей с информацией об участниках
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)
        sql = """
            SELECT u.id AS user_id, u.username, u.email, rp.joined_at, rp.comment
            FROM route_participants rp
            JOIN users u ON rp.user_id = u.id
            WHERE rp.route_id = %(route_id)s
            ORDER BY rp.joined_at DESC
        """
        cursor.execute(sql, {"route_id": route_id})
        return cursor.fetchall()
    except Exception as e:
        print(f"Ошибка при получении участников маршрута: {e}")
        return []
    finally:
        if cursor:
            cursor.close()
        close_connection(connection)


def get_participant_count(route_id):
    """
    Получить количество участников маршрута.
    :param route_id: id маршрута
    :return: количество участников (int)
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor()
        sql = """
            SELECT COUNT(*) FROM route_participants
            WHERE route_id = %(route_id)s
        """
        cursor.execute(sql, {"route_id": route_id})
        result = cursor.fetchone()
        return result[0] if result else 0
    except Exception as e:
        print(f"Ошибка при подсчёте участников: {e}")
        return 0
    finally:
        if cursor:
            cursor.close()
        close_connection(connection)