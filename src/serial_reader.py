from __future__ import annotations

import argparse
import json
import time
from random import uniform

import requests

from config import Config

try:
    import serial
except ImportError:  # pragma: no cover
    serial = None


def gerar_leitura_simulada() -> dict:
    return {
        "temperatura": round(uniform(20.0, 30.5), 1),
        "umidade": round(uniform(45.0, 85.0), 1),
        "pressao": round(uniform(1008.0, 1018.5), 1),
        "localizacao": "Laboratorio de Automacao",
        "fonte": "simulacao-python",
    }


def enviar_para_api(session: requests.Session, url: str, dados: dict) -> None:
    resposta = session.post(url, json=dados, timeout=5)
    resposta.raise_for_status()
    print(f"Leitura enviada com sucesso: {dados}")


def ler_serial(porta: str, baud: int, url: str) -> None:
    if serial is None:
        raise RuntimeError("A biblioteca pyserial nao esta instalada. Use 'pip install pyserial'.")

    with requests.Session() as session:
        with serial.Serial(porta, baud, timeout=2) as sensor_serial:
            print(f"Lendo dados da porta {porta} em {baud} bps.")
            while True:
                linha = sensor_serial.readline().decode("utf-8", errors="ignore").strip()
                if not linha:
                    time.sleep(0.1)
                    continue

                try:
                    dados = json.loads(linha)
                    dados.setdefault("fonte", "arduino")
                    dados.setdefault("localizacao", "Laboratorio de Automacao")
                    enviar_para_api(session, url, dados)
                except json.JSONDecodeError:
                    print(f"Linha serial invalida ignorada: {linha}")
                except requests.RequestException as exc:
                    print(f"Falha ao enviar dados para a API: {exc}")


def simular_envio(url: str, intervalo: float) -> None:
    with requests.Session() as session:
        print(f"Iniciando simulacao e enviando leituras para {url} a cada {intervalo:.1f}s.")
        while True:
            dados = gerar_leitura_simulada()
            try:
                enviar_para_api(session, url, dados)
            except requests.RequestException as exc:
                print(f"Falha ao enviar leitura simulada: {exc}")
            time.sleep(intervalo)


def main() -> None:
    parser = argparse.ArgumentParser(description="Leitor serial para a estacao meteorologica IoT.")
    parser.add_argument("--porta", default=Config.SERIAL_PORT, help="Porta serial do Arduino. Ex.: COM3")
    parser.add_argument("--baud", type=int, default=Config.SERIAL_BAUD, help="Taxa de transmissao serial.")
    parser.add_argument("--url", default=Config.API_URL, help="Endpoint POST da API Flask.")
    parser.add_argument("--simulate", action="store_true", help="Envia dados simulados em vez de ler a serial.")
    parser.add_argument("--intervalo", type=float, default=5.0, help="Intervalo entre leituras simuladas.")
    args = parser.parse_args()

    if args.simulate:
        simular_envio(args.url, args.intervalo)
        return

    try:
        ler_serial(args.porta, args.baud, args.url)
    except KeyboardInterrupt:
        print("Leitura serial encerrada pelo usuario.")
    except Exception as exc:  # pragma: no cover
        print(f"Erro ao executar o leitor serial: {exc}")


if __name__ == "__main__":
    main()
