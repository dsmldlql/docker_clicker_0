#!/usr/bin/env python3
"""
Chrome Daemon - фоновый сервис для управления Chrome.
Запускается в фоне и постоянно управляет браузером.

Запуск в фоне:
    docker exec -e DISPLAY=:1 -d chrome_1 python3 /home/scripts/chrome_daemon.py

Просмотр логов:
    docker exec chrome_1 tail -f /home/scripts/chrome_daemon.log

Остановка:
    docker exec chrome_1 pkill -f chrome_daemon.py
"""

import subprocess
import time
import logging
from datetime import datetime

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(message)s',
    handlers=[
        logging.FileHandler('/home/scripts/chrome_daemon.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


class ChromeDaemon:
    """Демон для управления Chrome."""
    
    def __init__(self, work_time: int = 60, pause_time: int = 30):
        self.work_time = work_time  # Время работы Chrome
        self.pause_time = pause_time  # Пауза между циклами
        self.running = True
    
    def _run(self, cmd: str):
        """Выполнить команду."""
        subprocess.run(cmd, shell=True)
    
    def open_chrome(self, url: str = ""):
        """Открыть Chrome."""
        if url:
            self._run(f"google-chrome --no-sandbox '{url}' &")
        else:
            self._run("google-chrome --no-sandbox &")
        time.sleep(4)
        logger.info("Chrome открыт")
    
    def close_chrome(self):
        """Закрыть Chrome."""
        self._run("xdotool search --name 'Google Chrome' windowclose")
        time.sleep(1)
        logger.info("Chrome закрыт")
    
    def kill_chrome(self):
        """Убить все процессы Chrome."""
        self._run("pkill -9 chrome")
        time.sleep(1)
        logger.info("Chrome убит (pkill)")
    
    def run_cycle(self, cycle_num: int):
        """Выполнить один цикл работы."""
        try:
            # Открываем
            self.open_chrome()
            
            # Работаем
            logger.info(f"Работаем {self.work_time} секунд...")
            time.sleep(self.work_time)
            
            # Закрываем
            self.close_chrome()
            
            # Пауза
            logger.info(f"Пауза {self.pause_time} секунд...")
            time.sleep(self.pause_time)
            
        except Exception as e:
            logger.error(f"Ошибка в цикле {cycle_num}: {e}")
            self.kill_chrome()
    
    def run(self, max_cycles: int = 0):
        """
        Запустить демон.
        
        Args:
            max_cycles: Максимальное количество циклов (0 = бесконечно)
        """
        logger.info("=" * 50)
        logger.info("Chrome Daemon запущен")
        logger.info(f"Время работы: {self.work_time}с, Пауза: {self.pause_time}с")
        logger.info(f"Максимум циклов: {'∞' if max_cycles == 0 else max_cycles}")
        logger.info("=" * 50)
        
        cycle = 0
        while self.running:
            cycle += 1
            
            if max_cycles > 0 and cycle > max_cycles:
                logger.info("Достигнут лимит циклов, завершение...")
                break
            
            logger.info(f"\n=== Цикл {cycle} ===")
            self.run_cycle(cycle)
        
        logger.info("Демон завершён")


def main():
    """Точка входа."""
    # Создаём демона: 60с работы, 30с пауза
    daemon = ChromeDaemon(work_time=60, pause_time=30)
    
    # Запускаем (0 = бесконечные циклы)
    try:
        daemon.run(max_cycles=0)
    except KeyboardInterrupt:
        logger.info("Остановлено пользователем")
        daemon.running = False


if __name__ == "__main__":
    main()
