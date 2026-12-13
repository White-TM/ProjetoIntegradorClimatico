# Observatório Climático Local — Cândido Mota/SP

Projeto Integrador / Extensionista voltado à coleta, auditoria de qualidade, armazenamento relacional em DuckDB e visualização interativa em Streamlit de dados meteorológicos históricos para apoio descritivo à agricultura familiar em Cândido Mota/SP.

## Objetivo, Público-Alvo e Recorte
- **Objetivo:** Disponibilizar um histórico meteorológico auditado e contextualizado frente à normal climatológica local, sem recomendações prescritivas automatizadas.
- **Público-alvo:** Agricultores familiares, pequenos produtores rurais e horticultores de Cândido Mota/SP.
- **Localidade:** Cândido Mota/SP (`cidade = 'Cândido Mota'`, `uf = 'SP'`, Latitude `-22.7464`, Longitude `-50.3869`, Fuso `America/Sao_Paulo`).
- **Período:** `01/10/2026` a `30/10/2026` (30 dias consecutivos).
- **Variáveis:** `temperature_2m_min` (`temp_min_c`), `temperature_2m_max` (`temp_max_c`), `precipitation_sum` (`precipitacao_mm`) e `et0_fao_evapotranspiration` (`et0_mm`).

## Estrutura Real do Repositório
```text
ProjetoIntegradorClimatico/
├── dados/
│   ├── clima_local.duckdb
│   └── raw_open_meteo.json
├── escopo/
│   ├── Diagrama_Lógico.jpeg
│   ├── Wireframe_Dashboard.jpeg
│   └── relatório.pdf
├── .gitignore
├── README.md
├── app.py
├── banco.py
├── coleta.py
├── consultas.sql
└── requirements.txt
```

## Como Executar o Projeto Localmente

1. **Clonar o repositório:**
```bash
git clone [https://github.com/White-TM/ProjetoIntegradorClimatico.git](https://github.com/White-TM/ProjetoIntegradorClimatico.git)
cd ProjetoIntegradorClimatico
```

2. **Criar e ativar o ambiente virtual Python:**
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux ou macOS:
source venv/bin/activate
```

3. **Instalar as dependências:**
```bash
pip install -r requirements.txt
```

4. **Executar a coleta, o banco de dados e o dashboard:**
```bash
python coleta.py
python banco.py
streamlit run app.py
```

## Cuidados Éticos e Limitações
- Os registros provêm de modelos atmosféricos de reanálise em grade espacial (API Histórica Open-Meteo / ERA5), não substituindo medições de estações físicas locais ou boletins oficiais de previsão do tempo.
- Nenhum dado pessoal ou cadastral da comunidade é coletado ou armazenado (conformidade com a LGPD — Lei nº 13.709/2018).

