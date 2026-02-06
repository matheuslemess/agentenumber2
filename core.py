"""
Logica principal do Assistente de Comentarios.
Usa o conhecimento do Gemini sobre a Biblia diretamente (sem PDF).
"""
import os
import re
import time
from pathlib import Path
from typing import List, Optional, Tuple
from dotenv import load_dotenv

# LLM
import google.generativeai as genai

# Models
from models import (
    EstiloComentario,
    ComentarioGerado,
    RespostaAgente
)

# Carregar variaveis de ambiente
load_dotenv()

# Configurar Gemini
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if GOOGLE_API_KEY:
    genai.configure(api_key=GOOGLE_API_KEY)

# Modelos Gemini com quota gratuita (2.5 series)
GEMINI_MODELS = [
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite", 
    "gemini-2.5-pro",
]

# Semanas disponiveis na apostila de Janeiro-Fevereiro 2026
SEMANAS_DISPONIVEIS = [
    {"id": "1", "nome": "6-12 de Janeiro", "leitura": "Isaias 24-27", "livro": "Isaias", "cap_inicio": 24, "cap_fim": 27},
    {"id": "2", "nome": "13-19 de Janeiro", "leitura": "Isaias 28-29", "livro": "Isaias", "cap_inicio": 28, "cap_fim": 29},
    {"id": "3", "nome": "20-26 de Janeiro", "leitura": "Isaias 30-32", "livro": "Isaias", "cap_inicio": 30, "cap_fim": 32},
    {"id": "4", "nome": "27 de Jan - 2 de Fev", "leitura": "Isaias 33-36", "livro": "Isaias", "cap_inicio": 33, "cap_fim": 36},
    {"id": "5", "nome": "3-9 de Fevereiro", "leitura": "Isaias 37-39", "livro": "Isaias", "cap_inicio": 37, "cap_fim": 39},
    {"id": "6", "nome": "10-16 de Fevereiro", "leitura": "Isaias 40-42", "livro": "Isaias", "cap_inicio": 40, "cap_fim": 42},
    {"id": "7", "nome": "17-23 de Fevereiro", "leitura": "Isaias 43-45", "livro": "Isaias", "cap_inicio": 43, "cap_fim": 45},
    {"id": "8", "nome": "24 de Fev - 2 de Mar", "leitura": "Isaias 46-49", "livro": "Isaias", "cap_inicio": 46, "cap_fim": 49},
]


def get_gemini_model(model_index: int = 0) -> Tuple[Optional[genai.GenerativeModel], str]:
    """Retorna um modelo Gemini configurado."""
    if model_index >= len(GEMINI_MODELS):
        model_index = 0
    
    model_name = GEMINI_MODELS[model_index]
    try:
        model = genai.GenerativeModel(model_name)
        return model, model_name
    except Exception as e:
        print(f"Erro ao criar modelo {model_name}: {e}")
        return get_gemini_model(model_index + 1)


