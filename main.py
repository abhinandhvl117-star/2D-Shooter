import pygame.time

from settings import *
from player import Player
from sprites import *
from random import randint,choice
from pytmx.util_pygame import load_pygame
from groups import AllSprites

class Game:
    #setup
    def __init__(self):
        self.display_surface = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Survivor")
        self.clock = pygame.time.Clock()
        self.running = 5


        #groups
        self.all_sprites = AllSprites()
        self.collision = pygame.sprite.Group()
        self.bullet_sprite = pygame.sprite.Group()
        self.enemy_sprite = pygame.sprite.Group()

        # self.player = Player((obj.x, obj.y), self.all_sprites, self.collision, game=self)

        #gun timer
        self.can_shoot = True
        self.shoot_time = 0
        self.gun_cooldown = 110

        #enemy timer
        self.enemy_event = pygame.event.custom_type()
        pygame.time.set_timer(self.enemy_event,300)
        self.spawn_positions = []

        #setups
        self.setup()
        self.load_image()

    def load_image(self):
        self.bullet_surf = pygame.image.load(join('images','gun','bullet.png')).convert_alpha()

        folders = list(walk(join('images','enemies')))[0][1]
        self.enemy_frames = {}
        for folder in folders:
            for folder_path,_,file_names in walk(join('images','enemies',folder)):
                self.enemy_frames[folder] = []
                for file_name in sorted(file_names, key=lambda name: int(name.split('.')[0])):
                    full = join(folder_path,file_name)
                    surf = pygame.image.load(full).convert_alpha()
                    self.enemy_frames[folder].append(surf)


    def input(self):
        keys = pygame.key.get_pressed()
        if (pygame.mouse.get_pressed()[0] or keys[pygame.K_x]) and self.can_shoot:
            pos = self.gun.rect.center + self.gun.player_direction * 50
            Bullet(self.bullet_surf,pos,self.gun.player_direction,(self.all_sprites,self.bullet_sprite))
            self.can_shoot = False
            self.shoot_time = pygame.time.get_ticks()

    def gun_timeer(self):
        if not self.can_shoot:
            current_time = pygame.time.get_ticks()
            if current_time - self.shoot_time >= self.gun_cooldown:
                self.can_shoot = True


    def setup(self):
        maps = load_pygame(join("data","maps","world.tmx"))
        for x,y,image in maps.get_layer_by_name("Ground").tiles():
            Sprite((x*TILE_SIZE,y*TILE_SIZE),image,self.all_sprites)

        for obj in maps.get_layer_by_name("Objects"):
            CollisionSprite((obj.x,obj.y),obj.image,(self.all_sprites,self.collision))

        for obj in maps.get_layer_by_name("Collisions"):
            CollisionSprite((obj.x,obj.y),pygame.Surface((obj.width,obj.height)),self.collision)

        for obj in maps.get_layer_by_name("Entities"):
            if obj.name == "Player":
                self.player = Player((obj.x,obj.y), self.all_sprites, self.collision,game=self)
                self.gun = Gun(self.player,self.all_sprites)
            else:
                self.spawn_positions.append((obj.x,obj.y))

    def bullet_collision(self):
        if self.bullet_sprite:
            for bullet in self.bullet_sprite:
                collision_sprites = pygame.sprite.spritecollide(bullet,self.enemy_sprite,False,pygame.sprite.collide_mask)
                if collision_sprites:
                    for sprite in collision_sprites:
                        sprite.destroy()
                    bullet.kill()

    # def player_collision(self):
    #     if pygame.sprite.spritecollide(self.player,self.enemy_sprite,False,pygame.sprite.collide_mask):
    #         self.running = False

    def player_collision(self):
        hits = pygame.sprite.spritecollide(
            self.player,
            self.enemy_sprite,
            False,
            pygame.sprite.collide_mask
        )
        for enemy in hits:
            self.player.take_damage(1)

            # KNOCKBACK
            # direction = pygame.Vector2(self.player.rect.center) - pygame.Vector2(enemy.rect.center)
            # if direction.length_squared() > 0:
            #     direction = direction.normalize()
            # else:
            #     direction = pygame.Vector2(0, 0)

            # knockback_strength = 10  # tweak as needed
            # self.player.hitbox_rect.center += direction * knockback_strength
            # self.player.rect.center = self.player.hitbox_rect.center



    def run(self):
        while self.running:
            #delta time
            dt = self.clock.tick(60)/1000

            #event loop
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                if event.type == self.enemy_event:
                    Enemy(choice(self.spawn_positions),choice(list(self.enemy_frames.values())),(self.all_sprites,self.enemy_sprite),self.player,self.collision)
            #update
            self.gun_timeer()
            self.input()
            self.all_sprites.update(dt)
            self.bullet_collision()
            self.player_collision()

            #draw
            self.display_surface.fill("black")
            self.all_sprites.draw(self.player.rect.center)
            pygame.display.update()
        pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.run()

