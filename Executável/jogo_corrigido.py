import pygame
import math
import sys
from random import choices, randint, uniform

import os
"Localiza os arquivos tanto ao executar o .py quanto ao gerar o .exe"
if getattr(sys, "frozen", False):
    # Quando for .exe, procura ao lado do executável e na pasta interna do PyInstaller.
    pastas = [
        os.path.dirname(sys.executable),
        getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
    ]
else:
    # Quando for executado como .py, procura na pasta do código.
    pastas = [os.path.dirname(os.path.abspath(__file__))]

def arquivo(nome):
    for pasta in pastas:
        caminho = os.path.join(pasta, nome)
        if os.path.isfile(caminho):
            return caminho
    # Mantém um caminho previsível para que o erro indique o arquivo ausente.
    return os.path.join(pastas[0], nome)

### dimensionamento da tela e atualização ###
LARGURA = 800
ALTURA = 600
FPS=60

### carrega imagens e as redimensiona em cache ###
_cache_imagens = {}
def carregar_imagem(nome, tamanho, cor = None):
    chave = (nome, tamanho, cor)
    if chave not in _cache_imagens:
        img = pygame.image.load(arquivo(nome)).convert_alpha()
        img = pygame.transform.scale(img, tamanho)
        if cor is not None:
            img = img.copy()
            overlay = pygame.Surface(tamanho, pygame.SRCALPHA)
            overlay.fill((*cor[:3], 255))
            img.blit(overlay, (0,0), special_flags=pygame.BLEND_RGBA_MULT)
        _cache_imagens[chave] = img
    return _cache_imagens[chave]

### define as propriedades básicas dos disparos ###
TIPOS_PROJETIL = { 
    "normal":{"tamanho":(10,20), "dano":1, "vel_y":-15},
    "forte":{},
    "zigzag":{} 
}
### classe que representa um projétil disparado pelo jogador ou inimigo ###
class Projetil:
    def  __init__(self, x, y, tipo="Normal", vel_x=0):
        cfg = TIPOS_PROJETIL[tipo]
        self.tipo = tipo
        self.dano = cfg["dano"]
        self.vel_x = vel_x
        self.vel_y = cfg["vel_y"]
        self.imagem = carregar_imagem(
            "tiro.gif", cfg["tamanho"]
        )
        self.rect = self.imagem.get_rect(center=(x, y))
    def atualizar(self):
        self.rect.x += self.vel_x
        self.rect.y += self.vel_y
    def fora_da_tela(self):
        return (self.rect.bottom < 0 or self.rect.top > ALTURA
                or self.rect.right < 0 or self.rect.left > LARGURA)
    def desenhar(self, tela):
        tela.blit(self.imagem, self.rect)

### define as propriedades básicas dos inimigos ###
TIPOS_INIMIGO = {
    "pequeno":{
        "tamanho": (35,50),
        "vida": 1,
        "vel": 5,
        "pontos": 1,
        "movimento": "reto",
        "cadencia": 0,
        "pontos_min": 0,
        "peso": 60,
        "cor": (220,220,220),
    },
    "medio":{
        "tamanho": (50,70),
        "vida": 2,
        "vel": 4,
        "pontos": 3,
        "movimento": "reto",
        "cadencia": 0,
        "pontos_min": 10,
        "peso": 25,
        "cor": (255,200,80),
    },
    "grande":{
        "tamanho": (75,95),
        "vida": 4,
        "vel": 3,
        "pontos": 5,
        "movimento": "reto",
        "cadencia": 0,
        "pontos_min": 25,
        "peso": 10,
        "cor": (255,110,110),
    },
    "onda":{
        "tamanho": (45,60),
        "vida": 2,
        "vel": 4,
        "pontos": 4,
        "movimento": "onda",
        "cadencia": 0,
        "pontos_min": 15,
        "peso": 15,
        "cor": (120,200,255),
    }
}

