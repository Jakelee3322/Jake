#!/usr/bin/env python3
"""
방구차 게임 (Fart Car Game)
플레이어는 슈퍼카를 피해 도망가며 방귀로 적을 막는 게임
레벨 1-100까지 난이도 증가

조작법:
- 화살표 키: 이동
- 스페이스바: 방귀 발사
- ESC: 게임 종료
"""

import pygame
import random
import sys
import math

# 초기화
pygame.init()
pygame.mixer.init()

# 화면 설정
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("방구차 게임 🚗💨")

# 색상 정의
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
BLUE = (0, 100, 255)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
PURPLE = (160, 32, 240)
GRAY = (128, 128, 128)
DARK_GREEN = (0, 128, 0)
BROWN = (139, 69, 19)

# FPS 설정
clock = pygame.time.Clock()
FPS = 60

# 폰트
font_small = pygame.font.Font(None, 24)
font_medium = pygame.font.Font(None, 36)
font_large = pygame.font.Font(None, 48)
font_huge = pygame.font.Font(None, 72)


class Player(pygame.sprite.Sprite):
    """플레이어 차량 (도망가는 차)"""

    def __init__(self):
        super().__init__()
        self.width = 40
        self.height = 60
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        self.draw_car()
        self.rect = self.image.get_rect()
        self.rect.centerx = SCREEN_WIDTH // 2
        self.rect.bottom = SCREEN_HEIGHT - 20
        self.speed = 5
        self.lives = 3
        self.invincible = False
        self.invincible_timer = 0

    def draw_car(self):
        """플레이어 차 그리기 (파란색 스포츠카)"""
        # 차체
        pygame.draw.rect(self.image, BLUE, (5, 15, 30, 40))
        # 창문
        pygame.draw.rect(self.image, (100, 200, 255), (10, 20, 20, 15))
        # 바퀴
        pygame.draw.circle(self.image, BLACK, (10, 15), 6)
        pygame.draw.circle(self.image, BLACK, (30, 15), 6)
        pygame.draw.circle(self.image, BLACK, (10, 50), 6)
        pygame.draw.circle(self.image, BLACK, (30, 50), 6)
        # 앞부분
        pygame.draw.polygon(self.image, (0, 150, 255), [(20, 0), (10, 15), (30, 15)])

    def update(self, keys):
        """플레이어 이동"""
        if keys[pygame.K_LEFT]:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT]:
            self.rect.x += self.speed
        if keys[pygame.K_UP]:
            self.rect.y -= self.speed
        if keys[pygame.K_DOWN]:
            self.rect.y += self.speed

        # 화면 경계 체크
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
        if self.rect.top < 0:
            self.rect.top = 0
        if self.rect.bottom > SCREEN_HEIGHT:
            self.rect.bottom = SCREEN_HEIGHT

        # 무적 시간 관리
        if self.invincible:
            self.invincible_timer -= 1
            if self.invincible_timer <= 0:
                self.invincible = False

    def activate_invincibility(self, duration=120):
        """무적 상태 활성화"""
        self.invincible = True
        self.invincible_timer = duration

    def draw(self, surface):
        """플레이어 그리기 (무적 시 깜빡임)"""
        if not self.invincible or self.invincible_timer % 10 < 5:
            surface.blit(self.image, self.rect)


class Enemy(pygame.sprite.Sprite):
    """적 슈퍼카"""

    def __init__(self, level):
        super().__init__()
        self.width = 40
        self.height = 60
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        self.level = level
        self.draw_supercar()
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, SCREEN_WIDTH - self.width)
        self.rect.y = random.randint(-200, -60)

        # 레벨에 따라 속도 증가
        base_speed = 2
        self.speed = base_speed + (level - 1) * 0.05
        self.speed = min(self.speed, 8)  # 최대 속도 제한

        self.slowed = False
        self.slow_timer = 0

    def draw_supercar(self):
        """적 슈퍼카 그리기 (빨간색/보라색 슈퍼카)"""
        colors = [RED, PURPLE, ORANGE, (255, 0, 127)]
        color = random.choice(colors)

        # 차체 (유선형)
        pygame.draw.ellipse(self.image, color, (5, 10, 30, 45))
        pygame.draw.rect(self.image, color, (5, 25, 30, 25))

        # 창문
        pygame.draw.ellipse(self.image, (50, 50, 50), (10, 20, 20, 15))

        # 바퀴
        pygame.draw.circle(self.image, BLACK, (10, 15), 6)
        pygame.draw.circle(self.image, BLACK, (30, 15), 6)
        pygame.draw.circle(self.image, BLACK, (10, 50), 6)
        pygame.draw.circle(self.image, BLACK, (30, 50), 6)

        # 스포일러
        pygame.draw.rect(self.image, BLACK, (8, 8, 24, 4))

    def update(self, player_pos):
        """적 이동 (플레이어를 향해 추적)"""
        # 느려짐 효과 처리
        if self.slowed:
            self.slow_timer -= 1
            if self.slow_timer <= 0:
                self.slowed = False

        # 플레이어를 향해 이동
        dx = player_pos[0] - self.rect.centerx
        dy = player_pos[1] - self.rect.centery
        distance = math.sqrt(dx**2 + dy**2)

        if distance > 0:
            speed = self.speed * 0.3 if self.slowed else self.speed
            self.rect.x += (dx / distance) * speed * 0.7
            self.rect.y += (dy / distance) * speed

    def apply_slow(self, duration=90):
        """느려짐 효과 적용"""
        self.slowed = True
        self.slow_timer = duration


