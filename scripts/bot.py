#!/usr/bin/env python3
"""
Bot - основной скрипт для работы в Docker контейнере.
Читает настройки из /home/config/settings.json и выполняет действия.

Запуск:
    docker exec -e DISPLAY=:1 chrome_N python3 /home/scripts/bot.py
"""

import json
import logging
import os
import subprocess
import sys
import time
from datetime import datetime
from typing import Optional, Dict, Any

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('/home/scripts/bot.log')
    ]
)
logger = logging.getLogger(__name__)


class Config:
    """Класс для загрузки и хранения конфигурации."""
    
    DEFAULT_CONFIG = {
        "container_id": 1,
        "login": "",
        "password": "",
        "target_url": "https://google.com",
        "work_interval_sec": 60,
        "pause_interval_sec": 30,
        "auto_close_chrome": True,
        "log_level": "INFO",
        "cycles": 0  # 0 = бесконечно
    }
    
    def __init__(self, config_path: str = "/home/config/settings.json"):
        self.config_path = config_path
        self.data = self.DEFAULT_CONFIG.copy()
        self.load()
    
    def load(self) -> None:
        """Загрузить конфигурацию из файла."""
        try:
            with open(self.config_path) as f:
                file_config = json.load(f)
                self.data.update(file_config)
            logger.info(f"Конфигурация загружена из {self.config_path}")
        except FileNotFoundError:
            logger.warning(f"Файл конфигурации не найден: {self.config_path}")
            logger.info("Используются настройки по умолчанию")
        except json.JSONDecodeError as e:
            logger.error(f"Ошибка парсинга JSON: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """Получить значение параметра."""
        return self.data.get(key, default)
    
    def __getitem__(self, key: str) -> Any:
        return self.data[key]
    
    def __repr__(self) -> str:
        return f"Config({self.data})"


class ChromeController:
    """Класс для управления Chrome через xdotool."""
    
    def __init__(self):
        pass
    
    def _run(self, cmd: str) -> str:
        """Выполнить команду и вернуть вывод."""
        result = subprocess.run(
            cmd, shell=True, capture_output=True, text=True
        )
        return result.stdout.strip()
    
    def _run_bg(self, cmd: str):
        """Выполнить команду в фоне."""
        subprocess.run(cmd, shell=True)
    
    def open(self, url: str = "") -> bool:
        """Открыть Chrome."""
        try:
            if url:
                self._run_bg(f"google-chrome --no-sandbox '{url}' &")
            else:
                self._run_bg("google-chrome --no-sandbox &")
            time.sleep(4)
            logger.info("Chrome открыт")
            return True
        except Exception as e:
            logger.error(f"Ошибка при открытии Chrome: {e}")
            return False
    
    def close(self) -> bool:
        """Закрыть Chrome."""
        try:
            self._run("xdotool search --name 'Google Chrome' windowclose")
            time.sleep(1)
            logger.info("Chrome закрыт")
            return True
        except Exception as e:
            logger.error(f"Ошибка при закрытии Chrome: {e}")
            return False
    
    def kill(self) -> bool:
        """Убить все процессы Chrome."""
        try:
            self._run("pkill -9 chrome")
            time.sleep(1)
            logger.info("Chrome убит (pkill)")
            return True
        except Exception as e:
            logger.error(f"Ошибка при закрытии Chrome: {e}")
            return False
    
    def is_running(self) -> bool:
        """Проверить, запущен ли Chrome."""
        result = self._run("pgrep -f 'google-chrome'")
        return bool(result)
    
    def navigate(self, url: str):
        """Перейти на URL."""
        self._run(f"xdotool key ctrl+l")
        time.sleep(0.5)
        self._run(f"xdotool type '{url}'")
        self._run("xdotool key Return")
        time.sleep(2)
        logger.info(f"Переход на {url}")
    
    def click(self, x: int, y: int):
        """Кликнуть по координатам."""
        self._run(f"xdotool mousemove {x} {y} click 1")
    
    def type_text(self, text: str):
        """Ввести текст."""
        self._run(f"xdotool type '{text}'")
    
    def press_key(self, key: str):
        """Нажать клавишу."""
        self._run(f"xdotool key {key}")


class Bot:
    """Основной бот для автоматизации."""
    
    def __init__(self, config: Config):
        self.config = config
        self.chrome = ChromeController()
        self.container_id = config.get("container_id", 1)
    
    def login(self) -> bool:
        """
        Выполнить вход в аккаунт.
        Переопределите этот метод для вашей логики.
        """
        logger.info(f"Выполняю вход для {self.config.get('login')}")
        
        # Пример: перейти на страницу входа
        self.chrome.navigate(self.config.get("target_url"))
        
        # Пример: ввести логин и пароль (координаты нужно подобрать)
        time.sleep(3)
        self.chrome.click(500, 400)  # Клик на поле логина
        self.chrome.type_text(self.config.get("login"))
        
        self.chrome.press_key("Tab")  # Переход к полю пароля
        self.chrome.type_text(self.config.get("password"))
        
        self.chrome.press_key("Return")  # Enter для входа
        
        time.sleep(5)
        logger.info("Вход выполнен")
        return True
    
    def do_work(self) -> bool:
        """
        Выполнить полезную работу.
        Переопределите этот метод для вашей логики.
        """
        logger.info("Выполняю работу...")
        
        # Здесь ваша логика
        # Например: клики, навигация, сбор данных
        
        time.sleep(self.config.get("work_interval_sec", 60))
        
        logger.info("Работа завершена")
        return True
    
    def run_cycle(self, cycle_num: int) -> bool:
        """Выполнить один цикл работы."""
        try:
            logger.info(f"\n{'='*50}")
            logger.info(f"ЦИКЛ {cycle_num}")
            logger.info(f"{'='*50}")
            
            # Проверяем, запущен ли Chrome
            if not self.chrome.is_running():
                logger.info("Открываю Chrome...")
                self.chrome.open()
            
            # Вход в аккаунт
            self.login()
            
            # Выполняем работу
            self.do_work()
            
            # Закрываем если нужно
            if self.config.get("auto_close_chrome"):
                logger.info("Закрываю Chrome...")
                self.chrome.close()
            
            return True
            
        except Exception as e:
            logger.error(f"Ошибка в цикле {cycle_num}: {e}")
            self.chrome.kill()
            return False
    
    def run(self) -> None:
        """Запустить бота."""
        cycles = self.config.get("cycles", 0)
        pause = self.config.get("pause_interval_sec", 30)
        
        logger.info("="*50)
        logger.info(f"Bot запущен (контейнер {self.container_id})")
        logger.info(f"Логин: {self.config.get('login')}")
        logger.info(f"URL: {self.config.get('target_url')}")
        logger.info(f"Циклов: {'∞' if cycles == 0 else cycles}")
        logger.info("="*50)
        
        cycle = 0
        while True:
            cycle += 1
            
            if cycles > 0 and cycle > cycles:
                logger.info("Достигнут лимит циклов, завершение...")
                break
            
            success = self.run_cycle(cycle)
            
            if success and pause > 0:
                logger.info(f"Пауза {pause} секунд перед следующим циклом...")
                time.sleep(pause)
        
        logger.info("Бот завершил работу")


def main():
    """Точка входа."""
    # Загружаем конфигурацию
    config = Config()
    
    # Устанавливаем уровень логирования
    log_level = config.get("log_level", "INFO")
    logger.setLevel(getattr(logging, log_level, logging.INFO))
    
    # Запускаем бота
    bot = Bot(config)
    
    try:
        bot.run()
    except KeyboardInterrupt:
        logger.info("Остановлено пользователем")
        bot.chrome.kill()
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")
        bot.chrome.kill()
        sys.exit(1)


if __name__ == "__main__":
    main()