### classe que representa um inimigo do jogador ###
class Inimigo:
    def __init__(self,tipo):
        cfg = TIPOS_INIMIGO[tipo]
        self.tipo = tipo
        tam = randint(*cfg["tamanho"])
        self.imagem = carregar_imagem("asteroide.png", (tam, tam), cfg["cor"])
        self.rect = self.imagem.get_rect()
        self.rect.x = randint(0, LARGURA - tam)
        self.rect.y = -tam
        self.x_base = self.rect.x
        self.vida = cfg["vida"]
        self.vel = cfg["vel"]
        self.pontos = cfg["pontos"]
        self.movimento = cfg["movimento"]
        self.cadencia = cfg["cadencia"]
        self.recarga = cfg["cadencia"] or 0
        self.fase = uniform(0, 6.28)
        "esse valor é usado para o movimento em zigue-zague, com 6.28 sendo aproximadamente 2pi"

    def atualizar(self, bonus_vel=0):
        self.rect.y += self.vel + bonus_vel
        if self.movimento == "onda":
            self.fase += 0.1
            x = self.x_base + 80 * math.sin(self.fase)
            self.rect.x = max(0, min(LARGURA - self.rect.width, int(x)))
        if self.cadencia:
            self.recarga -= 1
            if self.recarga <= 0 and self.rect.bottom > 0:
                self.recarga = self.cadencia
                return Projetil(self.rect.centerx, self.rect.bottom, "inimigo")
        return None

    def receber_dano(self, dano):
            """Reduz a vida. Devolve True se o inimigo foi destruído."""
            self.vida -= dano
            return self.vida <= 0

    def passou_da_tela(self):
            return self.rect.top > ALTURA

    def desenhar(self, tela):
            tela.blit(self.imagem, self.rect)

### define as propriedades básicas das armas do jogador ###
ARMAS = {
    "simples":{
        "tiros":[(0, 0, "normal")],
        "cooldown":10,
    },
    "duplo":{
        "tiros": [(-12, 0, "normal"), (12, 0, "normal")],
        "cooldown": 10,
    },
    "triplo":{
        "tiros": [(-15, -1, "normal"), (0, 0, "normal"), (15, 1, "normal")],
        "cooldown": 10,
    },
    }
ARMA_POR_PONTOS = [(25, "triplo"), (10, "duplo"), (0, "simples")]

