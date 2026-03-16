from flask import Flask, request, jsonify
from datetime import datetime, date
from dateutil.relativedelta import relativedelta

app = Flask(__name__)

# no terminal(pip install flask python-dateutil)

@app.route('/validade/<data_informada>/<int:quantidade>/<unidade>', methods=['GET'])
def validado(data_informada, quantidade, unidade):
    mapa_unidades = {
        'dias': 'days', 'meses': 'months', 'anos': 'years', 'semanas': 'weeks',
        'days': 'days', 'months': 'months', 'years': 'years', 'weeks': 'weeks'
    }

    try:
        unidade_en = mapa_unidades.get(unidade.lower())

        if not unidade_en:
            return jsonify({"erro": f"Unidade '{unidade}' inválida."}), 400

        data_dt = datetime.strptime(data_informada, '%Y-%m-%d').date()
        hoje = date.today()

        # --- ONDE O CÁLCULO COMEÇA ---

        # 1. Monta o dicionário de argumentos (ex: {'months': 6})
        # O Python prepara 'quantidade' para ser aplicada na unidade correta.
        kwargs = {unidade_en: quantidade}

        # 2. O CORAÇÃO DO CÁLCULO:
        # relativedelta(**kwargs) cria o intervalo de tempo (ex: +6 meses).
        # Somar (+) com data_dt aplica esse intervalo à data original,
        # gerando automaticamente o dia exato do vencimento no calendário.
        vencimento = data_dt + relativedelta(**kwargs)

        # --- FIM DO CÁLCULO PRINCIPAL ---

        if vencimento < hoje:
            situacao = "Vencido"
        elif vencimento > hoje:
            situacao = "Na validade"
        else:
            situacao = "Vence hoje"

        return jsonify({
            "status": "sucesso",
            "entrada": data_dt.strftime("%d/%m/%Y"),
            "adicionado": f"{quantidade} {unidade}",
            "vencimento": vencimento.strftime("%d/%m/%Y"),

            # CÁLCULO AUXILIAR: Subtrai a data final da inicial para obter o total bruto de dias.
            "dias_corridos": (vencimento - data_dt).days,

            "situacao": situacao,
            "hoje": hoje.strftime("%d/%m/%Y")
        })

    except ValueError:
        return jsonify({"erro": "Data inválida. Use AAAA-MM-DD"}), 400
    except Exception as e:
        return jsonify({"erro": str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5003)
