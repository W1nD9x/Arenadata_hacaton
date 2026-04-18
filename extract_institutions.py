import pandas as pd

# Load the dataset using ; as separator since we saw it uses it
df = pd.read_csv('D:\\Python\\Hahaton\\2024_second.csv', sep=';')

# Extract 'institutions' and save it to a new file
if 'institutions' in df.columns:
    # Save as CSV, preserving characters with utf-8-sig and using ; as separator
    df[['institutions']].to_csv('D:\\Python\\Hahaton\\2024_institutions.csv', index=False, sep=';', encoding='utf-8-sig')
    print("Successfully extracted 'institutions' column to institutions.csv")
else:
    print("Column 'institutions' not found in 2_dataset.csv! Available columns:", df.columns.tolist())
