import pandas as pd
import json

# 1. Загружаем твой JSON файл
file_name = 'all_institutions(8).json'
with open(file_name, 'r', encoding='utf-8') as f:
    data = json.load(f)

# 2. Превращаем JSON в плоскую таблицу (DataFrame)
# pd.json_normalize отлично справляется с вложенными JSON-объектами
df = pd.json_normalize(data)

# Очистка (по желанию): удаляем пустые колонки, где вообще нет данных
df = df.dropna(axis=1, how='all')

# 3. Сохраняем в CSV
# Используем utf-8-sig, чтобы русский текст корректно открывался в Excel
# Разделитель ';' тоже идеален для Excel и СУБД
output_name = '2016_second.csv'
df.to_csv(output_name, index=False, encoding='utf-8-sig', sep=';')

print(f"✅ Готово! Данные сохранены в {output_name}.")
print(f"📊 Всего строк: {len(df)}, колонок: {len(df.columns)}")