import pandas as pd


files = ['2016_second.csv', '2017_second.csv', '2018_second.csv', '2019_second.csv']

for file in files:
    df = pd.read_csv(file, sep=';', low_memory=False)
    df = df.fillna(0, inplace=True)
    df.to_csv(f"{file}")