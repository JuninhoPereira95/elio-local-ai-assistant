
import streamlit as st
from perfis import perfis
from base_conhecimento import construir_base_conhecimento
from busca import buscar_trechos
from respostas import eh_pergunta_definicao
from respostas import obter_resposta_direta
from ollama import enviar_mensagem

# Configurações da página
st.set_page_config(
    page_title="Assistente Local",
    page_icon="🤖",
    layout="wide"
)

# Define o tema inicial da interface
if "tema" not in st.session_state:
    st.session_state.tema = "dark"


# Carrega a base de conhecimento e mantém o resultado em cache
@st.cache_resource
def carregar_base():

    return construir_base_conhecimento()

# Carrega a base de conhecimento
with st.spinner("Carregando base de conhecimento..."):

    base = carregar_base()

# Define as cores do fundo principal de acordo com o tema
cores_fundo = {
    "dark": "#161B24",
    "white": "#FFFFFF",
    "sand": "#F4EBDD"
}

cor_fundo = cores_fundo[st.session_state.tema]

# Define as cores das fontes de acordo com o tema
cores_texto = {
    "dark": "#F3F4F6",
    "white": "#1F2937",
    "sand": "#4A4035"
}

cor_texto = cores_texto[st.session_state.tema]

# Define as cores dos widgets de acordo com o tema
cores_widgets = {
    "dark": "#263447",
    "white": "#E5E7EB",
    "sand": "#DCC8AA"
}

cor_widget = cores_widgets[st.session_state.tema]

# Define as cores da área de digitação
cores_chat_input = {
    "dark": "#1E2938",
    "white": "#F1F3F5",
    "sand": "#E8DDCB"
}
cor_chat_input = cores_chat_input[st.session_state.tema]

# Define as cores da borda da área de digitação
cores_borda_chat_input = {
    "dark": "#3D4B5E",
    "white": "#CBD5E1",
    "sand": "#CDBB9F"
}
cor_borda_chat_input = cores_borda_chat_input[st.session_state.tema]

