import requests
import csv
from datetime import datetime
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


BASE_URL = "https://10.100.0.8"     
session = requests.Session()
session.verify = False 

LOG_FILE = "results.csv"

def log(action, status, details=""):
    with open(LOG_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([datetime.now().isoformat(), action, status, details])

def test_login(username, password):
    try:
        response = session.post(f"{BASE_URL}/login", data={"username": username, "password": password})
        if response.status_code == 200 and "Неверный логин" not in response.text:
            log("Вход", "✅", f"Пользователь: {username}")
            return True
        else:
            log("Вход", "❌", f"Пользователь: {username} — ошибка входа")
            return False
    except Exception as e:
        log("Вход", "❌", f"Сбой при попытке входа: {str(e)}")
        return False

def test_register_access():
    try:
        response = session.get(f"{BASE_URL}/register")
        if "Регистрация недоступна" in response.text:
            log("Проверка регистрации", "✅", "Доступ закрыт для не-админа")
        elif "Добавить нового пользователя" in response.text or "Имя пользователя" in response.text:
            log("Проверка регистрации", "✅", "Доступ открыт для администратора")
        else:
            log("Проверка регистрации", "❌", "Регистрация доступна — ошибка")
    except Exception as e:
        log("Проверка регистрации", "❌", f"Ошибка при проверке: {str(e)}")

def test_main_page(username):
    try:
        response = session.get(f"{BASE_URL}/main/{username}")
        if response.status_code == 200 and username in response.text:
            log("Главная страница", "✅", f"Пользователь: {username}")
        else:
            log("Главная страница", "❌", f"Пользователь: {username} — доступ не получен")
    except Exception as e:
        log("Главная страница", "❌", f"Ошибка при загрузке: {str(e)}")


def test_logout():
    try:
        response = session.post(f"{BASE_URL}/logout")
        if response.status_code in [200, 302]:
            log("Выход", "✅", "Сессия завершена")
        else:
            log("Выход", "❌", "Неожиданный ответ от сервера")
    except Exception as e:
        log("Выход", "❌", f"Ошибка при выходе: {str(e)}")

def test_register_user(username, password, avatar_path):
    try:
        with open(avatar_path, "rb") as img:
            files = {"avatar": ("avatar.jpg", img, "image/jpeg")}
            data = {"username": username, "password": password}
            response = session.post(f"{BASE_URL}/register", data=data, files=files)

        if response.status_code == 302:
            log("Регистрация", "✅", f"Пользователь: {username}")
            return True
        elif "Пользователь уже существует" in response.text:
            log("Регистрация", "⚠️", f"Пользователь {username} уже существует")
            return True
        else:
            log("Регистрация", "❌", f"Ошибка регистрации: {response.status_code}")
            return False
    except Exception as e:
        log("Регистрация", "❌", f"Сбой при регистрации: {str(e)}")
        return False


new_user = "testuser"
new_pass = "test123"
avatar_file = "avatar.jpg" 

test_register_access()

if test_login("admin", "admin123"):
    test_main_page("admin")

    if test_register_user(new_user, new_pass, avatar_file):
        if test_login(new_user, new_pass):
            test_main_page(new_user)
            test_logout()
        else:
            log("Вход нового пользователя", "❌", "Не удалось войти после регистрации")
    else:
        log("Регистрация нового пользователя", "❌", "Регистрация не удалась")

    test_logout()  
else:
    log("Сценарий", "❌", "Вход под админом не удался — тест прерван")

