import math
import os
import random
import sys
import time

                                                                         
os.chdir(os.path.dirname(os.path.abspath(__file__)))

import pygame
from OpenGL.GL import *
from OpenGL.GLU import *

WIDTH, HEIGHT = 1000, 720
FPS = 60
CELL = 40
COLS, ROWS = 21, 15
MAZE_X = (WIDTH - COLS * CELL) // 2
MAZE_Y = 78

                                                                                  
MAZE = [
"111111111111111111111",
"100000000100000000001",
"101110110101101101101",
"100010000000001000001",
"111010111011101011101",
"100000100000001000001",
"101110101111101110101",
"100000000100000000001",
"101110110101101101101",
"100010000000001000001",
"111010111011101011101",
"100000100000001000001",
"101101101111101101101",
"100000000000000000001",
"111111111111111111111",
]
assert all(len(row) == COLS for row in MAZE)

LEVELS = [
    {"name": "GESH ELEMTEHAN", "objective": "EXAM PAPER", "enemy_count": 2, "speed": 1.65,
     "lines": ["DANA HAGHESH ELEMTEHAN", "ELDOCTOR DA SAHL", "ESTANA AKHOD SELFIE MA3 ELWARA2A"],
     "item": "PAPER"},
    {"name": "ESHRAB SEGARA", "objective": "CIGARETTE → LIGHTER", "enemy_count": 3, "speed": 1.75,
     "lines": ["ANA MEHTAG SEGARA", "HOWA ALI HAF ELWALA3A WALA EH", "+WAHED SCOOBY"],
     "item": "CIGARETTE"},
    {"name": "EWSAL LEL 3ARSH ELMALAKY", "objective": "ELWOSOL LEL 3ARSH ELMALAKY", "enemy_count": 4, "speed": 2.05,
     "lines": ["YEKHREBEET ELZAN", "YA 3AM SHALABY SEBNY ANAM", "AKHEERRAN HANAAAM"],
     "item": "BED"},
]
PLAYER_START = (1, 1)
ITEM_POSITIONS = [(19, 13), (1, 13), (10, 13)]

def cell_center(cell):
    x, y = cell
    return (MAZE_X + x * CELL + CELL / 2, MAZE_Y + y * CELL + CELL / 2)

def is_wall_cell(cx, cy):
    if cx < 0 or cy < 0 or cx >= COLS or cy >= ROWS:
        return True
    return MAZE[cy][cx] == "1"

def circle_rect_collision(x, y, radius, cx, cy):
    rx = MAZE_X + cx * CELL
    ry = MAZE_Y + cy * CELL                             #dayra tekhbat f maze
    qx = max(rx, min(x, rx + CELL))
    qy = max(ry, min(y, ry + CELL))
    return (x-qx)**2 + (y-qy)**2 < radius**2

