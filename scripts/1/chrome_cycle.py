#!/usr/bin/env python3
"""
Простой скрипт для цикла открытия/закрытия Chrome.
Упрощённая версия для быстрого запуска.

Запуск:
    docker exec -e DISPLAY=:1 chrome_1 python3 /home/scripts/chrome_cycle.py
"""

import subprocess
import time


def run(cmd):
    """Выполнить команду."""
    subprocess.run(cmd, shell=True)


def open_chrome():
    """Открыть Chrome."""
    run("google-chrome --no-sandbox &")
    time.sleep(4)


def close_chrome():
    """Закрыть Chrome."""
    run("xdotool search --name 'Google Chrome' windowclose")
    time.sleep(1)


def main():
    print("Запуск цикла открытия/закрытия Chrome...")
    
    for i in range(5):
        print(f"\n[Цикл {i+1}/5]")
        
        # Открываем
        print("  → Открываем Chrome...")
        open_chrome()
        
        # Ждём
        print(f"  → Ждём 10 секунд...")
        time.sleep(10)
        
        # Закрываем
        print("  → Закрываем Chrome...")
        close_chrome()
        
        # Пауза
        time.sleep(2)
    
    print("\n✓ Готово!")


if __name__ == "__main__":
    main()
