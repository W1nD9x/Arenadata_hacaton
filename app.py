import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import urllib.request
import json
import numpy as np
import pydeck as pdk

# --- CONFIG ---
st.set_page_config(page_title="Аналитика трудоустройства ВУЗов РФ", layout="wide")

# Глобальный стиль
st.markdown("""
<style>
    /* Темный фон только для основной части */
    .main {
        background-color: #0e1117 !important;
    }
    
    /* Боковая панель - серая */
    [data-testid="stSidebar"] {
        background-color: #d1d5db !important;
    }
    
    /* Основной текст в центре - белый */
    .main .stMarkdown, .main p, .main h1, .main h2, .main h3, .main label, .main span, [data-testid="stWidgetLabel"] {
        color: #ffffff !important;
    }
    
    /* Текст в боковой панели - черный */
    [data-testid="stSidebar"] [class*="st-"],
    [data-testid="stSidebar"] .stMarkdown, 
    [data-testid="stSidebar"] label, 
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: #000000 !important;
    }
    
    /* Поле выбора года (selectbox) - принудительно белый фон и черный шрифт */
    div[data-baseweb="select"], 
    div[data-baseweb="select"] > div {
        background-color: #ffffff !important;
        color: #000000 !important;
    }
    /* Все вложенные элементы текста в селекте - черные */
    div[data-baseweb="select"] * {
        color: #000000 !important;
    }
</style>
""", unsafe_allow_html=True)

st.title("🎓 Интерактивный дашборд: трудоустройство выпускников ВУЗов России")

# --- UTILS ---
def normalize_name(name):
    if not name: return ""
    n = str(name).lower().strip()
    n = n.replace('республика', '').replace('область', '').replace('край', '')
    n = n.replace('автономный округ', '').replace('ао', '').replace('г.', '').replace('город', '')
    n = n.replace(' - ', ' ').replace('-', ' ').replace('  ', ' ')
    # Специальные сокращения
    if 'ханты мансийский' in n: return 'югра'
    if 'саха' in n or 'якутия' in n: return 'якутия'
    if 'северная осетия' in n: return 'осетия'
    return n.strip()

# --- DATA LOADING ---
@st.cache_data
def load_data():
    df = pd.read_csv('final_merged_all_years.csv', sep=';', encoding='utf-8')
    df['region_mapped'] = df['region'].apply(normalize_name)
    
    # Загрузка GeoJSON
    url = "https://raw.githubusercontent.com/codeforamerica/click_that_hood/master/public/data/russia.geojson"
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as response:
            geojson_data = json.loads(response.read().decode())
    except:
        geojson_data = None
        
    return df, geojson_data

df_raw, geo_json_raw = load_data()

# --- SIDEBAR NAVIGATION & FILTERS ---
st.sidebar.header("🧭 Навигация")
menu_options = [
    "🗺 География", 
    "📊 Рейтинги ВУЗов", 
    "📉 Факторы успеха", 
    "🎓 Профили обучения", 
    "📦 Округа", 
    "📈 Динамика и Heatmap"
]
selected_menu = st.sidebar.radio("Выберите раздел аналитики:", menu_options)

st.sidebar.markdown("---")
st.sidebar.header("⚙️ Фильтры")

# Фильтр по годам
all_years = sorted(df_raw['year'].unique())
selected_year = st.sidebar.selectbox("Выберите год", ["Все года"] + list(all_years))

# Фильтр по регионам
all_regions = sorted(df_raw['region'].unique())
selected_regions = st.sidebar.multiselect(
    "Выберите регионы", 
    all_regions, 
    default=[],
    placeholder="Выберите регион"
)

# CSS для перевода внутренних текстов Streamlit (Select all и др.)
st.markdown("""
<style>
    /* Перевод плейсхолдера (Choose options) принудительно через CSS */
    div[data-baseweb="select"] div[aria-label="Choose options"]::before {
        content: "Выберите регион";
        font-size: 16px;
    }
    div[data-baseweb="select"] div[aria-label="Choose options"] {
        font-size: 0px !important;
    }
    
    /* Перевод 'Select all' во всплывающем списке */
    /* Прячем оригинальный текст первого элемента (который Select all) */
    div[role="listbox"] ul li:first-child span {
        font-size: 0 !important;
    }
    /* Подставляем русский текст */
    div[role="listbox"] ul li:first-child span::before {
        content: "Выбрать все";
        font-size: 14px !important;
        visibility: visible !important;
    }
</style>
""", unsafe_allow_html=True)

