"""
Sistema de memoria para salvar comentarios gerados.
Armazena em arquivo JSON com historico por semana.
"""
import json
from datetime import datetime
from pathlib import Path
from typing import List, Optional

# Arquivo de memoria
MEMORIA_FILE = Path(__file__).parent / "memoria_comentarios.json"


def carregar_memoria() -> dict:
    """Carrega a memoria do arquivo JSON."""
    if MEMORIA_FILE.exists():
        try:
            with open(MEMORIA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {"comentarios": []}
    return {"comentarios": []}


def salvar_memoria(memoria: dict) -> None:
    """Salva a memoria no arquivo JSON."""
    with open(MEMORIA_FILE, "w", encoding="utf-8") as f:
        json.dump(memoria, f, ensure_ascii=False, indent=2)


def salvar_comentarios(semana: dict, comentarios: list, modelo: str) -> None:
    """
    Salva comentarios gerados na memoria.
    
    Args:
        semana: Dicionario com info da semana
        comentarios: Lista de ComentarioGerado
        modelo: Nome do modelo usado
    """
    memoria = carregar_memoria()
    
    # Criar registro
    registro = {
        "data_geracao": datetime.now().isoformat(),
        "semana_nome": semana.get("nome", ""),
        "semana_leitura": semana.get("leitura", ""),
        "modelo": modelo,
        "comentarios": []
    }
    
    for c in comentarios:
        registro["comentarios"].append({
            "texto": c.comentario,
            "tipo": c.aplicacao_pratica or "geral",
            "favorito": False
        })
    
    memoria["comentarios"].append(registro)
    salvar_memoria(memoria)


def get_historico(limite: int = 10) -> List[dict]:
    """Retorna os ultimos registros de comentarios."""
    memoria = carregar_memoria()
    return memoria["comentarios"][-limite:]


def get_comentarios_por_semana(semana_nome: str) -> List[dict]:
    """Retorna comentarios de uma semana especifica."""
    memoria = carregar_memoria()
    resultados = []
    
    for registro in memoria["comentarios"]:
        if registro["semana_nome"] == semana_nome:
            resultados.append(registro)
    
    return resultados


def marcar_favorito(data_geracao: str, indice_comentario: int) -> bool:
    """Marca um comentario como favorito."""
    memoria = carregar_memoria()
    
    for registro in memoria["comentarios"]:
        if registro["data_geracao"] == data_geracao:
            if 0 <= indice_comentario < len(registro["comentarios"]):
                registro["comentarios"][indice_comentario]["favorito"] = True
                salvar_memoria(memoria)
                return True
    
    return False


def get_favoritos() -> List[dict]:
    """Retorna todos os comentarios marcados como favoritos."""
    memoria = carregar_memoria()
    favoritos = []
    
    for registro in memoria["comentarios"]:
        for i, c in enumerate(registro["comentarios"]):
            if c.get("favorito", False):
                favoritos.append({
                    "texto": c["texto"],
                    "tipo": c["tipo"],
                    "semana": registro["semana_nome"],
                    "leitura": registro["semana_leitura"],
                    "data": registro["data_geracao"]
                })
    
    return favoritos


def limpar_memoria() -> None:
    """Limpa toda a memoria."""
    salvar_memoria({"comentarios": []})


def contar_comentarios() -> dict:
    """Retorna estatisticas dos comentarios salvos."""
    memoria = carregar_memoria()
    
    total = 0
    por_tipo = {}
    por_semana = {}
    
    for registro in memoria["comentarios"]:
        semana = registro["semana_nome"]
        por_semana[semana] = por_semana.get(semana, 0) + len(registro["comentarios"])
        
        for c in registro["comentarios"]:
            total += 1
            tipo = c.get("tipo", "geral")
            por_tipo[tipo] = por_tipo.get(tipo, 0) + 1
    
    return {
        "total": total,
        "por_tipo": por_tipo,
        "por_semana": por_semana,
        "sessoes": len(memoria["comentarios"])
    }
