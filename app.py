from flask import Flask, render_template, request, redirect, url_for, flash, session

from db.connection import get_connection, close_connection
from db.users import login_user, register_user
from db.routes import search_routes, get_route_full, create_routes, get_all_routes, get_route, delete_route, get_route_owner, update_route_full
from db.points import add_point, get_points, get_point, delete_point, update_point, update_point_full
from db.media import add_media, get_point_media, delete_media, update_media_content, add_media_transaction
from db.participants import (
    join_route, leave_route, is_user_joined,
    get_user_participations, get_route_participants, get_participant_count
)
import os
import uuid
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Для flash-сообщений и сессий


def check_route_owner(route_id):
    """
    Проверяет, что маршрут принадлежит текущему пользователю.
    :return: True/False
    """
    if 'user_id' not in session:
        flash('Войдите в аккаунт', 'error')
        return False

    from db.routes import get_route_owner
    owner_id = get_route_owner(route_id)

    if owner_id is None:
        flash('Маршрут не найден', 'error')
        return False

    if owner_id != session['user_id']:
        flash('Это не ваш маршрут', 'error')
        return False

    return True

@app.route('/')
def index():
    """Главная страница - список всех маршрутов"""
    routes = get_all_routes()  # ← берём из БД
    return render_template('index.html', routes=routes)


@app.route('/register', methods=['GET', 'POST'])
def register():
    """Регистрация пользователя"""
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        # Вызываем функцию из модуля БД
        user_id = register_user(username, email, password)

        if user_id:
            flash('Регистрация успешна! Теперь войдите.', 'success')
            return redirect(url_for('login'))
        else:
            flash('Ошибка при регистрации. Возможно, логин или email уже заняты.', 'error')

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    """Вход пользователя"""
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        # Вызываем функцию из модуля БД
        user_id = login_user(username, password)

        if user_id:
            # Запоминаем пользователя в сессии
            session['user_id'] = user_id
            session['username'] = username
            flash(f'Добро пожаловать, {username}!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Неверный логин или пароль', 'error')

    return render_template('login.html')


@app.route('/logout')
def logout():
    """Выход пользователя"""
    session.clear()  # Очищаем сессию
    flash('Вы вышли из аккаунта', 'success')
    return redirect(url_for('index'))


@app.route('/create', methods=['GET', 'POST'])
def create_route():
    """Создание нового маршрута (только для вошедших пользователей)"""

    # Проверяем, вошёл ли пользователь
    if 'user_id' not in session:
        flash('Войдите в аккаунт, чтобы создать маршрут', 'error')
        return redirect(url_for('login'))

    if request.method == 'POST':
        title = request.form['title']
        city = request.form['city']
        description = request.form['description']

        # Вызываем функцию из модуля БД
        route_id = create_routes(session['user_id'], city, title, description)

        if route_id:
            flash('Маршрут создан!', 'success')
            return redirect(url_for('view_route', route_id=route_id))
        else:
            flash('Ошибка при создании маршрута', 'error')

    return render_template('create_route.html')


@app.route('/route/<int:route_id>')
def view_route(route_id):
    """Просмотр маршрута"""
    route = get_route_full(route_id)

    if route:
        # Получаем информацию об участниках
        participant_count = get_participant_count(route_id)

        is_joined = False
        if 'user_id' in session:
            is_joined = is_user_joined(session['user_id'], route_id)

        return render_template(
            'view_route.html',
            route=route,
            participant_count=participant_count,
            is_joined=is_joined
        )
    else:
        flash('Маршрут не найден', 'error')
        return redirect(url_for('index'))


@app.route('/route/<int:route_id>/add_point', methods=['GET', 'POST'])
def add_point_page(route_id):
    """Добавление точки к маршруту"""

    # Проверка: вошёл ли пользователь
    if 'user_id' not in session:
        flash('Войдите в аккаунт, чтобы добавить точку', 'error')
        return redirect(url_for('login'))

    # Проверка: существует ли маршрут и принадлежит ли он пользователю
    route = get_route(route_id)
    if not route:
        flash('Маршрут не найден', 'error')
        return redirect(url_for('index'))

    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']

        # Автоматически вычисляем order_number = max + 1
        existing_points = get_points(route_id)
        order_number = len(existing_points) + 1

        point_id = add_point(route_id, order_number, name, description)

        if point_id:
            flash('Точка добавлена!', 'success')
            return redirect(url_for('view_route', route_id=route_id))
        else:
            flash('Ошибка при добавлении точки', 'error')

    return render_template('add_point.html', route=route)


