import pandas as pd
import re

def normalize_name(name):
    if not isinstance(name, str): return ""
    name = name.lower()
    # Remove all punctuation
    name = re.sub(r'[^\w\s]', ' ', name)
    
    stop_words = {'федеральное', 'государственное', 'бюджетное', 'образовательное', 
                  'учреждение', 'высшего', 'образования', 'профессионального',
                  'автономная', 'некоммерческая', 'организация', 'частное',
                  'негосударственное', 'казенное', 'высшая', 'школа',
                  'университет', 'институт', 'академия', 'имени', 'им', 
                  'министерства', 'науки', 'российской', 'федерации',
                  'здравоохранения', 'культуры', 'спорта', 'филиал', 'в', 'г'}
    
    words = [w for w in name.split() if w not in stop_words and len(w) > 2]
    return set(words)

def find_best_match(u3_name, ui_norm):
    u3_norm = normalize_name(u3_name)
    if not u3_norm: return None
    
    best_match = None
    best_score = 0
    # First pass: try to find subset match or high jaccard
    for ui_name, ui_words in ui_norm.items():
        if not ui_words: continue
        
        intersection = len(u3_norm.intersection(ui_words))
        union = len(u3_norm.union(ui_words))
        if union == 0: continue
        jaccard = intersection / union
        
        if u3_norm.issubset(ui_words):
             return ui_name # perfect subset match
             
        if jaccard > best_score:
            best_score = jaccard
            best_match = ui_name
            
    if best_score > 0.3:
        return best_match
    return None

def main():
    years = [2020]
    
    for year in years:
        df3 = pd.read_csv(f'3_dataset_{year}.csv', sep=';', encoding='utf-8-sig')
        df2 = pd.read_csv(f'{year}_second.csv', sep=';', encoding='utf-8-sig')
        # if 'id' in df2.columns, maybe df2 has an extra unnamed column
        if 'Unnamed: 0' in df2.columns:
            df2 = df2.drop(columns=['Unnamed: 0'])
            
        u3_list = df3['university'].unique()
        ui_list = df2['name'].unique()
        
        ui_norm = {u: normalize_name(u) for u in ui_list}
        
        mapping = {}
        for u in u3_list:
            match = find_best_match(u, ui_norm)
            if match:
                mapping[u] = match
                
        df3['matched_university'] = df3['university'].map(mapping)
        
        merged = pd.merge(df3, df2, left_on='matched_university', right_on='name', how='left')
        
        output_file = f'merged_{year}.csv'
        merged = merged.drop(columns=['founders', 'url', 'okato', 'oktmo', 'gender'])
        merged.to_csv(output_file, index=False, encoding='utf-8-sig')
        print(f"Year {year}: df3 shape {df3.shape}, df2 shape {df2.shape}, merged shape {merged.shape}. Unmatched: {df3['matched_university'].isna().sum()}")

if __name__ == '__main__':
    main()
