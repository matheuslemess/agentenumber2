"""
Interface Streamlit para o Assistente de Comentarios.
Exibe todos os comentarios gerados com suas aplicacoes e historico.
"""
import streamlit as st
from core import gerar_comentarios, get_semanas
from memoria import salvar_comentarios, get_historico, contar_comentarios, get_favoritos

# Configuracao da pagina
st.set_page_config(
    page_title="Joias Espirituais",
    page_icon="💎",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    * { font-family: 'Inter', sans-serif; }
    
    .main { background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%); }
    
    .header-container {
        text-align: center;
        padding: 1.5rem 0;
    }
    
    .header-title {
        font-size: 2.2rem;
        font-weight: 700;
        background: linear-gradient(90deg, #667eea, #764ba2);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    .comment-card {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.08), rgba(118, 75, 162, 0.08));
        border: 1px solid rgba(102, 126, 234, 0.25);
        border-radius: 12px;
        padding: 1.2rem;
        margin-bottom: 0.8rem;
    }
    
    .comment-badge {
        display: inline-block;
        padding: 0.25rem 0.6rem;
        border-radius: 15px;
        font-size: 0.75rem;
        font-weight: 600;
        margin-bottom: 0.75rem;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .badge-vida { background: rgba(255, 107, 107, 0.2); color: #ff6b6b; }
    .badge-familia { background: rgba(255, 159, 67, 0.2); color: #ff9f43; }
    .badge-ministerio { background: rgba(46, 213, 115, 0.2); color: #2ed573; }
    .badge-trabalho { background: rgba(54, 174, 255, 0.2); color: #36aeff; }
    .badge-escola { background: rgba(156, 136, 255, 0.2); color: #9c88ff; }
    .badge-fe { background: rgba(255, 218, 121, 0.2); color: #ffda79; }
    .badge-relacionamentos { background: rgba(255, 121, 198, 0.2); color: #ff79c6; }
    .badge-desafios { background: rgba(139, 233, 253, 0.2); color: #8be9fd; }
    .badge-geral { background: rgba(189, 147, 249, 0.2); color: #bd93f9; }
    
    .comment-text {
        color: #e6f1ff;
        font-size: 1rem;
        line-height: 1.7;
    }
    
    .stButton > button {
        background: linear-gradient(90deg, #667eea, #764ba2) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 1rem 2rem !important;
        font-weight: 600 !important;
        font-size: 1.1rem !important;
        width: 100% !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 10px 30px rgba(102, 126, 234, 0.4) !important;
    }
    
    .stats-badge {
        display: inline-block;
        padding: 0.4rem 1rem;
        border-radius: 20px;
        font-size: 0.9rem;
        margin-right: 0.5rem;
        background: rgba(46, 213, 115, 0.15);
        color: #2ed573;
        border: 1px solid rgba(46, 213, 115, 0.3);
    }
    
    .history-card {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 8px;
        padding: 0.8rem;
        margin-bottom: 0.5rem;
    }
    
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# Sidebar com historico
with st.sidebar:
    st.markdown("## 📚 Historico")
    
    stats = contar_comentarios()
    
    if stats["total"] > 0:
        st.metric("Total de Comentarios", stats["total"])
        st.metric("Sessoes", stats["sessoes"])
        
        st.markdown("---")
        st.markdown("### Ultimos Gerados")
        
        historico = get_historico(5)
        for registro in reversed(historico):
            with st.expander(f"📅 {registro['semana_nome']}"):
                st.caption(f"📖 {registro['semana_leitura']}")
                st.caption(f"🕐 {registro['data_geracao'][:16]}")
                st.caption(f"📝 {len(registro['comentarios'])} comentarios")
                
                for c in registro["comentarios"][:3]:
                    st.markdown(f"• {c['texto'][:80]}...")
    else:
        st.info("Nenhum comentario salvo ainda.")

# Header
st.markdown("""
<div class="header-container">
    <h1 class="header-title">💎 Joias Espirituais</h1>
    <p style="color: #8892b0;">Comentarios Pessoais Automaticos</p>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# Selecionar semana
col1, col2 = st.columns([3, 1])

with col1:
    semanas = get_semanas()
    opcoes = [f"{s['nome']} - {s['leitura']}" for s in semanas]
    
    semana_idx = st.selectbox(
        "📅 Selecione a Semana",
        range(len(opcoes)),
        format_func=lambda x: opcoes[x],
    )
    
    semana_selecionada = semanas[semana_idx]

with col2:
    st.markdown("<br>", unsafe_allow_html=True)
    gerar = st.button("✨ Gerar", use_container_width=True)

# Gerar comentarios
if gerar:
    with st.spinner(f"📖 Lendo {semana_selecionada['leitura']} e gerando comentarios..."):
        resultado = gerar_comentarios(semana_selecionada)
    
    if resultado.sucesso and resultado.comentarios:
        # Salvar na memoria
        salvar_comentarios(semana_selecionada, resultado.comentarios, resultado.modelo_usado)
        
        st.markdown("---")
        
        st.markdown(f"""
        <div style="margin-bottom: 1.5rem;">
            <span class="stats-badge">✓ {len(resultado.comentarios)} comentarios gerados</span>
            <span class="stats-badge" style="background: rgba(102, 126, 234, 0.15); color: #667eea; border-color: rgba(102, 126, 234, 0.3);">
                🤖 {resultado.modelo_usado}
            </span>
            <span class="stats-badge" style="background: rgba(255, 159, 67, 0.15); color: #ff9f43; border-color: rgba(255, 159, 67, 0.3);">
                💾 Salvo
            </span>
        </div>
        """, unsafe_allow_html=True)
        
        # Icones e cores para cada tipo
        config_tipos = {
            "vida_pessoal": {"icone": "🏠", "titulo": "Vida Pessoal", "classe": "vida"},
            "familia": {"icone": "👨‍👩‍👧", "titulo": "Familia", "classe": "familia"},
            "ministerio": {"icone": "📖", "titulo": "Ministerio", "classe": "ministerio"},
            "trabalho": {"icone": "💼", "titulo": "Trabalho", "classe": "trabalho"},
            "escola": {"icone": "🎓", "titulo": "Escola", "classe": "escola"},
            "fe": {"icone": "🙏", "titulo": "Fe", "classe": "fe"},
            "relacionamentos": {"icone": "🤝", "titulo": "Relacionamentos", "classe": "relacionamentos"},
            "desafios": {"icone": "💪", "titulo": "Desafios", "classe": "desafios"},
            "geral": {"icone": "💬", "titulo": "Geral", "classe": "geral"},
        }
        
        # Exibir em grid de 2 colunas
        cols = st.columns(2)
        
        for i, comentario in enumerate(resultado.comentarios):
            tipo = comentario.aplicacao_pratica or "geral"
            config = config_tipos.get(tipo, config_tipos["geral"])
            
            with cols[i % 2]:
                st.markdown(f"""
                <div class="comment-card">
                    <span class="comment-badge badge-{config['classe']}">
                        {config['icone']} {config['titulo']}
                    </span>
                    <div class="comment-text">{comentario.comentario}</div>
                </div>
                """, unsafe_allow_html=True)
                
                with st.expander("📋 Copiar"):
                    st.code(comentario.comentario, language=None)
    else:
        st.error(f"Erro: {resultado.erro}")

# Footer
st.markdown("---")
st.caption("💎 Reuniao do Meio de Semana • Nossa Vida e Ministerio Cristao")
