# Скрипты для управления Chrome в Docker контейнере

## Запуск скриптов

### 1. Chrome Controller (полная версия)

```bash
# Запуск цикла открытия/закрытия (5 циклов)
docker exec -e DISPLAY=:1 chrome_1 python3 /home/scripts/chrome_controller.py

# Запуск с другим контейнером
docker exec -e DISPLAY=:1 chrome_2 python3 /home/scripts/chrome_controller.py
```

### 2. Chrome Cycle (упрощённая версия)

```bash
# Быстрый запуск
docker exec -e DISPLAY=:1 chrome_1 python3 /home/scripts/chrome_cycle.py
```

### 3. Chrome Daemon (фоновый режим)

```bash
# Запуск в фоне
docker exec -e DISPLAY=:1 -d chrome_1 python3 /home/scripts/chrome_daemon.py

# Просмотр логов
docker exec chrome_1 tail -f /home/scripts/chrome_daemon.log

# Остановка
docker exec chrome_1 pkill -f chrome_daemon.py
```

---

## Использование ChromeController в своих скриптах

```python
from chrome_controller import ChromeController

chrome = ChromeController()

# Открыть Chrome
chrome.open()

# Открыть Chrome с URL
chrome.open("https://google.com")

# Перейти на URL
chrome.navigate("https://github.com")

# Кликнуть по координатам
chrome.click(500, 300)

# Ввести текст
chrome.type_text("Hello World")

# Нажать клавишу
chrome.press_key("Enter")
chrome.press_key("ctrl+l")  # Фокус на адресную строку

# Обновить страницу
chrome.refresh()

# Закрыть Chrome
chrome.close()

# Принудительно закрыть
chrome.kill()

# Проверить, запущен ли Chrome
if chrome.is_running():
    print("Chrome работает")
```

---

## Команды xdotool для использования

```python
# Навигация
chrome.press_key("ctrl+l")      # Фокус на адресную строку
chrome.press_key("ctrl+t")      # Новая вкладка
chrome.press_key("ctrl+w")      # Закрыть вкладку
chrome.press_key("ctrl+tab")    # Следующая вкладка
chrome.press_key("F5")          # Обновить
chrome.press_key("alt+F4")      # Закрыть окно

# Клавиши
chrome.press_key("Return")      # Enter
chrome.press_key("Tab")         # Tab
chrome.press_key("Escape")      # Escape
chrome.press_key("Delete")      # Delete

# Мышь
chrome.click(100, 200)          # Клик по координатам
chrome.double_click(100, 200)   # Двойной клик

# Прокрутка
chrome.scroll_down()            # Вниз
chrome.scroll_up()              # Вверх
```

---

## Пример: Автоматический вход на сайт

```python
from chrome_controller import ChromeController
import time

chrome = ChromeController()

# Открываем Chrome
chrome.open()

# Переходим на сайт
chrome.navigate("https://example.com/login")

# Ждём загрузки
time.sleep(3)

# Кликаем на поле логина (координаты нужно подобрать)
chrome.click(500, 400)

# Вводим логин
chrome.type_text("myusername")

# Tab к полю пароля
chrome.press_key("Tab")

# Вводим пароль
chrome.type_text("mypassword")

# Enter для входа
chrome.press_key("Return")

# Ждём входа
time.sleep(5)

# Закрываем
chrome.close()
```

---

## Отладка

```bash
# Проверить, запущен ли Chrome
docker exec chrome_1 pgrep -f "google-chrome"

# Проверить, установлен ли xdotool
docker exec chrome_1 which xdotool

# Проверить DISPLAY
docker exec -e DISPLAY=:1 chrome_1 xdotool search --name ".*"

# Посмотреть процессы в контейнере
docker exec chrome_1 ps aux | grep chrome
```
