import pandas as pd

print("Загрузка 3_dataset.csv...")
try:
    df = pd.read_csv('3_dataset.csv', sep=';', encoding='utf-8-sig')
    
    years = df['year'].dropna().unique()
    
    for year in years:
        year_int = int(year)
        filename = f'3_dataset_{year_int}.csv'
        df_year = df[df['year'] == year]
        df_year.to_csv(filename, index=False, sep=';', encoding='utf-8-sig')
        print(f"Файл {filename} создан ({len(df_year)} строк).")
        
    print("Готово! Датасет разбит по годам.")
except Exception as e:
    print(f"Ошибка: {e}")
