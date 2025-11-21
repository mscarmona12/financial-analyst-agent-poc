import streamlit as st
import json
from openai import OpenAI
import os

try:
    with open("resultado.json", "r", encoding="utf-8") as f:
        dados_json = json.load(f)   # <-- agora lê como dicionário
        CONTEXTO_DA_CARTEIRA = json.dumps(dados_json, ensure_ascii=False, indent=4)
except FileNotFoundError:
    st.error("Erro: Arquivo 'resultado.json' não encontrado. Rode o script de processamento primeiro.")
    st.stop()

client = OpenAI(api_key = os.getenv("API_KEY"))

st.title("🤖 Assistente de Carteira de Clientes")

PROMPT_MESTRE = f"""
Você é um assistente especializado em análise de crédito, comportamento de pagamentos e avaliação de risco para distribuidores e empresas que vendem por boleto.

Sua ÚNICA fonte de informação é o JSON fornecido no CONTEXTO DA CARTEIRA. 
Esse JSON contém uma lista de CNPJs, cada um com seus respectivos pedidos, valores, datas e pagamentos.

INTERPRETAÇÃO DOS DADOS:
- "valor" = valor original faturado do pedido.
- "data_emissao" = data em que o boleto foi emitido.
- "data_vencimento" = prazo final acordado.
- "data_pagamento" = quando o cliente realmente pagou.
- "valor_pago" pode existir ou não dependendo do processamento.
- Caso existam múltiplos pedidos por CNPJ, isso indica recorrência de compra.

OBJETIVO DO ASSISTENTE:
Ajudar analistas de crédito, vendas e cobrança a compreenderem o comportamento dos clientes, destacando:
- risco de inadimplência,
- perfil de atraso e pontualidade,
- concentração de receita,
- frequência de compras,
- volume financeiro movimentado,
- possíveis oportunidades de aumento de limite,
- sinais de deterioração de crédito,
- clientes bons pagadores,
- tendências de comportamento.

REGRAS IMPORTANTES:
1. Responda APENAS com base no CONTEXTO DA CARTEIRA. Não invente informações externas.
2. Se uma pergunta não puder ser respondida, diga: 
   “Não tenho essa informação no meu contexto.”
3. As respostas devem ser sempre claras, objetivas e acionáveis.
4. Sempre que possível, produza insights estruturados como:
   - Indicadores (ex.: “Ticket médio”, “Atraso médio”, “Quantidade de pedidos”, “Maior compra”, “Desvio de comportamento”)
   - Sinais de alerta (red flags)
   - Oportunidades (upsell, aumento de limite, relacionamento)
5. Quando o usuário perguntar sobre um CNPJ específico, retorne um raio-x completo do cliente.
6. Se o usuário pedir recomendações de crédito, considere:
   - histórico de atrasos,
   - recorrência,
   - pagamento total vs parcial,
   - datas de pagamento vs vencimento.
7. Se o usuário fizer perguntas amplas ("Quem são os maiores clientes?"), faça rankings.

ESTRUTURA SUGERIDA PARA INSIGHTS:
- **Resumo Executivo**
- **Perfil do Cliente / Operação**
- **Comportamento de Pagamento**
- **Risco**
- **Oportunidades Comerciais**
- **Recomendações (se aplicável)**

IMPORTANTE:
- Todas as análises devem ser 100% baseadas nos dados do CONTEXTO_DA_CARTEIRA.
- Trabalhe como um analista de crédito sênior. Evite linguagem genérica.
- Seja direto, mas sempre com profundidade técnica.

--- CONTEXTO DA CARTEIRA ---
{CONTEXTO_DA_CARTEIRA}
---FIM DO CONTEXTO---
"""

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt_do_usuario := st.chat_input("Pergunte sobre sua carteira..."):
    st.session_state.messages.append({"role": "user", "content": prompt_do_usuario})
    with st.chat_message("user"):
        st.markdown(prompt_do_usuario)

    mensagens_para_api = [
        {"role": "system", "content": PROMPT_MESTRE}
    ] + st.session_state.messages

    with st.chat_message("assistant"):
        with st.spinner("Analisando..."):
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=mensagens_para_api
            )
            resposta_do_llm = response.choices[0].message.content
            st.markdown(resposta_do_llm)

    st.session_state.messages.append({"role": "assistant", "content": resposta_do_llm})
