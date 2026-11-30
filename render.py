import pygame
import math
from vector import Vector2D
from light import Ray

OBJECT_COLOR = (255, 255, 255)
GRID_COLOR = (50, 50, 50)
LIGHT_COLOR = (255, 220, 80)    # 입사광: 노란색
REFLECTED_COLOR = (80, 200, 255)   # 반사광: 하늘색


def world_to_screen(world_pos: Vector2D, camera_center: Vector2D, screen):      # 월드 좌표에서 화면 기준 좌표로 변환
    width, height = screen.get_size()

    x = width / 2 + world_pos.x - camera_center.x
    y = height / 2 - (world_pos.y - camera_center.y)

    return round(x), round(y)


def draw_grid(screen, camera_center: Vector2D, spacing=50):     # 격자 그리기
    width, height = screen.get_size()

    start_x = (width / 2 - camera_center.x) % spacing
    start_y = (height / 2 + camera_center.y) % spacing

    # 세로선
    x = start_x
    while x < width:
        pygame.draw.line(screen, GRID_COLOR, (round(x), 0), (round(x), height))
        x += spacing

    # 가로선
    y = start_y
    while y < height:
        pygame.draw.line(screen, GRID_COLOR, (0, round(y)), (width, round(y)))
        y += spacing


# 물체 그리기
def draw_body(screen, body, camera_center):
    # 화면 기준으로 물체 정점
    screen_vertices = [
        world_to_screen(vertex, camera_center, screen)
        for vertex in body.get_vertices()
    ]

    # 폴리곤 그리기
    pygame.draw.polygon(screen, OBJECT_COLOR, screen_vertices, width=2)


# 물체 무게중심 기준으로 알짜힘 그리기
def draw_force(screen, body, camera_center, force_scale=30):    # 화면, 물체, 화면 중앙, 힘 벡터 길이 스케일
    size = body.force.magnitude()   # 힘 크기
    if size == 0:
        return

    direction = body.force.normalize()  # 힘 방향 단위 벡터
    perpendicular = Vector2D(-direction.y, direction.x)     # 힘 법선 단위 벡터

    start = body.center     # 힘 벡터 시작점 = 무게중심
    end = start + body.force * force_scale      # 힘 벡터 끝점 = 시작 + 힘 크기 * 힘 방향

    # 짧은 화살표에서는 화살촉도 작게
    head = min(10, size * force_scale * 0.3)
    left = end - direction * head + perpendicular * head * 0.5
    right = end - direction * head - perpendicular * head * 0.5

    start, end, left, right = [
        world_to_screen(world_pos, camera_center, screen)
        for world_pos in (start, end, left, right)
    ]

    color = (255, 80, 80)
    pygame.draw.line(screen, color, start, end, 3)
    pygame.draw.polygon(screen, color, [end, left, right])


# 토크, 힘크기, 반사 모드, 광선 개수 표시
def draw_physics_info(screen, body, font, reflection_mode, ray_num):
    torque = body.torque
    force_size = body.force.magnitude()
    speed = body.velocity.magnitude()

    torque_surface = font.render(f"Torque: {torque:+.3f} N m", True, (255, 255, 255))
    force_surface = font.render(f"Force: {force_size:.3f} N", True, (255, 255, 255))
    mode_surface = font.render(f"Reflection: {reflection_mode}", True, (255, 255, 255))
    speed_surface = font.render(f"Speed: {speed:.3f} m/s", True, (255, 255, 255))
    ray_surface = font.render(f"Rays: {ray_num}", True, (255, 255, 255))

    screen.blit(torque_surface, (20, 20))
    screen.blit(force_surface, (20, 50))
    screen.blit(mode_surface, (20, 80))
    screen.blit(speed_surface, (20, 110))
    screen.blit(ray_surface, (20, 140))


# 광원에서 오는 광선 그리기
def draw_source_ray(screen, ray:Ray, point:Vector2D, camera_center:Vector2D):     # 화면, 광선, 교점, 화면 중앙
    start = world_to_screen(ray.origin, camera_center, screen)      # 광선 시작점

    if point is not None:       # 물체에 맞으면 교점까지만 표시
        end_point = point
    else:                       # 빗나가면 화면을 충분히 통과하도록 연장
        width, height = screen.get_size()
        screen_diagonal = (width ** 2 + height ** 2) ** 0.5

        length = (ray.origin - camera_center).magnitude() + screen_diagonal     # 광선 표시 길이를 광원에서 화면 중앙까지 길이 + 화면 대각선 길이만큼 여유

        end_point = ray.origin + ray.direction * length     # 광선 끝 점 = 광선 시작 + 광선방향*광선 길이

    end = world_to_screen(end_point, camera_center, screen)     # 광선 끝 계산 후 화면기준으로 변환

    pygame.draw.line(screen, LIGHT_COLOR, start, end, width=1)


# 정반사된 광선 그리기
def draw_specular_ray(screen, point, reflect_direction, camera_center):
    width, height = screen.get_size()
    screen_diagonal = (width ** 2 + height ** 2) ** 0.5

    length = (point - camera_center).magnitude() + screen_diagonal

    end_point = point + reflect_direction * length

    start = world_to_screen(point, camera_center, screen)
    end = world_to_screen(end_point, camera_center, screen)

    pygame.draw.line(screen, REFLECTED_COLOR, start, end, width=1)


# 램버시안 반사된 광선 그리기
def draw_lambertian_rays(screen, point, normal, camera_center, ray_count=7, length=100):        # 화면, 교점, 교점에서 법선, 화면 중앙, 표시할 난반사 광선 개수, 반사 광선을 표시할 기본 길이
    normalized_edge = Vector2D(-normal.y, normal.x)     # 법선 단위벡터를 반시계 방향으로 회전하여 물체의 면과 평행하게 함. -> 반사광의 방향 계산에 사용
    start = world_to_screen(point, camera_center, screen)

    for i in range(ray_count):      # 반사광의 광선 개수만큼 반복
        angle = -math.pi / 2 + (i + 0.5) * math.pi / ray_count      # 교점 법선 방향의 반원만큼의 범위에서 반사광 수로 균일하게 나눔

        intensity = math.cos(angle)     # 반사된 광선의 강도는 법선과 반사각에 대해 cos에 비례함.

        direction = normal * math.cos(angle) + normalized_edge * math.sin(angle)        # 반사광선 방향

        end_point = point + direction * (length * intensity)        # 코사인 가중치를 선 길이로 표현
        end = world_to_screen(end_point, camera_center, screen)

        pygame.draw.line(screen, REFLECTED_COLOR, start, end, width=1)