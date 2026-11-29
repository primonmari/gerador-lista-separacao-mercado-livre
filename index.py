
import io
import re
import pandas as pd

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse, Response


app = FastAPI(
    title="Gerador de Listas",
    description="Gerador de listas de separação do Mercado Livre"
)


# ============================================================
# 1. FORMATAR QUANTIDADE
# ============================================================

def formatar_quantidade(quantidade):

    if pd.isna(quantidade):
        return ""

    try:
        numero = float(quantidade)

        if numero.is_integer():
            return str(int(numero))

        return str(numero).rstrip("0").rstrip(".")

    except (ValueError, TypeError):
        return str(quantidade).strip()


# ============================================================
# 2. LER ARQUIVO EXCEL
# ============================================================

def ler_arquivo(conteudo, nome_arquivo):

    arquivo = io.BytesIO(conteudo)

    bruto = pd.read_excel(
        arquivo,
        header=None
    )

    linha_cabecalho = None

    for i in range(len(bruto)):

        valores = (
            bruto.iloc[i]
            .astype(str)
            .str.strip()
            .str.lower()
            .tolist()
        )

        encontrou_unidades = "unidades" in valores

        encontrou_titulo = "título do anúncio" in valores

        if encontrou_unidades and encontrou_titulo:

            linha_cabecalho = i
            break

    if linha_cabecalho is None:

        raise Exception(
            "Não encontrei as colunas "
            "'Unidades' e 'Título do anúncio'."
        )

    # Ler novamente com o cabeçalho correto

    arquivo.seek(0)

    df = pd.read_excel(
        arquivo,
        header=linha_cabecalho
    )

    df.columns = (
        df.columns
        .astype(str)
        .str.strip()
    )

    coluna_unidades = None
    coluna_titulo = None

    for coluna in df.columns:

        nome = str(coluna).strip().lower()

        if nome == "unidades":
            coluna_unidades = coluna

        if nome == "título do anúncio":
            coluna_titulo = coluna

    if coluna_unidades is None:
        raise Exception("Coluna 'Unidades' não encontrada.")

    if coluna_titulo is None:
        raise Exception("Coluna 'Título do anúncio' não encontrada.")

    # Criar lista

    lista = pd.DataFrame({

        "Quantidade": df[coluna_unidades],

        "Produto": df[coluna_titulo]

    })

    # Remover linhas sem produto

    lista = lista[
        lista["Produto"].notna()
    ]

    lista = lista[
        lista["Produto"]
        .astype(str)
        .str.strip() != ""
    ]

    # Nome do arquivo

    nome = re.sub(
        r"\s*\(\d+\)\s*$",
        "",
        nome_arquivo.rsplit(".", 1)[0]
    ).strip()

    return {
        "nome": nome,
        "quantidade": len(lista),
        "dados": lista
    }


# ============================================================
# 3. GERAR TEXTO FINAL
# ============================================================

def gerar_texto(todos_os_arquivos):

    texto_final = []

    for arquivo in todos_os_arquivos:

        texto_final.append(
            f"{arquivo['nome']} ({arquivo['quantidade']})"
        )

        texto_final.append("-" * 80)

        dados = arquivo["dados"]

        for _, linha in dados.iterrows():

            quantidade = formatar_quantidade(
                linha["Quantidade"]
            )

            produto = str(
                linha["Produto"]
            ).strip()

            texto_final.append(
                f"{quantidade}x - {produto}"
            )

        texto_final.append("")

    return "\n".join(texto_final)


# ============================================================
# 4. PÁGINA DO SITE
# ============================================================


