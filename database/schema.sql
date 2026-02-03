CREATE DATABASE indice;
USE indice;

CREATE TABLE urls (
    idurl INT AUTO_INCREMENT PRIMARY KEY,
    url TEXT
);

CREATE TABLE palavras (
    idpalavra INT AUTO_INCREMENT PRIMARY KEY,
    palavra VARCHAR(255)
);

CREATE TABLE palavra_localizacao (
    idpalavra_localizacao INT AUTO_INCREMENT PRIMARY KEY,
    idurl INT,
    idpalavra INT,
    localizacao INT,
    FOREIGN KEY (idurl) REFERENCES urls(idurl),
    FOREIGN KEY (idpalavra) REFERENCES palavras(idpalavra)
);