### dicionário para modelo de naves ###
TIPO_NAVE = {
    "padrao": {
        "nome": "Fighter",
        "tamanho": (50, 65),
        "vel": 10,
        "vida": 5,
        "cor": None,
    },
    "rapida": {
        "nome": "Jet",
        "tamanho": (45,60),
        "vel": 14,
        "vida": 3,
        "cor": (120,220,255),
    },
    "blindada": {
        "nome": "Sentry",
        "tamanho": (60,75),
        "vel": 7,
        "vida": 8,
        "cor": (255,190,90),
    },
}
### dicionário para fundos de paisagem ###
PAISAGENS = {
    "padrao": {"nome": "Padrao", "arquivo": "fundo.webp"},
    "azul": {"nome": "Azul", "arquivo": "fundo_azul.jpg"},
    "cinza": {"nome": "Cinza", "arquivo": "fundo_cinza.jpg"},
    "verde": {"nome": "Verde", "arquivo": "fundo_verde.jpg"},
    "pinkverse": {"nome": "Pinkverse", "arquivo": "fundo_pinkverse.jpg"},
}
### define as propriedades básicas das naves do jogador ###
class Jogador:
    def __init__(self, tipo="padrao"):
        cfg = TIPO_NAVE[tipo]
        self.tipo_nave = tipo
        self.imagem = carregar_imagem("nave.png", cfg["tamanho"], cfg["cor"])
        self.rect = self.imagem.get_rect(topleft=(375, 500))
        self.vel = cfg["vel"]
        self.vida = cfg["vida"]
        self.arma = "simples"
        self.recarga = 0
        self.invulneravel = 0

    def atualizar(self, teclas, projeteis, som_tiro):
        if teclas[pygame.K_RIGHT]:
            self.rect.x += self.vel
        if teclas[pygame.K_LEFT]:
            self.rect.x -= self.vel
        self.rect.clamp_ip(pygame.Rect(0, 0, LARGURA, ALTURA))

        if self.recarga > 0:
            self.recarga -= 1
        if self.invulneravel > 0:
            self.invulneravel -= 1

        if teclas[pygame.K_SPACE] and self.recarga == 0:
            self.atirar(projeteis)
            som_tiro.play()

    def atirar(self, projeteis):
        cfg = ARMAS[self.arma]
        for desloc_x, vel_x, tipo in cfg["tiros"]:
            projeteis.append(
                Projetil(self.rect.centerx + desloc_x, self.rect.top, tipo, vel_x)
            )
        self.recarga = cfg["cooldown"]

    def atualizar_arma(self, pontos):
        for minimo, arma in ARMA_POR_PONTOS:
            if pontos >= minimo:
                self.arma = arma
                break

    def receber_dano(self, dano=1):
        if self.invulneravel > 0:
            return
        self.vida -= dano
        self.invulneravel = FPS  # ~1 segundo de proteção

    def desenhar(self, tela):
        # pisca enquanto está invulnerável
        if self.invulneravel > 0 and (self.invulneravel // 4) % 2 == 0:
            return
        tela.blit(self.imagem, self.rect)

class Jogo:
    def __init__(self):
        pygame.init()
        self.tela = pygame.display.set_mode((LARGURA, ALTURA))
        pygame.display.set_caption("Super Space Alien Destroyer")
        self.clock = pygame.time.Clock()

        self.fundos = {
            chave: pygame.transform.scale(
                pygame.image.load(arquivo(info["arquivo"])).convert(),
                (LARGURA, ALTURA),
            )
            for chave, info in PAISAGENS.items()
        }
        self.menu = pygame.transform.scale(
            pygame.image.load(arquivo("menu.webp")).convert_alpha(), (LARGURA, ALTURA))

        self.fonte_titulo = pygame.font.Font(arquivo("ARCADE_I.TTF"), 30)
        self.fonte_menu = pygame.font.Font(arquivo("ARCADE_N.TTF"), 20)
        self.fonte = pygame.font.SysFont("arial", 40, True, True)

        pygame.mixer.music.load(arquivo("the_mountain-space-data-140450.mp3"))
        pygame.mixer.music.set_volume(0.05)
        pygame.mixer.music.play(-1)
        self.som_tiro = pygame.mixer.Sound(arquivo("tiro.mp3"))

        self.estado = "menu"
        self.rodando = True
        self.tipo_nave_escolhida = "padrao"
        self.paisagem_escolhida = "padrao"
        self.reiniciar()

    def reiniciar(self):
        self.inimigos = []
        self.tiros_jogador = []
        self.tiros_inimigos = []
        self.pontos = 0
        self.timer_spawn = 0
        self.jogador = Jogador(self.tipo_nave_escolhida)

    # --- lógica ---------------------------------------------------------
    def escolher_tipo_inimigo(self):
        tipos = [t for t, c in TIPOS_INIMIGO.items() if self.pontos >= c["pontos_min"]]
        pesos = [TIPOS_INIMIGO[t]["peso"] for t in tipos]
        return choices(tipos, weights=pesos)[0]

    def spawnar_inimigos(self):
        self.timer_spawn -= 1
        if self.timer_spawn <= 0:
            self.inimigos.append(Inimigo(self.escolher_tipo_inimigo()))
            # quanto mais pontos, mais rápido surgem inimigos
            self.timer_spawn = max(20, 70 - self.pontos)

    def atualizar(self):
        teclas = pygame.key.get_pressed()
        self.jogador.atualizar_arma(self.pontos)
        self.jogador.atualizar(teclas, self.tiros_jogador, self.som_tiro)
        self.spawnar_inimigos()

        bonus_vel = min(6, self.pontos // 10)

        # tiros do jogador
        for tiro in self.tiros_jogador[:]:
            tiro.atualizar()
            if tiro.fora_da_tela():
                self.tiros_jogador.remove(tiro)

        # inimigos
        for inimigo in self.inimigos[:]:
            novo_tiro = inimigo.atualizar(bonus_vel)
            if novo_tiro:
                self.tiros_inimigos.append(novo_tiro)

            if inimigo.rect.colliderect(self.jogador.rect):
                self.inimigos.remove(inimigo)
                self.jogador.receber_dano()
                continue

            for tiro in self.tiros_jogador[:]:
                if tiro.rect.colliderect(inimigo.rect):
                    self.tiros_jogador.remove(tiro)
                    if inimigo.receber_dano(tiro.dano):
                        self.pontos += inimigo.pontos
                        self.inimigos.remove(inimigo)
                        break

        # tiros dos inimigos
        for tiro in self.tiros_inimigos[:]:
            tiro.atualizar()
            if tiro.fora_da_tela():
                self.tiros_inimigos.remove(tiro)
            elif tiro.rect.colliderect(self.jogador.rect):
                self.tiros_inimigos.remove(tiro)
                self.jogador.receber_dano(tiro.dano)

        if self.jogador.vida <= 0:
            self.estado = "fim"

    # --- desenho --------------------------------------------------------
    def desenhar_menu(self):
        self.tela.blit(self.menu, (0, 0))
        titulo = self.fonte_titulo.render("Super Space Alien Destroyer", True, (255, 255, 255))
        texto = self.fonte_menu.render("Pressione ENTER para jogar", True, (255, 255, 0))
        nome_nave = TIPO_NAVE[self.tipo_nave_escolhida]["nome"]
        opcoes = self.fonte_menu.render("[1] Padrao [2] Rapida [3] Blindada", True, (180, 255, 180))
        selecionada = self.fonte_menu.render(f"Nave: {nome_nave}", True, (180, 255, 180))

## adicionando opções de paisagens no menu ##
        nome_paisagem = PAISAGENS[self.paisagem_escolhida]["nome"]
        texto_paisagem = self.fonte_menu.render(
            f"[B] Fundo: {nome_paisagem}", True, (180, 220, 255)
        )
        self.tela.blit(texto_paisagem, texto_paisagem.get_rect(center=(LARGURA // 2, 450)))

## adicionando dica de como jogar no menu ##
        como_jogar = self.fonte_menu.render(
            "[H] Como jogar", True, (255, 220, 120)
        )
        self.tela.blit(como_jogar, como_jogar.get_rect(center=(LARGURA // 2, 490)))
        
        self.tela.blit(titulo, titulo.get_rect(center=(LARGURA // 2, 220)))
        self.tela.blit(texto, texto.get_rect(center=(LARGURA // 2, 320)))
        self.tela.blit(opcoes, opcoes.get_rect(center=(LARGURA // 2, 360)))
        self.tela.blit(selecionada, selecionada.get_rect(center=(LARGURA // 2, 405)))

    ## método para instruções de jogo ##
    def desenhar_como_jogar(self):
        self.tela.blit(self.menu, (0,0))
        painel = pygame.Surface((LARGURA - 80, ALTURA - 100), pygame.SRCALPHA)
        painel.fill((0,0,0,200))
        self.tela.blit(painel, (40,50))

        titulo = self.fonte_titulo.render("COMO JOGAR", True, (255, 255, 0))
        linhas = [
            ("SETAS ESQ / DIR : Mover nave", (255, 255, 255)),
            ("ESPACO : Atirar", (255, 255, 255)),
            ("1,2,3 : Escolher Nave", (180, 255, 180)),
            ("B : Trocar fundo", (180, 220, 255)),
            ("ENTER : Iniciar jogo", (255, 255, 0)),
            ("ESC no fim : Voltar ao menu", (255, 180, 180)),
        ]
        rodape = self.fonte_menu.render("ESC ou ENTER para voltar", True, (180, 255, 180))

        self.tela.blit(titulo, titulo.get_rect(center=(LARGURA // 2, 105)))

        y_atual = 180
        for texto_linha, cor in linhas:
            surf = self.fonte_menu.render(texto_linha, True, cor)
            self.tela.blit(surf, surf.get_rect(center=(LARGURA // 2, y_atual)))
            y_atual += 45

        self.tela.blit(rodape, rodape.get_rect(center=(LARGURA // 2, 505)))

    def desenhar_jogo(self):
        self.tela.blit(self.fundos[self.paisagem_escolhida], (0,0))
        for tiro in self.tiros_jogador + self.tiros_inimigos:
            tiro.desenhar(self.tela)
        for inimigo in self.inimigos:
            inimigo.desenhar(self.tela)
        self.jogador.desenhar(self.tela)

        vida = self.fonte.render(f"vida: {max(0, self.jogador.vida)}", True, (255, 0, 0))
        pontos = self.fonte.render(f"pontos: {self.pontos}", True, (255, 255, 255))
        self.tela.blit(vida, (650, 0))
        self.tela.blit(pontos, (0, 0))

    def desenhar_fim(self):
        self.tela.fill((0, 0, 0))
        msg = self.fonte.render(f"Game Over! sua pontuação foi {self.pontos}", True, (255, 255, 0))
        dica = self.fonte_menu.render("ENTER para jogar de novo", True, (255, 255, 255))
        voltar = self.fonte_menu.render("ESC para voltar ao menu", True, (180,255,180))
        self.tela.blit(msg, msg.get_rect(center=(LARGURA // 2, 280)))
        self.tela.blit(dica, dica.get_rect(center=(LARGURA // 2, 360)))
        self.tela.blit(voltar, voltar.get_rect(center=(LARGURA // 2, 390)))

    # --- loop principal -------------------------------------------------
    def executar(self):
        while self.rodando:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    self.rodando = False
                elif evento.type == pygame.KEYDOWN:
                    if self.estado == "como_jogar":
                        if evento.key in (pygame.K_ESCAPE, pygame.K_RETURN):
                            self.estado = "menu"
                    elif evento.key == pygame.K_RETURN:
                        if self.estado == "menu":
                            self.reiniciar()
                            self.estado = "jogo"
                        elif self.estado == "fim":
                            self.reiniciar()
                            self.estado = "jogo"
                    elif evento.key == pygame.K_ESCAPE and self.estado == "fim":
                        self.reiniciar()
                        self.estado = "menu"
                    elif self.estado == "menu":
                        if evento.key == pygame.K_1:
                            self.tipo_nave_escolhida = "padrao"
                        elif evento.key == pygame.K_2:
                            self.tipo_nave_escolhida = "rapida"
                        elif evento.key == pygame.K_3:
                            self.tipo_nave_escolhida = "blindada"
                        elif evento.key == pygame.K_b:
                            chaves = list(PAISAGENS.keys())
                            atual = chaves.index(self.paisagem_escolhida)
                            self.paisagem_escolhida = chaves[(atual + 1) % len(chaves)]
                        elif evento.key == pygame.K_h:
                            self.estado = "como_jogar"

            if self.estado == "menu":
                self.desenhar_menu()
            elif self.estado == "como_jogar":
                self.desenhar_como_jogar()
            elif self.estado == "jogo":
                self.atualizar()
                self.desenhar_jogo()
            else:
                self.desenhar_fim()

            pygame.display.update()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    Jogo().executar()