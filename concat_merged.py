import pandas as pd
import glob

def main():
    # Находим все файлы по шаблону merged_20*.csv (от 2016 до 2024)
    files = sorted(glob.glob('merged_20*.csv'))
    print(f"Найдено файлов для объединения: {len(files)}")
    
    dfs = []
    for f in files:
        # Файлы merged_ были сохранены с запятой (',') в качестве разделителя по умолчанию
        df = pd.read_csv(f, sep=',', encoding='utf-8-sig', low_memory=False)
        print(f"[{f}] размер: {df.shape}")
        dfs.append(df)
        
    final_df = pd.concat(dfs, ignore_index=True)
    
    # Сохраняем итоговый файл. Чтобы он адекватно открывался в русском Excel, используем разделитель ';'
    output_file = 'final_merged_all_years.csv'
    final_df.to_csv(output_file, sep=';', index=False, encoding='utf-8-sig')
    
    print(f"\n✅ Все файлы (с 2016 по 2024 год) успешно объединены в '{output_file}'!")
    print(f"📊 Итоговый размер: {final_df.shape} (строк, колонок)")
    

if __name__ == '__main__':
    main()