# Применение фильтров
df = df_raw.copy()
if selected_year != "Все года":
    df = df[df['year'] == selected_year]
if selected_regions:
    df = df[df['region'].isin(selected_regions)]

# --- PAGES CONTENT ---

# --- ГЕОГРАФИЯ (Хороплет + Маркеры ВУЗов в Pydeck) ---
if selected_menu == "🗺 География":
    st.subheader("Карта регионов: Процент трудоустройства")
    
    # 1. Агрегация данных по нормализованным регионам
    reg_agg = df.groupby('region_mapped')['percent_employed'].mean().fillna(0).round(2).to_dict()
    
    # 2. Подготовка GeoJSON с данными
    if geo_json_raw:
        geojson_with_data = json.loads(json.dumps(geo_json_raw))
        
        for feature in geojson_with_data['features']:
            raw_name = feature['properties']['name']
            norm_name = normalize_name(raw_name)
            
            # Поиск значения по нормализованному имени
            val = reg_agg.get(norm_name, 0)
            
            feature['properties']['display_val'] = f"{val:.2f}%" if val > 0 else "Нет данных"
            feature['properties']['name_label'] = f"Регион: {raw_name}"
            
            # Унифицированный контент для подсказки
            if val > 0:
                info_html = f"""
                    <div style='background: rgba(0,255,255,0.1); padding: 8px; border-radius: 4px; border: 1px solid rgba(0,255,255,0.3);'>
                        <span style='color: #00FFFF; font-size: 12px;'>Трудоустройство:</span>
                        <span style='color: white; font-size: 18px; font-weight: 900; float: right;'>{val:.2f}%</span>
                    </div>
                """
            else:
                info_html = "<div style='color: #888; font-style: italic;'>Статистика трудоустройства для данного региона в выборке отсутствует.</div>"
            
            feature['properties']['info_content'] = info_html
            
            if val == 0:
                feature['properties']['fill_color'] = [100, 100, 100, 50]
            else:
                norm = max(0, min(1, (val - 60) / 30)) 
                feature['properties']['fill_color'] = [
                    int(255 * (1 - norm)), 
                    int(150 + (105 * norm)), 
                    int(255 * norm), 
                    200
                ]
        
        # Легенда (HTML)
        st.markdown("""
        <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 10px; background: rgba(255,255,255,0.05); padding: 12px; border-radius: 8px; border-left: 5px solid #00FFFF;">
            <b style="color: white; font-size: 0.9em;">Анализ трудоустройства (%):</b>
            <div style="width: 20px; height: 10px; background: #FF9600; border-radius: 2px;"></div> <span style="color: #ccc; font-size: 0.85em;">60%</span>
            <div style="width: 80px; height: 10px; background: linear-gradient(to right, #FF9600, #00FFFF); border-radius: 2px;"></div>
            <div style="width: 20px; height: 10px; background: #00FFFF; border-radius: 2px;"></div> <span style="color: #ccc; font-size: 0.85em;">90%+</span>
            <span style="color: #FFD700; margin-left: 20px; font-size: 0.85em;">● Города</span>
        </div>
        """, unsafe_allow_html=True)

        choropleth_layer = pdk.Layer(
            "GeoJsonLayer",
            geojson_with_data,
            pickable=True,
            stroked=True,
            filled=True,
            get_fill_color="properties.fill_color",
            get_line_color=[255, 255, 255, 120],
            line_width_min_pixels=1,
        )
        
        # Слой Маркеров (Города)
        map_points = df.dropna(subset=['lat', 'lng', 'percent_employed']).copy()
        
        # Группировка по городам для создания "карточек городов"
        city_groups = map_points.groupby('city')
        city_data = []
        
        for city, group in city_groups:
            lat = group['lat'].mean()
            lng = group['lng'].mean()
            count_uni = len(group['name'].unique())
            top_unis = group.groupby('name')['percent_employed'].mean().sort_values(ascending=False).head(10).reset_index()
            
            uni_items = []
            for _, row in top_unis.iterrows():
                short_name = (row['name'][:50] + '..') if len(row['name']) > 50 else row['name']
                uni_items.append(f"<li style='margin-bottom:4px; font-size:0.85em;'>{short_name} — <b>{row['percent_employed']:.2f}%</b></li>")
            
            uni_list_html = f"<div style='color: #00FFFF; font-size: 11px; margin-bottom: 5px;'>Топ ВУЗов по трудоустройству:</div><ul style='margin:0; padding-left:15px; color:#ddd;'>{''.join(uni_items)}</ul>"
            if len(group['name'].unique()) > 10:
                uni_list_html += f"<div style='color:#00FFFF; font-size:0.75em; margin-top:5px;'><i>+ еще {len(group['name'].unique())-10} заведений...</i></div>"

            city_data.append({
                "city": city,
                "lat": lat,
                "lng": lng,
                "count_uni": count_uni,
                "info_content": uni_list_html,
                "name_label": f"Город: {city} ({count_uni} ВУЗов)"
            })
            
        city_df = pd.DataFrame(city_data)

        scatterplot_layer = pdk.Layer(
            "ScatterplotLayer",
            data=city_df,
            get_position=["lng", "lat"],
            get_color=[255, 215, 0, 230],
            get_radius=15000, # Фиксированный размер, как просили
            pickable=True,
            outline=True,
            get_line_color=[0, 0, 0]
        )
        
        # 4. Рендеринг
        view_state = pdk.ViewState(
            latitude=62.0,
            longitude=95.0,
            zoom=2.5,
            pitch=0,
        )
        
        r = pdk.Deck(
            layers=[choropleth_layer, scatterplot_layer],
            initial_view_state=view_state,
            tooltip={
                "html": """
                    <div style="font-family: 'Segoe UI', sans-serif; padding: 10px; min-width: 250px; max-width: 380px;">
                        <div style="color: #aaa; font-size: 10px; text-transform: uppercase; margin-bottom: 5px;">Объект аналитики</div>
                        <div style="color: white; font-size: 15px; font-weight: bold; margin-bottom: 10px; border-bottom: 1px solid #444; padding-bottom: 5px;">{name_label}</div>
                        <div style="margin-top: 5px;">
                            {info_content}
                        </div>
                    </div>
                """,
                "style": {"backgroundColor": "#1e222d", "color": "white", "borderRadius": "10px", "boxShadow": "0 8px 30px rgba(0,0,0,0.6)"}
            },
            map_style="mapbox://styles/mapbox/dark-v11"
        )
        
        st.pydeck_chart(r)
    else:
        st.error("Не удалось загрузить GeoJSON данные.")

