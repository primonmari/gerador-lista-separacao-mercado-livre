# Gerador de Lista de Separação – Mercado Livre

## Sobre o projeto

Este projeto foi desenvolvido para atender às necessidades de uma empresa do segmento de materiais de construção que também realiza vendas por meio do **Mercado Livre**.

A ferramenta tem como objetivo agilizar e facilitar o processo de separação dos produtos vendidos na plataforma, tornando a rotina mais organizada e reduzindo o trabalho manual.

## Objetivo

O sistema permite selecionar vários arquivos Excel exportados do Mercado Livre e gerar automaticamente um único arquivo `.txt` com a lista de separação dos produtos.

A lista apresenta os produtos de cada arquivo, suas respectivas quantidades e a identificação do arquivo de origem, facilitando a conferência e a separação dos pedidos.

## Funcionalidades

- Upload de múltiplos arquivos Excel.
- Leitura automática das informações das planilhas.
- Identificação das colunas de quantidade e título do anúncio.
- Organização dos produtos em uma lista de separação.
- Geração automática de um arquivo `.txt` para consulta.

## Tecnologias utilizadas

- **Python:** processamento dos arquivos e lógica da aplicação.
- **Pandas:** leitura e manipulação dos dados das planilhas.
- **FastAPI:** desenvolvimento do backend e processamento das requisições.
- **HTML, CSS e JavaScript:** construção da interface e interação com o usuário.
- **OpenPyXL:** suporte à leitura de arquivos Excel `.xlsx`.

## Como executar o projeto

1. Clone este repositório:
   ```bash
   git clone https://github.com/SEU-USUARIO/SEU-REPOSITORIO.git
   ```

2. Acesse a pasta do projeto:
   ```bash
   cd SEU-REPOSITORIO
   ```

3. Crie um ambiente virtual:
   ```bash
   python -m venv .venv
   ```

4. Ative o ambiente virtual no Windows:
   ```bash
   .venv\Scripts\activate
   ```

5. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

6. Inicie a aplicação:
   ```bash
   uvicorn index:app --reload
   ```

7. Abra o navegador e acesse a aplicação pelo endereço local informado no terminal após iniciar o servidor.   

## Aplicação na rotina da empresa

A ferramenta foi pensada para o contexto de uma empresa de materiais de construção que possui vendas no Mercado Livre. Seu propósito é otimizar uma etapa importante da operação: a separação dos produtos vendidos.

Com a geração automática da lista, o processo se torna mais prático, organizado e rápido, contribuindo para a eficiência da rotina de expedição.

---

Desenvolvido por **mariprimon.dev**.
