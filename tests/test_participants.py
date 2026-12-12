import unittest
from db.users import register_user
from db.routes import create_routes
from db.participants import (
    join_route, leave_route, is_user_joined,
    get_user_participations, get_route_participants, get_participant_count
)
from db.connection import get_connection


class TestParticipants(unittest.TestCase):
    """Тесты для модуля участников маршрутов"""

    def setUp(self):
        """Создание тестовых данных"""
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("DELETE FROM route_participants WHERE comment LIKE 'Test%' OR comment IS NULL")
        cursor.execute("DELETE FROM routes WHERE title LIKE 'Test Route Part%'")
        cursor.execute("DELETE FROM users WHERE username LIKE 'test_part_%'")
        connection.commit()
        cursor.close()
        connection.close()

        # Создаём двух пользователей
        self.user1_id = register_user('test_part_user1', 'part1@mail.ru', 'password123')
        self.user2_id = register_user('test_part_user2', 'part2@mail.ru', 'password123')

        # Создаём маршрут
        self.route_id = create_routes(self.user1_id, 'Москва', 'Test Route Part', 'Description')

    def tearDown(self):
        """Очистка после тестов"""
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("DELETE FROM route_participants WHERE comment LIKE 'Test%' OR comment IS NULL")
        cursor.execute("DELETE FROM routes WHERE title LIKE 'Test Route Part%'")
        cursor.execute("DELETE FROM users WHERE username LIKE 'test_part_%'")
        connection.commit()
        cursor.close()
        connection.close()

    def test_join_route(self):
        """Тест записи на маршрут"""
        result = join_route(self.user2_id, self.route_id, 'Test comment')
        self.assertTrue(result)

    def test_join_route_duplicate(self):
        """Тест: нельзя записаться дважды"""
        join_route(self.user2_id, self.route_id)
        result = join_route(self.user2_id, self.route_id)
        self.assertFalse(result)

    def test_leave_route(self):
        """Тест отписки от маршрута"""
        join_route(self.user2_id, self.route_id)
        result = leave_route(self.user2_id, self.route_id)
        self.assertTrue(result)

        self.assertFalse(is_user_joined(self.user2_id, self.route_id))

    def test_leave_route_not_joined(self):
        """Тест отписки, если не был записан"""
        result = leave_route(self.user2_id, self.route_id)
        self.assertFalse(result)

    def test_is_user_joined(self):
        """Тест проверки записи"""
        self.assertFalse(is_user_joined(self.user2_id, self.route_id))

        join_route(self.user2_id, self.route_id)
        self.assertTrue(is_user_joined(self.user2_id, self.route_id))

    def test_get_user_participations(self):
        """Тест получения маршрутов пользователя"""
        join_route(self.user2_id, self.route_id, 'Test join')

        participations = get_user_participations(self.user2_id)
        self.assertIsInstance(participations, list)
        self.assertEqual(len(participations), 1)
        self.assertEqual(participations[0]['title'], 'Test Route Part')

    def test_get_route_participants(self):
        """Тест получения участников маршрута"""
        join_route(self.user2_id, self.route_id)

        participants = get_route_participants(self.route_id)
        self.assertIsInstance(participants, list)
        self.assertEqual(len(participants), 1)
        self.assertEqual(participants[0]['username'], 'test_part_user2')

    def test_get_participant_count(self):
        """Тест подсчёта участников"""
        self.assertEqual(get_participant_count(self.route_id), 0)

        join_route(self.user2_id, self.route_id)
        self.assertEqual(get_participant_count(self.route_id), 1)


if __name__ == '__main__':
    unittest.main()