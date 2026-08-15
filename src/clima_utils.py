"""Funcoes auxiliares para trabalhar com as series historicas do INMET.

O foco e a estacao automatica de Santa Teresa (ES), mas todas as funcoes
funcionam para qualquer estacao do INMET, porque as colunas sao identificadas
por palavras-chave e nao por posicao fixa (o cabecalho do INMET muda de ano
para ano).

Uso tipico:

    from clima_utils import carregar_pasta, agregar_diario

    bruto = carregar_pasta("data/raw")
    diario = agregar_diario(bruto)
"""

from __future__ import annotations

import re
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

# O INMET marca dado faltante com -9999 (e as vezes com campo vazio).
VALOR_AUSENTE = -9999

# Fuso de Santa Teresa em relacao ao UTC. O INMET publica tudo em UTC.
FUSO_LOCAL_HORAS = -3

# Regras de renomeacao: (nome_final, palavras_obrigatorias, palavras_proibidas).
# A comparacao e feita no nome da coluna sem acento e em caixa alta.
REGRAS_COLUNAS = [
    ("data", ["DATA"], ["HORA"]),
    ("hora_utc", ["HORA"], []),
    ("precipitacao_mm", ["PRECIPITACAO"], []),
    ("pressao_mb", ["PRESSAO"], ["MAX", "MIN"]),
    ("pressao_max_mb", ["PRESSAO", "MAX"], []),
    ("pressao_min_mb", ["PRESSAO", "MIN"], []),
    ("radiacao_kj_m2", ["RADIACAO"], []),
    ("orvalho_c", ["TEMPERATURA", "ORVALHO"], ["MAX", "MIN"]),
    ("orvalho_max_c", ["TEMPERATURA", "ORVALHO", "MAX"], []),
    ("orvalho_min_c", ["TEMPERATURA", "ORVALHO", "MIN"], []),
    ("temperatura_c", ["TEMPERATURA", "BULBO SECO"], []),
    ("temperatura_max_c", ["TEMPERATURA", "MAXIMA"], ["ORVALHO"]),
    ("temperatura_min_c", ["TEMPERATURA", "MINIMA"], ["ORVALHO"]),
    ("umidade_pct", ["UMIDADE", "HORARIA"], ["MAX", "MIN"]),
    ("umidade_max_pct", ["UMIDADE", "MAX"], []),
    ("umidade_min_pct", ["UMIDADE", "MIN"], []),
    ("vento_direcao_graus", ["VENTO", "DIRECAO"], []),
    ("vento_rajada_ms", ["VENTO", "RAJADA"], []),
    ("vento_velocidade_ms", ["VENTO", "VELOCIDADE"], []),
]

COLUNAS_NUMERICAS = [nome for nome, _, _ in REGRAS_COLUNAS if nome not in ("data", "hora_utc")]


def _sem_acento(texto: str) -> str:
    normalizado = unicodedata.normalize("NFKD", str(texto))
    return "".join(c for c in normalizado if not unicodedata.combining(c))


def _chave(texto: str) -> str:
    """Normaliza um nome de coluna para comparacao por palavra-chave."""
    return re.sub(r"\s+", " ", _sem_acento(texto).upper()).strip()


def _nome_padrao(coluna: str) -> str | None:
    """Devolve o nome padronizado de uma coluna do INMET, ou None se nao reconhecer."""
    chave = _chave(coluna)
    for nome, obrigatorias, proibidas in REGRAS_COLUNAS:
        if all(p in chave for p in obrigatorias) and not any(p in chave for p in proibidas):
            return nome
    return None


def ler_metadados(caminho: str | Path, encoding: str = "latin-1") -> dict:
    """Le o bloco de cabecalho do arquivo do INMET (regiao, estacao, codigo, altitude...)."""
    metadados: dict[str, str] = {}
    with open(caminho, "r", encoding=encoding, errors="ignore") as arquivo:
        for linha in arquivo:
            if _chave(linha).startswith("DATA"):
                break
            partes = [p.strip() for p in linha.strip().rstrip(";").split(";")]
            if len(partes) >= 2 and partes[0]:
                metadados[partes[0].rstrip(":").strip()] = partes[1]
    return metadados


