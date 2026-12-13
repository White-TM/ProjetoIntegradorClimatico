import json
from pathlib import Path
import duckdb
import pandas as pd


def processar_e_carregar() -> None:
    caminho_json = Path("dados/raw_open_meteo.json")
    caminho_db = Path("dados/clima_local.duckdb")

    with caminho_json.open("r", encoding="utf-8") as arquivo:
        pacote = json.load(arquivo)

    meta = pacote["metadados"]
    diario = pacote["dados_brutos"]["daily"]

    df = pd.DataFrame(
        {
            "cidade": meta["cidade"],
            "uf": meta["uf"],
            "data": pd.to_datetime(diario["time"]).date,
            "latitude": float(meta["latitude"]),
            "longitude": float(meta["longitude"]),
            "temp_min_c": pd.to_numeric(diario["temperature_2m_min"], errors="coerce"),
            "temp_max_c": pd.to_numeric(diario["temperature_2m_max"], errors="coerce"),
            "precipitacao_mm": pd.to_numeric(diario["precipitation_sum"], errors="coerce"),
            "et0_mm": pd.to_numeric(diario["et0_fao_evapotranspiration"], errors="coerce"),
        }
    )

   
    total_registros = len(df)
    duplicidades = int(df.duplicated(subset=["cidade", "uf", "data"]).sum())
    nulos_por_coluna = df.isna().sum().to_dict()
    inconsistencia_termica = int(
        ((df["temp_min_c"].notna()) & (df["temp_max_c"].notna()) & (df["temp_min_c"] > df["temp_max_c"])).sum()
    )
    chuva_negativa = int((df["precipitacao_mm"].dropna() < 0).sum())
    et0_negativa = int((df["et0_mm"].dropna() < 0).sum())

    print("=== AUDITORIA DE QUALIDADE DOS DADOS ===")
    print(f"Total de registros: {total_registros}")
    print(f"Duplicidades (cidade, uf, data): {duplicidades}")
    print(f"Valores ausentes (NULL) por coluna: {nulos_por_coluna}")
    print(f"Inconsistências térmicas (temp_min_c > temp_max_c): {inconsistencia_termica}")
    print(f"Valores negativos (precipitacao_mm / et0_mm): {chuva_negativa} / {et0_negativa}")

    if duplicidades > 0 or inconsistencia_termica > 0 or chuva_negativa > 0 or et0_negativa > 0:
        raise ValueError("Falha na auditoria de qualidade antes da carga no DuckDB.")

    con = duckdb.connect(str(caminho_db))


    con.execute("DROP TABLE IF EXISTS clima_diario;")
    con.execute(
        """
        CREATE TABLE clima_diario (
            cidade VARCHAR NOT NULL,
            uf VARCHAR(2) NOT NULL CHECK (length(uf) = 2),
            data DATE NOT NULL,
            latitude DOUBLE NOT NULL CHECK (latitude BETWEEN -90.0 AND 90.0),
            longitude DOUBLE NOT NULL CHECK (longitude BETWEEN -180.0 AND 180.0),
            temp_min_c DOUBLE CHECK (temp_min_c >= -10.0 AND temp_min_c <= 50.0),
            temp_max_c DOUBLE CHECK (temp_max_c >= -10.0 AND temp_max_c <= 55.0),
            precipitacao_mm DOUBLE CHECK (precipitacao_mm >= 0.0),
            et0_mm DOUBLE CHECK (et0_mm >= 0.0),
            PRIMARY KEY (cidade, uf, data),
            CHECK (temp_min_c IS NULL OR temp_max_c IS NULL OR temp_min_c <= temp_max_c)
        );
        """
    )

 
    con.execute(
        "DELETE FROM clima_diario WHERE cidade = ? AND uf = ? AND data BETWEEN ? AND ?;",
        [meta["cidade"], meta["uf"], meta["data_inicio"], meta["data_fim"]],
    )
    con.register("df_limpo", df)
    con.execute("INSERT INTO clima_diario SELECT * FROM df_limpo;")

    qtd_banco = con.execute("SELECT COUNT(*) FROM clima_diario;").fetchone()[0]
    con.close()
    print(f"[OK] Carga idempotente concluída. Registros em clima_diario: {qtd_banco}")


if __name__ == "__main__":
    processar_e_carregar()
