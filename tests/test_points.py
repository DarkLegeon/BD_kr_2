import unittest
from db.users import register_user
from db.routes import create_routes
from db.points import add_point, get_points, get_point, update_point_full, delete_point
from db.connection import get_connection


class TestPoints(unittest.TestCase):
    """Тесты для модуля точек маршрута"""

    def setUp(self):
        """Создание тестового пользователя и маршрута"""
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("DELETE FROM route_points WHERE name LIKE 'Test%'")
        cursor.execute("DELETE FROM routes WHERE title = 'Test Route Points'")
        cursor.execute("DELETE FROM users WHERE username = 'test_points_user'")
        connection.commit()
        cursor.close()
        connection.close()

        self.user_id = register_user('test_points_user', 'test_points@mail.ru', 'password123')
        self.route_id = create_routes(self.user_id, 'Москва', 'Test Route Points', 'Description')

    def tearDown(self):
        """Очистка после тестов"""
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("DELETE FROM route_points WHERE name LIKE 'Test%'")
        cursor.execute("DELETE FROM routes WHERE title = 'Test Route Points'")
        cursor.execute("DELETE FROM users WHERE username = 'test_points_user'")
        connection.commit()
        cursor.close()
        connection.close()

    def test_add_point(self):
        """Тест добавления точки"""
        point_id = add_point(self.route_id, 1, 'Test Point 1', 'Description 1')
        self.assertIsNotNone(point_id)
        self.assertIsInstance(point_id, int)

    def test_get_points(self):
        """Тест получения всех точек маршрута"""
        add_point(self.route_id, 1, 'Test Point 2', 'Description 2')
        add_point(self.route_id, 2, 'Test Point 3', 'Description 3')

        points = get_points(self.route_id)
        self.assertIsInstance(points, list)
        self.assertEqual(len(points), 2)

    def test_get_point(self):
        """Тест получения одной точки"""
        point_id = add_point(self.route_id, 1, 'Test Point 4', 'Description 4')

        point = get_point(point_id)
        self.assertIsNotNone(point)
        self.assertEqual(point['name'], 'Test Point 4')
        self.assertEqual(point['description'], 'Description 4')

    def test_get_nonexistent_point(self):
        """Тест получения несуществующей точки"""
        point = get_point(99999)
        self.assertIsNone(point)

    def test_update_point(self):
        """Тест обновления точки"""
        point_id = add_point(self.route_id, 1, 'Test Point 5', 'Old description')

        result = update_point_full(point_id, 'Updated Point', 'New description')
        self.assertTrue(result)

        point = get_point(point_id)
        self.assertEqual(point['name'], 'Updated Point')
        self.assertEqual(point['description'], 'New description')

    def test_delete_point(self):
        """Тест удаления точки"""
        point_id = add_point(self.route_id, 1, 'Test Point 6', 'Description 6')

        result = delete_point(point_id)
        self.assertTrue(result)

        point = get_point(point_id)
        self.assertIsNone(point)


if __name__ == '__main__':
    unittest.main()