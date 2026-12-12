from pathlib import Path
import duckdb
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Observatório Climático Local — Cândido Mota/SP",
    page_icon="🌦️",
    layout="wide",
)

CAMINHO_DB = Path("dados/clima_local.duckdb")


@st.cache_data
def carregar_dados() -> pd.DataFrame:
    if not CAMINHO_DB.exists():
        st.error("Banco de dados 'dados/clima_local.duckdb' não encontrado. Execute coleta.py e banco.py primeiro.")
        st.stop()
    con = duckdb.connect(str(CAMINHO_DB), read_only=True)
    df = con.sql("SELECT * FROM clima_diario ORDER BY data ASC;").df()
    con.close()
    df["data"] = pd.to_datetime(df["data"]).dt.date
    return df


df = carregar_dados()

# --- CABEÇALHO E FILTRO ---
st.title("🌦️ Observatório Climático Local — Cândido Mota/SP")
st.caption(
    f"Coordenadas: Latitude {df['latitude'].iloc[0]} | Longitude {df['longitude'].iloc[0]} | "
    "Apoio à Agricultura Familiar e Pequenos Produtores Rurais"
)

data_min = df["data"].min()
data_max = df["data"].max()

with st.sidebar:
    st.header("Filtros de Consulta")
    intervalo = st.date_input(
        "Selecione o intervalo de datas:",
        value=(data_min, data_max),
        min_value=data_min,
        max_value=data_max,
    )
    st.markdown("---")
    st.info(
        "**Nota Metodológica:** Os dados apresentados provêm de modelos de reanálise "
        "da API Histórica Open-Meteo e representam diagnóstico histórico retrospectivo, "
        "não substituindo previsão do tempo."
    )

if isinstance(intervalo, tuple) and len(intervalo) == 2:
    df_filtrado = df[(df["data"] >= intervalo[0]) & (df["data"] <= intervalo[1])].copy()
else:
    df_filtrado = df.copy()

st.markdown(f"**Período exibido:** `{df_filtrado['data'].min()}` a `{df_filtrado['data'].max()}` ({len(df_filtrado)} dias)")
st.markdown("---")

# --- 3 INDICADORES (KPIs) ---
media_max = df_filtrado["temp_max_c"].mean()
amplitude_media = (df_filtrado["temp_max_c"] - df_filtrado["temp_min_c"]).mean()
dias_acima_32 = int((df_filtrado["temp_max_c"] > 32.0).sum())

chuva_total = df_filtrado["precipitacao_mm"].sum()
dias_chuvosos = int((df_filtrado["precipitacao_mm"] >= 1.0).sum())
perc_chuvosos = (dias_chuvosos / len(df_filtrado) * 100.0) if len(df_filtrado) > 0 else 0.0

dias_calor_seco = int(
    ((df_filtrado["temp_max_c"] >= 30.0) & (df_filtrado["precipitacao_mm"] == 0.0)).sum()
)

col1, col2, col3 = st.columns(3)
with col1:
    st.metric(
        label="KPI 1: Temperatura Máxima Média",
        value=f"{media_max:.2f} °C" if pd.notna(media_max) else "N/D",
        delta=f"Amplitude média: {amplitude_media:.2f} °C | {dias_acima_32} dia(s) > 32 °C",
        delta_color="off",
    )
with col2:
    st.metric(
        label="KPI 2: Precipitação Acumulada",
        value=f"{chuva_total:.1f} mm" if pd.notna(chuva_total) else "N/D",
        delta=f"{dias_chuvosos} dia(s) com chuva >= 1 mm ({perc_chuvosos:.1f}%)",
        delta_color="off",
    )
with col3:
    st.metric(
        label="KPI 3: Dias Críticos de Calor Seco",
        value=f"{dias_calor_seco} dia(s)",
        delta="Critério: Temp. Máx. >= 30 °C e Chuva = 0 mm",
        delta_color="off",
    )

st.markdown("---")

# --- 2 GRÁFICOS ---
graf1, graf2 = st.columns(2)

with graf1:
    st.subheader("Gráfico 1: Temperatura Mínima e Máxima Diária (°C)")
    df_temp = df_filtrado.set_index("data")[["temp_min_c", "temp_max_c"]].rename(
        columns={"temp_min_c": "Temp. Mínima (°C)", "temp_max_c": "Temp. Máxima (°C)"}
    )
    st.line_chart(df_temp)

with graf2:
    st.subheader("Gráfico 2: Precipitação Diária Acumulada (mm)")
    df_chuva = df_filtrado.set_index("data")[["precipitacao_mm"]].rename(
        columns={"precipitacao_mm": "Precipitação (mm)"}
    )
    st.bar_chart(df_chuva)

# --- TABELA DE REGISTROS E RODAPÉ ---
st.subheader("Tabela de Consulta: Registros Diários (clima_diario)")
st.dataframe(df_filtrado, use_container_width=True, hide_index=True)

st.caption(
    "**Fonte:** API Histórica Open-Meteo (`archive-api.open-meteo.com`) | "
    "**Unidades:** Temperatura em graus Celsius (°C) e Precipitação em milímetros (mm) | "
    "**Limitações:** Dados em grade de reanálise atmosférica (não correspondem a estação física na propriedade); "
    "recorte pontual de 30 dias sem caráter de tendência climática de longo prazo ou previsão meteorológica."
)
