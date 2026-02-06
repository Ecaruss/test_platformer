import tkinter as tk
from tkinter import messagebox
import sys

# Настройки окна
WIDTH, HEIGHT = 800, 600

class Game:
    def __init__(self, root):
        self.root = root
        self.root.title("Платформер на Tkinter")
        
        # Создаем холст для рисования
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="skyblue")
        self.canvas.pack()
        
        # Игровые переменные
        self.game_active = True
        
        # Физика
        self.vel_y = 0
        self.vel_x = 0
        self.gravity = 0.8
        self.on_ground = False
        self.jump_strength = -15
        self.move_speed = 8
        
        # Состояния клавиш
        self.keys_pressed = {"left": False, "right": False, "up": False}
        
        # Списки для хранения объектов
        self.platforms = []
        self.victory_platform = None
        
        # Создаем игровые объекты
        self.create_player()
        self.create_level()
        
        # Привязка клавиш
        self.root.bind("<KeyPress>", self.key_press)
        self.root.bind("<KeyRelease>", self.key_release)
        
        # Фокус на окне для работы клавиш
        self.root.focus_set()
        
        self.update()
    
    def create_player(self):
        """Создание игрока"""
        self.player = self.canvas.create_rectangle(
            50, 450, 90, 490, 
            fill="red", outline="black", width=2,
            tags="player"
        )
        self.player_width = 40
        self.player_height = 40
    
    def create_level(self):
        """Создание уровня с платформами и зоной победы"""
        
        # Основа (земля)
        self.floor = self.canvas.create_rectangle(
            0, 550, WIDTH, 600, 
            fill="#654321", outline="", tags="platform"
        )
        self.platforms.append(self.floor)
        
        # Платформы для прохождения
        platforms_data = [
            # (x1, y1, x2, y2, цвет, название)
            (100, 480, 250, 500, "green", "platform1"),
            (300, 420, 450, 440, "green", "platform2"),
            (500, 380, 650, 400, "green", "platform3"),
            (200, 320, 350, 340, "green", "platform4"),
            (450, 260, 600, 280, "green", "platform5"),
            (100, 200, 250, 220, "green", "platform6"),
            (350, 160, 500, 180, "green", "platform7"),
            # Победная платформа (Теперь красная)
            (480, 120, 630, 140, "red", "victory_platform"),
            
            # Дополнительные платформы
            (50, 420, 150, 440, "brown", "help1"),
            (400, 340, 500, 360, "brown", "help2"),
            (250, 240, 300, 260, "brown", "help3"),
            (600, 200, 650, 220, "brown", "help4"),
        ]
        
        for x1, y1, x2, y2, color, name in platforms_data:
            platform = self.canvas.create_rectangle(
                x1, y1, x2, y2, 
                fill=color, outline="black", width=1,
                tags=("platform", name)
            )
            self.platforms.append(platform)
            
            if name == "victory_platform":
                self.victory_platform = platform
        
        # Визуальная зона победы (ФИНИШ, флаг, полоски)
        self.create_victory_zone()
    
    def create_victory_zone(self):
        """Оформление финишной зоны"""
        
        # 1. Рисуем белые полоски на красной платформе
        # Платформа находится от y=120 до y=140. Рисуем линии на этих координатах.
        # x1=480, x2=630
        self.canvas.create_line(480, 125, 630, 125, fill="white", width=3, tags="victory_decor")
        self.canvas.create_line(480, 135, 630, 135, fill="white", width=3, tags="victory_decor")
        
        # 2. Флагшток и флаг
        # Ставим флагшток справа от платформы
        pole_x = 640
        pole_bottom_y = 140
        pole_top_y = 90
        
        # Шток
        self.canvas.create_line(
            pole_x, pole_bottom_y, pole_x, pole_top_y,
            width=3, fill="black", tags="victory_decor"
        )
        
        # Красный флаг (треугольник)
        self.canvas.create_polygon(
            pole_x, pole_top_y,
            pole_x + 30, pole_top_y + 10,
            pole_x, pole_top_y + 20,
            fill="red", outline="black", tags="victory_decor"
        )
        
        # 3. Надпись "ФИНИШ"
        center_x = (480 + 630) / 2
        self.canvas.create_text(
            center_x, 90, text="ФИНИШ",
            fill="black", font=("Arial", 14, "bold"),
            tags="victory_decor"
        )
        
        # 4. Стрелка указывающая вниз на платформу
        self.canvas.create_line(
            center_x, 100, center_x, 115,
            arrow=tk.LAST, fill="black", width=2,
            tags="victory_decor"
        )
        
        # 5. Инструкция (текст изменен)
        self.canvas.create_text(
            150, 30, text="Доберись до красной платформы!", 
            fill="darkblue", font=("Arial", 12, "bold"),
            width=300, 
            justify=tk.CENTER
        )
    
    def key_press(self, event):
        """Обработка нажатия клавиш"""
        if not self.game_active:
            return
            
        if event.keysym == "Left":
            self.keys_pressed["left"] = True
        elif event.keysym == "Right":
            self.keys_pressed["right"] = True
        elif event.keysym in ("space", "Up"):
            self.keys_pressed["up"] = True
            self.jump()
    
    def key_release(self, event):
        """Обработка отпускания клавиш"""
        if not self.game_active:
            return
            
        if event.keysym == "Left":
            self.keys_pressed["left"] = False
        elif event.keysym == "Right":
            self.keys_pressed["right"] = False
        elif event.keysym in ("space", "Up"):
            self.keys_pressed["up"] = False
    
    def jump(self):
        """Прыжок игрока"""
        if self.on_ground and self.game_active:
            self.vel_y = self.jump_strength
            self.on_ground = False
    
    def move_player(self):
        """Движение игрока по горизонтали"""
        if not self.game_active:
            return
            
        self.vel_x = 0
        
        if self.keys_pressed["left"]:
            self.vel_x = -self.move_speed
        if self.keys_pressed["right"]:
            self.vel_x = self.move_speed
            
        # Проверяем столкновения по горизонтали
        p_pos = self.canvas.coords(self.player)
        new_x1 = p_pos[0] + self.vel_x
        new_x2 = p_pos[2] + self.vel_x
        
        for platform in self.platforms:
            plat_pos = self.canvas.coords(platform)
            
            if (self.vel_x > 0 and 
                new_x2 > plat_pos[0] and 
                p_pos[2] <= plat_pos[0] and
                p_pos[3] > plat_pos[1] + 5 and
                p_pos[1] < plat_pos[3] - 5):
                self.vel_x = min(self.vel_x, plat_pos[0] - p_pos[2])
            
            elif (self.vel_x < 0 and 
                  new_x1 < plat_pos[2] and 
                  p_pos[0] >= plat_pos[2] and
                  p_pos[3] > plat_pos[1] + 5 and
                  p_pos[1] < plat_pos[3] - 5):
                self.vel_x = max(self.vel_x, plat_pos[2] - p_pos[0])
        
        # Двигаем игрока
        self.canvas.move(self.player, self.vel_x, 0)
        
        # Проверяем границы экрана
        p_pos = self.canvas.coords(self.player)
        if p_pos[0] < 0:
            self.canvas.move(self.player, -p_pos[0], 0)
        elif p_pos[2] > WIDTH:
            self.canvas.move(self.player, WIDTH - p_pos[2], 0)
    
    def check_collision(self):
        """Проверка столкновений с платформами"""
        if not self.game_active:
            return False
            
        p_pos = self.canvas.coords(self.player)
        self.on_ground = False
        
        for platform in self.platforms:
            plat_pos = self.canvas.coords(platform)
            
            x_collision = (p_pos[2] > plat_pos[0] and p_pos[0] < plat_pos[2])
            
            if not x_collision:
                continue
                
            # Столкновение сверху
            if (self.vel_y >= 0 and
                p_pos[3] <= plat_pos[1] + 20 and
                p_pos[3] + self.vel_y >= plat_pos[1]):
                
                self.canvas.move(self.player, 0, plat_pos[1] - p_pos[3])
                self.vel_y = 0
                self.on_ground = True
                return True
            
            # Столкновение снизу
            elif (self.vel_y < 0 and
                  p_pos[1] >= plat_pos[3] - 10 and
                  p_pos[1] + self.vel_y <= plat_pos[3]):
                
                self.canvas.move(self.player, 0, plat_pos[3] - p_pos[1])
                self.vel_y = 0
                return True
        
        return False
    
    def check_victory(self):
        """Проверка достижения зоны победы"""
        if not self.game_active or not self.victory_platform:
            return False
            
        p_pos = self.canvas.coords(self.player)
        victory_pos = self.canvas.coords(self.victory_platform)
        
        if (p_pos[3] >= victory_pos[1] - 2 and
            p_pos[3] <= victory_pos[1] + 10 and
            p_pos[0] < victory_pos[2] and
            p_pos[2] > victory_pos[0] and
            self.on_ground):
            
            if abs(p_pos[3] - victory_pos[1]) < 5:
                self.game_active = False
                self.show_victory_message()
                return True
        
        return False
    
    def show_victory_message(self):
        """Показать сообщение о победе"""
        # Создаем затемняющий прямоугольник
        self.canvas.create_rectangle(
            0, 0, WIDTH, HEIGHT,
            fill="black", stipple="gray50",
            tags="overlay"
        )
        
        # Создаем окно победы
        victory_window = tk.Canvas(
            self.canvas, width=400, height=200,
            bg="gold", highlightthickness=3, highlightbackground="red"
        )
        
        # Текст победы (изменен)
        victory_window.create_text(
            200, 50, text="🎉 УРОВЕНЬ ПРОЙДЕН! 🎉",
            fill="red", font=("Arial", 20, "bold")
        )
        
        # Описание (Убраны лишние строки про визуальную зону)
        victory_window.create_text(
            200, 100, 
            text="Вы добрались до финиша!\nНеплохая работа!",
            fill="black", font=("Arial", 12),
            width=350,
            justify=tk.CENTER
        )
        
        # Функции для кнопок
        def quit_game():
            self.root.destroy()
            sys.exit(0)
        
        # Кнопка выхода
        quit_button = tk.Button(
            victory_window, text="Выйти", 
            command=quit_game,
            bg="red", fg="white", font=("Arial", 10, "bold"),
            padx=10, pady=5, cursor="hand2", width=10
        )
        
        # Кнопка перезапуска
        restart_button = tk.Button(
            victory_window, text="Еще раз", 
            command=self.restart_game,
            bg="green", fg="white", font=("Arial", 10, "bold"),
            padx=10, pady=5, cursor="hand2", width=10
        )
        
        # Помещаем окно победы на холст
        self.canvas.create_window(
            WIDTH/2, HEIGHT/2,
            window=victory_window,
            tags="victory_window"
        )
        
        # Кнопки
        victory_window.create_window(130, 160, window=restart_button)
        victory_window.create_window(270, 160, window=quit_button)
        
        # Анимация победной платформы (мигание красного цвета)
        self.animate_victory_platform()
    
    def animate_victory_platform(self):
        """Анимация победной платформы"""
        if not self.game_active and self.victory_platform:
            # Меняем только красный цвет на более светлый и обратно
            colors = ["red", "#ff6666", "white", "#ff6666", "red"]
            for i in range(5):
                self.root.after(i * 200, lambda c=colors[i]: 
                    self.canvas.itemconfig(self.victory_platform, fill=c))
    
    def restart_game(self):
        """Перезапуск игры"""
        self.canvas.delete("all")
        
        self.game_active = True
        self.keys_pressed = {"left": False, "right": False, "up": False}
        self.vel_y = 0
        self.vel_x = 0
        self.on_ground = False
        self.platforms = []
        self.victory_platform = None
        
        self.create_player()
        self.create_level()
        
        self.canvas.delete("overlay")
        self.canvas.delete("victory_window")
    
    def update(self):
        """Основной игровой цикл"""
        if self.game_active:
            self.vel_y += self.gravity
            self.move_player()
            self.canvas.move(self.player, 0, self.vel_y)
            self.check_collision()
            self.check_victory()
            self.debug_draw()
        
        self.root.after(30, self.update)
    
    def debug_draw(self):
        """Визуализация для отладки"""
        self.canvas.delete("debug")
        
        p_pos = self.canvas.coords(self.player)
        self.canvas.create_rectangle(
            p_pos[0], p_pos[1], p_pos[2], p_pos[3],
            outline="yellow", width=1, tags="debug"
        )
        
        # Текст статуса
        status = f"На земле: {self.on_ground} | Vy: {self.vel_y:.1f}"
        self.canvas.create_text(
            WIDTH - 10, 10, 
            text=status,
            fill="white", font=("Arial", 10), tags="debug",
            anchor="ne" 
        )

# Меню и инструкции
def show_instructions():
    instructions = """
    🎮 УПРАВЛЕНИЕ:
    ← → - движение влево/вправо
    Space или ↑ - прыжок
    
    🎯 ЦЕЛЬ:
    Доберись до КРАСНОЙ платформы с флагом!
    """
    messagebox.showinfo("Инструкция", instructions)

if __name__ == "__main__":
    root = tk.Tk()
    
    menu_bar = tk.Menu(root)
    root.config(menu=menu_bar)
    
    game_menu = tk.Menu(menu_bar, tearoff=0)
    menu_bar.add_cascade(label="Игра", menu=game_menu)
    game_menu.add_command(label="Инструкции", command=show_instructions)
    game_menu.add_separator()
    game_menu.add_command(label="Выход", command=root.quit)
    
    # Показываем инструкции при запуске
    root.after(100, show_instructions)
    
    game = Game(root)
    root.mainloop()
