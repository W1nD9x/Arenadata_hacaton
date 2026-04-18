import pandas as pd
import plotly.express as px
import urllib.request
import json
import sys

sys.stdout.reconfigure(encoding='utf-8')

print("Loading dataset...")
df = pd.read_csv('final_merged_all_years.csv', sep=';', encoding='utf-8')

mapping = {
    'Республика Татарстан': 'Татарстан',
    'Республика Башкортостан': 'Башкортостан',
    'Республика Бурятия': 'Бурятия',
    'Республика Дагестан': 'Дагестан',
    'Карачаево-Черкесская Республика': 'Карачаево-Черкесия',
    'Кабардино-Балкарская Республика': 'Кабардино-Балкария',
    'Республика Адыгея': 'Адыгея',
    'Республика Тыва': 'Тува',
    'Республика Ингушетия': 'Ингушетия',
    'Республика Марий Эл': 'Марий Эл',
    'Чувашская Республика': 'Чувашия',
    'Удмуртская Республика': 'Удмуртия',
    'Чеченская Республика': 'Чечня',
    'Республика Алтай': 'Алтай',
    'Республика Коми': 'Коми',
    'Республика Калмыкия': 'Калмыкия',
    'Республика Карелия': 'Карелия',
    'Республика Мордовия': 'Мордовия',
    'Республика Саха (Якутия)': 'Саха (Якутия)',
    'Республика Северная Осетия - Алания': 'Северная Осетия - Алания',
    'Республика Хакасия': 'Хакасия'
}

print("Aggregating data...")
df['region_mapped'] = df['region'].apply(lambda x: mapping.get(x, x))
# Count number of entries per region. This can be changed to sum/mean for other metrics.
agg_df = df.groupby('region_mapped').size().reset_index(name='Количество')

print("Downloading GeoJSON map...")
url = "https://raw.githubusercontent.com/codeforamerica/click_that_hood/master/public/data/russia.geojson"
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req) as response:
    geojson_data = json.loads(response.read().decode())

print("Building Choropleth Heatmap...")
fig = px.choropleth(
    agg_df,
    geojson=geojson_data,
    color="Количество",
    locations="region_mapped",
    featureidkey="properties.name",
    projection="mercator",
    title="Тепловая карта России по регионам (количество записей об учреждениях)"
)
fig.update_geos(fitbounds="locations", visible=False)
fig.update_layout(margin={"r":0,"t":40,"l":0,"b":0})

html_file = 'russia_heatmap_choropleth.html'
fig.write_html(html_file)

print(f"Map successfully saved to {html_file}")