# Personalização visual da barra lateral
st.markdown(
    """
    <style>

        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Poppins:wght@500;600;700&display=swap');

        /* Reduz o espaço superior da barra lateral */
        [data-testid="stSidebar"] .block-container {
            padding-top: 0.3rem;
        }

        /* Reduz o espaço reservado no cabeçalho da sidebar */
        [data-testid="stSidebarHeader"] {
            min-height: 0;
            height: 0;
            padding: 0;
        }

        /* Reposiciona o botão de recolher a sidebar */
        [data-testid="stSidebarCollapseButton"] {
            transform: translateY(12px) !important;
            z-index: 999 !important;
        }

        /* Cores da prévia Dark */
        .theme-preview.dark div:nth-child(1) { background: #161B24; }
        .theme-preview.dark div:nth-child(2) { background: #263447; }
        .theme-preview.dark div:nth-child(3) { background: #3D566E; }
        .theme-preview.dark div:nth-child(4) { background: #70B8D4; }

        /* Cores da prévia White */
        .theme-preview.white div:nth-child(1) { background: #FFFFFF; }
        .theme-preview.white div:nth-child(2) { background: #E5E7EB; }
        .theme-preview.white div:nth-child(3) { background: #CBD5E1; }
        .theme-preview.white div:nth-child(4) { background: #64748B; }

        /* Cores da prévia Sand */
        .theme-preview.sand div:nth-child(1) { background: #F4EBDD; }
        .theme-preview.sand div:nth-child(2) { background: #DCC8AA; }
        .theme-preview.sand div:nth-child(3) { background: #A68A64; }
        .theme-preview.sand div:nth-child(4) { background: #6F604D; }


        /* Organização dos botões de tema */
        [data-testid="stSidebar"] [class*="st-key-tema_"] button {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            gap: 5px;
            height: 76px;
            padding: 5px;
        }

        /* Quadrado Dark */
        .st-key-tema_dark button::before {
            content: "";
            display: block;
            width: 42px;
            height: 42px;
            border-radius: 7px;
            background:
                linear-gradient(to right, #161B24 50%, #263447 50%) top / 100% 50% no-repeat,
                linear-gradient(to right, #3D566E 50%, #70B8D4 50%) bottom / 100% 50% no-repeat;
        }

        /* Quadrado White */
        .st-key-tema_white button::before {
            content: "";
            display: block;
            width: 42px;
            height: 42px;
            border-radius: 7px;
            background:
                linear-gradient(to right, #FFFFFF 50%, #E5E7EB 50%) top / 100% 50% no-repeat,
                linear-gradient(to right, #CBD5E1 50%, #64748B 50%) bottom / 100% 50% no-repeat;
        }

        /* Quadrado Sand */
        .st-key-tema_sand button::before {
            content: "";
            display: block;
            width: 42px;
            height: 42px;
            border-radius: 7px;
            background:
                linear-gradient(to right, #F4EBDD 50%, #DCC8AA 50%) top / 100% 50% no-repeat,
                linear-gradient(to right, #A68A64 50%, #6F604D 50%) bottom / 100% 50% no-repeat;
        }

        /* Destaque do tema selecionado */
        [data-testid="stSidebar"] [class*="st-key-tema_"] button[kind="primary"] {
            border: 2px solid #70B8D4 !important;
            background-color: rgba(112, 184, 212, 0.12) !important;
        }

        /* Prepara a barra lateral para organizar o conteúdo verticalmente */
        [data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
            gap: 0.5rem;
        }

        /* Permite que o conteúdo da sidebar ocupe a altura disponível */
        [data-testid="stSidebarUserContent"] {
            height: 100%;
            display: flex;
            flex-direction: column;
        }

        /* Transforma o contêiner interno em uma coluna flexível */
        [data-testid="stSidebarUserContent"] > div {
            height: 100%;
            display: flex;
            flex-direction: column;
        }

        /* Permite que o conteúdo ocupe o espaço disponível */
        [data-testid="stSidebarUserContent"] > div > [data-testid="stVerticalBlock"] {
            flex: 1;
        }

        /* Faz o bloco vertical ocupar o espaço disponível */
        [data-testid="stSidebarUserContent"] [data-testid="stVerticalBlock"] {
            flex-grow: 1;
        }

        /* Faz o elemento reservado ocupar o espaço restante */
        [data-testid="stSidebarUserContent"] .stElementContainer:has(.sidebar-spacer) {
            flex-grow: 1;
            display: flex;
            flex-direction: column;
        }

        /* Faz o espaço interno preencher o elemento */
        .sidebar-spacer {
            flex-grow: 1;
            min-height: 20px;
        }

        /* Identidade visual do Elio */
        .elio-titulo {
            font-family: 'Poppins', sans-serif !important;
            font-size: 1.5rem;
            font-weight: 600;
            line-height: 1.2;
        }

    </style>
    """,
    unsafe_allow_html=True
)


