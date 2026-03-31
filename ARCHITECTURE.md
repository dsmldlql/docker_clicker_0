# Архитектура проекта

## Структура

```
docker_clicker_0/
├── docker-compose-multi.yml      # Конфигурация контейнеров
├── scripts/
│   ├── bot.py                    # ОДИН скрипт для всех контейнеров
│   ├── chrome_controller.py      # Библиотека для управления Chrome
│   └── ...
├── configs/
│   ├── 1/
│   │   └── settings.json         # Настройки для контейнера 1
│   ├── 2/
│   │   └── settings.json         # Настройки для контейнера 2
│   └── ...
└── chrome-profiles/
    └── 1/, 2/, 3/, 4/, 5/        # Профили Chrome (куки, логины)
```

## Принцип работы

1. **Один код** - все контейнеры запускают `scripts/bot.py`
2. **Разные настройки** - каждый контейнер читает свой `configs/N/settings.json`
3. **Разные данные** - каждый контейнер имеет свой профиль Chrome

## Конфигурация

### settings.json

```json
{
    "container_id": 1,              # ID контейнера
    "login": "user1@example.com",   # Логин для входа
    "password": "secret123",        # Пароль
    "target_url": "https://...",    # Целевой URL
    "work_interval_sec": 60,        # Время работы
    "pause_interval_sec": 30,       # Пауза между циклами
    "auto_close_chrome": true,      # Закрывать ли Chrome после цикла
    "log_level": "INFO",            # Уровень логирования
    "cycles": 0                     # Количество циклов (0 = бесконечно)
}
```

## Запуск

### 1. Поднять контейнеры

```bash
docker compose -f docker-compose-multi.yml up -d
```

### 2. Запустить бота во всех контейнерах

```bash
# Во всех контейнерах
for i in 1 2 3 4 5; do
    docker exec -e DISPLAY=:1 -d chrome_$i python3 /home/scripts/bot.py
done
```

### 3. Запустить в одном контейнере

```bash
docker exec -e DISPLAY=:1 chrome_1 python3 /home/scripts/bot.py
```

### 4. Запустить в фоне

```bash
docker exec -e DISPLAY=:1 -d chrome_1 python3 /home/scripts/bot.py
```

### 5. Посмотреть логи

```bash
# Логи бота
docker exec chrome_1 tail -f /home/scripts/bot.log

# Логи контейнера
docker logs -f chrome_1
```

### 6. Остановить

```bash
# Остановить бота
docker exec chrome_1 pkill -f bot.py

# Остановить все контейнеры
docker compose -f docker-compose-multi.yml down
```

## Переопределение логики

### Метод `login()`

Отвечает за вход в аккаунт. Переопределите для вашей логики:

```python
def login(self) -> bool:
    # Перейти на страницу входа
    self.chrome.navigate("https://yoursite.com/login")
    
    # Ввести логин (координаты нужно подобрать)
    time.sleep(3)
    self.chrome.click(500, 400)
    self.chrome.type_text(self.config.get("login"))
    
    # Ввести пароль
    self.chrome.press_key("Tab")
    self.chrome.type_text(self.config.get("password"))
    self.chrome.press_key("Return")
    
    time.sleep(5)
    return True
```

### Метод `do_work()`

Отвечает за основную работу. Переопределите для вашей логики:

```python
def do_work(self) -> bool:
    # Ваша логика здесь
    # Клики, навигация, сбор данных
    
    # Пример: обновлять страницу каждые 10 секунд
    for i in range(6):
        self.chrome.refresh()
        time.sleep(10)
    
    return True
```

## Переменные окружения

Контейнеры получают переменные:

- `CONTAINER_ID` - ID контейнера (1-5)
- `DISPLAY=:1` - X-дисплей для xdotool

## Тома (Volumes)

Каждый контейнер монтирует:

| Путь в хосте | Путь в контейнере | Описание |
|--------------|-------------------|----------|
| `./scripts` | `/home/scripts` | Общие скрипты |
| `./configs/N` | `/home/config` | Индивидуальные настройки |
| `./downloads/N` | `/home/downloads` | Загрузки |
| `./chrome-profiles/N` | `/home/.config/google-chrome` | Профиль Chrome |

## Примеры использования

### Пример 1: Разные сайты для каждого контейнера

```json
// configs/1/settings.json
{"target_url": "https://site1.com"}

// configs/2/settings.json
{"target_url": "https://site2.com"}
```

### Пример 2: Разное время работы

```json
// configs/1/settings.json
{"work_interval_sec": 60, "pause_interval_sec": 30}

// configs/2/settings.json
{"work_interval_sec": 120, "pause_interval_sec": 60}
```

### Пример 3: Ограниченное количество циклов

```json
// configs/3/settings.json
{"cycles": 10}  // Завершить после 10 циклов
```

## Отладка

```bash
# Проверить, запущен ли бот
docker exec chrome_1 pgrep -f bot.py

# Проверить, запущен ли Chrome
docker exec chrome_1 pgrep -f google-chrome

# Посмотреть процессы
docker exec chrome_1 ps aux

# Проверить конфиг
docker exec chrome_1 cat /home/config/settings.json
```

## Миграция старых скриптов

Если у вас есть старые скрипты в `scripts/1/`, `scripts/2/` и т.д.:

1. Переместите общий код в `scripts/bot.py`
2. Настройте `configs/N/settings.json` для каждого контейнера
3. Обновите `docker-compose-multi.yml` (готово!)
4. Перезапустите контейнеры
