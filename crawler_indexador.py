# -*- coding: utf-8 -*-
from bs4 import BeautifulSoup
import urllib3
import re
import nltk
import pymysql

# Abre as conexões com o banco (alterar o usuário e senha)
def abrirConexao():
    return pymysql.connect(host='localhost', user='root', passwd='', db='indice', autocommit = True, use_unicode=True, charset="utf8mb4")

# Verifica se a página já existe no banco
def paginaIndexada(url):
    retorno = -1
    conexao = abrirConexao()
    cursorUrl = conexao.cursor()
    cursorUrl.execute('SELECT idurl FROM urls WHERE url = %s', url)
    if cursorUrl.rowcount > 0:
        idurl = cursorUrl.fetchone()[0]
        cursorPalavra = conexao.cursor()
        cursorPalavra.execute('SELECT idurl FROM palavra_localizacao WHERE idurl = %s', idurl)
        
        if cursorPalavra.rowcount > 0:
            retorno = -2
        else:
            retorno = idurl
        cursorPalavra.close()
    cursorUrl.close()
    conexao.close()
    
    return retorno

# Insere a página no banco
def insertPagina(url):
    # print('Inserindo URL no banco:', url)
    conexao = abrirConexao()
    cursor = conexao.cursor()
    cursor.execute("INSERT INTO urls (url) VALUES (%s)", url)
    idpagina = cursor.lastrowid
    cursor.close()
    conexao.close()
    return idpagina

# Verifica se a palavra já existe no banco
def palavraIndexada(palavra):
    retorno = -1
    conexao = abrirConexao()
    cursor = conexao.cursor()
    cursor.execute('select idpalavra from palavras where palavra = %s', palavra)
    if cursor.rowcount > 0:
        retorno = cursor.fetchone()[0]

    cursor.close()
    conexao.close()
    return retorno

# Insere a palavra no banco
def insertPalavra(palavra):
    # print('Inserindo palavra no banco:', palavra)
    conexao = abrirConexao()
    cursor = conexao.cursor()
    cursor.execute("INSERT INTO palavras (palavra) VALUES (%s)", palavra)
    idpalavra = cursor.lastrowid
    cursor.close()
    conexao.close()
    return idpalavra

# Vincula a palavra na página e insere qual é a localização
def insertPalavraLocalizacao(idurl, idpalavra, localizacao):
    conexao = abrirConexao()
    cursor = conexao.cursor()
    cursor.execute("INSERT INTO palavra_localizacao (idurl, idpalavra, localizacao) VALUES (%s, %s, %s)", (idurl, idpalavra, localizacao))
    idpalavra_localizacao = cursor.lastrowid
    cursor.close()
    conexao.close()
    return idpalavra_localizacao

# Trata a sopa do html removendo tags de script e estilos
def getTexto(sopa):
   for tags in sopa(['script', 'style']):
       tags.decompose()
   return ' '.join(sopa.stripped_strings)

# Formata o texto para remover o que não é palavras, remover os stopwords e deixar apenas os radicais
def separaPalavras(texto):
    stop = nltk.corpus.stopwords.words('portuguese')
    stemmer = nltk.stem.RSLPStemmer()
    splitter = re.compile('\\W+')
    lista_palavras = []
    lista = [p for p in splitter.split(texto) if p != '']
    for p in lista:
        if stemmer.stem(p.lower()) not in stop:
            if len(p) > 1:
                lista_palavras.append(stemmer.stem(p.lower()))
    return lista_palavras

# Função que vai salvar novas páginas e palavras na localização correta
def indexador(url, sopa):
    indexada = paginaIndexada(url)
    if indexada == -2:
        print("Url já indexada: " + url)
        return 
    elif indexada == -1:
        idnova_pagina = insertPagina(url)
    elif indexada > 0:
        idnova_pagina = indexada
    
    print('Indexando: ' + url)
        
    texto = getTexto(sopa) 
    palavras = separaPalavras(texto)
    for i in range(len(palavras)):
        palavra = palavras[i]
        idpalavra = palavraIndexada(palavra) 
        if idpalavra == -1:
            idpalavra = insertPalavra(palavra)
        insertPalavraLocalizacao(idnova_pagina, idpalavra, i) 
    
