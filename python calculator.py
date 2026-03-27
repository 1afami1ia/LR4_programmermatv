import sys
from itertools import product

def read_relation(filename):
    """Читает отношение из TXT-файла"""
    with open(filename, 'r', encoding='utf-8') as f:
        lines = [line.strip() for line in f.readlines() if line.strip()]
    
    if not lines:
        raise ValueError(f"Файл {filename} пустой")

    # Первая строка — заголовок
    header_line = lines[0]
    # Пробуем разные разделители
    if ', ' in header_line:
        header = [h.strip() for h in header_line.split(', ')]
        delimiter = ', '
    else:
        header = [h.strip() for h in header_line.split(',')]
        delimiter = ','

    # Остальные строки — данные
    rows = []
    for line in lines[1:]:
        if delimiter in line:
            row = [val.strip() for val in line.split(delimiter)]
        else:
            row = [val.strip() for val in line.split(',')]
        
        if len(row) == len(header):
            rows.append(tuple(row))

    return header, rows


def print_relation(header, rows):
    """Красиво выводит отношение"""
    if not rows:
        print("Результат: пустое отношение")
        return
    
    # Вычисляем ширину колонок
    col_widths = [max(len(str(h)), max((len(str(r[i])) for r in rows), default=0)) 
                  for i, h in enumerate(header)]
    
    fmt = ' | '.join(f'{{:<{w}}}' for w in col_widths)
    print(fmt.format(*header))
    print('-' * (sum(col_widths) + 3 * (len(header) - 1)))
    
    for row in rows:
        print(fmt.format(*[str(x) for x in row]))


# ==================== ОПЕРАЦИИ ====================

def union(header1, r1, header2, r2):
    if header1 != header2:
        raise ValueError("Для объединения схемы (заголовки) должны совпадать")
    return header1, list(set(r1) | set(r2))


def intersection(header1, r1, header2, r2):
    if header1 != header2:
        raise ValueError("Для пересечения схемы должны совпадать")
    return header1, list(set(r1) & set(r2))


def difference(header1, r1, header2, r2):
    if header1 != header2:
        raise ValueError("Для вычитания схемы должны совпадать")
    return header1, list(set(r1) - set(r2))


def cartesian_product(header1, r1, header2, r2):
    new_header = header1[:]
    for h in header2:
        new_h = h if h not in header1 else f"R2.{h}"
        new_header.append(new_h)
    
    result = [t1 + t2 for t1 in r1 for t2 in r2]
    return new_header, result


def selection(header, rows, condition_str):
    """Простая выборка по условию"""
    def evaluate(row):
        try:
            expr = condition_str
            for i, attr in enumerate(header):
                val = row[i]
                # Экранируем строку, если это не число
                if val.replace('.', '', 1).replace('-', '', 1).isdigit():
                    expr = expr.replace(attr, val)
                else:
                    expr = expr.replace(attr, f'"{val}"')
            expr = expr.replace('&&', ' and ').replace('^', ' and ').replace('||', ' or ')
            return eval(expr, {"__builtins__": {}}, {})
        except:
            return False

    result = [row for row in rows if evaluate(row)]
    return header, result


def projection(header, rows, attrs_str):
    """Проекция на указанные атрибуты"""
    attrs = [a.strip() for a in attrs_str.split(',')]
    indices = []
    new_header = []
    for a in attrs:
        if a in header:
            idx = header.index(a)
            indices.append(idx)
            new_header.append(a)
        else:
            raise ValueError(f"Атрибут '{a}' не найден в отношении")
    
    # Убираем дубликаты
    result = list({tuple(row[i] for i in indices) for row in rows})
    return new_header, result