def _linha_do_cabecalho(caminho: str | Path, encoding: str = "latin-1") -> int:
    """Descobre em qual linha comeca a tabela de dados (o INMET ja mudou isso de ano para ano)."""
    with open(caminho, "r", encoding=encoding, errors="ignore") as arquivo:
        for i, linha in enumerate(arquivo):
            if _chave(linha).startswith("DATA"):
                return i
    raise ValueError(f"Nao encontrei a linha de cabecalho em {caminho}")


def _converter_data(serie: pd.Series) -> pd.Series:
    texto = serie.astype(str).str.strip()
    for formato in ("%Y/%m/%d", "%Y-%m-%d", "%d/%m/%Y"):
        convertido = pd.to_datetime(texto, format=formato, errors="coerce")
        if convertido.notna().mean() > 0.9:
            return convertido
    return pd.to_datetime(texto, errors="coerce", dayfirst=True)


def _converter_hora(serie: pd.Series) -> pd.Series:
    """Aceita '0000 UTC', '00:00' e '0'. Devolve a hora inteira (0 a 23)."""
    numeros = serie.astype(str).str.extract(r"(\d{1,4})")[0]
    horas = pd.to_numeric(numeros, errors="coerce")
    return np.where(horas > 23, horas // 100, horas)


def carregar_csv_inmet(caminho: str | Path, encoding: str = "latin-1") -> pd.DataFrame:
    """Le um CSV horario do INMET e devolve um DataFrame com colunas padronizadas.

    O arquivo original usa ponto e virgula como separador, virgula como decimal
    e traz um cabecalho de metadados antes da tabela.
    """
    caminho = Path(caminho)
    metadados = ler_metadados(caminho, encoding=encoding)
    pulo = _linha_do_cabecalho(caminho, encoding=encoding)

    df = pd.read_csv(
        caminho,
        sep=";",
        decimal=",",
        skiprows=pulo,
        encoding=encoding,
        na_values=["", " ", "null", str(VALOR_AUSENTE)],
        low_memory=False,
    )

    # Colunas vazias no fim da linha (o INMET termina cada linha com ';').
    df = df.loc[:, [c for c in df.columns if not str(c).startswith("Unnamed")]]

    renomear = {}
    for coluna in df.columns:
        novo = _nome_padrao(coluna)
        if novo and novo not in renomear.values():
            renomear[coluna] = novo
    df = df.rename(columns=renomear)
    df = df.loc[:, [c for c in df.columns if c in ("data", "hora_utc") or c in COLUNAS_NUMERICAS]]

    if "data" not in df.columns:
        raise ValueError(f"Nao identifiquei a coluna de data em {caminho.name}")

    df["data"] = _converter_data(df["data"])
    if "hora_utc" in df.columns:
        df["hora_utc"] = _converter_hora(df["hora_utc"])
    else:
        df["hora_utc"] = 0

    for coluna in COLUNAS_NUMERICAS:
        if coluna in df.columns:
            df[coluna] = pd.to_numeric(df[coluna], errors="coerce")
            df.loc[df[coluna] <= VALOR_AUSENTE, coluna] = np.nan

    df["timestamp_utc"] = df["data"] + pd.to_timedelta(df["hora_utc"], unit="h")
    df["timestamp_local"] = df["timestamp_utc"] + pd.Timedelta(hours=FUSO_LOCAL_HORAS)
    df["estacao"] = metadados.get("ESTACAO", caminho.stem)
    df["codigo_wmo"] = metadados.get("CODIGO (WMO)", "")
    df["arquivo"] = caminho.name

    df = df.drop(columns=["data", "hora_utc"])
    return df.sort_values("timestamp_local").reset_index(drop=True)


def carregar_pasta(pasta: str | Path, padrao: str = "*.CSV", verbose: bool = True) -> pd.DataFrame:
    """Le todos os CSVs de uma pasta (busca recursiva) e empilha em um unico DataFrame."""
    pasta = Path(pasta)
    arquivos = sorted({p for p in pasta.rglob(padrao)} | {p for p in pasta.rglob(padrao.lower())})
    if not arquivos:
        raise FileNotFoundError(f"Nenhum arquivo {padrao} encontrado em {pasta.resolve()}")

    partes = []
    for arquivo in arquivos:
        try:
            partes.append(carregar_csv_inmet(arquivo))
            if verbose:
                print(f"ok   {arquivo.name}")
        except Exception as erro:  # arquivo de outra estacao ou fora do padrao
            if verbose:
                print(f"erro {arquivo.name}: {erro}")

    df = pd.concat(partes, ignore_index=True)
    df = df.drop_duplicates(subset=["codigo_wmo", "timestamp_local"], keep="last")
    return df.sort_values("timestamp_local").reset_index(drop=True)


def filtrar_estacao(df: pd.DataFrame, codigo_wmo: str) -> pd.DataFrame:
    """Mantem apenas os registros de uma estacao (por exemplo a de Santa Teresa)."""
    return df[df["codigo_wmo"].str.upper() == codigo_wmo.upper()].reset_index(drop=True)


def agregar_diario(df: pd.DataFrame) -> pd.DataFrame:
    """Transforma a serie horaria em serie diaria (uma linha por dia, hora local)."""
    dados = df.copy()
    dados["dia"] = dados["timestamp_local"].dt.normalize()

    agregacoes = {
        "temperatura_c": ["mean", "min", "max"],
        "umidade_pct": ["mean", "min", "max"],
        "pressao_mb": ["mean", "min", "max"],
        "precipitacao_mm": ["sum", "count"],
        "vento_velocidade_ms": ["mean"],
        "vento_rajada_ms": ["max"],
        "radiacao_kj_m2": ["sum"],
    }
    agregacoes = {c: f for c, f in agregacoes.items() if c in dados.columns}

    diario = dados.groupby("dia").agg(agregacoes)
    diario.columns = [f"{coluna}_{funcao}" for coluna, funcao in diario.columns]
    diario = diario.rename(
        columns={
            "precipitacao_mm_sum": "chuva_mm",
            "precipitacao_mm_count": "horas_validas",
            "vento_rajada_ms_max": "rajada_max_ms",
            "radiacao_kj_m2_sum": "radiacao_total_kj_m2",
        }
    )

    diario["ano"] = diario.index.year
    diario["mes"] = diario.index.month
    diario["dia_do_ano"] = diario.index.dayofyear
    diario["choveu"] = (diario["chuva_mm"] > 1.0).astype(int)

    # Dias com pouquissima medicao viram NaN para nao poluir as medias.
    if "horas_validas" in diario.columns:
        diario.loc[diario["horas_validas"] < 12, "chuva_mm"] = np.nan
        diario.loc[diario["horas_validas"] < 12, "choveu"] = np.nan

    return diario.reset_index()


def resumo_qualidade(df: pd.DataFrame) -> pd.DataFrame:
    """Percentual de dados faltantes por coluna, para o relatorio de limpeza."""
    faltantes = df.isna().mean().mul(100).round(2).sort_values(ascending=False)
    return faltantes.rename("faltante_pct").to_frame()


def faltantes_por_ano(df: pd.DataFrame, coluna: str = "temperatura_c") -> pd.DataFrame:
    """Mostra, ano a ano, quanto da serie de uma variavel esta vazia."""
    dados = df.copy()
    dados["ano"] = dados["timestamp_local"].dt.year
    resultado = dados.groupby("ano")[coluna].agg(
        registros="size",
        validos="count",
    )
    resultado["faltante_pct"] = (1 - resultado["validos"] / resultado["registros"]).mul(100).round(2)
    return resultado


def url_dados_inmet(ano: int) -> str:
    """URL do pacote anual de dados historicos do INMET.

    Confirmar o link no portal antes de automatizar o download:
    https://portal.inmet.gov.br/dadoshistoricos
    """
    return f"https://portal.inmet.gov.br/uploads/dadoshistoricos/{ano}.zip"
