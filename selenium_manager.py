# selenium_manager.py
from selenium import webdriver
from selenium.webdriver.chrome.service import Service # Изменен импорт для Chrome
from selenium.webdriver.chrome.options import Options # Изменен импорт для Chrome
import time
import os

# Путь к ChromeDriver (chromedriver.exe)
# Убедитесь, что chromedriver.exe находится в папке вашего проекта
# или в системной переменной PATH, И ЧТО ВЕРСИЯ СОВПАДАЕТ С CHROME
WEBDRIVER_PATH = 'chromedriver.exe' # <<< ВОЗВРАЩЕНО НА chromedriver.exe

def open_browser_for_registration(registration_url):
    """
    Открывает браузер Chrome по указанной ссылке для ручной регистрации.
    Браузер остается открытым.
    """
    print(f"Запускаем браузер Chrome для регистрации: {registration_url}")
    try:
        service = Service(executable_path=WEBDRIVER_PATH)
        chrome_options = Options() # Создаем Chrome Options
        # Можно добавить опции, например, запуск в режиме инкогнито
        # chrome_options.add_argument("--incognito")
        # chrome_options.add_argument("--start-maximized") # Открыть на полный экран
        
        driver = webdriver.Chrome(service=service, options=chrome_options) # <<< ВОЗВРАЩЕНО НА webdriver.Chrome
        driver.get(registration_url)
        print("Браузер запущен. Пожалуйста, завершите регистрацию вручную.")
        return driver
    except Exception as e:
        print(f"Ошибка при запуске браузера Chrome: {e}")
        print(f"Убедитесь, что '{WEBDRIVER_PATH}' существует и его версия соответствует вашей версии Chrome.")
        print(f"Если у вас Chrome 146, возможно, придется понизить версию Chrome или использовать Firefox.")
        return None

def close_browser(driver):
    """
    Закрывает браузер.
    """
    if driver:
        print("Закрываем браузер Chrome.")
        driver.quit()
