import unittest
from db.users import register_user, login_user, get_user, get_user_by_username
from db.connection import get_connection


class TestUsers(unittest.TestCase):
    """Тесты для модуля пользователей"""

    def setUp(self): # setUp - аналог @BeforeEach, выполняется перед каждым тестом
        """Очистка тестовых данных перед каждым тестом"""
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("DELETE FROM users WHERE username LIKE 'test_%'")
        connection.commit()
        cursor.close()
        connection.close()

    def tearDown(self): # tearDown - аналог @AfterEach, выполнятся после каждого теста
        """Очистка после каждого теста"""
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("DELETE FROM users WHERE username LIKE 'test_%'")
        connection.commit()
        cursor.close()
        connection.close()

    def test_register_success(self):
        """Тест успешной регистрации"""
        user_id = register_user('test_user1', 'test1@mail.ru', 'password123')
        self.assertIsNotNone(user_id) # Не пусто
        self.assertIsInstance(user_id, int) # Является ли он объектом нужного класса
        self.assertGreater(user_id, 0) # Первый больше второго

    def test_register_duplicate_username(self):
        """Тест: нельзя зарегистрировать двух пользователей с одинаковым логином"""
        register_user('test_user2', 'test2@mail.ru', 'password123')
        result = register_user('test_user2', 'test3@mail.ru', 'password123')
        self.assertIsNone(result) # Пусто

    def test_register_duplicate_email(self):
        """Тест: нельзя зарегистрировать двух пользователей с одинаковым email"""
        register_user('test_user3', 'test4@mail.ru', 'password123')
        result = register_user('test_user4', 'test4@mail.ru', 'password123')
        self.assertIsNone(result) # Пусто

    def test_login_success(self):
        """Тест успешного входа"""
        register_user('test_user5', 'test5@mail.ru', 'password123')
        user_id = login_user('test_user5', 'password123')
        self.assertIsNotNone(user_id)
        self.assertIsInstance(user_id, int)

    def test_login_wrong_password(self):
        """Тест входа с неправильным паролем"""
        register_user('test_user6', 'test6@mail.ru', 'password123')
        user_id = login_user('test_user6', 'wrong_password')
        self.assertIsNone(user_id)

    def test_login_nonexistent_user(self):
        """Тест входа несуществующего пользователя"""
        user_id = login_user('nonexistent_user', 'password123')
        self.assertIsNone(user_id)

    def test_get_user(self):
        """Тест получения пользователя по ID"""
        user_id = register_user('test_user7', 'test7@mail.ru', 'password123')
        user = get_user(user_id)
        self.assertIsNotNone(user)
        self.assertEqual(user['username'], 'test_user7')
        self.assertEqual(user['email'], 'test7@mail.ru')

    def test_get_user_by_username(self):
        """Тест поиска пользователя по логину"""
        register_user('test_user8', 'test8@mail.ru', 'password123')
        user = get_user_by_username('test_user8')
        self.assertIsNotNone(user)
        self.assertEqual(user['email'], 'test8@mail.ru')

    def test_get_nonexistent_user(self):
        """Тест получения несуществующего пользователя"""
        user = get_user(99999)
        self.assertIsNone(user)


if __name__ == '__main__':
    unittest.main()