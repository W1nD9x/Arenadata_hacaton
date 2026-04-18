import pandas as pd
import numpy as np

file = pd.read_csv('D:\\Python\\Hahaton\\final_merged_all_years.csv', sep=';')


file.drop(columns=['object_level'], inplace=True)


file.to_csv('D:\\Python\\Hahaton\\final_merged_all_years.csv', sep=';', index=False)