def can_move(x, y, radius):
    min_cx = int((x-radius-MAZE_X)//CELL)
    max_cx = int((x+radius-MAZE_X)//CELL)
    min_cy = int((y-radius-MAZE_Y)//CELL)      #bashoof law eldayra momken takhod makan mn gheir m tekhbay fl heta
    max_cy = int((y+radius-MAZE_Y)//CELL)
    for cy in range(min_cy, max_cy+1):
        for cx in range(min_cx, max_cx+1):
            if is_wall_cell(cx, cy) and circle_rect_collision(x, y, radius, cx, cy):
                return False
    return True

def draw_rect(x, y, w, h, color, radius=0):
    glColor4f(*color)
    if radius <= 0:
        glBegin(GL_QUADS)
        glVertex2f(x, y); glVertex2f(x+w, y)               
        glVertex2f(x+w, y+h); glVertex2f(x, y+h)
        glEnd()
        return
                                                       
    r = min(radius, w/2, h/2)
    corners = [(x+w-r,y+r,180,270),(x+w-r,y+h-r,270,360),
               (x+r,y+h-r,0,90),(x+r,y+r,90,180)]
    glBegin(GL_TRIANGLE_FAN)
    glVertex2f(x+w/2, y+h/2)
    for cx,cy,a1,a2 in corners:
        for i in range(9):
            a = math.radians(a1+(a2-a1)*i/8)
            glVertex2f(cx+math.cos(a)*r, cy+math.sin(a)*r)
    glEnd()

def draw_circle(x, y, r, color, segments=24):
    glColor4f(*color)
    glBegin(GL_TRIANGLE_FAN)
    glVertex2f(x, y)
    for i in range(segments+1):
        a = 2*math.pi*i/segments
        glVertex2f(x+math.cos(a)*r, y+math.sin(a)*r)
    glEnd()

def draw_text(font, text, x, y, color=(1,1,1,1), center=False):
                                                                   
    surf = font.render(str(text), True, tuple(int(max(0,min(1,c))*255) for c in color[:3]))
    data = pygame.image.tostring(surf, "RGBA", True)   # raw data
    tex = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, tex)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, surf.get_width(), surf.get_height(), 0, GL_RGBA, GL_UNSIGNED_BYTE, data)#upload pix data tp gl
    glEnable(GL_TEXTURE_2D)
    glColor4f(1,1,1,1)
    if center: x -= surf.get_width()/2
    glBegin(GL_QUADS)
                                                                    
    glTexCoord2f(0,1); glVertex2f(x,y)
    glTexCoord2f(1,1); glVertex2f(x+surf.get_width(),y)
    glTexCoord2f(1,0); glVertex2f(x+surf.get_width(),y+surf.get_height())
    glTexCoord2f(0,0); glVertex2f(x,y+surf.get_height())
    glEnd()
    glDisable(GL_TEXTURE_2D)
    glDeleteTextures([tex])

def load_portrait():
    for name in ("friend.png", "friend.jpg", "friend.jpeg"):
        if os.path.exists(name):
            try:
                surf = pygame.image.load(name).convert_alpha()
                surf = pygame.transform.smoothscale(surf, (64,64))
                return pygame.image.tostring(surf, "RGBA", True)
            except pygame.error:
                pass
    return None

def make_texture(data, size=(64,64)):   # pix to op gl tx
    if data is None:
        return None
    tex = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, tex)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, size[0], size[1], 0, GL_RGBA, GL_UNSIGNED_BYTE, data)
    return tex



def find_asset(folder_name, stem):
    """Find an image under assets/<folder>, ignoring case and common image extensions."""
    assets_root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
    if not os.path.isdir(assets_root):
        return None

    folder_path = os.path.join(assets_root, folder_name)
    if not os.path.isdir(folder_path):
        actual = next(
            (n for n in os.listdir(assets_root) if n.casefold() == folder_name.casefold()),
            None
        )
        if actual:
            folder_path = os.path.join(assets_root, actual)

    if not os.path.isdir(folder_path):
        return None

    valid_extensions = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}
    for filename in os.listdir(folder_path):
        name, ext = os.path.splitext(filename)
        if name.casefold() == stem.casefold() and ext.casefold() in valid_extensions:
            return os.path.join(folder_path, filename)
    return None


def load_asset_texture(folder_name, stem):
    """Load a custom image as an OpenGL texture and preserve its dimensions."""
    path = find_asset(folder_name, stem)
    if not path:
        print(f"[Assets] Missing {folder_name}/{stem}; using built-in fallback.")
        return None
    try:
        surface = pygame.image.load(path).convert_alpha()
        width, height = surface.get_size()
        raw = pygame.image.tostring(surface, "RGBA", True)
        texture = make_texture(raw, (width, height))
        return (texture, width, height)
    except (pygame.error, OSError, ValueError) as exc:
        print(f"[Assets] Could not load {path}: {exc}")
        return None


def draw_image_sprite(x, y, texture_info, max_width, max_height):
    """Draw a centered image sprite while preserving its original aspect ratio."""
    if not texture_info:
        return
    texture, image_width, image_height = texture_info
    if not texture or image_width <= 0 or image_height <= 0:
        return

    scale = min(max_width / image_width, max_height / image_height)
    width, height = image_width * scale, image_height * scale
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, texture)
    glColor4f(1, 1, 1, 1)
    glBegin(GL_QUADS)
    glTexCoord2f(0, 1); glVertex2f(x-width/2, y-height/2)
    glTexCoord2f(1, 1); glVertex2f(x+width/2, y-height/2)
    glTexCoord2f(1, 0); glVertex2f(x+width/2, y+height/2)
    glTexCoord2f(0, 0); glVertex2f(x-width/2, y+height/2)
    glEnd()
    glDisable(GL_TEXTURE_2D)