# --- РЕЙТИНГИ ---
elif selected_menu == "📊 Рейтинги ВУЗов":
    col1, col2 = st.columns(2)
    
    # Агрегация по ВУЗам (среднее за выбранный период)
    uni_agg = df.groupby('name')['percent_employed'].mean().round(2).sort_values(ascending=False).reset_index()
    
    with col1:
        st.markdown("### Top-10 ВУЗов")
        top_10 = uni_agg.head(10)
        fig_top = px.bar(top_10, x='percent_employed', y='name', orientation='h', 
                         color='percent_employed', color_continuous_scale='Greens',
                         labels={'name': 'ВУЗ', 'percent_employed': '% трудоустройства'})
        fig_top.update_layout(yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig_top, use_container_width=True)
        
    with col2:
        st.markdown("### Bottom-10 ВУЗов")
        bot_10 = uni_agg.tail(10)
        fig_bot = px.bar(bot_10, x='percent_employed', y='name', orientation='h',
                         color='percent_employed', color_continuous_scale='Reds',
                         labels={'name': 'ВУЗ', 'percent_employed': '% трудоустройства'})
        fig_bot.update_layout(yaxis={'categoryorder':'total descending'})
        st.plotly_chart(fig_bot, use_container_width=True)

# --- ФАКТОРЫ УСПЕХА ---
elif selected_menu == "📉 Факторы успеха":
    st.subheader("Связь характеристик ВУЗа с трудоустройством")
    
    factor_x = st.selectbox("Выберите фактор (ось X):", [
        ("Средний балл ЕГЭ", "edu_ege_avg"),
        ("Зарплата преподавателей", "hr_faculty_salary"),
        ("Общий доход ВУЗа", "fin_income_total")
    ], format_func=lambda x: x[0])
    
    show_by_region = st.checkbox("Разделить по регионам (цвет)")
    
    scatter_params = {
        "data_frame": df.dropna(subset=[factor_x[1], 'percent_employed']),
        "x": factor_x[1],
        "y": "percent_employed",
        "size": "count_graduate",
        "hover_name": "name",
        "trendline": "ols",
        "labels": {factor_x[1]: factor_x[0], 'percent_employed': '% трудоустройства'},
        "size_max": 40,
        "opacity": 0.6,
        "height": 600
    }
    
    if show_by_region:
        scatter_params["color"] = "region"
        
    fig_scatter = px.scatter(**scatter_params)
    st.plotly_chart(fig_scatter, use_container_width=True)

