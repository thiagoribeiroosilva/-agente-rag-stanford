"""
Aplicação Streamlit: Agente de IA para responder perguntas
sobre o Common Data Set da Stanford University, usando RAG.
"""

import os
import time
import streamlit as st
from google import genai
import chromadb
from dotenv import load_dotenv

# Carrega a chave de API do arquivo .env
load_dotenv()
chave_api = os.getenv("GOOGLE_API_KEY")

PASTA_BANCO_VETORIAL = "chroma_db"
NOME_COLECAO = "stanford_cds"

# --- Configuração da página ---
st.set_page_config(page_title="Agente RAG - Stanford CDS", page_icon="🎓")
st.title("🎓 Agente de IA - Common Data Set Stanford 2025-2026")
st.write(
    "Faça perguntas sobre o documento Common Data Set da Stanford University "
    "(admissão, matrículas, notas, financeiro, etc.). As respostas são geradas "
    "com base **apenas** no conteúdo do PDF, usando RAG (Retrieval-Augmented Generation)."
)

# --- Verifica se a chave de API existe ---
if not chave_api:
    st.error("Chave GOOGLE_API_KEY não encontrada. Verifique o arquivo .env")
    st.stop()

# --- Inicializa o cliente do Gemini e o banco vetorial (uma vez só, com cache) ---
@st.cache_resource
def carregar_recursos():
    client = genai.Client(api_key=chave_api)
    cliente_chroma = chromadb.PersistentClient(path=PASTA_BANCO_VETORIAL)
    colecao = cliente_chroma.get_collection(name=NOME_COLECAO)
    return client, colecao

try:
    client, colecao = carregar_recursos()
except Exception as e:
    st.error(
        "Não foi possível carregar o banco vetorial. "
        "Você já rodou o script 'processar_documento.py'? Erro: " + str(e)
    )
    st.stop()


def gerar_embedding(texto, tentativas=5):
    for tentativa in range(tentativas):
        try:
            resultado = client.models.embed_content(
                model="gemini-embedding-001",
                contents=texto
            )
            return resultado.embeddings[0].values
        except Exception:
            time.sleep(5 * (tentativa + 1))
    raise RuntimeError("Não foi possível gerar o embedding da pergunta.")


def perguntar_ao_documento(pergunta, n_chunks=5, tentativas=5):
    embedding_pergunta = gerar_embedding(pergunta)
    resultados = colecao.query(
        query_embeddings=[embedding_pergunta],
        n_results=n_chunks
    )
    chunks_relevantes = resultados['documents'][0]
    contexto = "\n\n---\n\n".join(chunks_relevantes)

    prompt = f"""Você é um assistente que responde perguntas EXCLUSIVAMENTE com base no contexto abaixo,
extraído do Common Data Set da Stanford University (2025-2026).

Se a resposta não estiver clara no contexto, diga que não encontrou essa informação no documento.
Responda sempre em português, de forma clara e objetiva.

CONTEXTO:
{contexto}

PERGUNTA: {pergunta}

RESPOSTA:"""

    for tentativa in range(tentativas):
        try:
            resposta = client.models.generate_content(
                model="gemini-flash-latest",
                contents=prompt
            )
            return resposta.text
        except Exception as e:
            espera = 5 * (tentativa + 1)
            time.sleep(espera)

    return "Não foi possível gerar a resposta. O servidor do Gemini pode estar sobrecarregado — tente novamente."


# --- Histórico de conversa ---
if "mensagens" not in st.session_state:
    st.session_state.mensagens = []

# Mostra as mensagens anteriores
for msg in st.session_state.mensagens:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# --- Campo de pergunta ---
pergunta = st.chat_input("Digite sua pergunta sobre o documento...")

if pergunta:
    # Mostra a pergunta do usuário
    st.session_state.mensagens.append({"role": "user", "content": pergunta})
    with st.chat_message("user"):
        st.markdown(pergunta)

    # Gera e mostra a resposta
    with st.chat_message("assistant"):
        with st.spinner("Buscando no documento e gerando resposta..."):
            resposta = perguntar_ao_documento(pergunta)
            st.markdown(resposta)

    st.session_state.mensagens.append({"role": "assistant", "content": resposta})