def natural_join(header1, r1, header2, r2):
    common = [h for h in header1 if h in header2]
    if not common:
        return cartesian_product(header1, r1, header2, r2)

    idx1 = [header1.index(h) for h in common]
    idx2 = [header2.index(h) for h in common]

    # Словарь для быстрого поиска
    map2 = {}
    for t2 in r2:
        key = tuple(t2[i] for i in idx2)
        map2.setdefault(key, []).append(t2)

    new_header = header1[:]
    for h in header2:
        if h not in common:
            new_header.append(h)

    result = []
    for t1 in r1:
        key = tuple(t1[i] for i in idx1)
        if key in map2:
            for t2 in map2[key]:
                new_tuple = list(t1)
                for i, h in enumerate(header2):
                    if h not in common:
                        new_tuple.append(t2[i])
                result.append(tuple(new_tuple))

    return new_header, result


def division(header1, r1, header2, r2):
    """Деление R ÷ S"""
    if not r2:
        return header1, r1

    if not all(h in header1 for h in header2):
        raise ValueError("Все атрибуты делителя должны присутствовать в делимом")

    idx_divisor = [header1.index(h) for h in header2]
    idx_quotient = [i for i in range(len(header1)) if i not in set(idx_divisor)]

    quotient_header = [header1[i] for i in idx_quotient]

    possible_quotients = {tuple(row[i] for i in idx_quotient) for row in r1}

    result = []
    for q in possible_quotients:
        matching = [row for row in r1 if tuple(row[i] for i in idx_quotient) == q]
        suffixes = {tuple(row[i] for i in idx_divisor) for row in matching}
        if suffixes == set(r2):
            result.append(q)

    return quotient_header, result


# ==================== ГЛАВНАЯ ФУНКЦИЯ ====================

def main():
    if len(sys.argv) < 3:
        print("Использование: python calculator.py relation1.txt relation2.txt")
        print("Файлы должны быть в формате TXT с первой строкой-заголовком.")
        sys.exit(1)

    file1 = sys.argv[1]
    file2 = sys.argv[2]

    try:
        header1, rel1 = read_relation(file1)
        header2, rel2 = read_relation(file2)
    except Exception as e:
        print(f"Ошибка при чтении файлов: {e}")
        sys.exit(1)

    print(f"Отношение 1 ({file1}): {len(rel1)} кортежей, атрибуты: {header1}")
    print(f"Отношение 2 ({file2}): {len(rel2)} кортежей, атрибуты: {header2}\n")

    operations = {
        '1': ('Объединение (Union)', lambda: union(header1, rel1, header2, rel2)),
        '2': ('Пересечение (Intersection)', lambda: intersection(header1, rel1, header2, rel2)),
        '3': ('Вычитание (Difference R−S)', lambda: difference(header1, rel1, header2, rel2)),
        '4': ('Декартово произведение', lambda: cartesian_product(header1, rel1, header2, rel2)),
        '5': ('Выборка (Selection)', 
              lambda: selection(header1, rel1, input("Введите условие (например: PRICE > 100 && COMPANY = \"КомпанияA\"): "))),
        '6': ('Проекция (Projection)', 
              lambda: projection(header1, rel1, input("Введите атрибуты через запятую (ID,NAME,PRICE): "))),
        '7': ('Соединение (Natural Join)', lambda: natural_join(header1, rel1, header2, rel2)),
        '8': ('Деление (Division R÷S)', lambda: division(header1, rel1, header2, rel2)),
    }

    while True:
        print("\n=== Калькулятор операций реляционной алгебры ===")
        for k, (name, _) in operations.items():
            print(f"{k}. {name}")
        print("0. Выход (или exit)")

        choice = input("\nВыберите операцию: ").strip().lower()

        if choice in ('0', 'exit', 'quit'):
            print("Программа завершена.")
            break

        if choice not in operations:
            print("Ошибка: неверный выбор операции.")
            continue

        try:
            op_name, func = operations[choice]
            print(f"\n→ Выполняется: {op_name}")
            new_header, new_rows = func()
            print_relation(new_header, new_rows)
            print(f"→ Результат: {len(new_rows)} кортежей")
        except Exception as e:
            print(f"Ошибка выполнения операции: {e}")


if __name__ == "__main__":
    main()