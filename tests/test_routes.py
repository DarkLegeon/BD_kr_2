import unittest
from db.users import register_user
from db.routes import (
    create_routes, get_route, get_all_routes, get_user_routes,
    update_route_full, delete_route, search_routes, get_route_owner
)
from db.connection import get_connection


class TestRoutes(unittest.TestCase):
    """Тесты для модуля маршрутов"""

    def setUp(self):
        """Создание тестового пользователя"""
        # Очищаем данные
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("DELETE FROM routes WHERE title LIKE 'Test%'")
        cursor.execute("DELETE FROM users WHERE username = 'test_route_user'")
        connection.commit()
        cursor.close()
        connection.close()

        # Создаём пользователя
        self.user_id = register_user('test_route_user', 'test_route@mail.ru', 'password123')

    def tearDown(self):
        """Очистка после тестов"""
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("DELETE FROM routes WHERE title LIKE 'Test%'")
        cursor.execute("DELETE FROM users WHERE username = 'test_route_user'")
        connection.commit()
        cursor.close()
        connection.close()

    def test_create_route(self):
        """Тест создания маршрута"""
        route_id = create_routes(self.user_id, 'Москва', 'Test Route', 'Test description')
        self.assertIsNotNone(route_id)
        self.assertIsInstance(route_id, int)

    def test_get_route(self):
        """Тест получения маршрута по ID"""
        route_id = create_routes(self.user_id, 'Москва', 'Test Route 2', 'Test description')
        route = get_route(route_id)
        self.assertIsNotNone(route)
        self.assertEqual(route['title'], 'Test Route 2')
        self.assertEqual(route['city'], 'Москва')
        self.assertEqual(route['author'], 'test_route_user')

    def test_get_nonexistent_route(self):
        """Тест получения несуществующего маршрута"""
        route = get_route(99999)
        self.assertIsNone(route)

    def test_get_all_routes(self):
        """Тест получения всех маршрутов"""
        create_routes(self.user_id, 'Москва', 'Test Route 3', 'Description 1')
        create_routes(self.user_id, 'Питер', 'Test Route 4', 'Description 2')

        routes = get_all_routes()
        self.assertIsInstance(routes, list)
        self.assertGreater(len(routes), 0)

    def test_get_user_routes(self):
        """Тест получения маршрутов пользователя"""
        create_routes(self.user_id, 'Москва', 'Test Route 5', 'Description')

        routes = get_user_routes(self.user_id)
        self.assertIsInstance(routes, list)
        self.assertGreater(len(routes), 0)

    def test_update_route(self):
        """Тест обновления маршрута"""
        route_id = create_routes(self.user_id, 'Москва', 'Test Route 6', 'Old description')

        result = update_route_full(route_id, 'Updated Route', 'Питер', 'New description')
        self.assertTrue(result)

        route = get_route(route_id)
        self.assertEqual(route['title'], 'Updated Route')
        self.assertEqual(route['city'], 'Питер')

    def test_delete_route(self):
        """Тест удаления маршрута"""
        route_id = create_routes(self.user_id, 'Москва', 'Test Route 7', 'Description')

        result = delete_route(route_id)
        self.assertTrue(result)

        route = get_route(route_id)
        self.assertIsNone(route)

    def test_search_routes_by_city(self):
        """Тест поиска маршрутов по городу"""
        create_routes(self.user_id, 'Москва', 'Test Route 8', 'Description')
        create_routes(self.user_id, 'Питер', 'Test Route 9', 'Description')

        routes = search_routes(city='Москва')
        self.assertIsInstance(routes, list)
        self.assertEqual(len(routes), 1)
        self.assertEqual(routes[0]['city'], 'Москва')

    def test_search_routes_by_query(self):
        """Тест поиска маршрутов по описанию"""
        create_routes(self.user_id, 'Москва', 'Test Route 10', 'Уникальное описание')
        create_routes(self.user_id, 'Питер', 'Test Route 11', 'Другое описание')

        routes = search_routes(query='Уникальное')
        self.assertEqual(len(routes), 1)
        self.assertEqual(routes[0]['title'], 'Test Route 10')

    def test_get_route_owner(self):
        """Тест получения владельца маршрута"""
        route_id = create_routes(self.user_id, 'Москва', 'Test Route 12', 'Description')

        owner_id = get_route_owner(route_id)
        self.assertEqual(owner_id, self.user_id)

    def test_get_nonexistent_route_owner(self):
        """Тест получения владельца несуществующего маршрута"""
        owner_id = get_route_owner(99999)
        self.assertIsNone(owner_id)


if __name__ == '__main__':
    unittest.main()