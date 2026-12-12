"""
Модуль для работы с медиа данными точек маршрута
"""

from db.connection import get_connection, close_connection


def add_media(point_id, media_type, content, order_number):
    """
    Добавление медиа данных для точки маршрута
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
        sql = """
            INSERT INTO point_media (point_id, media_type, content, order_number)
            VALUES (%(point_id)s, %(media_type)s, %(content)s, %(order_number)s)
        """
        cursor.execute(sql, {
            "point_id": point_id,
            "media_type": media_type,
            "content": content,
            "order_number": order_number
        })

        connection.commit()
        return cursor.lastrowid
    except Exception as e:
        print(f"Ошибка при добавлении медиа данных для точки маршрута: {e}")
        return None
    finally:
        if cursor:
            cursor.close()
        close_connection(connection)


def get_point_media(point_id):
    """
    Получение медиа данных для точки маршрута
    :param point_id: id точки
    :return: [{media_id, point_id, media_type, m_order_number}], []
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)
        sql = """
            SELECT * FROM point_media
            WHERE point_id = %(point_id)s
            ORDER BY order_number
        """
        cursor.execute(sql, {"point_id": point_id})

        return cursor.fetchall()
    except Exception as e:
        print(f"Ошибка при получении медиа данных для точки маршрута: {e}")
        return []
    finally:
        if cursor:
            cursor.close()
        close_connection(connection)


def delete_media(media_id):
    """
    Удаление медиа данных для точки маршрута
    :param media_id: id медиа данных
    :return: True/False
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor()
        sql = """
            DELETE FROM point_media
            WHERE id = %(media_id)s
        """
        cursor.execute(sql, {"media_id": media_id})

        connection.commit()
        return cursor.rowcount > 0
    except Exception as e:
        print(f"Ошибка при удалении медиа данных для точки маршрута: {e}")
        return False
    finally:
        if cursor:
            cursor.close()
        close_connection(connection)


def update_media(media_id, content):
    """
    Изменение медиа данных для точки маршрута
    :param media_id: id медиа данных
    :param content: Медиа данные
    :return: True/False
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor()
        sql = """
            UPDATE point_media
            SET content = %(content)s
            WHERE id = %(media_id)s
        """
        cursor.execute(sql, {
            "content": content,
            "media_id": media_id
        })

        connection.commit()
        return cursor.rowcount > 0
    except Exception as e:
        print(f"Ошибка при изменении медиа данных для точки маршрута: {e}")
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
        sql = """
            UPDATE point_media
            SET content = %(content)s
            WHERE id = %(media_id)s
        """
        cursor.execute(sql, {
            "content": content,
            "media_id": media_id
        })
        connection.commit()
        return True
    except Exception as e:
        print(f"Ошибка при обновлении медиа: {e}")
        return False
    finally:
        if cursor:
            cursor.close()
        close_connection(connection)


def add_media_transaction(point_id, text_content=None, image_content=None, start_order=1):
    """
    Добавление текста и/или фото к точке в одной транзакции.
    Либо оба медиа сохранятся, либо ни одного.

    :param point_id: id точки
    :param text_content: текст (или None)
    :param image_content: путь к фото (или None)
    :param start_order: начальный номер порядка
    :return: True если успешно, False если ошибка (всё откатилось)
    """
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor()

        # Явно начинаем транзакцию
        connection.start_transaction()

        order = start_order

        # 1. Добавляем текст (если есть)
        if text_content:
            sql = """
                INSERT INTO point_media (point_id, media_type, content, order_number)
                VALUES (%(point_id)s, 'text', %(content)s, %(order)s)
            """
            cursor.execute(sql, {
                "point_id": point_id,
                "content": text_content,
                "order": order
            })
            order += 1

        # 2. Добавляем фото (если есть)
        if image_content:
            sql = """
                INSERT INTO point_media (point_id, media_type, content, order_number)
                VALUES (%(point_id)s, 'image', %(content)s, %(order)s)
            """
            cursor.execute(sql, {
                "point_id": point_id,
                "content": image_content,
                "order": order
            })

        # 3. Фиксируем транзакцию — оба INSERT сохраняются
        connection.commit()
        return True

    except Exception as e:
        # Если хоть что-то пошло не так — откатываем всё
        connection.rollback()
        print(f"Ошибка при добавлении медиа, транзакция отменена: {e}")
        return False

    finally:
        if cursor:
            cursor.close()
        close_connection(connection)