class Fart(pygame.sprite.Sprite):
    """방귀 (연막)"""

    def __init__(self, x, y):
        super().__init__()
        self.size = 20
        self.image = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        self.draw_fart()
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.lifetime = 120  # 2초
        self.alpha = 255

    def draw_fart(self):
        """방귀 구름 그리기"""
        # 여러 원으로 구름 효과
        colors = [(150, 200, 100), (180, 220, 120), (200, 230, 150)]
        color = random.choice(colors)

        pygame.draw.circle(self.image, color, (10, 10), 10)
        pygame.draw.circle(self.image, color, (5, 5), 6)
        pygame.draw.circle(self.image, color, (15, 5), 6)

    def update(self):
        """방귀 업데이트"""
        self.lifetime -= 1
        self.alpha = int((self.lifetime / 120) * 255)

        # 크기 증가
        self.size += 0.5

        if self.lifetime <= 0:
            self.kill()


class Particle(pygame.sprite.Sprite):
    """파티클 효과"""

    def __init__(self, x, y, color):
        super().__init__()
        self.image = pygame.Surface((4, 4))
        self.image.fill(color)
        self.rect = self.image.get_rect(center=(x, y))
        self.vel_x = random.randint(-3, 3)
        self.vel_y = random.randint(-3, 3)
        self.lifetime = random.randint(20, 40)

    def update(self):
        self.rect.x += self.vel_x
        self.rect.y += self.vel_y
        self.lifetime -= 1
        if self.lifetime <= 0:
            self.kill()