# Função principal que recebe a url e qual a profundidade que vai rodar
def crawl(paginas, profundidade):
    print('Iniciando crawl para ' + str(len(paginas)) + ' paginas')
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    novas_paginas = set()
    
    for pagina in paginas:
        http = urllib3.PoolManager()
        try:
            dados_pagina = http.request('GET', pagina)
        except:
            print('Erro ao abrir a pagina ' + pagina)
            continue
        
        sopa = BeautifulSoup(dados_pagina.data, "lxml")
        indexador(pagina, sopa)
        
        if(profundidade > 0):
            links = sopa.find_all('a')
            for link in links:
                if('href' in link.attrs):
                    url = link.get('href')
                    
                    if(url[0:4] == 'http'):
                        novas_paginas.add(url)
                       
                    if(url[0] == '/'):
                        url = pagina + url
                        novas_paginas.add(url)
                    
            crawl(novas_paginas,profundidade-1)
            

# Busca o ID de uma palavra
def getIdPalavra(palavra):
    retorno = -1 #não existe a palavra no índice
    conexao = abrirConexao()
    cursor = conexao.cursor()
    cursor.execute('select idpalavra from palavras where palavra = %s', palavra)
    if cursor.rowcount > 0:
        retorno = cursor.fetchone()[0]
    cursor.close()
    conexao.close()
    return retorno

# Busca apenas uma palavra no banco de dados com base no ID dela
def buscaUmaPalavra(palavra):
   idpalavra = getIdPalavra(palavra)
   conexao = abrirConexao()
   cursor = conexao.cursor()
   cursor.execute('SELECT urls.url FROM palavra_localizacao plc INNER JOIN urls ON plc.idurl = urls.idurl WHERE plc.idpalavra = %s', idpalavra)
   paginas = set()
   for url in cursor:
      paginas.add(url[0])
   print('Buscando palavra '+str(palavra)+ ': ', paginas)
   cursor.close()
   conexao.close()

# Busca mais de uma palavra no banco
def buscaMaisPalavras(consulta):
    listacampos = 'p1.idurl'
    listatabelas = ''
    listaclausulas = ''
    palavrasid = []
    
    palavras = consulta.split(' ')
    numerotabela = 1
    for palavra in palavras:
        idpalavra = getIdPalavra(palavra)
        if idpalavra > 0:
            palavrasid.append(idpalavra)
            if numerotabela > 1:
                listatabelas += ', '
                listaclausulas += ' and '
                listaclausulas += 'p%d.idurl = p%d.idurl and ' % (numerotabela - 1, numerotabela)
            listacampos += ', p%d.localizacao' % numerotabela
            listatabelas += ' palavra_localizacao p%d' % numerotabela
            listaclausulas += 'p%d.idpalavra = %d' % (numerotabela, idpalavra)
            numerotabela += 1
    consultacompleta = 'SELECT %s FROM %s WHERE %s' % (listacampos, listatabelas, listaclausulas)
    
    conexao = abrirConexao()
    cursor = conexao.cursor()
    cursor.execute(consultacompleta)
    linhas = [linha for linha in cursor]
    cursor.close()
    conexao.close()
    
    return linhas, palavrasid

# Busca URL
def getUrl(idurl):
    retorno = ''
    conexao = abrirConexao()
    cursor = conexao.cursor()
    cursor.execute('select url from urls where idurl = %s', idurl)
    if cursor.rowcount > 0:
        retorno = cursor.fetchone()[0]
    cursor.close()
    conexao.close()
    return retorno

# Calcula o score com base na frequencia que as palavras aparecem
def frequenciaScore(linhas):
    contagem = dict([(linha[0], 0) for linha in linhas])
    for linha in linhas:
        contagem[linha[0]] += 1
    return contagem

# Calcula o score com base na localização, quando mais em cima do texto melhor
def localizacaoScore(linhas):
    localizacoes = dict([linha[0], 1000000] for linha in linhas)
    for linha in linhas:
        soma = sum(linha[1:])
        if soma < localizacoes[linha[0]]:
            localizacoes[linha[0]] = soma
    return localizacoes