# Personalização visual dinâmica da interface
st.markdown(
    f"""
    <style>

        /* Fundos principais */
        [data-testid="stApp"],
        [data-testid="stAppViewContainer"],
        [data-testid="stMainBlockContainer"],
        [data-testid="stHeader"],
        [data-testid="stSidebar"] > div:first-child {{
            background-color: {cor_fundo} !important;
        }}

        /* Fonte padrão da interface */
        .stApp,
        .stApp input,
        .stApp textarea,
        .stApp button,
        .stApp select {{
            font-family: 'Inter', sans-serif !important;
        }}

        /* Cores dos textos */
        .stApp,
        .stApp p,
        .stApp label,
        .stApp span,
        .stApp div,
        .stApp h1,
        .stApp h2,
        .stApp h3,
        .stApp li,
        .stApp [data-testid="stMarkdown"] {{
            color: {cor_texto} !important;
        }}

        /* Seletor de perfil */
        [data-testid="stSidebar"] input[role="combobox"] {{
            background-color: {cor_widget} !important;
            color: {cor_texto} !important;
            -webkit-text-fill-color: {cor_texto} !important;
        }}

        [data-testid="stSidebar"] input[role="combobox"]::placeholder {{
            color: {cor_texto} !important;
        }}

        [data-testid="stSidebar"] button[aria-label="Open"] {{
            background-color: {cor_widget} !important;
            color: {cor_texto} !important;
        }}

        [data-testid="stSidebar"] button[aria-label="Open"] svg {{
            fill: {cor_texto} !important;
        }}

        /* Botão de limpar conversa */
        [data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"]:has(p) {{
            background-color: {cor_widget} !important;
            color: {cor_texto} !important;
            border-color: {cor_widget} !important;
        }}

        [data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"]:has(p) p {{
            color: {cor_texto} !important;
        }}

        /* Botões de seleção de tema */
        [data-testid="stSidebar"] [class*="st-key-tema_"] button[kind="secondary"] {{
            background-color: {cor_widget} !important;
            color: {cor_texto} !important;
            border: 1px solid {cor_widget} !important;
        }}

        [data-testid="stSidebar"] [class*="st-key-tema_"] button[kind="secondary"]:hover {{
            border-color: #70B8D4 !important;
            background-color: {cor_widget} !important;
            transition: background-color 0.2s ease, border-color 0.2s ease;
        }}

        /* Área de digitação */
        [data-testid="stChatInput"] {{
            background-color: transparent !important;
            border: none !important;
            box-shadow: none !important;
        }}

        [data-testid="stChatInput"] > div {{
            background-color: {cor_chat_input} !important;
            border: 1px solid {cor_borda_chat_input} !important;
            border-radius: 12px !important;
            box-shadow: none !important;
        }}

        /* Campo de texto */
        [data-testid="stChatInputTextArea"] {{
            background-color: transparent !important;
            color: {cor_texto} !important;
            -webkit-text-fill-color: {cor_texto} !important;
            border: none !important;
            box-shadow: none !important;
        }}

        [data-testid="stChatInputTextArea"]::placeholder {{
            color: {cor_texto} !important;
            opacity: 0.65;
        }}

        /* Botão de envio */
        [data-testid="stChatInputSubmitButton"] {{
            background-color: {cor_widget} !important;
            color: {cor_texto} !important;
        }}

        [data-testid="stChatInputSubmitButton"] svg {{
            fill: {cor_texto} !important;
        }}

        /* Fundo da área ao redor da digitação */
        [data-testid="stBottomBlockContainer"] {{
            background-color: {cor_fundo} !important;
        }}

    </style>
    """,
    unsafe_allow_html=True
)

# Barra lateral
with st.sidebar:

    # Cabeçalho personalizado do Elio
    col_icone, col_titulo = st.columns([0.20, 0.80], vertical_alignment="center")

    with col_icone:
        st.image("images/elio_sparkle.png", width=40)

    with col_titulo:
        st.markdown(
            """
            <div class="elio-titulo">Elio</div>
            """,
            unsafe_allow_html=True
        )

    st.title("Configurações")

    # Opções disponíveis na interface
    opcoes_perfis = {
        "Geral": "geral",
        "Segurança da Informação": "seguranca",
        "Desenvolvimento de Jogos": "jogos"
    }


    # Seleção do perfil
    perfil_selecionado = st.selectbox(
        "Selecione o perfil:",
        list(opcoes_perfis.keys())
    )
    # Botão para limpar a conversa
    if st.button("Limpar conversa"):

        # Reinicia o histórico
        st.session_state.historico = [
            {
                "role": "assistant",
                "content": "Olá! Sou seu assistente local. Como posso ajudar?"
            }
        ]

        # Limpa os resultados da busca
        st.session_state.resultados_busca = []

        # Atualiza a interface
        st.rerun()

    # Espaço flexível entre as configurações e os temas
    st.markdown('<div class="sidebar-spacer"></div>', unsafe_allow_html=True)

    # Título da seção de temas
    st.markdown("**Temas**")
    
    col_dark, col_white, col_sand = st.columns(3)

    with col_dark:
        if st.button(
            "Dark",
            key="tema_dark",
            type="primary" if st.session_state.tema == "dark" else "secondary"
        ):
            st.session_state.tema = "dark"
            st.rerun()

    with col_white:
        if st.button(
            "White",
            key="tema_white",
            type="primary" if st.session_state.tema == "white" else "secondary"
        ):
            st.session_state.tema = "white"
            st.rerun()

    with col_sand:
        if st.button(
            "Sand",
            key="tema_sand",
            type="primary" if st.session_state.tema == "sand" else "secondary"
        ):
            st.session_state.tema = "sand"
            st.rerun()


    # Recupera as instruções do perfil selecionado
    instrucao_system = perfis[
        opcoes_perfis[perfil_selecionado]
    ]


# Área principal
st.title("Assistente Local")

st.caption("Seu assistente pessoal com inteligência artificial local.")

st.divider()



