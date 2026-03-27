import sys
import os

def set_calculator(file1_path: str, file2_path: str):
    """
    Калькулятор множеств.
    Принимает пути к двум файлам с элементами множеств (по одному на строку).
    Предлагает выбрать операцию алгебры множеств в цикле.
    Выход по команде 0 или 'exit'.
    """
    # Проверка существования файлов
    if not os.path.exists(file1_path):
        print(f"Ошибка: файл не найден — {file1_path}")
        return
    if not os.path.exists(file2_path):
        print(f"Ошибка: файл не найден — {file2_path}")
        return

    # Чтение множеств из файлов
    with open(file1_path, 'r', encoding='utf-8') as f:
        set_a = {line.strip() for line in f if line.strip()}
    
    with open(file2_path, 'r', encoding='utf-8') as f:
        set_b = {line.strip() for line in f if line.strip()}

    print(f"Множество A загружено: {len(set_a)} элементов")
    print(f"Множество B загружено: {len(set_b)} элементов")
    print("-" * 50)

    operations = {
        "1": ("Объединение (A ∪ B)", lambda a, b: a | b),
        "2": ("Пересечение (A ∩ B)", lambda a, b: a & b),
        "3": ("Разность A - B", lambda a, b: a - b),
        "4": ("Разность B - A", lambda a, b: b - a),
        "5": ("Симметрическая разность (A Δ B)", lambda a, b: a ^ b),
        "6": ("Дополнение A относительно B (B - A)", lambda a, b: b - a),  # дублирует 4, но для удобства
    }

    while True:
        print("\nВыберите операцию:")
        for key, (name, _) in operations.items():
            print(f"{key}. {name}")
        print("0. Выход (или введите 'exit')")

        choice = input("\nВаш выбор: ").strip().lower()

        if choice in ("0", "exit", "quit"):
            print("Выход из калькулятора множеств.")
            break

        if choice in operations:
            op_name, op_func = operations[choice]
            result = op_func(set_a, set_b)
            
            print(f"\nРезультат операции: {op_name}")
            print(f"Количество элементов: {len(result)}")
            
            if result:
                print("Элементы результата:")
                # Сортируем для удобства чтения (если возможно)
                try:
                    sorted_result = sorted(result, key=lambda x: (str(x).isdigit(), x))
                    for item in sorted_result:
                        print(item)
                except:
                    for item in sorted(result):
                        print(item)
            else:
                print("Результат — пустое множество.")
        else:
            print("Неверный выбор. Попробуйте снова.")


# Пример использования:
if __name__ == "__main__":
    if len(sys.argv) == 3:
        # Запуск из командной строки: python script.py file1.txt file2.txt
        set_calculator(sys.argv[1], sys.argv[2])
    else:
        # Интерактивный ввод путей
        f1 = input("Введите путь к первому файлу (множество A): ").strip()
        f2 = input("Введите путь ко второму файлу (множество B): ").strip()
        set_calculator(f1, f2)