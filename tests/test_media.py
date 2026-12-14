import unittest
from unittest.mock import MagicMock, patch

from db.users import register_user
from db.routes import create_routes
from db.points import add_point
from db.media import add_media, get_point_media, update_media_content, delete_media, add_media_transaction
from db.connection import get_connection


class TestMedia(unittest.TestCase):
    """Тесты для модуля медиа"""

    def setUp(self):
        """Создание тестовых данных"""
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("DELETE FROM point_media WHERE content LIKE 'Test%'")
        cursor.execute("DELETE FROM route_points WHERE name = 'Test Point Media'")
        cursor.execute("DELETE FROM routes WHERE title = 'Test Route Media'")
        cursor.execute("DELETE FROM users WHERE username = 'test_media_user'")
        connection.commit()
        cursor.close()
        connection.close()

        self.user_id = register_user('test_media_user', 'test_media@mail.ru', 'password123')
        self.route_id = create_routes(self.user_id, 'Москва', 'Test Route Media', 'Description')
        self.point_id = add_point(self.route_id, 1, 'Test Point Media', 'Description')

    def tearDown(self):
        """Очистка после тестов"""
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("DELETE FROM point_media WHERE content LIKE 'Test%'")
        cursor.execute("DELETE FROM route_points WHERE name = 'Test Point Media'")
        cursor.execute("DELETE FROM routes WHERE title = 'Test Route Media'")
        cursor.execute("DELETE FROM users WHERE username = 'test_media_user'")
        connection.commit()
        cursor.close()
        connection.close()

    def test_add_text_media(self):
        """Тест добавления текстового медиа"""
        media_id = add_media(self.point_id, 'text', 'Test text content', 1)
        self.assertIsNotNone(media_id)
        self.assertIsInstance(media_id, int)

    def test_add_image_media(self):
        """Тест добавления медиа изображения"""
        media_id = add_media(self.point_id, 'image', '/static/uploads/test.jpg', 1)
        self.assertIsNotNone(media_id)

    def test_get_point_media(self):
        """Тест получения всех медиа точки"""
        add_media(self.point_id, 'text', 'Test text 1', 1)
        add_media(self.point_id, 'text', 'Test text 2', 2)

        media_list = get_point_media(self.point_id)
        self.assertIsInstance(media_list, list)
        self.assertEqual(len(media_list), 2)

    def test_update_media(self):
        """Тест обновления медиа"""
        media_id = add_media(self.point_id, 'text', 'Old content', 1)

        result = update_media_content(media_id, 'Updated content')
        self.assertTrue(result)

    def test_delete_media(self):
        """Тест удаления медиа"""
        media_id = add_media(self.point_id, 'text', 'Test content to delete', 1)

        result = delete_media(media_id)
        self.assertTrue(result)

        media_list = get_point_media(self.point_id)
        self.assertEqual(len(media_list), 0)

    def test_add_media_transaction_both(self):
        """Тест добавления текста и фото в одной транзакции"""
        result = add_media_transaction(
            self.point_id,
            text_content='Test text',
            image_content='/static/uploads/test.jpg',
            start_order=1
        )
        self.assertTrue(result)

        media_list = get_point_media(self.point_id)
        self.assertEqual(len(media_list), 2)

    def test_add_media_transaction_text_only(self):
        """Тест добавления только текста через транзакцию"""
        result = add_media_transaction(
            self.point_id,
            text_content='Only text',
            image_content=None,
            start_order=1
        )
        self.assertTrue(result)

        media_list = get_point_media(self.point_id)
        self.assertEqual(len(media_list), 1)
        self.assertEqual(media_list[0]['media_type'], 'text')

    def test_add_media_transaction_image_only(self):
        """Тест добавления только фото через транзакцию"""
        result = add_media_transaction(
            self.point_id,
            text_content=None,
            image_content='/static/uploads/test.jpg',
            start_order=1
        )
        self.assertTrue(result)

        media_list = get_point_media(self.point_id)
        self.assertEqual(len(media_list), 1)
        self.assertEqual(media_list[0]['media_type'], 'image')

    def test_add_media_transaction_rollback(self):
        """
        Тест отката транзакции
        Имитируем ошибку на уровне БД — оба INSERT должны откатиться.
        """
        # Создаём фейковый курсор, который падает на втором вызове execute
        mock_cursor = MagicMock()
        call_count = 0

        def mock_execute(sql, params=None):
            nonlocal call_count # Внешняя переменная, которую функция будет менять, а не создавать свою локальную
            call_count += 1
            if call_count >= 2: # Когда делаем 2 инсерт, то кидаем ошибку
                raise Exception("Имитация ошибки БД для теста отката")
            return 1  # Возвращаем как будто 1 строка затронута

        mock_cursor.execute = mock_execute
        mock_cursor.lastrowid = 1 # ID последней вставленной строки
        mock_cursor.rowcount = 1 # Количество затронутых строк

        # Создаём фейковое соединение
        mock_connection = MagicMock()
        mock_connection.cursor.return_value = mock_cursor

        # Подменяем get_connection в модуле db.media
        with patch('db.media.get_connection', return_value=mock_connection):
            result = add_media_transaction(
                self.point_id,
                text_content='Should rollback',
                image_content='/static/uploads/rollback_test.jpg',
                start_order=1
            )

        # Проверяем, что функция вернула False (откат)
        self.assertFalse(result, "Функция должна вернуть False при ошибке")

        # Проверяем, что rollback был вызван
        mock_connection.rollback.assert_called_once()

        # Проверяем, что commit НЕ был вызван
        mock_connection.commit.assert_not_called()

        # Проверяем, что в БД ничего не добавилось
        media_list = get_point_media(self.point_id)
        self.assertEqual(len(media_list), 0, "Транзакция должна была откатиться!")


if __name__ == '__main__':
    unittest.main()