class Game:
    """게임 메인 클래스"""

    def __init__(self):
        self.player = Player()
        self.enemies = pygame.sprite.Group()
        self.farts = pygame.sprite.Group()
        self.particles = pygame.sprite.Group()

        self.level = 1
        self.score = 0
        self.distance = 0
        self.game_over = False
        self.paused = False

        self.spawn_timer = 0
        self.spawn_rate = 90  # 1.5초마다 생성

        self.show_level_up = False
        self.level_up_timer = 0

    def spawn_enemy(self):
        """적 생성"""
        # 레벨에 따라 생성되는 적의 수 증가
        enemies_per_spawn = min(1 + (self.level - 1) // 10, 5)
        for _ in range(enemies_per_spawn):
            enemy = Enemy(self.level)
            self.enemies.add(enemy)

    def shoot_fart(self):
        """방귀 발사"""
        fart = Fart(self.player.rect.centerx, self.player.rect.top)
        self.farts.add(fart)

    def check_collisions(self):
        """충돌 체크"""
        # 적과 방귀 충돌
        for fart in self.farts:
            hit_enemies = pygame.sprite.spritecollide(fart, self.enemies, False)
            for enemy in hit_enemies:
                enemy.apply_slow(90)
                # 파티클 효과
                for _ in range(10):
                    particle = Particle(enemy.rect.centerx, enemy.rect.centery, GREEN)
                    self.particles.add(particle)

        # 플레이어와 적 충돌
        if not self.player.invincible:
            hit_enemies = pygame.sprite.spritecollide(self.player, self.enemies, True)
            if hit_enemies:
                self.player.lives -= 1
                self.player.activate_invincibility(120)

                # 파티클 효과
                for _ in range(20):
                    particle = Particle(self.player.rect.centerx, self.player.rect.centery, RED)
                    self.particles.add(particle)

                if self.player.lives <= 0:
                    self.game_over = True

    def update_level(self):
        """레벨 업데이트"""
        new_level = 1 + self.distance // 500
        new_level = min(new_level, 100)  # 최대 레벨 100

        if new_level > self.level:
            self.level = new_level
            self.show_level_up = True
            self.level_up_timer = 120

        # 레벨에 따라 생성 속도 증가
        self.spawn_rate = max(30, 90 - (self.level - 1) * 0.6)

    def update(self, keys):
        """게임 업데이트"""
        if self.game_over or self.paused:
            return

        # 플레이어 업데이트
        self.player.update(keys)

        # 적 업데이트
        for enemy in self.enemies:
            enemy.update(self.player.rect.center)

            # 화면 밖으로 나간 적 제거
            if enemy.rect.top > SCREEN_HEIGHT:
                enemy.kill()

        # 방귀 업데이트
        self.farts.update()

        # 파티클 업데이트
        self.particles.update()

        # 충돌 체크
        self.check_collisions()

        # 적 생성
        self.spawn_timer += 1
        if self.spawn_timer >= self.spawn_rate:
            self.spawn_enemy()
            self.spawn_timer = 0

        # 거리 및 점수 증가
        self.distance += 1
        self.score += 1

        # 레벨 업데이트
        self.update_level()

        # 레벨 업 메시지 타이머
        if self.show_level_up:
            self.level_up_timer -= 1
            if self.level_up_timer <= 0:
                self.show_level_up = False

    def draw(self):
        """게임 그리기"""
        # 배경 (도로)
        screen.fill(GRAY)

        # 도로 차선
        for i in range(0, SCREEN_HEIGHT, 40):
            y = (i + self.distance // 2) % SCREEN_HEIGHT
            pygame.draw.rect(screen, WHITE, (SCREEN_WIDTH // 2 - 2, y, 4, 20))

        # 방귀 그리기
        for fart in self.farts:
            screen.blit(fart.image, fart.rect)

        # 파티클 그리기
        self.particles.draw(screen)

        # 적 그리기
        for enemy in self.enemies:
            screen.blit(enemy.image, enemy.rect)
            # 느려진 적 표시
            if enemy.slowed:
                pygame.draw.circle(screen, GREEN, enemy.rect.center, 30, 2)

        # 플레이어 그리기
        self.player.draw(screen)

        # UI 그리기
        self.draw_ui()

    def draw_ui(self):
        """UI 그리기"""
        # 레벨
        level_text = font_medium.render(f"레벨: {self.level}/100", True, WHITE)
        screen.blit(level_text, (10, 10))

        # 점수
        score_text = font_small.render(f"점수: {self.score}", True, WHITE)
        screen.blit(score_text, (10, 50))

        # 거리
        distance_text = font_small.render(f"거리: {self.distance}m", True, WHITE)
        screen.blit(distance_text, (10, 75))

        # 생명
        lives_text = font_small.render(f"생명: {'❤️' * self.player.lives}", True, RED)
        screen.blit(lives_text, (10, 100))

        # 적 수
        enemy_count = font_small.render(f"적: {len(self.enemies)}", True, YELLOW)
        screen.blit(enemy_count, (SCREEN_WIDTH - 150, 10))

        # 레벨 업 메시지
        if self.show_level_up:
            level_up_text = font_large.render(f"레벨 {self.level}!", True, YELLOW)
            text_rect = level_up_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))

            # 배경
            bg_rect = text_rect.inflate(40, 20)
            pygame.draw.rect(screen, BLACK, bg_rect)
            pygame.draw.rect(screen, YELLOW, bg_rect, 3)

            screen.blit(level_up_text, text_rect)

        # 게임 오버
        if self.game_over:
            # 반투명 배경
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(128)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))

            # 게임 오버 텍스트
            game_over_text = font_huge.render("게임 오버!", True, RED)
            game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
            screen.blit(game_over_text, game_over_rect)

            # 최종 점수
            final_score = font_medium.render(f"최종 점수: {self.score}", True, WHITE)
            score_rect = final_score.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
            screen.blit(final_score, score_rect)

            # 최종 레벨
            final_level = font_medium.render(f"최종 레벨: {self.level}/100", True, WHITE)
            level_rect = final_level.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60))
            screen.blit(final_level, level_rect)

            # 재시작 안내
            restart_text = font_small.render("R: 재시작  |  ESC: 종료", True, YELLOW)
            restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 110))
            screen.blit(restart_text, restart_rect)


def show_start_screen():
    """시작 화면"""
    start = False

    while not start:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    start = True
                if event.key == pygame.K_ESCAPE:
                    return False

        screen.fill(BLUE)

        # 제목
        title = font_huge.render("방구차 게임", True, YELLOW)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 100))
        screen.blit(title, title_rect)

        # 부제
        subtitle = font_medium.render("🚗💨 Fart Car Game", True, WHITE)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, 160))
        screen.blit(subtitle, subtitle_rect)

        # 설명
        instructions = [
            "슈퍼카를 피해 도망가세요!",
            "",
            "조작법:",
            "화살표 키 - 이동",
            "스페이스바 - 방귀 발사 💨",
            "",
            "레벨 1-100까지 도전하세요!",
            "",
            "스페이스바를 눌러 시작"
        ]

        y = 220
        for line in instructions:
            text = font_small.render(line, True, WHITE)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, y))
            screen.blit(text, text_rect)
            y += 35

        pygame.display.flip()
        clock.tick(FPS)

    return True


def main():
    """메인 함수"""
    running = True

    while running:
        # 시작 화면
        if not show_start_screen():
            break

        # 게임 초기화
        game = Game()

        # 게임 루프
        while running and not game.game_over:
            # 이벤트 처리
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    if event.key == pygame.K_SPACE:
                        game.shoot_fart()

            # 키 입력 받기
            keys = pygame.key.get_pressed()

            # 게임 업데이트
            game.update(keys)

            # 그리기
            game.draw()

            # 화면 업데이트
            pygame.display.flip()
            clock.tick(FPS)

        # 게임 오버 처리
        if game.game_over:
            game_over_running = True
            while game_over_running:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        running = False
                        game_over_running = False

                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_ESCAPE:
                            running = False
                            game_over_running = False
                        if event.key == pygame.K_r:
                            game_over_running = False

                # 게임 오버 화면 그리기
                game.draw()
                pygame.display.flip()
                clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
