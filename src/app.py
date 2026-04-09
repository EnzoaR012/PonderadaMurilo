from __future__ import annotations

from math import ceil

from flask import Flask, abort, jsonify, redirect, render_template, request, url_for

from config import Config
from database import (
    atualizar_leitura,
    buscar_leitura,
    contar_leituras,
    deletar_leitura,
    init_db,
    inserir_leitura,
    listar_leituras,
    listar_serie_temporal,
    listar_ultimas_leituras,
    obter_estatisticas,
    popular_banco_exemplo,
)


def wants_json_response() -> bool:
    formato = request.args.get("formato", "").lower()
    if formato == "json":
        return True
    accepts_json = request.accept_mimetypes["application/json"]
    accepts_html = request.accept_mimetypes["text/html"]
    return accepts_json > accepts_html


def get_request_payload() -> dict:
    if request.is_json:
        return request.get_json(silent=True) or {}
    return request.form.to_dict()


def parse_float(value, field_name: str, required: bool = True) -> float | None:
    if value in (None, ""):
        if required:
            raise ValueError(f"O campo '{field_name}' e obrigatorio.")
        return None

    try:
        return round(float(value), 2)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"O campo '{field_name}' deve ser numerico.") from exc


def parse_leitura_payload(payload: dict, partial: bool = False) -> dict:
    dados: dict = {}

    if "temperatura" in payload or not partial:
        dados["temperatura"] = parse_float(payload.get("temperatura"), "temperatura", required=not partial)
    if "umidade" in payload or not partial:
        dados["umidade"] = parse_float(payload.get("umidade"), "umidade", required=not partial)
    if "pressao" in payload:
        dados["pressao"] = parse_float(payload.get("pressao"), "pressao", required=False)
    elif not partial:
        dados["pressao"] = None

    for campo in ("localizacao", "fonte", "timestamp"):
        if campo in payload and payload.get(campo) not in (None, ""):
            dados[campo] = str(payload.get(campo)).strip()

    return {chave: valor for chave, valor in dados.items() if valor is not None or chave == "pressao"}


def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)

    init_db()
    if app.config["AUTO_SEED"]:
        popular_banco_exemplo()

    @app.route("/")
    def index():
        leituras = listar_ultimas_leituras(10)
        estatisticas = obter_estatisticas()
        serie = listar_serie_temporal(24)

        if wants_json_response():
            return jsonify(
                {
                    "leituras": leituras,
                    "estatisticas": estatisticas,
                    "serie_temporal": serie,
                }
            )

        return render_template(
            "index.html",
            leituras=leituras,
            estatisticas=estatisticas,
            serie_temporal=serie,
        )

    @app.route("/leituras", methods=["GET"])
    def listar():
        pagina = max(1, request.args.get("pagina", default=1, type=int) or 1)
        limite = min(50, max(1, request.args.get("limite", default=10, type=int) or 10))
        total = contar_leituras()
        total_paginas = max(1, ceil(total / limite)) if total else 1
        offset = (pagina - 1) * limite
        leituras = listar_leituras(limite=limite, offset=offset)

        if wants_json_response():
            return jsonify(
                {
                    "leituras": leituras,
                    "paginacao": {
                        "pagina": pagina,
                        "limite": limite,
                        "total": total,
                        "total_paginas": total_paginas,
                    },
                }
            )

        return render_template(
            "historico.html",
            leituras=leituras,
            pagina=pagina,
            limite=limite,
            total=total,
            total_paginas=total_paginas,
        )

    @app.route("/leituras", methods=["POST"])
    def criar():
        payload = get_request_payload()
        if not payload:
            return jsonify({"erro": "Nenhum dado enviado."}), 400

        try:
            dados = parse_leitura_payload(payload)
        except ValueError as exc:
            return jsonify({"erro": str(exc)}), 400

        novo_id = inserir_leitura(
            temperatura=dados["temperatura"],
            umidade=dados["umidade"],
            pressao=dados.get("pressao"),
            localizacao=dados.get("localizacao", "Laboratorio de Automacao"),
            fonte=dados.get("fonte", "api"),
            timestamp=dados.get("timestamp"),
        )

        resposta = {"id": novo_id, "status": "criado"}
        if wants_json_response() or request.is_json:
            return jsonify(resposta), 201
        return redirect(url_for("detalhe", leitura_id=novo_id))

    @app.route("/leituras/<int:leitura_id>", methods=["GET"])
    def detalhe(leitura_id: int):
        leitura = buscar_leitura(leitura_id)
        if not leitura:
            abort(404)

        if wants_json_response():
            return jsonify(leitura)
        return render_template("detalhe.html", leitura=leitura)

    @app.route("/leituras/<int:leitura_id>/editar", methods=["GET"])
    def editar(leitura_id: int):
        leitura = buscar_leitura(leitura_id)
        if not leitura:
            abort(404)
        return render_template("editar.html", leitura=leitura)

    @app.route("/leituras/<int:leitura_id>", methods=["PUT"])
    def atualizar(leitura_id: int):
        if not buscar_leitura(leitura_id):
            return jsonify({"erro": "Leitura nao encontrada."}), 404

        payload = get_request_payload()
        if not payload:
            return jsonify({"erro": "Nenhum dado enviado."}), 400

        try:
            dados = parse_leitura_payload(payload, partial=True)
        except ValueError as exc:
            return jsonify({"erro": str(exc)}), 400

        if not dados:
            return jsonify({"erro": "Nenhum campo valido para atualizacao."}), 400

        atualizado = atualizar_leitura(leitura_id, dados)
        if not atualizado:
            return jsonify({"erro": "Nao foi possivel atualizar a leitura."}), 400

        return jsonify({"status": "atualizado", "leitura": buscar_leitura(leitura_id)})

    @app.route("/leituras/<int:leitura_id>", methods=["DELETE"])
    def deletar(leitura_id: int):
        removido = deletar_leitura(leitura_id)
        if not removido:
            return jsonify({"erro": "Leitura nao encontrada."}), 404
        return jsonify({"status": "removido", "id": leitura_id})

    @app.route("/api/estatisticas", methods=["GET"])
    def estatisticas():
        dados = obter_estatisticas()
        if wants_json_response():
            return jsonify(dados)
        return render_template("estatisticas.html", estatisticas=dados)

    @app.errorhandler(404)
    def not_found(_error):
        mensagem = "O recurso solicitado nao foi encontrado."
        if wants_json_response():
            return jsonify({"erro": mensagem}), 404
        return render_template("erro.html", codigo=404, mensagem=mensagem), 404

    @app.errorhandler(400)
    def bad_request(_error):
        mensagem = "A requisicao enviada nao e valida."
        if wants_json_response():
            return jsonify({"erro": mensagem}), 400
        return render_template("erro.html", codigo=400, mensagem=mensagem), 400

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host=Config.APP_HOST, port=Config.APP_PORT, debug=Config.DEBUG)
