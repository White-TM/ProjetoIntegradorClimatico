-- Consulta Consolidada dos Indicadores (KPIs) — Cândido Mota/SP (Outubro/2026)
SELECT
    cidade,
    uf,
    COUNT(*) AS total_dias,
    ROUND(AVG(temp_max_c), 2) AS temp_max_media_c,
    ROUND(AVG(temp_min_c), 2) AS temp_min_media_c,
    ROUND(AVG(temp_max_c - temp_min_c), 2) AS amplitude_termica_media_c,
    COUNT(CASE WHEN temp_max_c > 32.0 THEN 1 END) AS dias_acima_32c,
    ROUND(SUM(precipitacao_mm), 2) AS precipitacao_total_mm,
    ROUND(SUM(et0_mm), 2) AS et0_total_mm,
    ROUND(SUM(precipitacao_mm - et0_mm), 2) AS balanco_hidrico_simples_mm,
    ROUND(MAX(precipitacao_mm), 2) AS maior_chuva_diaria_mm,
    COUNT(CASE WHEN precipitacao_mm >= 1.0 THEN 1 END) AS dias_chuva_relevante,
    ROUND(100.0 * COUNT(CASE WHEN precipitacao_mm >= 1.0 THEN 1 END) / COUNT(*), 1) AS perc_dias_chuvosos,
    COUNT(CASE WHEN temp_max_c >= 30.0 AND precipitacao_mm < 1.0 THEN 1 END) AS dias_calor_seco
FROM clima_diario
GROUP BY cidade, uf;

-- Detalhamento dos dias críticos de calor seco (temp_max_c >= 30.0 °C e precipitacao_mm < 1.0 mm)
SELECT
    cidade,
    uf,
    data,
    temp_max_c,
    precipitacao_mm,
    et0_mm
FROM clima_diario
WHERE temp_max_c >= 30.0
  AND precipitacao_mm < 1.0
ORDER BY data ASC;
