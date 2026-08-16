"""
Script responsável por:
1. Ler o PDF
2. Dividir o texto em chunks
3. Gerar embeddings
4. Salvar tudo em um banco vetorial persistente (ChromaDB)

Rode este script sempre que quiser (re)processar o documento.
"""

import os
import time
from pypdf import PdfReader
from google import genai
import chromadb
from dotenv import load_dotenv

# Carrega a chave de API do arquivo .env
load_dotenv()
chave_api = os.getenv("GOOGLE_API_KEY")

if not chave_api:
    raise ValueError("Chave GOOGLE_API_KEY não encontrada. Verifique o arquivo .env")

# Cria o cliente do Gemini
client = genai.Client(api_key=chave_api)

CAMINHO_PDF = "data/stanford_cds.pdf"
PASTA_BANCO_VETORIAL = "chroma_db"
NOME_COLECAO = "stanford_cds"


def extrair_texto_pdf(caminho):
    print(f"Lendo o PDF: {caminho}")
    leitor = PdfReader(caminho)
    texto_completo = ""
    for pagina in leitor.pages:
        texto_pagina = pagina.extract_text()
        if texto_pagina:
            texto_completo += texto_pagina + "\n"
    print(f"Total de caracteres extraídos: {len(texto_completo)}")
    return texto_completo


def dividir_em_chunks(texto, tamanho_chunk=1000, sobreposicao=150):
    chunks = []
    inicio = 0
    while inicio < len(texto):
        fim = inicio + tamanho_chunk
        chunks.append(texto[inicio:fim])
        inicio += tamanho_chunk - sobreposicao
    return chunks


def gerar_embedding(texto, tentativas=5):
    for tentativa in range(tentativas):
        try:
            resultado = client.models.embed_content(
                model="gemini-embedding-001",
                contents=texto
            )
            return resultado.embeddings[0].values
        except Exception as e:
            espera = 5 * (tentativa + 1)
            print(f"  Erro ao gerar embedding (tentativa {tentativa + 1}): {e}")
            print(f"  Aguardando {espera}s...")
            time.sleep(espera)
    raise RuntimeError("Não foi possível gerar o embedding após várias tentativas.")


def montar_banco_vetorial(chunks):
    print("Criando banco vetorial persistente...")
    cliente_chroma = chromadb.PersistentClient(path=PASTA_BANCO_VETORIAL)

    # Remove a coleção antiga, se existir, para começar do zero
    try:
        cliente_chroma.delete_collection(NOME_COLECAO)
    except Exception:
        pass

    colecao = cliente_chroma.create_collection(name=NOME_COLECAO)

    print(f"Gerando embeddings de {len(chunks)} chunks...")
    for i, chunk in enumerate(chunks):
        embedding = gerar_embedding(chunk)
        colecao.add(
            ids=[str(i)],
            embeddings=[embedding],
            documents=[chunk]
        )
        if (i + 1) % 10 == 0:
            print(f"  {i + 1}/{len(chunks)} chunks processados...")
        time.sleep(1)

    print(f"\nConcluído! Total de chunks armazenados: {colecao.count()}")


if __name__ == "__main__":
    texto = extrair_texto_pdf(CAMINHO_PDF)
    chunks = dividir_em_chunks(texto)
    print(f"Total de chunks gerados: {len(chunks)}")
    montar_banco_vetorial(chunks)
    print("\n✅ Processamento concluído! O banco vetorial foi salvo na pasta 'chroma_db/'.")