def gerar_comentarios(
    semana: dict,
    model_index: int = 0,
    max_retries: int = 5
) -> RespostaAgente:
    """
    Gera MULTIPLOS comentarios baseados na leitura da semana.
    Usa o conhecimento do Gemini sobre a Biblia diretamente.
    """
    model, model_name = get_gemini_model(model_index)
    
    if model is None:
        return RespostaAgente(sucesso=False, erro="Nenhum modelo disponivel")
    
    livro = semana.get("livro", "Isaias")
    cap_inicio = semana.get("cap_inicio", 1)
    cap_fim = semana.get("cap_fim", 1)
    
    # Listar cada capitulo
    capitulos = ", ".join([f"{livro} {c}" for c in range(cap_inicio, cap_fim + 1)])
    
    prompt = f"""Voce e um estudante experiente da Biblia preparando comentarios para a secao "Joias Espirituais" da reuniao do meio de semana das Testemunhas de Jeova.

SEMANA: {semana['nome']}
LEITURA DA BIBLIA: {semana['leitura']}
CAPITULOS: {capitulos}

VOCE DEVE LER E ANALISAR OS SEGUINTES CAPITULOS:
- {livro} capitulo {cap_inicio}
- {livro} capitulo {cap_inicio + 1 if cap_fim > cap_inicio else cap_inicio}
- {livro} capitulo {cap_fim}

TAREFA: Baseado ESPECIFICAMENTE nos capitulos {cap_inicio} a {cap_fim} de {livro}, gere comentarios com aplicacoes PESSOAIS.

Para CADA CAPITULO ({cap_inicio}, {cap_inicio + 1 if cap_fim > cap_inicio else ''}, {cap_fim}), gere pelo menos 2-3 comentarios diferentes.
Total esperado: 6 a 10 comentarios.

FORMATO OBRIGATORIO:

---COMENTARIO 1: [TIPO]---
[Comentario de 2-3 frases em PRIMEIRA PESSOA]
Texto: {livro} [capitulo]:[versiculo]

TIPOS (use variedade):
- VIDA PESSOAL
- FAMILIA  
- MINISTERIO
- TRABALHO
- FE
- DESAFIOS

REGRAS IMPORTANTES:
1. CADA comentario deve citar um versiculo ESPECIFICO de {livro} {cap_inicio}-{cap_fim}
2. NAO use versiculos de outros livros (como Genesis, Salmos, etc)
3. SEMPRE primeira pessoa: "Eu aprendo...", "Isso me ajuda...", "Na minha vida..."
4. Seja ESPECIFICO sobre o que o versiculo ensina
5. Mencione personagens ou eventos dos capitulos (ex: Ezequias em Isaias 38)

EXEMPLOS DE CAPITULOS PARA USAR:
- Isaias 37: Ezequias confia em Jeova contra Senaqueribe
- Isaias 38: Ezequias fica doente e ora, Jeova adiciona 15 anos
- Isaias 39: Visita dos mensageiros de Babilonia

Gere os comentarios (minimo 6, maximo 10):"""

    for attempt in range(max_retries):
        try:
            print(f"Gerando comentarios para {semana['leitura']}...")
            response = model.generate_content(prompt)
            
            # Parsear todos os comentarios
            texto_completo = response.text
            comentarios = []
            
            # Buscar todos os comentarios com regex
            matches = re.findall(
                r'---COMENTARIO \d+:\s*([^-]+)---\s*(.*?)(?=---COMENTARIO|$)',
                texto_completo,
                re.DOTALL | re.IGNORECASE
            )
            
            for tipo, texto in matches:
                tipo = tipo.strip().upper()
                texto = texto.strip()
                
                if texto:
                    # Mapear tipo para categoria
                    categoria = "geral"
                    if "VIDA" in tipo:
                        categoria = "vida_pessoal"
                    elif "FAMIL" in tipo:
                        categoria = "familia"
                    elif "MINIST" in tipo:
                        categoria = "ministerio"
                    elif "TRABALHO" in tipo:
                        categoria = "trabalho"
                    elif "FE" in tipo or "FÉ" in tipo:
                        categoria = "fe"
                    elif "DESAFIO" in tipo:
                        categoria = "desafios"
                    
                    comentarios.append(ComentarioGerado(
                        comentario=texto,
                        textos_biblicos=[],
                        aplicacao_pratica=categoria,
                        estilo_usado=EstiloComentario.COM_APLICACAO
                    ))
            
            # Se nao conseguiu parsear, retorna o texto completo
            if not comentarios:
                comentarios.append(ComentarioGerado(
                    comentario=texto_completo,
                    textos_biblicos=[],
                    estilo_usado=EstiloComentario.COM_APLICACAO
                ))
            
            print(f"  [OK] {len(comentarios)} comentarios gerados sobre {semana['leitura']}")
            
            return RespostaAgente(
                sucesso=True,
                comentarios=comentarios,
                modelo_usado=model_name
            )
            
        except Exception as e:
            error_str = str(e)
            
            if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str:
                wait_match = re.search(r'retry after (\d+)', error_str.lower())
                wait_time = int(wait_match.group(1)) if wait_match else 30
                
                print(f"Quota excedida para {model_name}. Aguardando {wait_time}s...")
                time.sleep(wait_time)
                
                next_model = (model_index + 1) % len(GEMINI_MODELS)
                print(f"Tentando modelo {GEMINI_MODELS[next_model]}...")
                return gerar_comentarios(semana, next_model, max_retries)
            
            print(f"Tentativa {attempt + 1}/{max_retries} falhou: {e}")
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)
    
    return RespostaAgente(sucesso=False, erro="Erro ao gerar comentarios. Tente novamente.")


def get_semanas():
    """Retorna lista de semanas disponiveis."""
    return SEMANAS_DISPONIVEIS


if __name__ == "__main__":
    semana = SEMANAS_DISPONIVEIS[4]  # Isaias 37-39
    resultado = gerar_comentarios(semana)
    print(f"Gerados: {len(resultado.comentarios)} comentarios")
    for c in resultado.comentarios:
        print(f"\n[{c.aplicacao_pratica}]\n{c.comentario[:200]}...")
