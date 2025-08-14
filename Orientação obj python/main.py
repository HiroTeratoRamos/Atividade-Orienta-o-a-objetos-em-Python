import pygame
import random
import math

pygame.init()

LARGURA = 800
ALTURA = 600
FPS = 60

BRANCO = (255, 255, 255)
PRETO = (0, 0, 0)
AZUL = (0, 0, 255)
VERMELHO = (255, 0, 0)
VERDE = (0, 255, 0)
AMARELO = (255, 255, 0)
ROXO = (128, 0, 128)
LARANJA = (255, 165, 0)
CYAN = (0, 255, 255)

MENU = 'MENU'
JOGANDO = 'JOGANDO'
GAME_OVER = 'GAME_OVER'

class Nave:
    def _init_(self, x, y):
        self.x = x
        self.y = y
        self.largura = 50
        self.altura = 30
        self.velocidade = 5
        self.vida = 100
        self.vida_maxima = 100
        
    def mover(self, teclas):
        if teclas[pygame.K_LEFT] and self.x > 0:
            self.x -= self.velocidade
        if teclas[pygame.K_RIGHT] and self.x < LARGURA - self.largura:
            self.x += self.velocidade
        if teclas[pygame.K_UP] and self.y > 0:
            self.y -= self.velocidade
        if teclas[pygame.K_DOWN] and self.y < ALTURA - self.altura:
            self.y += self.velocidade
    
    def atirar(self):
        return Projetil(self.x + self.largura//2, self.y)
    
    def desenhar(self, tela):
        pygame.draw.polygon(tela, AZUL, [
            (self.x + self.largura//2, self.y),
            (self.x, self.y + self.altura),
            (self.x + self.largura//4, self.y + self.altura - 5),
            (self.x + 3*self.largura//4, self.y + self.altura - 5),
            (self.x + self.largura, self.y + self.altura)
        ])
        
        barra_largura = self.largura
        barra_altura = 5
        vida_percentual = self.vida / self.vida_maxima
        
        pygame.draw.rect(tela, VERMELHO, 
                        (self.x, self.y - 10, barra_largura, barra_altura))
        pygame.draw.rect(tela, VERDE, 
                        (self.x, self.y - 10, barra_largura * vida_percentual, barra_altura))

class Asteroide:
    def _init_(self, x, y, **kwargs):
        self.x = x
        self.y = y
        self.raio = kwargs.get('raio', random.randint(20, 40))
        self.velocidade_x = kwargs.get('velocidade_x', random.randint(-3, 3))
        self.velocidade_y = kwargs.get('velocidade_y', random.randint(1, 4))
        self.cor = kwargs.get('cor', VERMELHO)
        self.pontos = kwargs.get('pontos', 10)
        self.tipo = kwargs.get('tipo', 'normal')
        self.vida = kwargs.get('vida', 1)
        self.vida_maxima = self.vida
        
        if self.tipo == 'super':
            self.raio = kwargs.get('raio', random.randint(35, 55))
            self.cor = kwargs.get('cor', ROXO)
            self.pontos = kwargs.get('pontos', 50)
            self.vida = kwargs.get('vida', 3)
            self.vida_maxima = self.vida
            self.velocidade_y = kwargs.get('velocidade_y', random.randint(1, 3))
        elif self.tipo == 'rapido':
            self.raio = kwargs.get('raio', random.randint(15, 25))
            self.cor = kwargs.get('cor', LARANJA)
            self.pontos = kwargs.get('pontos', 25)
            self.velocidade_y = kwargs.get('velocidade_y', random.randint(3, 6))
        
    def mover(self):
        self.x += self.velocidade_x
        self.y += self.velocidade_y
        
        if self.x <= self.raio or self.x >= LARGURA - self.raio:
            self.velocidade_x *= -1
    
    def desenhar(self, tela):
        pygame.draw.circle(tela, self.cor, (int(self.x), int(self.y)), self.raio)
        
        if self.tipo == 'super':
            pygame.draw.circle(tela, BRANCO, (int(self.x), int(self.y)), self.raio, 3)
            pygame.draw.circle(tela, CYAN, (int(self.x), int(self.y)), self.raio//3)
        
        if self.vida_maxima > 1:
            barra_largura = self.raio * 2
            barra_altura = 4
            vida_percentual = self.vida / self.vida_maxima
            
            barra_x = self.x - self.raio
            barra_y = self.y - self.raio - 8
            
            pygame.draw.rect(tela, PRETO, (barra_x, barra_y, barra_largura, barra_altura))
            pygame.draw.rect(tela, VERDE, (barra_x, barra_y, barra_largura * vida_percentual, barra_altura))
    
    def fora_da_tela(self):
        return self.y > ALTURA + self.raio
    
    def colidiu_com(self, outro_objeto):
        if hasattr(outro_objeto, 'raio'):
            distancia = math.sqrt((self.x - outro_objeto.x)*2 + (self.y - outro_objeto.y)*2)
            return distancia < self.raio + outro_objeto.raio
        else:
            return (outro_objeto.x < self.x + self.raio and
                    outro_objeto.x + outro_objeto.largura > self.x - self.raio and
                    outro_objeto.y < self.y + self.raio and
                    outro_objeto.y + outro_objeto.altura > self.y - self.raio)
    
    def receber_dano(self):
        self.vida -= 1
        return self.vida <= 0

class Projetil:
    def _init_(self, x, y):
        self.x = x
        self.y = y
        self.raio = 5
        self.velocidade = 8
        
    def mover(self):
        self.y -= self.velocidade
    
    def desenhar(self, tela):
        pygame.draw.circle(tela, AMARELO, (int(self.x), int(self.y)), self.raio)
        pygame.draw.circle(tela, BRANCO, (int(self.x), int(self.y)), self.raio//2)
    
    def fora_da_tela(self):
        return self.y < -self.raio

class Jogo:
    def _init_(self):
        self.tela = pygame.display.set_mode((LARGURA, ALTURA))
        pygame.display.set_caption("Jogo da Nave")
        self.clock = pygame.time.Clock()
        
        self.state = MENU
        
        self.nave = Nave(LARGURA//2, ALTURA - 100)
        self.asteroides = []
        self.projeteis = []
        self.pontuacao = 0
        self.tempo_ultimo_asteroide = 0
        self.tempo_jogo = 0
        
        self.fonte_grande = pygame.font.Font(None, 72)
        self.fonte_media = pygame.font.Font(None, 48)
        self.fonte_pequena = pygame.font.Font(None, 24)
        
        self.asteroides_destruidos = 0
        self.super_asteroides_destruidos = 0
        
    def gerar_asteroide(self):
        tempo_atual = pygame.time.get_ticks()
        if tempo_atual - self.tempo_ultimo_asteroide > 1000:
            x = random.randint(50, LARGURA - 50)
            y = -50
            
            chance = random.random()
            
            if chance < 0.05:
                asteroide = Asteroide(x, y, tipo='super')
            elif chance < 0.15:
                asteroide = Asteroide(x, y, tipo='rapido')
            else:
                asteroide = Asteroide(x, y, tipo='normal')
                
            self.asteroides.append(asteroide)
            self.tempo_ultimo_asteroide = tempo_atual
    
    def processar_eventos_menu(self):
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return False
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_SPACE:
                    self.iniciar_jogo()
                elif evento.key == pygame.K_ESCAPE:
                    return False
        return True
    
    def processar_eventos_jogo(self):
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return False
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_SPACE:
                    self.projeteis.append(self.nave.atirar())
                elif evento.key == pygame.K_ESCAPE:
                    self.state = MENU
        return True
    
    def processar_eventos_game_over(self):
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return False
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_SPACE:
                    self.state = MENU
                elif evento.key == pygame.K_ESCAPE:
                    return False
        return True
    
    def iniciar_jogo(self):
        self.state = JOGANDO
        self.nave = Nave(LARGURA//2, ALTURA - 100)
        self.asteroides = []
        self.projeteis = []
        self.pontuacao = 0
        self.tempo_ultimo_asteroide = 0
        self.tempo_jogo = pygame.time.get_ticks()
        self.asteroides_destruidos = 0
        self.super_asteroides_destruidos = 0
    
    def atualizar_jogo(self):
        teclas = pygame.key.get_pressed()
        self.nave.mover(teclas)
        
        self.gerar_asteroide()
        
        for asteroide in self.asteroides[:]:
            asteroide.mover()
            if asteroide.fora_da_tela():
                self.asteroides.remove(asteroide)
            elif asteroide.colidiu_com(self.nave):
                dano = 15 if asteroide.tipo == 'super' else 10
                self.nave.vida -= dano
                self.asteroides.remove(asteroide)
                if self.nave.vida <= 0:
                    self.state = GAME_OVER
                    return
        
        for projetil in self.projeteis[:]:
            projetil.mover()
            if projetil.fora_da_tela():
                self.projeteis.remove(projetil)
            else:
                for asteroide in self.asteroides[:]:
                    if asteroide.colidiu_com(projetil):
                        if asteroide.receber_dano():
                            self.pontuacao += asteroide.pontos
                            self.asteroides_destruidos += 1
                            if asteroide.tipo == 'super':
                                self.super_asteroides_destruidos += 1
                            self.asteroides.remove(asteroide)
                        self.projeteis.remove(projetil)
                        break
    
    def desenhar_menu(self):
        self.tela.fill(PRETO)
        
        titulo = self.fonte_grande.render("JOGO DA NAVE", True, CYAN)
        rect_titulo = titulo.get_rect(center=(LARGURA//2, 150))
        self.tela.blit(titulo, rect_titulo)
        
        subtitulo = self.fonte_media.render("UI, Feedback e Interação", True, AMARELO)
        rect_subtitulo = subtitulo.get_rect(center=(LARGURA//2, 200))
        self.tela.blit(subtitulo, rect_subtitulo)
        
        instrucoes = [
            "ESPAÇO - Iniciar Jogo",
            "",
            "CONTROLES:",
            "Setas - Mover nave",
            "Espaço - Atirar",
            "ESC - Menu",
            "",
            "TIPOS DE ASTEROIDES:",
            "Vermelho - Normal (10 pts)",
            "Laranja - Rápido (25 pts)", 
            "Roxo - Super (50 pts, 3 vidas)"
        ]
        
        y_offset = 280
        for instrucao in instrucoes:
            if instrucao == "":
                y_offset += 20
                continue
            cor = BRANCO
            if "CONTROLES:" in instrucao or "TIPOS DE ASTEROIDES:" in instrucao:
                cor = VERDE
            elif "Vermelho" in instrucao:
                cor = VERMELHO
            elif "Laranja" in instrucao:
                cor = LARANJA
            elif "Roxo" in instrucao:
                cor = ROXO
                
            texto = self.fonte_pequena.render(instrucao, True, cor)
            rect_texto = texto.get_rect(center=(LARGURA//2, y_offset))
            self.tela.blit(texto, rect_texto)
            y_offset += 25
    
    def desenhar_jogo(self):
        self.tela.fill(PRETO)
        
        self.nave.desenhar(self.tela)
        
        for asteroide in self.asteroides:
            asteroide.desenhar(self.tela)
        
        for projetil in self.projeteis:
            projetil.desenhar(self.tela)
        
        tempo_decorrido = (pygame.time.get_ticks() - self.tempo_jogo) // 1000
        
        textos_hud = [
            f"Pontuação: {self.pontuacao}",
            f"Vida: {self.nave.vida}/{self.nave.vida_maxima}",
            f"Tempo: {tempo_decorrido}s",
            f"Asteroides: {self.asteroides_destruidos}",
            f"Super Asteroides: {self.super_asteroides_destruidos}"
        ]
        
        for i, texto in enumerate(textos_hud):
            superficie = self.fonte_pequena.render(texto, True, BRANCO)
            self.tela.blit(superficie, (10, 10 + i * 25))
        
        instrucao = self.fonte_pequena.render("ESC: Menu", True, BRANCO)
        self.tela.blit(instrucao, (LARGURA - 100, 10))
    
    def desenhar_game_over(self):
        self.tela.fill(PRETO)
        
        texto_game_over = self.fonte_grande.render("GAME OVER", True, VERMELHO)
        rect_game_over = texto_game_over.get_rect(center=(LARGURA//2, 180))
        self.tela.blit(texto_game_over, rect_game_over)
        
        tempo_total = (pygame.time.get_ticks() - self.tempo_jogo) // 1000
        
        estatisticas = [
            f"Pontuação Final: {self.pontuacao}",
            f"Tempo Sobrevivido: {tempo_total}s",
            f"Asteroides Destruídos: {self.asteroides_destruidos}",
            f"Super Asteroides: {self.super_asteroides_destruidos}",
            "",
            "ESPAÇO - Menu Principal",
            "ESC - Sair"
        ]
        
        y_offset = 250
        for stat in estatisticas:
            if stat == "":
                y_offset += 20
                continue
            cor = AMARELO if "ESPAÇO" in stat or "ESC" in stat else BRANCO
            texto = self.fonte_pequena.render(stat, True, cor)
            rect_texto = texto.get_rect(center=(LARGURA//2, y_offset))
            self.tela.blit(texto, rect_texto)
            y_offset += 30
    
    def rodar(self):
        rodando = True
        
        while rodando:
            self.clock.tick(FPS)
            
            if self.state == MENU:
                rodando = self.processar_eventos_menu()
                self.desenhar_menu()
            elif self.state == JOGANDO:
                rodando = self.processar_eventos_jogo()
                if rodando and self.state == JOGANDO:
                    self.atualizar_jogo()
                self.desenhar_jogo()
            elif self.state == GAME_OVER:
                rodando = self.processar_eventos_game_over()
                self.desenhar_game_over()
            
            pygame.display.flip()
        
        pygame.quit()

if _name_ == "_main_":
    jogo = Jogo()
    jogo.rodar()