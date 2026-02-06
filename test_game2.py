import pygame
import sys
import math

# Инициализация Pygame
pygame.init()
pygame.font.init()

# Настройки окна
WIDTH, HEIGHT = 800, 600
FPS = 60

# Цвета
SKY_BLUE = (135, 206, 235)
RED = (255, 50, 50)
DARK_RED = (200, 0, 0)
GREEN = (0, 180, 0)
BROWN = (139, 69, 19)
DARK_BROWN = (101, 67, 33)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
YELLOW = (255, 255, 0)
GOLD = (255, 215, 0)
DARK_BLUE = (0, 0, 139)
WOOD_BROWN = (101, 67, 33)
PLATFORM_GREEN = (34, 139, 34)
PLATFORM_BROWN = (160, 82, 45)

class Player:
    def __init__(self, x, y):
        self.width = 40
        self.height = 40
        self.rect = pygame.Rect(x, y, self.width, self.height)
        
        # Физика
        self.vel_x = 0
        self.vel_y = 0
        self.gravity = 0.8
        self.jump_strength = -15
        self.move_speed = 8
        self.on_ground = False
        
        # Анимация
        self.animation_counter = 0
        self.color = RED
        self.original_color = RED
        
        # Состояние
        self.is_moving = False
        self.facing_right = True
        
    def update(self, platforms):
        # Движение по горизонтали
        keys = pygame.key.get_pressed()
        self.vel_x = 0
        self.is_moving = False
        
        if keys[pygame.K_LEFT]:
            self.vel_x = -self.move_speed
            self.is_moving = True
            self.facing_right = False
        if keys[pygame.K_RIGHT]:
            self.vel_x = self.move_speed
            self.is_moving = True
            self.facing_right = True
            
        # Прыжок
        if keys[pygame.K_SPACE] or keys[pygame.K_UP]:
            if self.on_ground:
                self.vel_y = self.jump_strength
                self.on_ground = False
        
        # Гравитация
        self.vel_y += self.gravity
        if self.vel_y > 20:  # Терминальная скорость
            self.vel_y = 20
            
        # Обновление позиции X
        self.rect.x += self.vel_x
        
        # Коллизии по X
        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                if self.vel_x > 0:
                    self.rect.right = platform.rect.left
                elif self.vel_x < 0:
                    self.rect.left = platform.rect.right
        
        # Обновление позиции Y
        self.rect.y += self.vel_y
        self.on_ground = False
        
        # Коллизии по Y
        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                if self.vel_y > 0:
                    self.rect.bottom = platform.rect.top
                    self.on_ground = True
                    self.vel_y = 0
                elif self.vel_y < 0:
                    self.rect.top = platform.rect.bottom
                    self.vel_y = 0
        
        # Границы экрана
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > WIDTH:
            self.rect.right = WIDTH
        if self.rect.top < 0:
            self.rect.top = 0
            self.vel_y = 0
            
        # Анимация
        self.animation_counter += 1
        if self.is_moving and self.on_ground:
            # Мигание при движении
            if self.animation_counter % 10 < 5:
                self.color = (255, 100, 100)  # Светло-красный
            else:
                self.color = self.original_color
        else:
            self.color = self.original_color
            
        # Эффект прыжка
        if not self.on_ground:
            self.color = (255, 150, 150)  # Более светлый красный в прыжке
    
    def draw(self, screen):
        # Рисуем игрока с тенями для объема
        pygame.draw.rect(screen, (200, 0, 0), self.rect)  # Темно-красная тень
        pygame.draw.rect(screen, self.color, self.rect.inflate(-4, -4))
        
        # Глаза
        eye_x = self.rect.centerx + (5 if self.facing_right else -5)
        pygame.draw.circle(screen, WHITE, (eye_x, self.rect.centery - 5), 6)
        pygame.draw.circle(screen, BLACK, (eye_x, self.rect.centery - 5), 3)
        
        # Улыбка
        smile_y = self.rect.centery + 5
        start_x = self.rect.centerx - 8
        end_x = self.rect.centerx + 8
        if self.facing_right:
            pygame.draw.arc(screen, BLACK, 
                           (self.rect.centerx - 10, smile_y - 5, 20, 10),
                           0, math.pi, 2)
        else:
            pygame.draw.arc(screen, BLACK, 
                           (self.rect.centerx - 10, smile_y - 5, 20, 10),
                           math.pi, 2*math.pi, 2)