@app.route('/point/<int:point_id>/add_text', methods=['GET', 'POST'])
def add_text_to_point(point_id):
    """Добавление текстового медиа к точке"""

    # Проверка: вошёл ли пользователь
    if 'user_id' not in session:
        flash('Войдите в аккаунт', 'error')
        return redirect(url_for('login'))

    # Получаем точку, чтобы знать route_id для возврата
    point = get_point(point_id)
    if not point:
        flash('Точка не найдена', 'error')
        return redirect(url_for('index'))

    route_id = point['route_id']

    if request.method == 'POST':
        content = request.form['content']

        # Автоматически вычисляем order_number = max + 1
        existing_media = get_point_media(point_id)
        order_number = len(existing_media) + 1

        media_id = add_media(point_id, 'text', content, order_number)

        if media_id:
            flash('Текст добавлен!', 'success')
            return redirect(url_for('view_route', route_id=route_id))
        else:
            flash('Ошибка при добавлении текста', 'error')

    return render_template('add_text.html', point=point)


# Разрешённые расширения файлов
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}


def allowed_file(filename):
    """Проверка, что файл имеет разрешённое расширение"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/point/<int:point_id>/add_image', methods=['GET', 'POST'])
def add_image_to_point(point_id):
    """Добавление фото к точке маршрута"""

    # Проверка: вошёл ли пользователь
    if 'user_id' not in session:
        flash('Войдите в аккаунт', 'error')
        return redirect(url_for('login'))

    # Получаем точку
    point = get_point(point_id)
    if not point:
        flash('Точка не найдена', 'error')
        return redirect(url_for('index'))

    route_id = point['route_id']

    if request.method == 'POST':
        # Проверяем, что файл был загружен
        if 'image' not in request.files:
            flash('Файл не выбран', 'error')
            return redirect(request.url)

        file = request.files['image']

        # Если пользователь не выбрал файл (пустая форма)
        if file.filename == '':
            flash('Файл не выбран', 'error')
            return redirect(request.url)

        # Проверяем расширение
        if file and allowed_file(file.filename):
            # Генерируем уникальное имя файла
            original_ext = file.filename.rsplit('.', 1)[1].lower()
            unique_filename = f"{uuid.uuid4().hex}.{original_ext}"

            # Путь для сохранения
            upload_folder = os.path.join(app.static_folder, 'uploads')
            filepath = os.path.join(upload_folder, unique_filename)

            # Сохраняем файл
            file.save(filepath)

            # Путь для отображения в браузере (относительный)
            media_content = f"/static/uploads/{unique_filename}"

            # Вычисляем order_number
            existing_media = get_point_media(point_id)
            order_number = len(existing_media) + 1

            # Сохраняем в БД
            media_id = add_media(point_id, 'image', media_content, order_number)

            if media_id:
                flash('Фото добавлено!', 'success')
                return redirect(url_for('view_route', route_id=route_id))
            else:
                flash('Ошибка при сохранении в БД', 'error')
        else:
            flash('Недопустимый формат файла. Разрешены: png, jpg, jpeg, gif, webp', 'error')

    return render_template('add_image.html', point=point)


@app.route('/search')
def search():
    """Поиск маршрутов"""
    query = request.args.get('q', '')
    city = request.args.get('city', '')

    # Вызываем функцию поиска из модуля БД
    routes = search_routes(city=city if city else None,
                           query=query if query else None)

    return render_template('index.html', routes=routes)


@app.route('/route/<int:route_id>/delete', methods=['POST'])
def delete_route_page(route_id):
    """Удаление маршрута (каскадно удалит точки и медиа)"""
    if not check_route_owner(route_id):
        return redirect(url_for('index'))

    if delete_route(route_id):
        flash('Маршрут удалён', 'success')
    else:
        flash('Ошибка при удалении маршрута', 'error')

    return redirect(url_for('index'))


@app.route('/point/<int:point_id>/delete', methods=['POST'])
def delete_point_page(point_id):
    """Удаление точки маршрута"""
    point = get_point(point_id)
    if not point:
        flash('Точка не найдена', 'error')
        return redirect(url_for('index'))

    # Проверяем права через маршрут, которому принадлежит точка
    if not check_route_owner(point['route_id']):
        return redirect(url_for('index'))

    if delete_point(point_id):
        flash('Точка удалена', 'success')
    else:
        flash('Ошибка при удалении точки', 'error')

    return redirect(url_for('view_route', route_id=point['route_id']))


@app.route('/media/<int:media_id>/delete', methods=['POST'])
def delete_media_page(media_id):
    """Удаление медиа (текста или фото)"""
    # Чтобы не делать лишний запрос в БД, передаём route_id прямо из формы
    route_id = request.form.get('route_id')

    if not route_id or not check_route_owner(int(route_id)):
        flash('Доступ запрещён', 'error')
        return redirect(url_for('index'))

    if delete_media(media_id):
        flash('Медиа удалено', 'success')
    else:
        flash('Ошибка при удалении медиа', 'error')

    return redirect(url_for('view_route', route_id=route_id))


@app.route('/route/<int:route_id>/edit', methods=['GET', 'POST'])
def edit_route_page(route_id):
    """Редактирование маршрута"""
    if not check_route_owner(route_id):
        return redirect(url_for('index'))

    route = get_route(route_id)
    if not route:
        flash('Маршрут не найден', 'error')
        return redirect(url_for('index'))

    if request.method == 'POST':
        title = request.form['title']
        city = request.form['city']
        description = request.form['description']

        if update_route_full(route_id, title, city, description):
            flash('Маршрут обновлён', 'success')
        else:
            flash('Ошибка при обновлении маршрута', 'error')

        return redirect(url_for('view_route', route_id=route_id))

    return render_template('edit_route.html', route=route)


@app.route('/point/<int:point_id>/edit', methods=['GET', 'POST'])
def edit_point_page(point_id):
    """Редактирование точки маршрута"""
    point = get_point(point_id)
    if not point:
        flash('Точка не найдена', 'error')
        return redirect(url_for('index'))

    if not check_route_owner(point['route_id']):
        return redirect(url_for('index'))

    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']

        if update_point_full(point_id, name, description):
            flash('Точка обновлена', 'success')
        else:
            flash('Ошибка при обновлении точки', 'error')

        return redirect(url_for('view_route', route_id=point['route_id']))

    return render_template('edit_point.html', point=point)


@app.route('/media/<int:media_id>/edit', methods=['GET', 'POST'])
def edit_media_page(media_id):
    """Редактирование текстового медиа"""
    # Получаем медиа, чтобы знать point_id и route_id
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)
        sql = "SELECT * FROM point_media WHERE id = %s"
        cursor.execute(sql, (media_id,))
        media = cursor.fetchone()
    finally:
        if cursor:
            cursor.close()
        close_connection(connection)

    if not media:
        flash('Медиа не найдено', 'error')
        return redirect(url_for('index'))

    point = get_point(media['point_id'])
    if not point:
        flash('Точка не найдена', 'error')
        return redirect(url_for('index'))

    if not check_route_owner(point['route_id']):
        return redirect(url_for('index'))

    if request.method == 'POST':
        content = request.form['content']

        if update_media_content(media_id, content):
            flash('Медиа обновлено', 'success')
        else:
            flash('Ошибка при обновлении медиа', 'error')

        return redirect(url_for('view_route', route_id=point['route_id']))

    return render_template('edit_media.html', media=media, point=point)


@app.route('/route/<int:route_id>/join', methods=['POST'])
def join_route_page(route_id):
    """Запись пользователя на маршрут"""
    if 'user_id' not in session:
        flash('Войдите в аккаунт, чтобы записаться на маршрут', 'error')
        return redirect(url_for('login'))

    user_id = session['user_id']

    # Проверка: нельзя записаться на свой маршрут
    route = get_route(route_id)
    if not route:
        flash('Маршрут не найден', 'error')
        return redirect(url_for('index'))

    if route['author'] == session['username']:
        flash('Нельзя записаться на собственный маршрут', 'error')
        return redirect(url_for('view_route', route_id=route_id))

    # Попытка записаться
    if join_route(user_id, route_id):
        flash('Вы записались на маршрут!', 'success')
    else:
        flash('Вы уже записаны на этот маршрут', 'info')

    return redirect(url_for('view_route', route_id=route_id))


@app.route('/route/<int:route_id>/leave', methods=['POST'])
def leave_route_page(route_id):
    """Отписка пользователя от маршрута"""
    if 'user_id' not in session:
        flash('Войдите в аккаунт', 'error')
        return redirect(url_for('login'))

    user_id = session['user_id']

    if leave_route(user_id, route_id):
        flash('Вы отписались от маршрута', 'success')
    else:
        flash('Вы не были записаны на этот маршрут', 'info')

    return redirect(url_for('view_route', route_id=route_id))


@app.route('/my-routes')
def my_routes():
    """Страница маршрутов, на которые записан пользователь"""
    if 'user_id' not in session:
        flash('Войдите в аккаунт', 'error')
        return redirect(url_for('login'))

    participations = get_user_participations(session['user_id'])
    return render_template('my_routes.html', participations=participations)


@app.route('/point/<int:point_id>/add_media', methods=['GET', 'POST'])
def add_media_page(point_id):
    """Одновременное добавление текста и фото к точке (с транзакцией)"""

    if 'user_id' not in session:
        flash('Войдите в аккаунт', 'error')
        return redirect(url_for('login'))

    point = get_point(point_id)
    if not point:
        flash('Точка не найдена', 'error')
        return redirect(url_for('index'))

    if not check_route_owner(point['route_id']):
        return redirect(url_for('index'))

    route_id = point['route_id']
    saved_filepath = None  # Запоминаем путь к файлу, чтобы удалить при откате

    if request.method == 'POST':
        text_content = request.form.get('text', '').strip()
        image_file = request.files.get('image')

        # Проверяем, что хотя бы одно поле заполнено
        if not text_content and (not image_file or image_file.filename == ''):
            flash('Заполните хотя бы одно поле: текст или фото', 'error')
            return redirect(request.url)

        # Сохраняем файл на диск (если есть)
        image_content = None
        if image_file and image_file.filename != '':
            if not allowed_file(image_file.filename):
                flash('Недопустимый формат файла. Разрешены: png, jpg, jpeg, gif, webp', 'error')
                return redirect(request.url)

            original_ext = image_file.filename.rsplit('.', 1)[1].lower()
            unique_filename = f"{uuid.uuid4().hex}.{original_ext}"
            upload_folder = os.path.join(app.static_folder, 'uploads')
            saved_filepath = os.path.join(upload_folder, unique_filename)
            image_file.save(saved_filepath)
            image_content = f"/static/uploads/{unique_filename}"

        # Вычисляем начальный order_number
        existing_media = get_point_media(point_id)
        start_order = len(existing_media) + 1

        # Вызываем функцию с транзакцией
        if add_media_transaction(point_id, text_content or None, image_content, start_order):
            flash('Медиа добавлено!', 'success')
            return redirect(url_for('view_route', route_id=route_id))
        else:
            # Транзакция откатилась — удаляем файл с диска
            if saved_filepath and os.path.exists(saved_filepath):
                os.remove(saved_filepath)
                print(f"Файл удалён после отката транзакции: {saved_filepath}")

            flash('Ошибка при добавлении медиа, изменения отменены', 'error')
            return redirect(request.url)

    return render_template('add_media.html', point=point)


if __name__ == '__main__':
    app.run(debug=True)



# python app.py - Запуск сайта

# pip install alembic
# pip install pymysql


# Alembic
# alembic current - Показывает текущую версию базы
# alembic upgrade head - Применяет все неприменённые миграции
# alembic revision -m "описание" - Создаёт новый файл миграции
# alembic downgrade -1 - Откатывает последнюю миграцию
# alembic history - История миграций

# python -m unittest discover tests -v - Запуск тестов


# alembic revision -m "add_route_participants_table"

# alembic revision -m "add_avatar_to_users" # Создаём файл миграции
# alembic upgrade head
# alembic downgrade 002

















# 0) Именнованные подставновки вместо %s
# 1) Добавить возможность пользователя записаться на маррут
# 2) Разобраться со скоростью обработки работы с бд, почему она такая медленная (4-5 и более секунд обрабатывается создание точки и прочего)
#   2.1) finally: Повторяет слишком часто (возможно он слишком позднно освобождает пул) (Преподаватель предположил)
#   2.2) НО мне кажется проблема во включённом WireSock Secure Connect (без него примерно за 1 секунду всё обрабатывается)
# 3) Через алембик сделать миграцию на все новшества бд (когда добавлю возможность пользователя записаться на маршрут)
# 4) Сделать, чтобы можно было менять текст и картинку одновременно для точки (Это я сказал преподавателю что у меня негде использовать транзакцию и он дал такое задание что бы я потренировался использовать транзакцию)
# 5) Разобраться как хранить медиа картинки (что например будет если мы для разных точек поставим картинки с одинаковыми названиями, а у нас ведь путь храниться в бд, а картинки в папке проекта)