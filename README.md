# Super Space Alien Destroyer

Jogo arcade 2D de tiro espacial desenvolvido em Python com a biblioteca **Pygame** como projeto final de programação orientada a objetos. O jogador pilota uma nave espacial, enfrenta diferentes tipos de asteroides/inimigos, evolui suas armas conforme acumula pontos e pode personalizar tanto o modelo da nave quanto a paisagem de fundo.

---

## Como Executar o Projeto

### 1. Pré-requisitos
* **Python 3** instalado (recomendado Python 3.10 ou superior).
* Biblioteca **Pygame** instalada.

### 2. Instalação das dependências
Abra o terminal na pasta do projeto (`jogo_1`) e execute:

```bash
pip install pygame

```

### 3. Executando o jogo
Com os arquivos de imagem, som e fonte na mesma pasta do `Nave.py`, abra o terminal na pasta do projeto e execute:

```
python Nave.py
```

## Controles

### No Menu Inicial
* **`1` / `2` / `3`**: Escolhe a nave (**Fighter**, **Jet** ou **Sentry**).
* **`B`**: Troca o fundo (**Padrao**, **Azul**, **Cinza**, **Verde** ou **Pinkverse**).
* **`H`**: Abre a tela **Como Jogar**.
* **`ENTER`**: Inicia a partida.

### Durante a Partida e Fim de Jogo
* **`Seta Esquerda` / `Seta Direita`**: Move a nave.
* **`Espaço`**: Atirar.
* **`ENTER`** *(no Game Over)*: Jogar novamente.
* **`ESC`** *(no Game Over ou em Como Jogar)*: Voltar ao menu.

## Organização do Código

* **`Jogo`**: Gerencia a janela, o loop principal, os estados do jogo (`menu`, `como_jogar`, `jogo` e `fim`), a pontuação, o surgimento progressivo dos inimigos e os recursos visuais e sonoros.
* **`Jogador`**: Controla o movimento horizontal, os limites da tela, os disparos, a invulnerabilidade temporária ao sofrer dano e a evolução de armas conforme a pontuação.
* **`Inimigo`**: Define os inimigos com diferentes tamanhos, vidas, velocidades, pontuações e padrões de movimento (`reto` ou `onda`).
* **`Projetil`**: Representa os disparos, cuidando do deslocamento, do dano e da remoção quando saem da tela.
* **Dicionários (`TIPO_NAVE`, `TIPOS_INIMIGO`, `ARMAS`, `TIPOS_PROJETIL`, `PAISAGENS`)**: Centralizam as configurações do jogo para facilitar adicionar novas opções sem alterar a lógica principal.

## O Que Deu Certo e Aprendizados

* Separar classes e dicionários deixou simples incluir novas naves, fundos e a tela de instruções, além do cache de imagens evitar recarregamentos repetidos.
* Durante o desenvolvimento, ajustamos detalhes de sintaxe, compatibilidade de caracteres nas fontes arcade e a transição entre as telas.