@app.get("/", response_class=HTMLResponse)
async def inicio():

    return """
    <!DOCTYPE html>
    <html lang="pt-BR">

    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">

        <title>Gerador de Lista Separação Mercado Livre</title>

        <style>

            * {
                box-sizing: border-box;
            }

            body {
                margin: 0;
                padding: 30px 16px;
                background: #EBEBEB;
                color: #2D3277;
                font-family: Arial, sans-serif;
            }

            .container {
                max-width: 680px;
                margin: 50px auto;
            }

            h1 {
                font-size: 30px;
                line-height: 1.3;
                margin-bottom: 12px;
                color: #2D3277;
            }

            p {
                color: #666666;
                line-height: 1.6;
            }

            .card {
                background: #FFFFFF;
                border: 1px solid #E0E0E0;
                border-radius: 14px;
                padding: 28px;
                margin-top: 30px;
                box-shadow: 0 3px 12px rgba(0, 0, 0, 0.04);
            }

            h3 {
                color: #2D3277;
                margin-top: 0;
            }

            .upload {
                display: block;
                border: 2px dotted #FEE601;
                border-radius: 12px;
                padding: 42px 15px;
                text-align: center;
                cursor: pointer;
                margin-top: 22px;
                background: #FFFDF0;
                transition: 0.2s;
            }

            .upload:hover {
                background: #FFF9CC;
                border-color: #E5C900;
            }

            .upload p {
                margin-bottom: 0;
                color: #555555;
            }

            input {
                display: none;
            }

            button {
                width: 100%;
                border: none;
                border-radius: 8px;
                padding: 15px;
                margin-top: 22px;
                background: #3483FA;
                color: #FFFFFF;
                font-weight: bold;
                font-size: 15px;
                cursor: pointer;
                transition: 0.2s;
            }

            button:hover {
                background: #2968C8;
            }

            button:disabled {
                opacity: .5;
                cursor: not-allowed;
            }

            #resultado {
                margin-top: 20px;
                white-space: pre-line;
            }

            .arquivo {
                padding: 12px;
                background: #F5F5F5;
                border: 1px solid #EEEEEE;
                border-radius: 8px;
                margin-top: 8px;
                font-size: 13px;
                color: #444444;
                word-break: break-word;
            }

            .erro {
                color: #D32F2F;
            }

            .sucesso {
                color: #168A50;
                font-weight: bold;
            }

            footer {
                margin-top: 35px;
                text-align: center;
                font-size: 13px;
                color: #777777;
            }

            footer span {
                color: #2D3277;
                font-weight: bold;
            }

            @media (max-width: 480px) {

                .container {
                    margin: 20px auto;
                }

                h1 {
                    font-size: 25px;
                }

                .card {
                    padding: 20px;
                }

            }

        </style>

    </head>

    <body>

        <main class="container">

            <h1>Gerador de Lista Separação Mercado Livre</h1>

            <p>
                Selecione suas planilhas Excel e gere
                automaticamente sua lista de separação.
            </p>

            <section class="card">

                <h3>Selecionar arquivos Excel</h3>

                <p>
                    Você pode selecionar vários arquivos
                    .xlsx ou .xls.
                </p>

                <label class="upload">

                    <span style="font-size:35px;">📁</span>

                    <p>
                        Clique aqui para selecionar
                        suas planilhas
                    </p>

                    <input
                        type="file"
                        id="arquivos"
                        multiple
                        accept=".xlsx,.xls"
                    >

                </label>

                <div id="selecionados"></div>

                <button id="gerar" disabled>
                    Gerar lista de separação
                </button>

                <div id="resultado"></div>

            </section>

            <footer>
                Desenvolvido por <span>mariprimon.dev</span>
            </footer>

        </main>

        <script>

            const input = document.getElementById("arquivos");
            const botao = document.getElementById("gerar");
            const selecionados = document.getElementById("selecionados");
            const resultado = document.getElementById("resultado");

            let arquivos = [];

            input.addEventListener("change", () => {

                arquivos = Array.from(input.files);

                selecionados.innerHTML = "";

                resultado.innerHTML = "";

                arquivos.forEach(arquivo => {

                    const div = document.createElement("div");

                    div.className = "arquivo";

                    div.textContent = "📄 " + arquivo.name;

                    selecionados.appendChild(div);

                });

                botao.disabled = arquivos.length === 0;

            });

            botao.addEventListener("click", async () => {

                if (arquivos.length === 0) return;

                botao.disabled = true;

                botao.textContent = "Processando arquivos...";

                resultado.textContent = "";

                const dados = new FormData();

                arquivos.forEach(arquivo => {
                    dados.append("files", arquivo);
                });

                try {

                    const resposta = await fetch("/gerar", {
                        method: "POST",
                        body: dados
                    });

                    if (!resposta.ok) {

                        const erro = await resposta.json();

                        throw new Error(
                            erro.detail || "Erro ao processar arquivos."
                        );

                    }

                    const blob = await resposta.blob();

                    const url = URL.createObjectURL(blob);

                    const link = document.createElement("a");

                    link.href = url;

                    link.download = "Lista_de_Separacao_Mercado_Livre.txt";

                    link.click();

                    URL.revokeObjectURL(url);

                    resultado.innerHTML =
                        '<p class="sucesso">✓ Lista gerada com sucesso!</p>';

                } catch (erro) {

                    const mensagem = document.createElement("p");

                    mensagem.className = "erro";

                    mensagem.textContent = erro.message;

                    resultado.replaceChildren(mensagem);

                } finally {

                    botao.disabled = arquivos.length === 0;

                    botao.textContent = "Gerar lista de separação";

                }

            });

        </script>

    </body>
    </html>
    """


# ============================================================
# 5. RECEBER E PROCESSAR OS ARQUIVOS
# ============================================================

@app.post("/gerar")
async def processar_arquivos(
    files: list[UploadFile] = File(...)
):

    if not files:
        raise HTTPException(
            status_code=400,
            detail="Nenhum arquivo foi enviado."
        )

    todos_os_arquivos = []

    for arquivo in files:

        nome = arquivo.filename or "arquivo.xlsx"

        try:

            conteudo = await arquivo.read()

            dados = ler_arquivo(
                conteudo,
                nome
            )

            todos_os_arquivos.append(dados)

        except Exception as erro:

            raise HTTPException(
                status_code=400,
                detail=f"Erro no arquivo {nome}: {str(erro)}"
            )

    conteudo_final = gerar_texto(
        todos_os_arquivos
    )

    return Response(

        content=conteudo_final.encode("utf-8"),

        media_type="text/plain; charset=utf-8",

        headers={
            "Content-Disposition":
            'attachment; filename="Lista_de_Separacao_Mercado_Livre.txt"'
        }

    )
