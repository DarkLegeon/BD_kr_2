"""
Модуль вспомогательных функций
"""

import hashlib


def hash_password(password):
    """Хэшируем пароль, который ввёл пользователь"""
    return hashlib.sha256(password.encode()).hexdigest()


def check_password(password, hashed_password):
    """Сравниваем хэши пароля введённого пользователем и пароля пользователя"""
    return hash_password(password) == hashed_password