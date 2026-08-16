# 🎓 Agente de IA com RAG — Common Data Set Stanford University

Projeto desenvolvido por **Thiago Ribeiro Silva** como challenge final da trilha **ONE (Oracle Next Education) — AI Tech Builder**, em parceria entre Alura e Oracle.

## 📌 Descrição do Projeto

Este projeto é um agente de inteligência artificial capaz de responder perguntas em linguagem natural sobre o conteúdo do **Common Data Set (CDS) 2025-2026 da Stanford University**, um documento oficial com dados institucionais sobre admissão, matrículas, corpo docente, financeiro e outras estatísticas da universidade.

O agente utiliza uma abordagem de **RAG (Retrieval-Augmented Generation)**: em vez de depender apenas do conhecimento prévio do modelo de linguagem, o sistema busca trechos relevantes diretamente no PDF antes de gerar cada resposta — garantindo respostas fundamentadas no documento real, e não "inventadas" pela IA.

## 🎯 Problema

Documentos institucionais como o Common Data Set costumam ser longos (neste caso, 46 páginas), densos e organizados em tabelas técnicas. Encontrar uma informação específica manualmente é demorado e exige que a pessoa saiba exatamente em qual seção procurar. Isso dificulta o acesso rápido à informação por estudantes, pesquisadores ou candidatos interessados nos dados da universidade.

## 💡 Solução

Foi desenvolvido um agente conversacional que:
1. Lê e processa o PDF do Common Data Set;
2. Divide o conteúdo em pequenos trechos (chunks);
3. Transforma esses trechos em vetores numéricos (embeddings) que representam seu significado;
4. Armazena esses vetores em um banco de dados vetorial (ChromaDB);
5. Ao receber uma pergunta do usuário, busca os trechos mais relevantes do documento;
6. Envia esses trechos como contexto para o modelo de linguagem (Gemini), que gera uma resposta em português, baseada exclusivamente no conteúdo do PDF.

A interface é um chat simples, criado com Streamlit, acessível via navegador.

## 🏗️ Arquitetura
┌─────────────────┐ ┌──────────────────┐ ┌───────────────────┐
│ PDF (CDS) │────▶│ Processamento │────▶│ Banco Vetorial │
│ stanford_cds.pdf│ │ - Extração texto │ │ (ChromaDB) │
│ │ │ - Divisão em │ │ - 115 chunks │
│ │ │ chunks │ │ - embeddings │
│ │ │ - Geração de │ │ (Gemini) │
│ │ │ embeddings │ │ │
└─────────────────┘ └──────────────────┘ └─────────┬──────────┘
│
▼
┌─────────────────┐ ┌──────────────────┐ ┌───────────────────┐
│ Usuário │────▶│ Interface Chat │────▶│ Retrieval │
│ (pergunta em │ │ (Streamlit) │ │ (busca por │
│ linguagem │◀────│ │◀────│ similaridade) │
│ natural) │ │ │ │ │ │
└─────────────────┘ └──────────────────┘ │ ▼ │
│ Generation │
│ (Gemini gera │
│ resposta com base │
│ no contexto) │
└───────────────────┘
**Fluxo resumido:**
`PDF → Chunks → Embeddings → ChromaDB → (pergunta do usuário) → Busca por similaridade → Contexto relevante → Gemini gera resposta → Interface exibe resposta`

## 🛠️ Tecnologias Utilizadas

| Categoria | Tecnologia |
|---|---|
| Linguagem | Python 3.14 |
| Leitura de PDF | pypdf |
| Modelo de linguagem (LLM) | Google Gemini (`gemini-flash-latest`) |
| Embeddings | Google Gemini (`gemini-embedding-001`) |
| Banco de dados vetorial | ChromaDB |
| Interface | Streamlit |
| Controle de versão | Git & GitHub |
| Deploy | Oracle Cloud Infrastructure (OCI Compute) |
| Gerenciamento de variáveis sensíveis | python-dotenv |

## ❓ Exemplos de Perguntas e Respostas

**Pergunta:** Quantos alunos se inscreveram (applied) para o processo seletivo?
**Resposta:** Com base no documento, um total de 60.646 estudantes (first-time, first-year) se inscreveram no processo seletivo. Detalhamento: Homens: 31.609, Mulheres: 29.011, Sexo não informado: 26.

**Pergunta:** Qual é a pontuação média do SAT dos calouros?
**Resposta:** O documento não informa a média aritmética exata, mas apresenta as pontuações por percentis dos calouros matriculados: SAT Composto — 25º percentil: 1.520, mediana: 1.550, 75º percentil: 1.570.

**Pergunta:** Qual é a taxa de aceitação da Stanford?
**Resposta:** Não encontrei essa informação no documento. *(o agente reconhece corretamente quando a informação não está disponível no contexto, evitando respostas inventadas)*

## ▶️ Instruções para Executar Localmente

### Pré-requisitos
- Python 3.10 ou superior instalado
- Uma chave de API gratuita do Google Gemini ([obter aqui](https://aistudio.google.com/apikey))

### Passo a passo

```bash
# 1. Clone o repositório
git clone https://github.com/thiagoribeiroosilva/-agente-rag-stanford.git
cd agente-rag-stanford

# 2. Crie e ative um ambiente virtual
python -m venv venv
# Windows:
.\venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Configure sua chave de API
# Crie um arquivo .env na raiz do projeto com o conteúdo:
# GOOGLE_API_KEY=sua_chave_aqui

# 5. Processe o documento (gera o banco vetorial)
python processar_documento.py

# 6. Execute a aplicação
streamlit run app.py
```

A aplicação abrirá automaticamente em `http://localhost:8501`.

## 🎥 Demonstração da Aplicação

![Demonstração do chat funcionando](screenshots/demonstracao.png)

## ☁️ Aplicação em Produção (Oracle Cloud Infrastructure)

A aplicação está publicada em uma VM (Compute Instance) na Oracle Cloud Infrastructure, rodando de forma permanente via `systemd`.

🔗 **Acesse a aplicação:** http://144.22.216.6:8501

![Instância rodando na OCI](screenshots/oci-deploy.png)

**Detalhes técnicos do deploy:**
- Instância: `VM.Standard.E2.1.Micro` (Always Free Tier)
- Sistema operacional: Ubuntu 24.04
- Região: São Paulo (sa-saopaulo-1)
- A aplicação roda como serviço systemd (`agente-rag.service`), reiniciando automaticamente em caso de falha

## 📂 Estrutura do Projeto
agente-rag-stanford/
├── app.py # Interface do chat (Streamlit)
├── processar_documento.py # Script de processamento do PDF e geração do banco vetorial
├── requirements.txt # Dependências do projeto
├── .gitignore # Arquivos ignorados pelo Git
├── .env # Chave de API (NÃO versionado)
├── data/
│ └── stanford_cds.pdf # Documento fonte (Common Data Set)
└── README.md # Este arquivo
## 👤 Autor

**Thiago Ribeiro Silva**
Projeto desenvolvido para a trilha ONE (Oracle Next Education) — AI Tech Builder, Alura/Oracle.