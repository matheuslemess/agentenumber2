# 💎 Joias Espirituais - Gerador de Comentários

Gerador automático de comentários pessoais para as reuniões das Testemunhas de Jeová.

## ✨ Funcionalidades

- 📖 **Reunião do Meio de Semana** - Gera comentários para "Joias Espirituais"
- 🎯 **Múltiplas Aplicações** - Vida pessoal, família, ministério, trabalho, fé
- 💾 **Memória** - Salva histórico de comentários gerados
- 🤖 **Gemini AI** - Usa modelos Gemini 2.5 para geração

## 🚀 Instalação

```bash
# Clone o repositório
git clone https://github.com/seu-usuario/joias-espirituais.git
cd joias-espirituais

# Crie ambiente virtual
python -m venv .venv
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac

# Instale dependências
pip install -r requirements.txt
```

## ⚙️ Configuração

1. Crie um arquivo `.env` na raiz:

```env
GOOGLE_API_KEY=sua_chave_aqui
```

2. Baixe os PDFs necessários e coloque em `knowledge/`:
   - `mwb_T_YYYYMM.pdf` - Apostila "Nossa Vida e Ministério"
   - `nwt_T.pdf` - Bíblia (opcional)

## 📱 Uso

```bash
streamlit run app.py
```

Acesse: http://localhost:8504

## 📁 Estrutura

```
├── app.py          # Interface Streamlit
├── core.py         # Lógica de geração (Gemini)
├── memoria.py      # Sistema de memória/histórico
├── models.py       # Modelos Pydantic
├── knowledge/      # PDFs (não versionados)
├── config/         # Configurações YAML
└── requirements.txt
```

## 🛠️ Tecnologias

- Python 3.12+
- Streamlit
- Google Gemini AI
- Pydantic

## 📄 Licença

MIT
