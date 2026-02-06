"""
Modelos de dados para o Assistente de Comentários.
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum


class EstiloComentario(str, Enum):
    """Estilos disponíveis para geração de comentários."""
    SIMPLES = "simples"
    COM_APLICACAO = "com_aplicacao"
    APROFUNDADO = "aprofundado"


class EntradaComentario(BaseModel):
    """Entrada do usuário para geração de comentário."""
    texto_joias: str = Field(
        ...,
        description="Texto da seção Joias Espirituais da apostila"
    )
    estilo: EstiloComentario = Field(
        default=EstiloComentario.SIMPLES,
        description="Estilo do comentário a ser gerado"
    )
    semana: Optional[str] = Field(
        default=None,
        description="Identificador da semana (ex: '6-12 de Janeiro')"
    )


class ComentarioGerado(BaseModel):
    """Comentário gerado pelo agente."""
    comentario: str = Field(
        ...,
        description="Texto do comentário sugerido"
    )
    textos_biblicos: List[str] = Field(
        default_factory=list,
        description="Textos bíblicos relacionados"
    )
    aplicacao_pratica: Optional[str] = Field(
        default=None,
        description="Sugestão de aplicação prática"
    )
    estilo_usado: EstiloComentario = Field(
        ...,
        description="Estilo utilizado na geração"
    )


class RespostaAgente(BaseModel):
    """Resposta completa do agente."""
    sucesso: bool = Field(..., description="Se a geração foi bem-sucedida")
    comentarios: List[ComentarioGerado] = Field(
        default_factory=list,
        description="Lista de comentários gerados"
    )
    erro: Optional[str] = Field(
        default=None,
        description="Mensagem de erro, se houver"
    )
    modelo_usado: Optional[str] = Field(
        default=None,
        description="Modelo de IA utilizado"
    )
