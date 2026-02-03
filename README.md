# Recuperação da Informação na Web e Redes Sociais

Este projeto foi desenvolvido no contexto da disciplina **Recuperação da Informação na Web e Redes Sociais**, cursada durante a pós-graduação em Ciência de Dados e Machine Learning.

O objetivo do trabalho foi implementar um sistema simples de **indexação, recuperação e ranqueamento de páginas web**, a partir de uma URL fornecida pelo usuário, utilizando técnicas clássicas de Recuperação da Informação aplicadas a textos em português.

---

## Objetivo do Projeto

- Realizar a **coleta e indexação** de uma página web e dos links referenciados por ela (profundidade 1);
- Processar o texto das páginas utilizando técnicas de **pré-processamento textual**;
- Permitir a **consulta por duas palavras-chave**;
- Retornar as páginas mais relevantes com base em critérios de ranqueamento a serem definidos.

---

## Abordagem e Metodologia

O sistema implementa um pipeline clássico de Recuperação da Informação:

1. **Coleta das páginas**
   - Download da página inicial fornecida pelo usuário;
   - Coleta dos links referenciados (nível 1).

2. **Pré-processamento textual**
   - Remoção de scripts e estilos do HTML;
   - Tokenização;
   - Remoção de stopwords em português;
   - Stemming utilizando o algoritmo RSLP.

3. **Indexação**
   - Armazenamento das URLs;
   - Armazenamento das palavras;
   - Registro da posição (localização) das palavras nos documentos;
   - Persistência dos dados em banco MySQL.

4. **Recuperação e ranqueamento**
   O ranqueamento dos documentos é feito com base em três critérios:
   - **Frequência** das palavras no documento;
   - **Localização** das palavras no texto (quanto mais próximas do início, melhor);
   - **Distância** entre as palavras no documento (quanto mais próximas entre si, melhor).

---

## Critérios de Ranqueamento

Os critérios são combinados por meio de uma soma ponderada, após normalização dos scores:

- Frequência (peso menor, para evitar viés de páginas que repetem termos excessivamente);
- Localização (peso intermediário);
- Distância entre termos (maior peso, por indicar maior proximidade semântica).

Os pesos foram definidos considerando o domínio analisado, como o site **letras.mus.br**, onde:
- títulos, headers e proximidade entre termos são fortes indicadores de relevância;
- páginas de rankings e listas tendem a repetir termos, exigindo menor peso para frequência.

---

## Autoria e Contexto Acadêmico

Este projeto foi desenvolvido a partir de um **código-base fornecido pelo professor da disciplina**, utilizado como material didático para estudo dos conceitos fundamentais de Recuperação da Informação.

Minhas contribuições concentraram-se principalmente em:
- compreensão e análise do pipeline completo de indexação e busca;
- implementação e ajuste da **etapa de ranqueamento dos documentos**;
- normalização dos critérios de frequência, localização e distância;
- definição e justificativa dos pesos aplicados a cada critério;
- análise crítica dos resultados obtidos a partir de diferentes consultas.

---

## Estrutura

- A pasta **database/** contém o script de criação do banco de dados MySQL.
- crawler_indexador.py script em Python que executa todo o pipeline de Recuperação da Informação.

---

## Tecnologias Utilizadas

- Python
- BeautifulSoup
- NLTK
- MySQL
- Expressões regulares
- Conceitos clássicos de Recuperação da Informação

---

## Execução

1. Configure o banco de dados MySQL conforme as tabelas utilizadas no código;
2. Execute o script principal;
3. Informe:
   - uma URL inicial;
   - duas palavras-chave para a busca;
4. O sistema retornará as **10 páginas mais bem ranqueadas**.

---

## Observações

Este projeto tem caráter **acadêmico e educacional**, com foco no entendimento dos fundamentos da Recuperação da Informação.  
Ele representa um passo importante na consolidação de conceitos.

---

## Exemplo de Resultado

Para o site `letras.mus.br` e a consulta `"tayl swift"` (considerando stemming), o sistema retornou páginas relevantes do artista, músicas e rankings associados.

