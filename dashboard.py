import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# Configuracao da pagina
st.set_page_config(
    page_title="Dashboard Socioeconomico",
    page_icon="📊",
    layout="wide"
)

# Carregar dados
@st.cache_data
def carregar_dados():
    df = pd.read_excel('dados_processados.xlsx')
    return df

df = carregar_dados()

# CSS customizado para melhorar visual
st.markdown("""
<style>
    .big-metric {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
    }
    .critical-text {
        color: #e74c3c;
        font-weight: bold;
        font-size: 1.2rem;
    }
    .success-text {
        color: #27ae60;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# SIDEBAR
st.sidebar.title("Filtros")
zona_selecionada = st.sidebar.multiselect(
    "Selecione a(s) Zona(s):",
    options=df['Zona'].unique(),
    default=df['Zona'].unique()
)

df_filtrado = df[df['Zona'].isin(zona_selecionada)]
st.sidebar.markdown(f"**{len(df_filtrado)} registros** selecionados")

# HEADER
st.title("Dashboard de Analise Socioeconomica e Infraestrutura Urbana")
st.markdown("Analise completa com principais achados e recomendacoes estrategicas")
st.markdown("---")

# CRIAR ABAS
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Resumo Executivo",
    "Infraestrutura", 
    "Perfil Social",
    "Casos Criticos",
    "Recomendacoes"
])

# ======================== ABA 1: RESUMO EXECUTIVO ========================
with tab1:
    st.header("Resumo Executivo")
    
    # Metricas principais
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Total Residencias", len(df_filtrado))
    
    with col2:
        cobertura_esgoto = (df_filtrado['Tem coleta de esgoto?'] == 'Sim').mean() * 100
        st.metric("Cobertura Esgoto", f"{cobertura_esgoto:.1f}%", 
                  delta=f"-{93.1-cobertura_esgoto:.1f}% vs meta", 
                  delta_color="inverse")
    
    with col3:
        sem_banheiro = (df_filtrado['num_banheiros'] == 0).sum()
        st.metric("SEM Banheiro", sem_banheiro, 
                  delta="EMERGENCIAL" if sem_banheiro > 0 else "OK",
                  delta_color="inverse")
    
    with col4:
        pobreza = len(df_filtrado[df_filtrado['Somando os recebimentos de todas as pessoas da residência, qual a renda total familiar?'].isin(['Até 1 salário mínimo', 'Até meio salário mínimo'])])
        st.metric("Em Situacao de Pobreza", pobreza,
                  delta=f"{pobreza/len(df_filtrado)*100:.1f}%")
    
    with col5:
        vuln_media = df_filtrado['vulnerabilidade'].mean()
        st.metric("Vulnerabilidade Media", f"{vuln_media:.2f}/18")
    
    st.markdown("---")
    
    # Principais Achados
    st.subheader("Principais Achados")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### PROBLEMAS CRÍTICOS IDENTIFICADOS")
        
        st.markdown(f"""
        - Cobertura de esgoto CRITICA: apenas **{(df_filtrado['Tem coleta de esgoto?'] == 'Sim').mean()*100:.1f}%**
        - Zona Norte com deficit grave de água: **{(df[df['Zona']=='Zona Norte']['Tem água encanada?'] == 'Sim').mean()*100:.1f}%**
        - **{(df_filtrado['num_banheiros'] == 0).sum()} residencias** sem banheiro (EMERGENCIAL)
        - **{(df_filtrado['Escolaridade'].str.contains('afalbetizado', case=False, na=False)).sum()} pessoas** não alfabetizadas
        - **{len(df_filtrado[df_filtrado['Somando os recebimentos de todas as pessoas da residência, qual a renda total familiar?'].isin(['Até 1 salário mínimo', 'Até meio salário mínimo'])])} familias ({len(df_filtrado[df_filtrado['Somando os recebimentos de todas as pessoas da residência, qual a renda total familiar?'].isin(['Até 1 salário mínimo', 'Até meio salário mínimo'])])/len(df_filtrado)*100:.1f}%)** em situacao de pobreza
        """)
    
    with col2:
        st.markdown("#### PONTOS POSITIVOS")
        
        st.markdown(f"""
        - Energia regularizada: **100%** de cobertura
        - Coleta de lixo: **{(df_filtrado['Tem coleta de lixo?'] == 'Sim').mean()*100:.1f}%**
        - **{(df_filtrado['Qual a sua ocupação'] == 'Trabalhando').sum()} pessoas ({(df_filtrado['Qual a sua ocupação'] == 'Trabalhando').sum()/len(df_filtrado)*100:.1f}%)** trabalhando
        - Alta adesao ao Auxilio Brasil: **{(df_filtrado['Você recebe auxílio Brasil (Antigo Bolsa Família)?'] == 'Sim').mean()*100:.1f}%**
        - Maioria (41.4%) tem Ensino Medio Completo
        """)
    
    st.markdown("---")
    
    # Graficos lado a lado
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Ranking de Prioridade por Zona")
        
        ranking = df_filtrado.groupby('Zona').agg({
            'vulnerabilidade': 'mean',
            'indice_saneamento': 'mean'
        }).round(2)
        
        ranking['Score'] = (
            ranking['vulnerabilidade'] * 1.5 +
            (10 - ranking['indice_saneamento']) * 1.0
        ).round(2)
        
        ranking = ranking.sort_values('Score', ascending=False)
        
        fig, ax = plt.subplots(figsize=(8, 5))
        cores = ['#e74c3c', '#f39c12', '#3498db', '#27ae60'][:len(ranking)]
        bars = ax.barh(ranking.index, ranking['Score'], color=cores, edgecolor='black')
        
        for i, (idx, val) in enumerate(ranking['Score'].items()):
            ax.text(val + 0.3, i, f'{val:.2f}', va='center', fontweight='bold')
        
        ax.set_xlabel('Score de Prioridade', fontweight='bold')
        ax.set_title('Zonas Prioritarias (maior = mais urgente)', fontweight='bold')
        ax.grid(axis='x', alpha=0.3)
        plt.tight_layout()
        st.pyplot(fig)
    
    with col2:
        st.subheader("Top 5 Bairros Mais Criticos")
        
        bairros_top5 = df_filtrado.groupby('Endereço (BAIRRO)').agg({
            'vulnerabilidade': 'mean',
            'indice_saneamento': 'mean'
        }).round(2)
        
        bairros_top5['Score'] = (
            bairros_top5['vulnerabilidade'] * 2 +
            (10 - bairros_top5['indice_saneamento'])
        ).round(2)
        
        bairros_top5 = bairros_top5.nlargest(5, 'Score').sort_values('Score', ascending=True)
        
        fig, ax = plt.subplots(figsize=(8, 5))
        cores = plt.cm.Reds(bairros_top5['Score'] / bairros_top5['Score'].max())
        ax.barh(range(len(bairros_top5)), bairros_top5['Score'], 
                color=cores, edgecolor='black')
        ax.set_yticks(range(len(bairros_top5)))
        ax.set_yticklabels(bairros_top5.index, fontsize=9)
        ax.set_xlabel('Score Critico', fontweight='bold')
        ax.set_title('Bairros que precisam de intervencao urgente', fontweight='bold')
        ax.grid(axis='x', alpha=0.3)
        plt.tight_layout()
        st.pyplot(fig)

# ======================== ABA 2: INFRAESTRUTURA ========================
with tab2:
    st.header("Analise de Infraestrutura")
    
    # Grafico principal
    st.subheader("Cobertura de Servicos Basicos")
    
    servicos = {
        'Agua\nEncanada': (df_filtrado['Tem água encanada?'] == 'Sim').mean() * 100,
        'Coleta de\nEsgoto': (df_filtrado['Tem coleta de esgoto?'] == 'Sim').mean() * 100,
        'Coleta de\nLixo': (df_filtrado['Tem coleta de lixo?'] == 'Sim').mean() * 100,
        'Energia\nRegularizada': (df_filtrado['Tem energia elétrica regularizada?'] == 'Sim').mean() * 100
    }
    
    fig, ax = plt.subplots(figsize=(12, 6))
    cores = ['#e74c3c', '#c0392b', '#27ae60', '#2ecc71']
    bars = ax.bar(servicos.keys(), servicos.values(), color=cores, 
                   edgecolor='black', linewidth=1.5, alpha=0.8)
    
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + 1.5,
                f'{height:.1f}%', ha='center', va='bottom', 
                fontweight='bold', fontsize=14)
    
    ax.axhline(y=100, color='gray', linestyle='--', linewidth=2, alpha=0.7, label='Meta: 100%')
    ax.set_ylabel('Cobertura (%)', fontsize=14, fontweight='bold')
    ax.set_title('Cobertura de Servicos Basicos de Infraestrutura', 
                 fontsize=16, fontweight='bold', pad=20)
    ax.set_ylim(0, 110)
    ax.legend(fontsize=12)
    ax.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    st.pyplot(fig)
    
    st.markdown("---")
    
    # Comparacao por zona
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Cobertura de Agua por Zona")
        
        zonas = df_filtrado['Zona'].unique()
        agua_zona = [(df_filtrado[df_filtrado['Zona']==z]['Tem água encanada?'] == 'Sim').mean()*100 for z in zonas]
        
        fig, ax = plt.subplots(figsize=(8, 6))
        cores_agua = ['#e74c3c' if x < 50 else '#f39c12' if x < 80 else '#27ae60' for x in agua_zona]
        bars = ax.bar(zonas, agua_zona, color=cores_agua, edgecolor='black', linewidth=1.5)
        
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 2,
                    f'{height:.1f}%', ha='center', va='bottom', fontweight='bold')
        
        ax.axhline(y=100, color='gray', linestyle='--', alpha=0.5)
        ax.set_ylabel('Cobertura (%)', fontweight='bold')
        ax.set_title('Agua Encanada por Zona', fontweight='bold', pad=15)
        ax.set_ylim(0, 110)
        ax.grid(axis='y', alpha=0.3)
        plt.tight_layout()
        st.pyplot(fig)
    
    with col2:
        st.subheader("Cobertura de Esgoto por Zona")
        
        esgoto_zona = [(df_filtrado[df_filtrado['Zona']==z]['Tem coleta de esgoto?'] == 'Sim').mean()*100 for z in zonas]
        
        fig, ax = plt.subplots(figsize=(8, 6))
        cores_esgoto = ['#e74c3c' if x < 50 else '#f39c12' if x < 80 else '#27ae60' for x in esgoto_zona]
        bars = ax.bar(zonas, esgoto_zona, color=cores_esgoto, edgecolor='black', linewidth=1.5)
        
        for bar in bars:
            height = bar.get_height()
            if height > 0:
                ax.text(bar.get_x() + bar.get_width()/2., height + 2,
                        f'{height:.1f}%', ha='center', va='bottom', fontweight='bold')
        
        ax.axhline(y=100, color='gray', linestyle='--', alpha=0.5)
        ax.set_ylabel('Cobertura (%)', fontweight='bold')
        ax.set_title('Coleta de Esgoto por Zona', fontweight='bold', pad=15)
        ax.set_ylim(0, 110)
        ax.grid(axis='y', alpha=0.3)
        plt.tight_layout()
        st.pyplot(fig)
    
    st.markdown("---")
    
    # Indices de saneamento
    st.subheader("Indice de Saneamento por Faixa")
    
    faixas_san = df_filtrado['faixa_saneamento'].value_counts()
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        fig, ax = plt.subplots(figsize=(10, 5))
        cores_faixa = ['#e74c3c', '#f39c12', '#27ae60']
        bars = ax.bar(faixas_san.index, faixas_san.values, color=cores_faixa, 
                       edgecolor='black', linewidth=1.5)
        
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 0.2,
                    f'{int(height)} ({height/len(df_filtrado)*100:.1f}%)', 
                    ha='center', va='bottom', fontweight='bold')
        
        ax.set_ylabel('Numero de Residencias', fontweight='bold')
        ax.set_title('Distribuicao por Faixa de Saneamento', fontweight='bold', pad=15)
        ax.grid(axis='y', alpha=0.3)
        plt.tight_layout()
        st.pyplot(fig)
    
    with col2:
        st.markdown("### Interpretacao")
        st.markdown(f"""
        **Baixo (0-3):** {faixas_san.get('Baixo (0-3)', 0)} residencias  
        **Medio (3-6):** {faixas_san.get('Medio (3-6)', 0)} residencias  
        **Alto (6-10):** {faixas_san.get('Alto (6-10)', 0)} residencias
        
        **Media geral:** {df_filtrado['indice_saneamento'].mean():.2f}/10
        """)

# ======================== ABA 3: PERFIL SOCIAL ========================
with tab3:
    st.header("Perfil Socioeconomico da Populacao")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Distribuicao de Escolaridade")
        
        escolaridade = df_filtrado['Escolaridade'].value_counts()
        
        fig, ax = plt.subplots(figsize=(9, 9))
        cores_esc = ['#27ae60', '#e74c3c', '#f39c12', '#f39c12', '#3498db', '#3498db']
        wedges, texts, autotexts = ax.pie(escolaridade.values, labels=escolaridade.index,
                                            autopct='%1.1f%%', startangle=90, colors=cores_esc)
        
        for text in texts:
            text.set_fontsize(10)
            text.set_fontweight('bold')
        
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontsize(11)
            autotext.set_fontweight('bold')
        
        ax.set_title('Nivel de Escolaridade', fontsize=14, fontweight='bold', pad=20)
        plt.tight_layout()
        st.pyplot(fig)
    
    with col2:
        st.subheader("Distribuicao de Renda Familiar")
        
        renda = df_filtrado['Somando os recebimentos de todas as pessoas da residência, qual a renda total familiar?'].value_counts()
        
        fig, ax = plt.subplots(figsize=(9, 6))
        cores_renda = ['#3498db', '#e74c3c', '#c0392b']
        bars = ax.barh(renda.index, renda.values, color=cores_renda, edgecolor='black', linewidth=1.5)
        
        for i, (idx, val) in enumerate(renda.items()):
            percentual = val / len(df_filtrado) * 100
            ax.text(val + 0.3, i, f'{val} ({percentual:.1f}%)', 
                    va='center', fontweight='bold', fontsize=11)
        
        ax.set_xlabel('Numero de Familias', fontsize=12, fontweight='bold')
        ax.set_title('Faixas de Renda', fontsize=14, fontweight='bold', pad=20)
        ax.set_xlim(0, max(renda.values) + 3)
        ax.grid(axis='x', alpha=0.3)
        plt.tight_layout()
        st.pyplot(fig)
    
    st.markdown("---")
    
    # Ocupacao e beneficios
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Situacao Ocupacional")
        
        ocupacao = df_filtrado['Qual a sua ocupação'].value_counts()
        
        fig, ax = plt.subplots(figsize=(9, 5))
        cores_ocup = ['#27ae60', '#e74c3c', '#3498db', '#95a5a6']
        bars = ax.bar(range(len(ocupacao)), ocupacao.values, color=cores_ocup, 
                       edgecolor='black', linewidth=1.5)
        
        ax.set_xticks(range(len(ocupacao)))
        ax.set_xticklabels(ocupacao.index, rotation=45, ha='right')
        
        for i, val in enumerate(ocupacao.values):
            ax.text(i, val + 0.3, f'{val}\n({val/len(df_filtrado)*100:.1f}%)', 
                    ha='center', fontweight='bold')
        
        ax.set_ylabel('Quantidade', fontweight='bold')
        ax.set_title('Distribuicao por Ocupacao', fontweight='bold', pad=15)
        ax.grid(axis='y', alpha=0.3)
        plt.tight_layout()
        st.pyplot(fig)
    
    with col2:
        st.subheader("Acesso a Beneficios e Tarifas Sociais")
        
        beneficios = {
            'Auxilio\nBrasil': (df_filtrado['Você recebe auxílio Brasil (Antigo Bolsa Família)?'] == 'Sim').mean() * 100,
            'Auxilio\nPandemia': (df_filtrado['Você recebeu auxílio do governo durante a pandemia?'] == 'Sim').mean() * 100,
            'Tarifa Social\nAgua': (df_filtrado['Você possui tarifa social de água?'] == 'Sim').mean() * 100,
            'Tarifa Social\nEnergia': (df_filtrado['Você possui tarifa social de energia?'] == 'Sim').mean() * 100
        }
        
        fig, ax = plt.subplots(figsize=(9, 5))
        cores_benef = ['#27ae60', '#3498db', '#f39c12', '#e67e22']
        bars = ax.bar(beneficios.keys(), beneficios.values(), color=cores_benef,
                       edgecolor='black', linewidth=1.5)
        
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 2,
                    f'{height:.1f}%', ha='center', va='bottom', fontweight='bold')
        
        ax.set_ylabel('Cobertura (%)', fontweight='bold')
        ax.set_title('Beneficios Sociais e Tarifas', fontweight='bold', pad=15)
        ax.set_ylim(0, 100)
        ax.grid(axis='y', alpha=0.3)
        plt.tight_layout()
        st.pyplot(fig)

# ======================== ABA 4: CASOS CRITICOS ========================
with tab4:
    st.header("Casos Criticos para Intervencao Prioritaria")
    
    # Casos emergenciais
    st.subheader("1. CASOS EMERGENCIAIS: Residencias SEM Banheiro")
    
    casos_sem_banheiro = df_filtrado[df_filtrado['num_banheiros'] == 0]
    
    if len(casos_sem_banheiro) > 0:
        st.markdown(f"**Total: {len(casos_sem_banheiro)} residencias (PRIORIDADE MAXIMA)**")
        
        for idx, row in casos_sem_banheiro.iterrows():
            with st.expander(f"Caso {idx+1}: {row['Endereço (BAIRRO)']} - {row['Zona']}"):
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.markdown("**Infraestrutura:**")
                    st.markdown(f"- Agua: {row['Tem água encanada?']}")
                    st.markdown(f"- Esgoto: {row['Tem coleta de esgoto?']}")
                    st.markdown(f"- Banheiros: {row['num_banheiros']}")
                
                with col2:
                    st.markdown("**Perfil Social:**")
                    st.markdown(f"- Escolaridade: {row['Escolaridade']}")
                    st.markdown(f"- Ocupacao: {row['Qual a sua ocupação']}")
                
                with col3:
                    st.markdown("**Indices:**")
                    st.markdown(f"- Vulnerabilidade: {row['vulnerabilidade']}/18")
                    st.markdown(f"- Saneamento: {row['indice_saneamento']:.2f}/10")
    else:
        st.success("Nenhum caso emergencial encontrado nas zonas selecionadas")
    
    st.markdown("---")
    
    # Alta vulnerabilidade
    st.subheader("2. CASOS DE ALTA VULNERABILIDADE (Score 7+)")
    
    casos_alta_vuln = df_filtrado[df_filtrado['vulnerabilidade'] >= 7]
    
    if len(casos_alta_vuln) > 0:
        st.markdown(f"**Total: {len(casos_alta_vuln)} residencias**")
        
        st.dataframe(
            casos_alta_vuln[['Zona', 'Endereço (BAIRRO)', 'vulnerabilidade', 
                             'indice_saneamento', 'num_banheiros', 'Escolaridade']].sort_values('vulnerabilidade', ascending=False),
            use_container_width=True
        )
    else:
        st.success("Nenhum caso de alta vulnerabilidade nas zonas selecionadas")
    
    st.markdown("---")
    
    # Deficit de agua
    st.subheader("3. DEFICIT DE AGUA: Residencias SEM Agua Encanada")
    
    casos_sem_agua = df_filtrado[df_filtrado['Tem água encanada?'] == 'Não']
    
    if len(casos_sem_agua) > 0:
        st.markdown(f"**Total: {len(casos_sem_agua)} residencias ({len(casos_sem_agua)/len(df_filtrado)*100:.1f}%)**")
        
        dist_agua = casos_sem_agua['Zona'].value_counts()
        
        fig, ax = plt.subplots(figsize=(10, 5))
        bars = ax.bar(dist_agua.index, dist_agua.values, color='#e74c3c', 
                       edgecolor='black', linewidth=1.5)
        
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 0.2,
                    f'{int(height)}', ha='center', va='bottom', fontweight='bold', fontsize=12)
        
        ax.set_ylabel('Numero de Residencias', fontweight='bold')
        ax.set_title('Distribuicao do Deficit de Agua por Zona', fontweight='bold', pad=15)
        ax.grid(axis='y', alpha=0.3)
        plt.tight_layout()
        st.pyplot(fig)
    else:
        st.success("Todas as residencias tem agua encanada nas zonas selecionadas")
    
    st.markdown("---")
    
    # Resumo multiplos fatores
    st.subheader("4. RESUMO: Casos com Multiplos Fatores Criticos")
    
    casos_prioritarios = df_filtrado[
        (df_filtrado['vulnerabilidade'] >= 7) | 
        (df_filtrado['num_banheiros'] == 0) | 
        (df_filtrado['Tem água encanada?'] == 'Não')
    ]
    
    st.markdown(f"**Total de casos prioritarios: {len(casos_prioritarios)} ({len(casos_prioritarios)/len(df_filtrado)*100:.1f}%)**")
    
    col1, col2 = st.columns(2)
    
    with col1:
        dist_prior = casos_prioritarios['Zona'].value_counts()
        
        fig, ax = plt.subplots(figsize=(8, 5))
        bars = ax.bar(dist_prior.index, dist_prior.values, color='#e74c3c',
                       edgecolor='black', linewidth=1.5)
        
        for i, (zona, val) in enumerate(dist_prior.items()):
            total_zona = len(df_filtrado[df_filtrado['Zona'] == zona])
            perc = val/total_zona*100 if total_zona > 0 else 0
            ax.text(i, val + 0.2, f'{int(val)}\n({perc:.1f}%)', 
                    ha='center', fontweight='bold')
        
        ax.set_ylabel('Casos Prioritarios', fontweight='bold')
        ax.set_title('Casos Criticos por Zona', fontweight='bold', pad=15)
        ax.grid(axis='y', alpha=0.3)
        plt.tight_layout()
        st.pyplot(fig)
    
    with col2:
        st.markdown("### Requer Acao Imediata")
        for zona in casos_prioritarios['Zona'].unique():
            qtd = len(casos_prioritarios[casos_prioritarios['Zona'] == zona])
            total = len(df_filtrado[df_filtrado['Zona'] == zona])
            st.markdown(f"**{zona}:** {qtd}/{total} ({qtd/total*100:.1f}%)")

# ======================== ABA 5: RECOMENDACOES ========================
with tab5:
    st.header("Recomendacoes Estrategicas")
    
    st.markdown("""
    Com base na analise completa dos dados, seguem as recomendacoes priorizadas por ordem de urgencia.
    """)
    
    st.markdown("---")
    
    # EIXO 1
    st.subheader("EIXO 1 - INTERVENCOES EMERGENCIAIS")
    st.markdown("**Objetivo:** Eliminar situacoes de risco imediato a saude e dignidade humana")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown(f"""
        **1.1 Construcao de Modulos Sanitarios**
        - **Publico-alvo:** {(df['num_banheiros'] == 0).sum()} residencias sem banheiro
        - **Localizacao prioritaria:** {', '.join(df[df['num_banheiros']==0]['Endereço (BAIRRO)'].unique())}
        - **Justificativa:** Situacao emergencial que viola dignidade humana
        
        **1.2 Sistema de Abastecimento de Agua**
        - **Publico-alvo:** Zona Norte ({(df[df['Zona']=='Zona Norte']['Tem água encanada?'] == 'Não').sum()} residencias sem agua)
        - **Solucao:** Expandir rede de agua encanada
        - **Justificativa:** Agua e direito basico fundamental
        """)
    
    with col2:
        st.markdown("### Impacto Esperado")
        st.markdown(f"""
        - **Banheiros:** Eliminar deficit de {(df['num_banheiros'] == 0).sum()} casos
        - **Agua:** Elevar cobertura de 33.3% para 100% na Zona Norte
        - **Beneficiados:** {(df['num_banheiros'] == 0).sum() + (df[df['Zona']=='Zona Norte']['Tem água encanada?'] == 'Não').sum()} familias
        """)
    
    st.markdown("---")
    
    # EIXO 2
    st.subheader("EIXO 2 - INFRAESTRUTURA DE REDE")
    st.markdown("**Objetivo:** Expandir redes de agua e esgoto para cobertura universal")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown(f"""
        **2.1 Expansao da Rede de Agua Encanada**
        - **Prioridade 1:** Zona Norte (cobertura atual: {(df[df['Zona']=='Zona Norte']['Tem água encanada?'] == 'Sim').mean()*100:.1f}%)
        - **Prioridade 2:** Zona Sul (cobertura atual: {(df[df['Zona']=='Zona Sul']['Tem água encanada?'] == 'Sim').mean()*100:.1f}%)
        - **Meta:** Atingir 100% de cobertura
        - **Beneficiados:** {(df['Tem água encanada?'] == 'Não').sum()} residencias
        
        **2.2 Implantacao de Sistema de Esgotamento Sanitario**
        - **Situacao atual:** Apenas {(df['Tem coleta de esgoto?'] == 'Sim').mean()*100:.1f}% de cobertura (CRITICO)
        - **Meta:** Expansao significativa da rede de esgoto
        - **Justificativa:** Prevencao de doencas e protecao ambiental
        - **Beneficiados:** {(df['Tem coleta de esgoto?'] == 'Não').sum()} residencias sem cobertura
        """)
    
    with col2:
        st.markdown("### Metas de Cobertura")
        
        fig, ax = plt.subplots(figsize=(6, 4))
        servicos = ['Agua', 'Esgoto']
        atual = [65.5, 6.9]
        meta = [100, 80]
        
        x = np.arange(len(servicos))
        width = 0.35
        
        ax.bar(x - width/2, atual, width, label='Atual', color='#e74c3c')
        ax.bar(x + width/2, meta, width, label='Meta', color='#27ae60')
        
        ax.set_ylabel('%', fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels(servicos)
        ax.legend()
        ax.set_ylim(0, 110)
        plt.tight_layout()
        st.pyplot(fig)
    
    st.markdown("---")
    
    # EIXO 3
    st.subheader("EIXO 3 - DESENVOLVIMENTO SOCIOECONOMICO")
    st.markdown("**Objetivo:** Fortalecer capacidades e promover desenvolvimento social")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(f"""
        **3.1 Programa de Alfabetizacao de Adultos**
        - **Publico:** {(df['Escolaridade'].str.contains('afalbetizado', case=False, na=False)).sum()} pessoas nao alfabetizadas ({(df['Escolaridade'].str.contains('afalbetizado', case=False, na=False)).sum()/len(df)*100:.1f}%)
        - **Parceria:** Secretaria de Educacao
        - **Justificativa:** Inclusao social e acesso a oportunidades
        
        **3.2 Capacitacao Profissional e Geracao de Renda**
        - **Publico:** {(df['Qual a sua ocupação'] == 'Desempregado').sum()} desempregados ({(df['Qual a sua ocupação'] == 'Desempregado').sum()/len(df)*100:.1f}%)
        - **Foco:** Cursos profissionalizantes em construcao civil, manutencao predial
        - **Justificativa:** Reducao do desemprego e melhoria de renda
        """)
    
    with col2:
        st.markdown(f"""
        **3.3 Campanha de Adesao a Tarifas Sociais**
        - **Situacao:** Apenas {(df['Você possui tarifa social de água?'] == 'Sim').mean()*100:.1f}% tem tarifa social de agua
        - **Potencial:** {(df['Você recebe auxílio Brasil (Antigo Bolsa Família)?'] == 'Sim').sum()} familias elegiveis ({(df['Você recebe auxílio Brasil (Antigo Bolsa Família)?'] == 'Sim').mean()*100:.1f}%)
        - **Beneficio:** Reducao significativa nos custos com agua e energia
        - **Justificativa:** Muitas familias elegiveis nao conhecem o beneficio
        """)
    
    st.markdown("---")
    
    # RESUMO DAS ACOES
    st.subheader("RESUMO DAS ACOES PRIORITARIAS")
    
    acoes_resumo = pd.DataFrame({
        'Eixo': ['Emergencial', 'Emergencial', 'Infraestrutura', 'Infraestrutura', 
                 'Socioeconomico', 'Socioeconomico', 'Socioeconomico'],
        'Acao': [
            'Modulos Sanitarios',
            'Agua Emergencial Zona Norte',
            'Expansao Rede Agua',
            'Sistema Esgoto',
            'Alfabetizacao',
            'Capacitacao',
            'Tarifas Sociais'
        ],
        'Beneficiados': [
            f"{(df['num_banheiros'] == 0).sum()} familias",
            f"{(df[df['Zona']=='Zona Norte']['Tem água encanada?'] == 'Não').sum()} familias",
            f"{(df['Tem água encanada?'] == 'Não').sum()} familias",
            f"{(df['Tem coleta de esgoto?'] == 'Não').sum()} familias",
            f"{(df['Escolaridade'].str.contains('afalbetizado', case=False, na=False)).sum()} pessoas",
            f"{(df['Qual a sua ocupação'] == 'Desempregado').sum()} pessoas",
            f"{(df['Você recebe auxílio Brasil (Antigo Bolsa Família)?'] == 'Sim').sum()} familias potenciais"
        ],
        'Prioridade': ['MAXIMA', 'MAXIMA', 'ALTA', 'ALTA', 'MEDIA', 'MEDIA', 'MEDIA']
    })
    
    # Colorir por prioridade
    def colorir_prioridade(val):
        if val == 'MAXIMA':
            return 'background-color: #e74c3c; color: white; font-weight: bold'
        elif val == 'ALTA':
            return 'background-color: #f39c12; color: white; font-weight: bold'
        else:
            return 'background-color: #3498db; color: white; font-weight: bold'
    
    st.dataframe(
        acoes_resumo.style.applymap(colorir_prioridade, subset=['Prioridade']),
        use_container_width=True,
        height=300
    )
    
    st.markdown("---")
    
    # PROXIMOS PASSOS
    st.subheader("PROXIMOS PASSOS RECOMENDADOS")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("### 1. PLANEJAMENTO")
        st.markdown("""
        - Elaborar projetos tecnicos detalhados
        - Levantar orcamentos especificos
        - Definir cronograma executivo
        - Identificar fontes de financiamento
        """)
    
    with col2:
        st.markdown("### 2. MOBILIZACAO")
        st.markdown("""
        - Reunioes com comunidade
        - Parcerias com associacoes locais
        - Cadastramento de beneficiarios
        - Campanhas de conscientizacao
        """)
    
    with col3:
        st.markdown("### 3. MONITORAMENTO")
        st.markdown("""
        - Definir indicadores de progresso
        - Criar sistema de acompanhamento
        - Avaliaçõs periódicas
        - Ajustes conforme necessário
        """)

# FOOTER
st.markdown("---")
st.caption("Dashboard desenvolvido com Streamlit | Analise Socioeconomica e Infraestrutura Urbana | Dados baseados em 29 entrevistas")

