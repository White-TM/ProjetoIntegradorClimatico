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
        st.error("Banco 'dados/clima_local.duckdb' não encontrado. Execute coleta.py e banco.py primeiro.")
        st.stop()
    con = duckdb.connect(str(CAMINHO_DB), read_only=True)
    df = con.sql("SELECT * FROM clima_diario ORDER BY data ASC;").df()
    con.close()
    df["data"] = pd.to_datetime(df["data"]).dt.date
    return df


df = carregar_dados()

st.title("🌦️ Observatório Climático Local — Cândido Mota/SP")
st.caption(
    f"Município: {df['cidade'].iloc[0]}/{df['uf'].iloc[0]} | "
    f"Latitude {df['latitude'].iloc[0]} | Longitude {df['longitude'].iloc[0]}"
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
        "**Referência Climatológica (Outubro — ERA5):**\n\n"
        "- Precipitação normal: **~139,0 mm**\n"
        "- Temp. máxima normal: **~29,2 °C**\n\n"
        "Os dados exibidos têm caráter exclusivamente descritivo e histórico, "
        "não substituindo previsão meteorológica nem assistência agronômica."
    )

if isinstance(intervalo, tuple) and len(intervalo) == 2:
    df_filtrado = df[(df["data"] >= intervalo[0]) & (df["data"] <= intervalo[1])].copy()
else:
    df_filtrado = df.copy()

st.markdown(f"**Período exibido:** `{df_filtrado['data'].min()}` a `{df_filtrado['data'].max()}` ({len(df_filtrado)} dias)")
st.markdown("---")

# --- CARTÕES COM EXATAMENTE UM NÚMERO POR CARTÃO ---
media_max = df_filtrado["temp_max_c"].mean()
chuva_total = df_filtrado["precipitacao_mm"].sum()
et0_total = df_filtrado["et0_mm"].sum()
dias_calor_seco = int(
    ((df_filtrado["temp_max_c"] >= 30.0) & (df_filtrado["precipitacao_mm"] < 1.0)).sum()
)

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.metric(
        label="Temp. Máxima Média (Normal: ~29,2 °C)",
        value=f"{media_max:.2f} °C" if pd.notna(media_max) else "N/D",
    )
with c2:
    st.metric(
        label="Precipitação Acumulada (Normal: ~139 mm)",
        value=f"{chuva_total:.1f} mm" if pd.notna(chuva_total) else "N/D",
    )
with c3:
    st.metric(
        label="Evapotranspiração Acumulada (ET0)",
        value=f"{et0_total:.1f} mm" if pd.notna(et0_total) else "N/D",
    )
with c4:
    st.metric(
        label="Dias de Calor Seco (≥30 °C e <1 mm)",
        value=f"{dias_calor_seco} dia(s)",
    )

st.markdown("---")

# --- GRÁFICOS DIÁRIOS ---
graf1, graf2 = st.columns(2)

with graf1:
    st.subheader("Temperatura Mínima e Máxima Diária (°C)")
    df_temp = df_filtrado.set_index("data")[["temp_min_c", "temp_max_c"]].rename(
        columns={"temp_min_c": "Temp. Mínima (°C)", "temp_max_c": "Temp. Máxima (°C)"}
    )
    st.line_chart(df_temp)

with graf2:
    st.subheader("Precipitação Diária e Evapotranspiração ET0 (mm)")
    df_hidrico = df_filtrado.set_index("data")[["precipitacao_mm", "et0_mm"]].rename(
        columns={"precipitacao_mm": "Precipitação (mm)", "et0_mm": "ET0 (mm)"}
    )
    st.bar_chart(df_hidrico)

# --- TABELA DE REGISTROS ---
st.subheader("Registros Diários Auditados (clima_diario)")
st.dataframe(df_filtrado, use_container_width=True, hide_index=True)

st.caption(
    "**Fonte:** API Histórica Open-Meteo (Reanálise ERA5) | "
    "**Unidades:** Temperatura (°C), Precipitação e ET0 (mm) | "
    "**Limitações:** Dados em grade espacial (não correspondem a estação física instalada na propriedade); "
    "diagnóstico histórico descritivo de 30 dias sem caráter prescritivo ou de previsão do tempo."
)
