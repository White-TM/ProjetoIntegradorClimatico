from datetime import datetime, timezone
import json
from pathlib import Path
import requests

CIDADE = "Cândido Mota"
UF = "SP"
LATITUDE = -22.7464
LONGITUDE = -50.3869
DATA_INICIO = "2026-10-01"
DATA_FIM = "2026-10-30"
FUSO_HORARIO = "America/Sao_Paulo"

URL_API = "https://archive-api.open-meteo.com/v1/archive"
PARAMETROS = {
    "latitude": LATITUDE,
    "longitude": LONGITUDE,
    "start_date": DATA_INICIO,
    "end_date": DATA_FIM,
    "daily": [
        "temperature_2m_min",
        "temperature_2m_max",
        "precipitation_sum",
        "et0_fao_evapotranspiration",
    ],
    "timezone": FUSO_HORARIO,
}


def executar_coleta() -> None:
    pasta_dados = Path("dados")
    pasta_dados.mkdir(parents=True, exist_ok=True)

    resposta = requests.get(URL_API, params=PARAMETROS, timeout=30)
    resposta.raise_for_status()

    pacote_bruto = {
        "metadados": {
            "cidade": CIDADE,
            "uf": UF,
            "latitude": LATITUDE,
            "longitude": LONGITUDE,
            "data_inicio": DATA_INICIO,
            "data_fim": DATA_FIM,
            "fuso_horario": FUSO_HORARIO,
            "uri_requisicao": resposta.url,
            "coletado_em_utc": datetime.now(timezone.utc).isoformat(),
        },
        "dados_brutos": resposta.json(),
    }

    caminho_json = pasta_dados / "raw_open_meteo.json"
    with caminho_json.open("w", encoding="utf-8") as arquivo:
        json.dump(pacote_bruto, arquivo, ensure_ascii=False, indent=2)

    print(f"[OK] Coleta concluída com rastreabilidade em: {caminho_json}")


if __name__ == "__main__":
    executar_coleta()
