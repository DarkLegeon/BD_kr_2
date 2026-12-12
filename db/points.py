"""
Модуль для работы с точками маршрутов
"""

from db.connection import get_connection, close_connection


def add_point(route_id, order_number, name, description):
    """
    Добавление точки в маршрут
    :param route_id: id маршрута
    :param order_number: номер точки в маршруте
    :param name: название точки
    :param description: описание точки
    :return: point_id, None
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor()
        sql = """
            INSERT INTO route_points (route_id, order_number, name, description)
            VALUES (%(route_id)s, %(order_number)s, %(name)s, %(description)s)
        """
        cursor.execute(sql, {
            "route_id": route_id,
            "order_number": order_number,
            "name": name,
            "description": description
        })

        connection.commit()
        return cursor.lastrowid
    except Exception as e:
        print(f"Ошибка при добавлении точки маршрута: {e}")
        return None
    finally:
        if cursor:
            cursor.close()
        close_connection(connection)


def get_points(route_id):
    """
    Получение всех точек маршрута начиная с начала и до конца маршрута
    :param route_id: id маршрута
    :return: [{point_id, route_id, p_order_number, p_name, p_description}], []
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)
        sql = """
            SELECT * FROM route_points
            WHERE route_id = %(route_id)s
            ORDER BY order_number
        """
        cursor.execute(sql, {"route_id": route_id})

        return cursor.fetchall()
    except Exception as e:
        print(f"Ошибка при получении всех точек маршрута: {e}")
        return []
    finally:
        if cursor:
            cursor.close()
        close_connection(connection)


def update_point(point_id, name, description):
    """
    Обновление названия и описания точки маршрута
    :param point_id: id точки
    :param name: Название точки
    :param description: Описание точки
    :return: True/False
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor()
        sql = """
            UPDATE route_points
            SET name = %(name)s, description = %(description)s
            WHERE id = %(point_id)s
        """
        cursor.execute(sql, {
            "name": name,
            "description": description,
            "point_id": point_id
        })

        connection.commit()
        return cursor.rowcount > 0
    except Exception as e:
        print(f"Ошибка при обновлении названия и описания точки маршрута: {e}")
        return False
    finally:
        if cursor:
            cursor.close()
        close_connection(connection)


def delete_point(point_id):
    """
    Удаление точки маршрута
    :param point_id: id точки
    :return: True/False
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor()
        sql = """
            DELETE FROM route_points
            WHERE id = %(point_id)s
        """
        cursor.execute(sql, {"point_id": point_id})

        connection.commit()
        return cursor.rowcount > 0
    except Exception as e:
        print(f"Ошибка при удалении точки маршрута: {e}")
        return False
    finally:
        if cursor:
            cursor.close()
        close_connection(connection)


def get_point(point_id):
    """
    Получение одной точки маршрута
    :param point_id: id точки
    :return: {point_id, route_id, p_order_number, p_name, p_description}, None
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)
        sql = """
            SELECT * FROM route_points
            WHERE id = %(point_id)s
        """
        cursor.execute(sql, {"point_id": point_id})

        return cursor.fetchone()
    except Exception as e:
        print(f"Ошибка при получении одной точки маршрута: {e}")
        return None
    finally:
        if cursor:
            cursor.close()
        close_connection(connection)


def update_point_full(point_id, name, description):
    """
    Полное обновление точки маршрута.
    :param point_id: id точки
    :param name: новое название
    :param description: новое описание
    :return: True/False
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor()
        sql = """
            UPDATE route_points
            SET name = %(name)s, description = %(description)s
            WHERE id = %(point_id)s
        """
        cursor.execute(sql, {
            "name": name,
            "description": description,
            "point_id": point_id
        })
        connection.commit()
        return True
    except Exception as e:
        print(f"Ошибка при обновлении точки: {e}")
        return False
    finally:
        if cursor:
            cursor.close()
        close_connection(connection)