# Calcula o score com base na distancia entre as palavras
def distanciaScore(linhas):
    if len(linhas[0]) <= 2:
        return dict([(linha[0], 1.0) for linha in linhas]) 
    distancias = dict([(linha[0], 1000000) for linha in linhas])
    for linha in linhas:
        dist = sum([abs(linha[i] - linha[i - 1]) for i in range(2, len(linha))]) 
        if dist < distancias[linha[0]]: 
            distancias[linha[0]] = dist
    return distancias

#Inicia a pesquisa das palavras e lista as 10 melhores com base no score
def pesquisa(consulta):
    linhas, palavrasid = buscaMaisPalavras(consulta)
    score_freq = frequenciaScore(linhas)
    score_local = localizacaoScore(linhas)
    score_dist = distanciaScore(linhas)
    
    # A parcela abaixo do código foi feita considerando o site "https://www.letras.mus.br/", que é um site de músicas que mostra os artistas mais acessados, músicas recomendadas
    
    # O parâmetro de frequência é um parâmetro que quanto maior o valor, melhor (na teoria) e
    # os demais parâmetros de localização e distancia quanto menores os seus valores, melhor.
    # Com isso, é necessário normalizar os parâmetros de localização e distância, transformando esses valores em um valor onde maior também é melhor:
    
    norm_freq = {idurl: score_freq[idurl] for idurl in score_freq}
    norm_local = {idurl: 1.0 / (score_local[idurl] + 1) for idurl in score_local} # Somar +1 evita divisão por 0
    norm_dist = {idurl: 1.0 / (score_dist[idurl] + 1) for idurl in score_dist} # Somar +1 evita divisão por 0
    
    
    peso_freq = 0.001 # Coloquei um multiplicador que diminui a importância de frequência para que páginas de listas, rankings ou que spammem a palavra procurada tenham menos relevância
                        # Algo importante de se observar em um site como o letras.mus.br
    peso_local = 5 # Parâmetro com certa importância, considerando que as palavras podem estar em headers ou no título da página, concedendo boa relevância contextual
                        # Em um site como o letras.mus.br, o nome de artista ou de músicas aparece no topo do documento
    peso_dist = 10 # O maior peso dos 3 parâmetros, pois é o que considero com mais importância, a proximidade entre as palavras, em que a proximidade semântica entre os termos indica que o documento trata do assunto
                        # Em sites como o letras.mus.br, além de retornar páginas somente do artista ou da música, é importante também trazer as listas e ranking, o que esse parâmetro também cobre bem.
    
    scores = {}
    for idurl in score_freq.keys():
        scores[idurl] = (
            peso_freq * norm_freq.get(idurl, 0) +
            peso_local * norm_local.get(idurl, 0) +
            peso_dist * norm_dist.get(idurl, 0)
        )

    
    scoresordenado = sorted([(score, url) for (url, score) in scores.items()], reverse = 1)
    for (score, idurl) in scoresordenado[0:10]:
        print('%f\t%s' % (score, getUrl(idurl)))


url = input("Digite a URL: ")
listapaginas = [url]
crawl(listapaginas, 1)
print('Finalizado!!')

palavras_pesquisar =  input("Digite duas palavras a pesquisar: ")
print(palavras_pesquisar)

pesquisa(palavras_pesquisar)
            



# Para o site letras.mus.br e a pesquisa "tayl swift" (respeitando o stemming das palavras), o output foi
    
#7.530000	https://www.letras.mus.br//taylor-swift/
#6.314000	https://www.letras.mus.br//taylor-swift/august/
#5.349510	https://www.letras.mus.br//mais-acessadas/artistas/
#5.349510	https://www.letras.mus.br//mais-acessadas/musicas/
#5.349253	https://www.letras.mus.br//mais-acessadas/
#5.120063	https://www.letras.mus.br//top-albuns/
#5.090207	https://www.letras.mus.br//academy/cursos/?utm_source=letras&utm_medium=menu-burger&utm_content=link-cursos&utm_campaign=perpetuo
#5.089773	https://www.letras.mus.br//playlists/1981076/
#5.065412	https://www.letras.mus.br//academy/dicionario/?utm_source=letras&utm_medium=menu-burger&utm_content=link-treino_pronuncia&utm_campaign=perpetuo
#5.053083	https://www.letras.mus.br//letra/T/


