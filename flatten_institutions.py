import pandas as pd
import ast

def process_institutions():
    print("Loading institutions.csv...")
    # read the CSV properly, handling quotes
    df = pd.read_csv('D:\\Python\\Hahaton\\2024_second.csv', sep=';', header=None, names=['val'])
    
    all_institutions = []
    
    for index, row in df.iterrows():
        val = row['val']
        if pd.isna(val) or val == 'institutions' or str(val).strip() == '':
            continue
            
        try:
            inst_list = ast.literal_eval(str(val))
            if isinstance(inst_list, list):
                all_institutions.extend(inst_list)
        except Exception as e:
            print(f"Error parsing index {index}: {e}")
            
    print(f"Parsed {len(all_institutions)} individual institutions.")
    
    # Flatten the json objects
    flat_df = pd.json_normalize(all_institutions)
    
    output_filename = 'D:\\Python\\Hahaton\\2024_institutions.csv'
    flat_df.to_csv(output_filename, index=False, sep=';', encoding='utf-8-sig')
    print(f"Successfully saved flattened data to {output_filename}")
    print(f"Columns generated: {list(flat_df.columns)}")

if __name__ == '__main__':
    process_institutions()
