import pandas as pd 

file = pd.read_csv('D:\\Python\\Hahaton\\3_dataset.csv', sep=';')


if 'gender' in file.columns:
    file = file[~file['gender'].str.contains('Мужской', na=False)]

if 'gender' in file.columns:
    file = file[~file['gender'].str.contains('Женский', na=False)]

file.to_csv('D:\\Python\\Hahaton\\3_dataset.csv', index=False, sep=';', encoding='utf-8-sig')

# print(file.head())