# --- ПРОФИЛИ ОБУЧЕНИЯ ---
elif selected_menu == "🎓 Профили обучения":
    st.subheader("Профили обучения и трудоустройство")
    
    profile_mapping = {
        'students_math_natural': 'Мат. и естественные науки',
        'students_engineering': 'Инженерия и IT',
        'students_medical': 'Медицина',
        'students_agriculture': 'Сельское хозяйство',
        'students_social': 'Соц. науки и экономика',
        'students_education': 'Педагогика',
        'students_humanities': 'Гуманитарные науки',
        'students_arts': 'Искусство и культура'
    }
    profile_cols = list(profile_mapping.keys())
    
    # Выбор региона для детализации
    target_region = st.selectbox("Сравнение профилей в регионе:", sorted(df['region'].unique()))
    reg_data = df[df['region'] == target_region].groupby('name').agg({
        **{c: 'mean' for c in profile_cols},
        'percent_employed': 'mean'
    }).reset_index()
    
    # Перевод в длинный формат
    reg_melted = reg_data.melt(id_vars=['name', 'percent_employed'], value_vars=profile_cols, 
                               var_name='Направление', value_name='Кол-во студентов')
    
    # Замена названий на русские
    reg_melted['Направление'] = reg_melted['Направление'].map(profile_mapping)
    
    fig_stacked = px.bar(reg_melted, x='name', y='Кол-во студентов', color='Направление',
                         title=f"Профили студентов в ВУЗах региона: {target_region}",
                         barmode='stack', height=600)
    fig_stacked.update_xaxes(showticklabels=False)  # Скрыть названия на оси X
    st.plotly_chart(fig_stacked, use_container_width=True)

# --- ОКРУГА ---
elif selected_menu == "📦 Округа":
    st.subheader("Распределение трудоустройства по федеральным округам")
    
    fig_box = px.box(df, x='federal_district', y='percent_employed', color='federal_district',
                     points="all", hover_data=['name'],
                     title="Вариативность трудоустройства внутри округов")
    fig_box.update_layout(xaxis_title="Федеральный округ", yaxis_title="% Трудоустройства")
    st.plotly_chart(fig_box, use_container_width=True)

# --- ДИНАМИКА И HEATMAP ---
elif selected_menu == "📈 Динамика и Heatmap":
    col_dyn1, col_dyn2 = st.columns([1, 1.5])
    
    with col_dyn1:
        st.markdown("### Динамика по годам")
        sel_regions = st.multiselect("Выберите регионы для сравнения:", 
                                     sorted(df_raw['region'].unique()), 
                                     default=sorted(df_raw['region'].unique())[:3])
        
        if sel_regions:
            dyn_df = df_raw[df_raw['region'].isin(sel_regions)].groupby(['year', 'region'])['percent_employed'].mean().reset_index()
            fig_line = px.line(dyn_df, x='year', y='percent_employed', color='region', markers=True)
            st.plotly_chart(fig_line, use_container_width=True)
        else:
            st.info("Выберите регионы выше для отображения графика")
            
    with col_dyn2:
        st.markdown("### Heatmap: Регион vs Год")
        # Берем топ-20 регионов по количеству студентов для информативности
        top_regions_by_size = df_raw.groupby('region_mapped')['count_graduate'].sum().nlargest(20).index
        h_df = df_raw[df_raw['region_mapped'].isin(top_regions_by_size)].groupby(['region_mapped', 'year'])['percent_employed'].mean().unstack()
        
        fig_heat = px.imshow(h_df, text_auto=True, color_continuous_scale='RdYlGn',
                             labels=dict(x="Год", y="Регион", color="% Трудоустройства"),
                             title="Топ-20 регионов: % трудоустройства по годам")
        st.plotly_chart(fig_heat, use_container_width=True)

st.sidebar.markdown("---")
