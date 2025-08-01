# импорт
import json
import argparse
from tabulate import tabulate

# Структура для блока с аргументами

def parse_args():
    parser = argparse.ArgumentParser(description='LogHandler')
    parser.add_argument(
        '--file', nargs='+', required=True,
        help='Один или несколько лог-файлов (можно указать через пробел)'
    )
    parser.add_argument(
        '--report', choices=['average'], required=True,
        help='Тип отчёта, например average'
    )
    parser.add_argument(
        '--date',
        help='Фильтр по дате (формат: YYYY-MM-DD)'
    )
    return parser.parse_args()

# Функция обработки логов
def load_log(file_paths, date_filter=None):
    all_logs = []

    for filename in file_paths:
        try:
            with open(filename, 'r', encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        # Пропускаем пустые строки
                        continue

                    try:
                        record = json.loads(line)
                        # Фильтрация по дате (если указана)
                        if date_filter and not record["@timestamp"].startswith(date_filter):
                            continue
                        all_logs.append(record)
                    except json.JSONDecodeError:
                        print(f"Ошибка в строке: {line}")

        except FileNotFoundError:
            print(f" Файл не найден: {filename}")

    return all_logs


def generate_average_report(logs):
    stats = {}

    # 1 Группируем логи по url
    for l in logs:
        url = l["url"]
        rt = l.get("response_time", 0)

        if url not in stats:
            stats[url] = {"count": 1, "time_sum": rt}
        else:
            stats[url]["count"] += 1
            stats[url]["time_sum"] += rt

    # 2 Список для табличного отчета
    report_data = []
    for url, data in stats.items():
        avg_time = data["time_sum"] / data["count"]
        report_data.append([url, data["count"], round(avg_time, 3)])

    # 3 Сортировка по кол-ву запросов
    report_data.sort(key=lambda x: x[1], reverse=True)

    return report_data

# Словарь отчетов
REPORTS = {
    "average": generate_average_report
}


if __name__ == "__main__":
    # 1 читаем аргумент
    args = parse_args()
    # 2 загружаем логи
    logs = load_log(args.file, args.date)
    # 3 генерируем логи
    report_data = generate_average_report(logs)
    # 4 Проверка, есть ли что обрабатывать
    if not logs:
        print("Нет данных для отчета")
    # 5 Находим функцию для нужного отчета
    report_func = REPORTS.get(args.report)
    # 6 выводим таблицу в консоль
    print(tabulate(report_data, headers=["Endpoint", "Count", "Avg Time"], tablefmt="github"))

