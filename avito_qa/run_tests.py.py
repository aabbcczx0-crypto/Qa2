#!/usr/bin/env python3
"""
"""

import subprocess
import sys
import os
from datetime import datetime

def main():
    print("\n" + "*" * 60)
    print("  ЗАПУСК ТЕСТОВ API АВИТО")
    print("  автор: я")
    print(f"  время: {datetime.now().strftime('%H:%M:%S')}")
    print("*" * 60 + "\n")
    
    # проверяю что файл с тестами есть
    if not os.path.exists("test_api.py"):
        print("ошибка: файл test_api.py не найден!")
        print("положите его в ту же папку что и этот скрипт")
        return 1
    
    # проверяю библиотеки
    print("проверяю библиотеки...")
    try:
        import pytest
        import requests
        print("   библиотеки установлены")
    except ImportError:
        print("   библиотеки не установлены")
        print("  устанавливаю...")
        try:
            # пытаюсь установить
            subprocess.check_call([sys.executable, "-m", "pip", "install", "pytest", "requests"])
            print("   установлено")
        except:
            print(" ✗ не удалось установить")
            print("  попробуйте вручную: pip install pytest requests")
            return 1
    
    # запускаю тесты
    print("\nзапускаю тесты...")
    print("(может занять пару минут)")
    
    # команда для запуска pytest
    cmd = [sys.executable, "-m", "pytest", "test_api.py", "-v"]
    
    print(f"команда: {' '.join(cmd)}")
    
    try:
        # запускаю
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=120  # жду 2 минуты максимум
        )
        
        # вывожу результат
        print("\n" + "=" * 60)
        print("РЕЗУЛЬТАТ:")
        print("=" * 60)
        
        print(result.stdout)
        
        if result.stderr:
            print("\nОШИБКИ:")
            print(result.stderr)
        
        # анализ результата
        if result.returncode == 0:
            print("\n" + "" * 30)
            print("  ВСЕ ТЕСТЫ ПРОШЛИ!")
            print("" * 30)
        else:
            print("\n" + "" * 30)
            print(f"  ЕСТЬ ПРОБЛЕМЫ! код возврата: {result.returncode}")
            print("" * 30)
        
        return result.returncode
        
    except subprocess.TimeoutExpired:
        print("\n тесты выполняются слишком долго!")
        print("возможно проблема с сервером")
        return 1
    except Exception as e:
        print(f"\n ошибка при запуске: {e}")
        return 1

if __name__ == "__main__":
    # запускаю основную функцию
    exit_code = main()
    
    # если на винде, жду нажатия ентер
    if os.name == 'nt':
        input("\nнажмите Enter для выхода...")
    
    sys.exit(exit_code)