# Inicializa o histórico caso ainda não exista
if "historico" not in st.session_state:

    st.session_state.historico = [
        {
            "role": "assistant",
            "content": "Olá! Como posso ajudar você hoje?"
        }
    ]

# Inicializa os resultados da última busca
if "resultados_busca" not in st.session_state:

    st.session_state.resultados_busca = []


# Exibe as mensagens armazenadas no histórico
for mensagem in st.session_state.historico:

    # Define o avatar personalizado do Elio
    avatar = "images/elio_avatar.png" if mensagem["role"] == "assistant" else None

    with st.chat_message(mensagem["role"], avatar=avatar):

        # Exibe o conteúdo da mensagem
        st.write(mensagem["content"])

        # Verifica se a mensagem possui fontes associadas
        if mensagem.get("fontes"):

            with st.expander("Consultar fontes utilizadas"):

                # Percorre as fontes da resposta
                for fonte in mensagem["fontes"]:

                    st.markdown(f"**Documento:** {fonte['documento']}")

                    st.markdown(f"**Seção:** {fonte['titulo']}")

                    st.write(fonte["texto"])

                    st.divider()
    
# Campo para digitar uma nova pergunta
pergunta = st.chat_input("Digite sua pergunta...")


# Verifica se o usuário enviou uma mensagem
if pergunta:

    # Armazena a pergunta no histórico
    st.session_state.historico.append(
        {
            "role": "user",
            "content": pergunta
        }
    )

    # Verifica se o perfil selecionado é Segurança da Informação
    if perfil_selecionado == "Segurança da Informação":

        # Verifica se a pergunta é de definição
        if eh_pergunta_definicao(pergunta):

            resultados = buscar_trechos(
                pergunta,
                base,
                relevancia_hibrida_minima=0.30
            )

        else:

            resultados = buscar_trechos(pergunta, base)


        # Verifica se a busca encontrou informações relevantes
        if not resultados:

            mensagem = "Não encontrei informações suficientes na base de conhecimento."

        else:

            # Tenta obter uma resposta diretamente do documento
            resposta_direta = obter_resposta_direta(pergunta, resultados)

            if resposta_direta is not None:

                # Utiliza diretamente a definição recuperada
                mensagem = resposta_direta

            else:

                # Inicializa o contexto dos documentos
                contexto = ""

                # Percorre os trechos recuperados
                for resultado in resultados:

                    # Organiza a hierarquia da seção
                    hierarquia = " > ".join(
                        resultado["hierarquia"].values()
                    )

                    # Adiciona os dados ao contexto
                    contexto += f"""
    Documento: {resultado['documento']}

    Hierarquia: {hierarquia}

    Título: {resultado['titulo']}

    Conteúdo:
    {resultado['texto']}
    """

                # Envia a conversa, o perfil e o contexto ao Gemma
                with st.spinner("O assistente está pensando..."):

                    resposta_gemma = enviar_mensagem(
                        st.session_state.historico,
                        instrucao_system,
                        contexto
                    )

                # Verifica se a comunicação foi bem-sucedida
                if resposta_gemma is not None:

                    mensagem = resposta_gemma

                else:

                    mensagem = "Não foi possível obter uma resposta do assistente. Verifique se o Ollama está funcionando."

    else:

        # Outros perfis não utilizam a base RAG
        resultados = []

        # Envia a pergunta diretamente ao Gemma
        with st.spinner("O assistente está pensando..."):

            resposta_gemma = enviar_mensagem(
                st.session_state.historico,
                instrucao_system
            )

        # Verifica se a comunicação foi bem-sucedida
        if resposta_gemma is not None:

            mensagem = resposta_gemma

        else:

            mensagem = "Não foi possível obter uma resposta do assistente. Verifique se o Ollama está funcionando."


    # Armazena os resultados da busca
    st.session_state.resultados_busca = resultados

    # Inicializa a lista de fontes da resposta
    fontes = []

    # Percorre os resultados recuperados pelo RAG
    for resultado in resultados:

        # Armazena somente as informações necessárias
        fontes.append(
            {
                "documento": resultado["documento"],
                "titulo": resultado["titulo"],
                "texto": resultado["texto"]
            }
        )


    # Adiciona a resposta e suas fontes ao histórico
    st.session_state.historico.append(
        {
            "role": "assistant",
            "content": mensagem,
            "fontes": fontes
        }
    )

    # Atualiza a interface
    st.rerun()