def draw_face(x, y, radius, texture):
    if texture:
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, texture)
        glColor4f(1,1,1,1)
                                                                      
        glBegin(GL_QUADS)
        glTexCoord2f(0,1); glVertex2f(x-radius,y-radius)
        glTexCoord2f(1,1); glVertex2f(x+radius,y-radius)
        glTexCoord2f(1,0); glVertex2f(x+radius,y+radius)
        glTexCoord2f(0,0); glVertex2f(x-radius,y+radius)
        glEnd()
        glDisable(GL_TEXTURE_2D)
                                                                       
        glLineWidth(4)
        glColor4f(1.0,0.83,0.24,1)
        glBegin(GL_LINE_LOOP)
        for i in range(48):
            a = 2*math.pi*i/48
            glVertex2f(x+math.cos(a)*(radius+2), y+math.sin(a)*(radius+2))
        glEnd()
    else:
        draw_circle(x,y,radius,(1.0,0.78,0.48,1))
        draw_circle(x-7,y+4,3,(0.08,0.08,0.12,1))
        draw_circle(x+7,y+4,3,(0.08,0.08,0.12,1))
        draw_rect(x-8,y-9,16,3,(0.45,0.08,0.12,1),2)

class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Rehlet Makram")
        pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MAJOR_VERSION, 2)
        pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MINOR_VERSION, 1)
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.DOUBLEBUF | pygame.OPENGL)
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("arial", 20, bold=True)
        self.small = pygame.font.SysFont("arial", 15, bold=True)
        self.big = pygame.font.SysFont("arial", 48, bold=True)
        self.title_font = pygame.font.SysFont("arial", 58, bold=True)
        self.portrait_data = load_portrait()
        self.portrait_tex = make_texture(self.portrait_data)
                                                       
        self.asset_textures = {
            "makram": load_asset_texture("Characters", "makram"),
            "alarm": load_asset_texture("Enemies", "alarm"),
            "teacher": load_asset_texture("Enemies", "teacher"),
            "hater": load_asset_texture("Enemies", "hater"),
            "bed": load_asset_texture("Objects", "bed"),
            "cig": load_asset_texture("Objects", "cig"),
            "lighter": load_asset_texture("Objects", "lighter"),
            "paper": load_asset_texture("Objects", "paper"),
        }
                                                           
        self.victory_image = load_asset_texture("Victory", "victory")
        self.victory_sound = None
        sound_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "Sounds", "victory.wav")
        if os.path.isfile(sound_path):
            try:
                if not pygame.mixer.get_init():
                    pygame.mixer.init()
                self.victory_sound = pygame.mixer.Sound(sound_path)
            except pygame.error as exc:
                print(f"[Audio] Could not load victory.wav: {exc}")
        self.state = "menu"
        self.menu_choice = 0
        self.level_index = 0
        self.score = 0
        self.start_time = time.time()
        self.level_time = 0
        self.dialogue_until = 0
        self.dialogue = ""
        self.victory_line = "FINALLY... I CAN REST IN PEACE."
        self.victory_started = 0.0
        self.running = True
        self.reset_level()

    def reset_level(self):
        self.player = list(cell_center(PLAYER_START))
        self.player_speed = 175
        self.enemies = []
        starts = [(19,1),(19,13),(1,13),(10,7)]
        for i in range(LEVELS[self.level_index]["enemy_count"]):
            self.enemies.append({"pos": list(cell_center(starts[i])), "cell": starts[i], "stun": 0})
        self.objective_stage = 0
        self.items_collected = 0
        self.level_time = 0
        self.last_dialogue = -1
        self.say(random.choice(LEVELS[self.level_index]["lines"]))

    def say(self, text):
        self.dialogue = text
        self.dialogue_until = time.time() + 3.5

    def start_level(self, index):
        self.level_index = index
        self.state = "playing"
        self.reset_level()

    def finish_level(self):
        self.score += 500
        self.state = "victory"
        if self.level_index < 2:
            self.say("LEVEL CLEARED! SOMEHOW.")
        else:
            self.victory_started = time.time()
            self.say("FINALLY... I CAN REST IN PEACE.")
            if self.victory_sound:
                try:
                    self.victory_sound.stop()
                    self.victory_sound.play()
                except pygame.error as exc:
                    print(f"[Audio] Could not play victory sound: {exc}")

    def restart(self):
        self.score = 0
        self.start_time = time.time()
        self.start_level(self.level_index)

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            if event.type == pygame.KEYDOWN:
                if self.state == "menu":
                    if event.key in (pygame.K_UP, pygame.K_w):
                        self.menu_choice = (self.menu_choice-1) % 3
                    elif event.key in (pygame.K_DOWN, pygame.K_s):
                        self.menu_choice = (self.menu_choice+1) % 3
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self.score = 0
                        self.start_time = time.time()
                        self.start_level(self.menu_choice)
                elif self.state in ("gameover", "victory"):
                    if event.key == pygame.K_r:
                        self.restart()
                    elif event.key in (pygame.K_m, pygame.K_ESCAPE):
                        self.state = "menu"
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE) and self.state == "victory":
                        if self.level_index < 2:
                            self.start_level(self.level_index+1)
                        else:
                            self.state = "menu"
                elif event.key == pygame.K_ESCAPE:
                    self.state = "menu"

    def move_player(self, dt):
        keys = pygame.key.get_pressed()
        dx = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (keys[pygame.K_LEFT] or keys[pygame.K_a])
        dy = (keys[pygame.K_DOWN] or keys[pygame.K_s]) - (keys[pygame.K_UP] or keys[pygame.K_w])
        length = math.hypot(dx,dy)
        if length:
            dx,dy = dx/length,dy/length
            nx = self.player[0] + dx*self.player_speed*dt
            ny = self.player[1] + dy*self.player_speed*dt
            if can_move(nx,self.player[1],13): self.player[0] = nx
            if can_move(self.player[0],ny,13): self.player[1] = ny

    def move_enemy(self, enemy, dt, speed):
        ex,ey = enemy["pos"]
        px,py = self.player
                                                                     
        start = (int((ex-MAZE_X)//CELL), int((ey-MAZE_Y)//CELL))
        goal = (int((px-MAZE_X)//CELL), int((py-MAZE_Y)//CELL))
        queue = [start]
        came = {start: None}
        for node in queue:
            if node == goal: break
            for nxt in ((node[0]+1,node[1]),(node[0]-1,node[1]),(node[0],node[1]+1),(node[0],node[1]-1)):
                if not is_wall_cell(*nxt) and nxt not in came:
                    came[nxt] = node
                    queue.append(nxt)
        step = goal
        if goal in came:
            while came.get(step) is not None and came[step] != start:
                step = came[step]
        tx,ty = cell_center(step)
        vx,vy = tx-ex,ty-ey
        dist = math.hypot(vx,vy)
        if dist > 1:
            amount = min(dist, speed*CELL*dt)
            enemy["pos"][0] += vx/dist*amount
            enemy["pos"][1] += vy/dist*amount

    def update(self, dt):
        if self.state != "playing": return
        self.level_time += dt
        self.move_player(dt)
        config = LEVELS[self.level_index]
                                                               
        speed = config["speed"] * (1 + min(self.level_time/180, 0.22))
        for enemy in self.enemies:
            self.move_enemy(enemy,dt,speed)
            if math.dist(enemy["pos"],self.player) < 24:
                self.state = "gameover"
                self.say("OH SHI2")
                return
                                           
        if self.level_index == 0:
            target = ITEM_POSITIONS[0]
            if math.dist(self.player,cell_center(target)) < 23:
                self.items_collected = 1
                self.score += 300
                self.finish_level()
        elif self.level_index == 1:
            target = ITEM_POSITIONS[1] if self.objective_stage == 0 else ITEM_POSITIONS[2]
            if math.dist(self.player,cell_center(target)) < 23:
                self.score += 250
                self.items_collected += 1
                if self.objective_stage == 0:
                    self.objective_stage = 1
                    self.say("GEBNA ELSAGAYER NA2ES ELWALA3A")
                else:
                    self.finish_level()
        else:
            if math.dist(self.player,cell_center(ITEM_POSITIONS[0])) < 24:
                self.items_collected = 1
                self.finish_level()

    def draw_background(self):
        draw_rect(0,0,WIDTH,HEIGHT,(0.035,0.055,0.10,1))
                                                
        for i in range(24):
            x = (i*137 + 31) % WIDTH
            y = (i*83 + 19) % HEIGHT
            draw_circle(x,y,2,(0.20,0.75,0.70,0.45))
        draw_rect(18,18,WIDTH-36,HEIGHT-36,(0.07,0.10,0.17,1),18)

    def draw_maze(self):
        for y,row in enumerate(MAZE):
            for x,val in enumerate(row):
                px,py = MAZE_X+x*CELL,MAZE_Y+y*CELL
                if val == "1":
                    draw_rect(px+1,py+1,CELL-2,CELL-2,(0.15,0.25,0.42,1),7)
                    draw_rect(px+5,py+5,CELL-10,CELL-10,(0.19,0.32,0.52,1),5)
                else:
                    draw_rect(px+2,py+2,CELL-4,CELL-4,(0.075,0.105,0.17,1),4)

    def draw_item(self, cell, label, color, asset_name=None):
        x, y = cell_center(cell)
        pulse = 2 * math.sin(time.time() * 5)
        image = self.asset_textures.get(asset_name) if asset_name else None
        if image:
            draw_image_sprite(x, y, image, 38 + pulse, 38 + pulse)
        else:
            draw_circle(x, y, 13 + pulse, color)
            draw_circle(x, y, 6, (1, 1, 1, 0.95))
        draw_text(self.small, label, x, y + 22, (1, 0.92, 0.70, 1), True)

    def draw_hud(self):
        cfg = LEVELS[self.level_index]
        draw_text(self.font,f"LEVEL {self.level_index+1}: {cfg['name']}",35,34,(0.98,0.82,0.35,1))
        draw_text(self.small,f"SCORE  {self.score}",WIDTH-200,34,(0.55,0.94,0.84,1))
        draw_text(self.small,f"TIME  {int(self.level_time)}s",WIDTH-200,56,(0.85,0.88,0.95,1))
        if self.level_index == 1:
            objective = "CIGARETTE" if self.objective_stage == 0 else "LIGHTER"
        elif self.level_index == 0: objective = "EXAM PAPER"
        else: objective = "THE BED"
        draw_text(self.small,f"OBJECTIVE: {objective}   |   COLLECTED: {self.items_collected}",35,HEIGHT-42,(0.80,0.88,1,1))
        if time.time() < self.dialogue_until:
            draw_rect(230,HEIGHT-82,540,32,(0.40,0.13,0.24,0.96),10)
            draw_text(self.small,self.dialogue,500,HEIGHT-75,(1,0.91,0.88,1),True)

    def draw_game(self):
        self.draw_background()
        self.draw_maze()
        if self.level_index == 0:
            self.draw_item(ITEM_POSITIONS[0], "PAPER", (1,0.82,0.25,1), "paper")
        elif self.level_index == 1:
            if self.objective_stage == 0:
                self.draw_item(ITEM_POSITIONS[1], "CIG", (0.95,0.60,0.34,1), "cig")
            else:
                self.draw_item(ITEM_POSITIONS[2], "LIGHTER", (0.35,0.86,1,1), "lighter")
        else:
            self.draw_item(ITEM_POSITIONS[0], "BED", (0.55,0.85,1,1), "bed")
                                                                                 
        enemy_assets = ["teacher", "hater", "hater", "alarm"]
        enemy_labels = ["TEACHER", "HATER", "HATER", "ALARM"]
        for i, enemy in enumerate(self.enemies):
            ex, ey = enemy["pos"]
            key = enemy_assets[i] if i < len(enemy_assets) else "hater"
            image = self.asset_textures.get(key)
            if image:
                draw_image_sprite(ex, ey, image, 38, 38)
            else:
                draw_circle(ex, ey, 16, (0.90, 0.22 + 0.08*i, 0.30, 1))
                draw_circle(ex-5, ey+3, 3, (1,1,1,1))
                draw_circle(ex+5, ey+3, 3, (1,1,1,1))
                draw_circle(ex-5, ey+3, 1.5, (0.05,0.05,0.08,1))
                draw_circle(ex+5, ey+3, 1.5, (0.05,0.05,0.08,1))
            label = enemy_labels[i] if i < len(enemy_labels) else "HATER"
            draw_text(self.small, label, ex, ey-29, (1,0.78,0.78,1), True)

        player_image = self.asset_textures.get("makram")
        if player_image:
            draw_image_sprite(self.player[0], self.player[1], player_image, 40, 40)
        else:
            draw_face(self.player[0], self.player[1], 15, self.portrait_tex)
        self.draw_hud()

    def draw_menu(self):
        self.draw_background()
                                     
        for i in range(35):
            x=(i*97 + time.time()*25*(1+i%3))%WIDTH
            y=(i*53 + math.sin(time.time()*2+i)*22)%HEIGHT
            draw_circle(x,y,3,(0.25+0.5*(i%2),0.75,0.65,0.8))
        draw_text(self.title_font,"REHLET MAKRAM",WIDTH/2,112,(1,0.82,0.28,1),True)
        draw_text(self.font,"MOGHAMARAT MAKRAM ELA ELSEREER",WIDTH/2,180,(0.72,0.88,1,1),True)
        options=["LEVEL 1: ELEMTEHAN","LEVEL 2: ELSEGARA ELMOMEETA","LEVEL 3: ELNOMA ELABADEYA"]
        for i,label in enumerate(options):
            y=275+i*82
            selected=i==self.menu_choice
            draw_rect(235,y,530,58,(0.17,0.47,0.49,1) if selected else (0.12,0.17,0.27,1),13)
            if selected:
                draw_text(self.big,"▶",260,y+4,(1,0.83,0.28,1))
            draw_text(self.font,label,WIDTH/2+12,y+17,(1,1,1,1) if selected else (0.70,0.76,0.86,1),True)
        if self.asset_textures.get("makram"):
            draw_image_sprite(WIDTH/2, 560, self.asset_textures["makram"], 68, 68)
        else:
            draw_face(WIDTH/2, 560, 28, self.portrait_tex)
        draw_text(self.small,"ARROWS / WASD TO MOVE  •  ENTER TO SELECT",WIDTH/2,625,(0.75,0.85,0.95,1),True)
        draw_text(self.small,"ESC: MENU DURING GAME",WIDTH/2,650,(0.55,0.67,0.80,1),True)

    def draw_overlay(self, title, subtitle, color):
        self.draw_background()
        final_victory = self.state == "victory" and self.level_index == 2 and self.victory_image
        draw_text(self.title_font,title,WIDTH/2,150 if final_victory else 210,color,True)
        draw_text(self.font,subtitle,WIDTH/2,220 if final_victory else 300,(0.91,0.93,1,1),True)
        draw_text(self.font,f"FINAL SCORE: {self.score}",WIDTH/2,275 if final_victory else 365,(1,0.84,0.34,1),True)
        draw_text(self.small,"R = RESTART     M / ESC = MAIN MENU",WIDTH/2,320 if final_victory else 440,(0.75,0.86,1,1),True)
        if self.state=="victory":
            if self.level_index == 2 and self.victory_image:
                draw_image_sprite(WIDTH/2, 545, self.victory_image, 420, 210)
                draw_text(self.small, "THE END - MAKRAM KHALAS HAYNAM EL18 SA3A BETO3O", WIDTH/2, 665, (0.75,0.92,1,1), True)
            else:
                draw_text(self.font,"ENTER = NEXT LEVEL",WIDTH/2,485,(0.50,0.95,0.76,1),True)
                                  
            for i in range(45):
                x=(i*71+time.time()*80)%WIDTH
                y=(i*41+time.time()*115)%HEIGHT
                draw_rect(x,y,5,8,(1,0.75,0.25,0.9),2)

    def render(self):
        glViewport(0,0,WIDTH,HEIGHT)
        glMatrixMode(GL_PROJECTION); glLoadIdentity()
        glOrtho(0,WIDTH,HEIGHT,0,-1,1)
        glMatrixMode(GL_MODELVIEW); glLoadIdentity()
        glClearColor(0.02,0.03,0.06,1)
        glClear(GL_COLOR_BUFFER_BIT)
        glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA)
        glDisable(GL_DEPTH_TEST)
        if self.state=="menu": self.draw_menu()
        elif self.state=="playing": self.draw_game()
        elif self.state=="gameover": self.draw_overlay("GAME OVER","OH SHI2",(1,0.35,0.38,1))
        elif self.state=="victory":
            if self.level_index == 2:
                count = min(len(self.victory_line), int((time.time()-self.victory_started)*18))
                msg = self.victory_line[:count]
            else:
                msg = "YOU SURVIVED. AGAINST ALL ODDS."
            self.draw_overlay("YOU DID IT!",msg,(0.42,1,0.72,1))
        pygame.display.flip()

    def run(self):
        while self.running:
            dt=min(self.clock.tick(FPS)/1000.0,0.04)
            self.handle_events()
            self.update(dt)
            self.render()
        if self.portrait_tex:
            glDeleteTextures([self.portrait_tex])
        for texture_info in self.asset_textures.values():
            if texture_info and texture_info[0]:
                glDeleteTextures([texture_info[0]])
        if self.victory_image and self.victory_image[0]:
            glDeleteTextures([self.victory_image[0]])
        pygame.quit()

if __name__ == "__main__":
    try:
        Game().run()
    except Exception as exc:
        pygame.quit()
        print("The game could not start:", exc)
        print("Check that Pygame, PyOpenGL and a working OpenGL driver are installed.")
        raise
