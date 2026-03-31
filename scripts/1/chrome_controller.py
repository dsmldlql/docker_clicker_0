#!/usr/bin/env python3
"""
Chrome Controller - управление браузером Chrome внутри Docker контейнера.
Использует xdotool для автоматизации действий.

Запуск:
    docker exec -e DISPLAY=:1 chrome_1 python3 /home/scripts/chrome_controller.py
"""

import subprocess
import time
from typing import Optional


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
        """
        Открыть Chrome.
        
        Args:
            url: URL для открытия (опционально)
        
        Returns:
            True если успешно
        """
        try:
            if url:
                self._run_bg(f"google-chrome --no-sandbox '{url}' &")
            else:
                self._run_bg("google-chrome --no-sandbox &")
            time.sleep(4)
            return True
        except Exception as e:
            print(f"Ошибка при открытии Chrome: {e}")
            return False
    
    def close(self) -> bool:
        """
        Закрыть Chrome.
        
        Returns:
            True если успешно
        """
        try:
            self._run("xdotool search --name 'Google Chrome' windowclose")
            time.sleep(1)
            return True
        except Exception as e:
            print(f"Ошибка при закрытии Chrome: {e}")
            return False
    
    def kill(self) -> bool:
        """
        Принудительно закрыть все процессы Chrome.
        
        Returns:
            True если успешно
        """
        try:
            self._run("pkill -9 chrome")
            time.sleep(1)
            return True
        except Exception as e:
            print(f"Ошибка при закрытии Chrome: {e}")
            return False
    
    def get_window(self) -> Optional[str]:
        """
        Получить ID окна Chrome.
        
        Returns:
            ID окна или None
        """
        result = self._run("xdotool search --name 'Google Chrome' 2>/dev/null")
        return result if result else None
    
    def wait_for_window(self, timeout: int = 10) -> bool:
        """
        Ждать появления окна Chrome.
        
        Args:
            timeout: Максимальное время ожидания в секундах
        
        Returns:
            True если окно появилось
        """
        start = time.time()
        while time.time() - start < timeout:
            if self.get_window():
                return True
            time.sleep(0.5)
        return False
    
    def click(self, x: int, y: int, button: int = 1):
        """
        Кликнуть мышкой по координатам.
        
        Args:
            x: Координата X
            y: Координата Y
            button: Кнопка мыши (1=левая, 2=средняя, 3=правая)
        """
        self._run(f"xdotool mousemove {x} {y} click {button}")
    
    def double_click(self, x: int, y: int):
        """Двойной клик по координатам."""
        self._run(f"xdotool mousemove {x} {y} click --repeat 2 1")
    
    def type_text(self, text: str, delay: int = 0):
        """
        Ввести текст.
        
        Args:
            text: Текст для ввода
            delay: Задержка между символами (мс)
        """
        if delay:
            self._run(f"xdotool type --delay {delay} '{text}'")
        else:
            self._run(f"xdotool type '{text}'")
    
    def press_key(self, key: str):
        """
        Нажать клавишу.
        
        Args:
            key: Название клавиши (Enter, Tab, ctrl+l, alt+F4, и т.д.)
        """
        self._run(f"xdotool key {key}")
    
    def press_keys(self, *keys):
        """Нажать комбинацию клавиш."""
        keys_str = " ".join(keys)
        self._run(f"xdotool key {keys_str}")
    
    def navigate(self, url: str):
        """
        Перейти на URL (через адресную строку).
        
        Args:
            url: URL для перехода
        """
        # Ctrl+L для фокуса на адресную строку
        self.press_key("ctrl+l")
        time.sleep(0.5)
        # Вводим URL
        self.type_text(url)
        # Enter
        self.press_key("Return")
        time.sleep(2)
    
    def refresh(self):
        """Обновить страницу (F5)."""
        self.press_key("F5")
        time.sleep(1)
    
    def scroll_down(self, pixels: int = 500):
        """Прокрутить вниз."""
        self._run(f"xdotool key Down")
    
    def scroll_up(self, pixels: int = 500):
        """Прокрутить вверх."""
        self._run(f"xdotool key Up")
    
    def get_screen_size(self) -> tuple:
        """Получить размер экрана."""
        result = self._run("xdotool get_desktop_geometry")
        if result:
            parts = result.split()
            return int(parts[0]), int(parts[1])
        return 1366, 768
    
    def is_running(self) -> bool:
        """Проверить, запущен ли Chrome."""
        result = self._run("pgrep -f 'google-chrome'")
        return bool(result)


def main():
    """Пример использования: цикл открытия/закрытия Chrome."""
    chrome = ChromeController()
    
    print("=" * 50)
    print("Chrome Controller - цикл открытия/закрытия")
    print("=" * 50)
    
    cycles = 5
    work_time = 10  # секунд работы браузера
    
    for i in range(cycles):
        print(f"\n=== Цикл {i+1}/{cycles} ===")
        
        # Проверяем, не запущен ли уже Chrome
        if chrome.is_running():
            print("Chrome уже запущен, закрываем...")
            chrome.close()
            time.sleep(1)
        
        # Открываем Chrome
        print("Открываем Chrome...")
        if chrome.open():
            if chrome.wait_for_window(timeout=5):
                print("✓ Окно Chrome открыто")
            else:
                print("⚠ Окно не появилось, но процесс запущен")
        else:
            print("✗ Не удалось открыть Chrome")
            continue
        
        # Ждём указанное время
        print(f"Работаем {work_time} секунд...")
        time.sleep(work_time)
        
        # Закрываем Chrome
        print("Закрываем Chrome...")
        if chrome.close():
            print("✓ Chrome закрыт")
        else:
            print("⚠ Не удалось закрыть корректно, пробуем kill...")
            chrome.kill()
        
        # Пауза между циклами
        time.sleep(2)
    
    print("\n" + "=" * 50)
    print("Завершено!")
    print("=" * 50)


if __name__ == "__main__":
    main()