class Platform:
    def __init__(self, x, y, width, height, color_type="green"):
        self.rect = pygame.Rect(x, y, width, height)
        self.color_type = color_type
        
        if color_type == "green":
            self.base_color = PLATFORM_GREEN
            self.top_color = (50, 205, 50)
            self.shadow_color = (0, 100, 0)
        elif color_type == "brown":
            self.base_color = PLATFORM_BROWN
            self.top_color = (139, 69, 19)
            self.shadow_color = (101, 50, 19)
        elif color_type == "red":
            self.base_color = DARK_RED
            self.top_color = RED
            self.shadow_color = (150, 0, 0)
        else:  # земля
            self.base_color = DARK_BROWN
            self.top_color = BROWN
            self.shadow_color = (85, 50, 30)
            
        self.is_victory = (color_type == "red")
    
    def draw(self, screen):
        # Тень
        pygame.draw.rect(screen, self.shadow_color, 
                        (self.rect.x + 3, self.rect.y + 3, 
                         self.rect.width, self.rect.height))
        
        # Основная платформа
        pygame.draw.rect(screen, self.base_color, self.rect)
        
        # Верхняя часть (светлее)
        top_rect = pygame.Rect(self.rect.x, self.rect.y, 
                              self.rect.width, self.rect.height // 3)
        pygame.draw.rect(screen, self.top_color, top_rect)
        
        # Текстура - линии на боках
        pygame.draw.line(screen, self.shadow_color,
                        (self.rect.left, self.rect.top),
                        (self.rect.left, self.rect.bottom), 2)
        pygame.draw.line(screen, self.top_color,
                        (self.rect.right, self.rect.top),
                        (self.rect.right, self.rect.bottom), 2)

class VictoryFlag:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.pole_height = 50
        self.flag_width = 30
        self.flag_height = 20
        self.wave_offset = 0
        
    def update(self):
        self.wave_offset = (self.wave_offset + 0.1) % (2 * math.pi)
    
    def draw(self, screen):
        # Флагшток
        pygame.draw.line(screen, BLACK, 
                        (self.x, self.y),
                        (self.x, self.y - self.pole_height), 4)
        
        # Флаг (треугольник с волной)
        points = []
        for i in range(10):
            t = i / 9.0
            wave = math.sin(t * math.pi + self.wave_offset) * 3
            px = self.x + t * self.flag_width
            py = self.y - self.pole_height + 10 + wave
            points.append((px, py))
        
        # Добавляем точку на флагштоке для закрытия треугольника
        points.append((self.x, self.y - self.pole_height + 10))
        
        if len(points) >= 3:
            pygame.draw.polygon(screen, RED, points)
            pygame.draw.polygon(screen, BLACK, points, 2)

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Платформер на Pygame")
        self.clock = pygame.time.Clock()
        
        # Шрифты
        self.title_font = pygame.font.SysFont("arial", 32, bold=True)
        self.normal_font = pygame.font.SysFont("arial", 14)
        self.small_font = pygame.font.SysFont("arial", 12)
        
        # Игровые объекты
        self.platforms = []
        self.victory_platform = None
        self.victory_flag = None
        self.player = None
        self.victory_animation_counter = 0
        
        # Состояние игры
        self.game_active = True
        self.show_victory_screen = False
        self.victory_blink_counter = 0
        
        # Эффекты
        self.particles = []
        
        self.reset_game()
        
        # Инструкция при запуске
        self.show_instructions = True
        self.instruction_alpha = 255
        
    def reset_game(self):
        """Сброс игры к начальному состоянию"""
        self.platforms.clear()
        self.particles.clear()
        
        # Создание игрока
        self.player = Player(50, 450)
        
        # Создание уровня (платформы)
        self.create_level()
        
        # Сброс состояния
        self.game_active = True
        self.show_victory_screen = False
        self.victory_animation_counter = 0
        self.victory_blink_counter = 0
    
    def create_level(self):
        """Создание уровня с платформами"""
        
        # Пол (земля)
        self.platforms.append(Platform(0, 550, WIDTH, 50, "ground"))
        
        # Основные платформы
        platforms_data = [
            # (x, y, ширина, высота, тип)
            (100, 480, 150, 20, "green"),
            (300, 420, 150, 20, "green"),
            (500, 380, 150, 20, "green"),
            (200, 320, 150, 20, "green"),
            (450, 260, 150, 20, "green"),
            (100, 200, 150, 20, "green"),
            (350, 160, 150, 20, "green"),
            
            # Победная платформа
            (480, 120, 150, 20, "red"),
            
            # Дополнительные платформы
            (50, 420, 100, 20, "brown"),
            (400, 340, 100, 20, "brown"),
            (250, 240, 50, 20, "brown"),
            (600, 200, 50, 20, "brown"),
        ]
        
        for x, y, width, height, color_type in platforms_data:
            platform = Platform(x, y, width, height, color_type)
            self.platforms.append(platform)
            
            if color_type == "red":
                self.victory_platform = platform
                self.victory_flag = VictoryFlag(x + width + 10, y)
    
    def check_victory(self):
        """Проверка достижения победной платформы"""
        if not self.game_active or not self.victory_platform:
            return False
        
        # Проверяем, стоит ли игрок на победной платформе
        if (self.player.rect.colliderect(self.victory_platform.rect) and
            abs(self.player.rect.bottom - self.victory_platform.rect.top) < 10 and
            self.player.on_ground):
            
            self.game_active = False
            self.show_victory_screen = True
            
            # Создаем победные частицы
            for _ in range(30):
                self.create_particle(
                    self.victory_platform.rect.centerx,
                    self.victory_platform.rect.top,
                    color=GOLD
                )
            
            return True
        
        return False
    
    def create_particle(self, x, y, color=GOLD):
        """Создание частицы для эффектов"""
        self.particles.append({
            'x': x,
            'y': y,
            'color': color,
            'size': pygame.Vector2(5, 5),
            'velocity': pygame.Vector2(
                (pygame.time.get_ticks() % 20) - 10,
                -15 - (pygame.time.get_ticks() % 10)
            ),
            'gravity': 0.5,
            'life': 60
        })
    
    def update_particles(self):
        """Обновление частиц"""
        for particle in self.particles[:]:
            particle['velocity'].y += particle['gravity']
            particle['x'] += particle['velocity'].x
            particle['y'] += particle['velocity'].y
            particle['life'] -= 1
            
            # Уменьшение размера
            particle['size'].x = max(0, particle['size'].x - 0.1)
            particle['size'].y = max(0, particle['size'].y - 0.1)
            
            if particle['life'] <= 0:
                self.particles.remove(particle)
    
    def draw_particles(self):
        """Отрисовка частиц"""
        for particle in self.particles:
            alpha = int(255 * (particle['life'] / 60))
            color_with_alpha = (*particle['color'], alpha)
            
            # Создаем поверхность с альфа-каналом
            surf = pygame.Surface((int(particle['size'].x), int(particle['size'].y)), pygame.SRCALPHA)
            pygame.draw.ellipse(surf, color_with_alpha, (0, 0, particle['size'].x, particle['size'].y))
            self.screen.blit(surf, (int(particle['x']), int(particle['y'])))
    
    def handle_events(self):
        """Обработка событий"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                
                # Перезапуск игры
                if event.key == pygame.K_r and not self.game_active:
                    self.reset_game()
                
                # Скрыть инструкцию
                if event.key == pygame.K_RETURN and self.show_instructions:
                    self.show_instructions = False
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if self.show_victory_screen:
                    # Проверка кликов по кнопкам на экране победы
                    mouse_pos = pygame.mouse.get_pos()
                    
                    # Кнопка "Еще раз"
                    restart_rect = pygame.Rect(WIDTH//2 - 100, HEIGHT//2 + 40, 90, 40)
                    if restart_rect.collidepoint(mouse_pos):
                        self.reset_game()
                    
                    # Кнопка "Выйти"
                    quit_rect = pygame.Rect(WIDTH//2 + 10, HEIGHT//2 + 40, 90, 40)
                    if quit_rect.collidepoint(mouse_pos):
                        pygame.quit()
                        sys.exit()
    
    def draw_victory_screen(self):
        """Отрисовка экрана победы"""
        # Полупрозрачное наложение
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        self.screen.blit(overlay, (0, 0))
        
        # Окно победы
        window_rect = pygame.Rect(WIDTH//2 - 200, HEIGHT//2 - 100, 400, 200)
        pygame.draw.rect(self.screen, GOLD, window_rect)
        pygame.draw.rect(self.screen, RED, window_rect, 5)
        
        # Заголовок с анимацией
        self.victory_blink_counter += 1
        blink_factor = abs(math.sin(self.victory_blink_counter * 0.1))
        title_color = (
            int(255 * blink_factor),
            0,
            0
        )
        
        title = self.title_font.render("🎉 УРОВЕНЬ ПРОЙДЕН! 🎉", True, title_color)
        self.screen.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//2 - 80))
        
        # Текст
        text = self.normal_font.render("Вы добрались до финиша!", True, BLACK)
        self.screen.blit(text, (WIDTH//2 - text.get_width()//2, HEIGHT//2 - 30))
        
        text2 = self.normal_font.render("Неплохая работа!", True, BLACK)
        self.screen.blit(text2, (WIDTH//2 - text2.get_width()//2, HEIGHT//2))
        
        # Кнопки
        # Кнопка "Еще раз"
        restart_rect = pygame.Rect(WIDTH//2 - 100, HEIGHT//2 + 40, 90, 40)
        pygame.draw.rect(self.screen, GREEN, restart_rect)
        pygame.draw.rect(self.screen, BLACK, restart_rect, 2)
        restart_text = self.normal_font.render("Еще раз", True, WHITE)
        self.screen.blit(restart_text, 
                        (restart_rect.centerx - restart_text.get_width()//2,
                         restart_rect.centery - restart_text.get_height()//2))
        
        # Кнопка "Выйти"
        quit_rect = pygame.Rect(WIDTH//2 + 10, HEIGHT//2 + 40, 90, 40)
        pygame.draw.rect(self.screen, RED, quit_rect)
        pygame.draw.rect(self.screen, BLACK, quit_rect, 2)
        quit_text = self.normal_font.render("Выйти", True, WHITE)
        self.screen.blit(quit_text, 
                        (quit_rect.centerx - quit_text.get_width()//2,
                         quit_rect.centery - quit_text.get_height()//2))
        
        # Инструкция
        hint = self.small_font.render("Или нажмите R для перезапуска", True, WHITE)
        self.screen.blit(hint, (WIDTH//2 - hint.get_width()//2, HEIGHT//2 + 100))
    
    def draw_instructions(self):
        """Отрисовка инструкции"""
        # Затемнение фона
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        self.screen.blit(overlay, (0, 0))
        
        # Окно инструкции
        window_rect = pygame.Rect(WIDTH//2 - 250, HEIGHT//2 - 150, 500, 300)
        pygame.draw.rect(self.screen, (50, 50, 150), window_rect)
        pygame.draw.rect(self.screen, WHITE, window_rect, 3)
        
        # Заголовок
        title = self.title_font.render("🎮 ИНСТРУКЦИЯ", True, YELLOW)
        self.screen.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//2 - 130))
        
        # Текст инструкции
        instructions = [
            "УПРАВЛЕНИЕ:",
            "← → - движение влево/вправо",
            "Space или ↑ - прыжок",
            "",
            "ЦЕЛЬ:",
            "Доберись до КРАСНОЙ платформы с флагом!",
            "",
            "Нажмите Enter чтобы начать"
        ]
        
        for i, line in enumerate(instructions):
            color = YELLOW if "УПРАВЛЕНИЕ" in line or "ЦЕЛЬ" in line else WHITE
            text = self.normal_font.render(line, True, color)
            self.screen.blit(text, 
                           (WIDTH//2 - text.get_width()//2,
                            HEIGHT//2 - 70 + i * 30))
    
    def draw_hud(self):
        """Отрисовка интерфейса"""
        # Инструкция в углу
        instruction = self.small_font.render("Доберись до красной платформы!", True, DARK_BLUE)
        self.screen.blit(instruction, (150, 30))
        
        # Отладочная информация (как в оригинале)
        if self.game_active:
            status = f"На земле: {self.player.on_ground} | Vy: {self.player.vel_y:.1f}"
            status_text = self.small_font.render(status, True, WHITE)
            self.screen.blit(status_text, (WIDTH - 10, 10))
            
            # Рамка вокруг игрока для отладки
            pygame.draw.rect(self.screen, YELLOW, self.player.rect, 1)
    
    def draw_victory_zone(self):
        """Отрисовка финишной зоны"""
        if not self.victory_platform:
            return
            
        # Белые полоски на платформе
        stripe_y1 = self.victory_platform.rect.y + 5
        stripe_y2 = self.victory_platform.rect.y + 15
        pygame.draw.line(self.screen, WHITE,
                        (self.victory_platform.rect.x, stripe_y1),
                        (self.victory_platform.rect.right, stripe_y1), 3)
        pygame.draw.line(self.screen, WHITE,
                        (self.victory_platform.rect.x, stripe_y2),
                        (self.victory_platform.rect.right, stripe_y2), 3)
        
        # Флаг
        if self.victory_flag:
            self.victory_flag.update()
            self.victory_flag.draw(self.screen)
        
        # Надпись "ФИНИШ"
        center_x = self.victory_platform.rect.centerx
        finish_text = self.normal_font.render("ФИНИШ", True, BLACK)
        self.screen.blit(finish_text, (center_x - finish_text.get_width()//2,
                                      self.victory_platform.rect.y - 30))
        
        # Стрелка
        arrow_y = self.victory_platform.rect.y - 15
        pygame.draw.line(self.screen, BLACK,
                        (center_x, arrow_y),
                        (center_x, self.victory_platform.rect.y - 5), 2)
        # Наконечник стрелки
        pygame.draw.polygon(self.screen, BLACK, [
            (center_x, self.victory_platform.rect.y - 5),
            (center_x - 5, self.victory_platform.rect.y - 15),
            (center_x + 5, self.victory_platform.rect.y - 15)
        ])
    
    def run(self):
        """Основной игровой цикл"""
        while True:
            self.handle_events()
            
            # Обновление
            if self.game_active:
                self.player.update(self.platforms)
                self.check_victory()
            
            self.update_particles()
            
            # Отрисовка
            self.screen.fill(SKY_BLUE)
            
            # Рисуем все платформы
            for platform in self.platforms:
                platform.draw(self.screen)
            
            # Рисуем финишную зону
            self.draw_victory_zone()
            
            # Рисуем игрока
            if self.player:
                self.player.draw(self.screen)
            
            # Рисуем частицы
            self.draw_particles()
            
            # Рисуем HUD
            self.draw_hud()
            
            # Рисуем экран победы
            if self.show_victory_screen:
                self.draw_victory_screen()
            
            # Рисуем инструкцию
            if self.show_instructions:
                self.draw_instructions()
            
            # Обновление экрана
            pygame.display.flip()
            self.clock.tick(FPS)

if __name__ == "__main__":
    game = Game()
    game.run()