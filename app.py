'''
IMPORTAÇÕES:
- Flask: O "motor" da aplicação web.
- request: Para capturar os dados enviados pelo usuário (JSON).
- jsonify: Para transformar dicionários Python em respostas JSON.
- BaseModel: Classe base do Pydantic para criar modelos de validação.
- Field: Função do Pydantic usada para adicionar regras e detalhes extras aos campos.
  O '...' indica que o campo é OBRIGATÓRIO. A 'description' explica o formato esperado.
- datetime: Para manipular datas básicas do sistema.
- relativedelta: A forma mais precisa de calcular diferença entre meses e anos separadamente.
'''

from flask import Flask, request, jsonify
from pydantic import BaseModel, Field, ValidationError
from datetime import datetime
from dateutil.relativedelta import relativedelta

app = Flask(__name__)

'''
MODELO DE DADOS:
- EntradaData: Define a estrutura que o JSON deve ter.
- Field: Valida o campo 'data'. Se o usuário não enviar ou enviar errado, o Pydantic trava.
'''
class EntradaData(BaseModel):
    data: str = Field(..., description="Data no formato YYYY-MM-DD")


@app.route('/verificacao-data/<data_informada>', methods=['GET'])
def verificacao_data(data_informada):
    '''
    LÓGICA DA ROTA:
    1. Recebe o JSON e valida com o modelo EntradaData.
    2. Converte a string de texto para um objeto de data real (strptime).

    O QUE É O 'diff'?
    - É a variável que armazena o resultado do 'relativedelta'.
    - Diferente de uma conta comum, o 'diff' quebra a diferença em anos, meses e dias.
    - Exemplo: Se a diferença for 1 ano e 2 meses, diff.years será 1 e diff.months será 2.

    CÁLCULO DE MESES:
    - (diff.years * 12 + diff.months) transforma os anos em meses (multiplicando por 12)
      e soma com os meses que sobraram para dar o total exato.

    O QUE É O 'abs()' (Valor Absoluto):
    - É uma função que remove o sinal de menos (-).
    - Garante que a distância entre as datas seja sempre um número positivo,
      mesmo que a data informada seja no futuro.
    '''
    try:
        # Valida os dados de entrada com o Pydantic
        # Corrigido: Removido o .json, pois data_informada vem da URL
        corpo = EntradaData(data=data_informada)

        # Transforma o texto do JSON em uma data que o Python entende
        data_dt = datetime.strptime(corpo.data, '%Y-%m-%d').date()
        hoje = datetime.today().date()

        # O 'diff' calcula a diferença detalhada entre hoje e a data informada
        # Corrigido: Usando data_dt (objeto) em vez da string original
        diff = relativedelta(hoje, data_dt)

        # Define se a data pertence ao passado, futuro ou se é hoje (presente)
        if data_dt < hoje:
            situacao = "passado"
        elif data_dt > hoje:
            situacao = "futuro"
        else:
            situacao = "presente"

        tentar_diferenca_dia = abs(diff.years * 12 + diff.months)


        return jsonify({
            "situacao": situacao,
            # Usamos abs() em todos para nunca retornar números negativos
            "dias_diferenca": abs((hoje - data_dt).days),
            "meses_diferenca": abs(diff.years * 12 + diff.months),
            "anos_diferenca": abs(diff.years)
        })

    except (ValueError, ValidationError, TypeError):
        # Retorna erro caso a data esteja no formato errado ou o JSON esteja vazio
        return jsonify({"erro": "Formato de data inválido ou JSON ausente. Use YYYY-MM-DD"}), 400


if __name__ == '__main__':
    # Roda o servidor na porta 5003 com debug ativo para facilitar testes
    app.run(debug=True, port=5003)
