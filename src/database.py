from __future__ import annotations

import math
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from random import uniform

from config import Config


DB_PATH = Path(Config.DATABASE_PATH)
SCHEMA_PATH = Path(__file__).resolve().with_name("schema.sql")
ALLOWED_UPDATE_FIELDS = {"temperatura", "umidade", "pressao", "localizacao", "timestamp", "fonte"}


def get_db_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=5000")
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    with get_db_connection() as conn:
        conn.executescript(schema)
        conn.commit()


def inserir_leitura(
    temperatura: float,
    umidade: float,
    pressao: float | None = None,
    localizacao: str = "Laboratorio de Automacao",
    fonte: str = "api",
    timestamp: str | None = None,
) -> int:
    query = """
        INSERT INTO leituras (temperatura, umidade, pressao, localizacao, fonte, timestamp)
        VALUES (?, ?, ?, ?, ?, COALESCE(?, datetime('now', 'localtime')))
    """
    with get_db_connection() as conn:
        cursor = conn.execute(
            query,
            (temperatura, umidade, pressao, localizacao, fonte, timestamp),
        )
        conn.commit()
        return int(cursor.lastrowid)


def listar_leituras(limite: int = 50, offset: int = 0) -> list[dict]:
    query = """
        SELECT id, temperatura, umidade, pressao, localizacao, fonte, timestamp
        FROM leituras
        ORDER BY datetime(timestamp) DESC, id DESC
        LIMIT ? OFFSET ?
    """
    with get_db_connection() as conn:
        rows = conn.execute(query, (limite, offset)).fetchall()
    return [dict(row) for row in rows]


def listar_ultimas_leituras(limite: int = 10) -> list[dict]:
    return listar_leituras(limite=limite, offset=0)


def listar_serie_temporal(limite: int = 30) -> list[dict]:
    query = """
        SELECT *
        FROM (
            SELECT id, temperatura, umidade, pressao, localizacao, fonte, timestamp
            FROM leituras
            ORDER BY datetime(timestamp) DESC, id DESC
            LIMIT ?
        )
        ORDER BY datetime(timestamp) ASC, id ASC
    """
    with get_db_connection() as conn:
        rows = conn.execute(query, (limite,)).fetchall()
    return [dict(row) for row in rows]


def contar_leituras() -> int:
    with get_db_connection() as conn:
        row = conn.execute("SELECT COUNT(*) AS total FROM leituras").fetchone()
    return int(row["total"])


def buscar_leitura(leitura_id: int) -> dict | None:
    query = """
        SELECT id, temperatura, umidade, pressao, localizacao, fonte, timestamp
        FROM leituras
        WHERE id = ?
    """
    with get_db_connection() as conn:
        row = conn.execute(query, (leitura_id,)).fetchone()
    return dict(row) if row else None


def atualizar_leitura(leitura_id: int, dados: dict) -> bool:
    campos = [campo for campo in dados if campo in ALLOWED_UPDATE_FIELDS]
    if not campos:
        return False

    set_clause = ", ".join(f"{campo} = ?" for campo in campos)
    values = [dados[campo] for campo in campos]
    values.append(leitura_id)

    query = f"UPDATE leituras SET {set_clause} WHERE id = ?"
    with get_db_connection() as conn:
        cursor = conn.execute(query, values)
        conn.commit()
    return cursor.rowcount > 0


def deletar_leitura(leitura_id: int) -> bool:
    with get_db_connection() as conn:
        cursor = conn.execute("DELETE FROM leituras WHERE id = ?", (leitura_id,))
        conn.commit()
    return cursor.rowcount > 0


def obter_estatisticas() -> dict:
    query = """
        SELECT
            COUNT(*) AS total,
            ROUND(AVG(temperatura), 2) AS temperatura_media,
            ROUND(MIN(temperatura), 2) AS temperatura_min,
            ROUND(MAX(temperatura), 2) AS temperatura_max,
            ROUND(AVG(umidade), 2) AS umidade_media,
            ROUND(MIN(umidade), 2) AS umidade_min,
            ROUND(MAX(umidade), 2) AS umidade_max,
            ROUND(AVG(pressao), 2) AS pressao_media,
            ROUND(MIN(pressao), 2) AS pressao_min,
            ROUND(MAX(pressao), 2) AS pressao_max,
            MIN(timestamp) AS primeira_leitura,
            MAX(timestamp) AS ultima_leitura
        FROM leituras
    """
    with get_db_connection() as conn:
        row = conn.execute(query).fetchone()

    dados = dict(row)
    return {
        "total": int(dados["total"] or 0),
        "temperatura": {
            "media": dados["temperatura_media"],
            "min": dados["temperatura_min"],
            "max": dados["temperatura_max"],
        },
        "umidade": {
            "media": dados["umidade_media"],
            "min": dados["umidade_min"],
            "max": dados["umidade_max"],
        },
        "pressao": {
            "media": dados["pressao_media"],
            "min": dados["pressao_min"],
            "max": dados["pressao_max"],
        },
        "periodo": {
            "inicio": dados["primeira_leitura"],
            "fim": dados["ultima_leitura"],
        },
    }


def popular_banco_exemplo(total: int = 36) -> int:
    existente = contar_leituras()
    if existente >= total:
        return 0

    faltantes = total - existente
    base_time = datetime.now().replace(second=0, microsecond=0) - timedelta(minutes=faltantes * 10)

    inseridos = 0
    for indice in range(faltantes):
        angulo = (existente + indice) / 4
        temperatura = round(24 + math.sin(angulo) * 4 + uniform(-0.6, 0.6), 1)
        umidade = round(62 + math.cos(angulo / 2) * 12 + uniform(-1.5, 1.5), 1)
        pressao = round(1012 + math.sin(angulo / 3) * 5 + uniform(-0.8, 0.8), 1)
        timestamp = (base_time + timedelta(minutes=indice * 10)).strftime("%Y-%m-%d %H:%M:%S")
        inserir_leitura(
            temperatura=temperatura,
            umidade=max(20.0, min(95.0, umidade)),
            pressao=pressao,
            localizacao="Laboratorio de Automacao",
            fonte="simulacao",
            timestamp=timestamp,
        )
        inseridos += 1
    return inseridos
