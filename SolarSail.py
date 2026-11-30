import pygame

from body import Rectangle, Polygon
from light import Light
from collision import collide
from reflection import specular_reflection, lambertian_reflection
from vector import Vector2D
from render import draw_grid, draw_body, draw_force, draw_physics_info, draw_source_ray, draw_specular_ray, draw_lambertian_rays

pygame.init()



font = pygame.font.Font(None, 40)

clock = pygame.time.Clock()
FPS = 60

GRID_SPACING = 50   # 격자 간격
screen_width = 1600
screen_height = 900
screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption("Solarsail")

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)


# 물체 형태 정보 반환
def body_shape(shape):
    if shape == "Rectangle":
        return Rectangle(
            x=800,
            y=450,
            width=5,
            height=300,
            mass=1
        )

    elif shape == "Triangle":
        half_width = 150 * (3 ** 0.5)

        return Polygon(
            x=800,
            y=450,
            vertices=[
                (200, 0),
                (-100, half_width),
                (-100, -half_width)
            ],
            mass=1
        )

shape_mode = "Rectangle"
body = body_shape(shape_mode)

initial_center = Vector2D(body.center.x, body.center.y)
def reset_body(body, initial_center):       # 물체 상태 초기화 함수
    body.center = Vector2D(initial_center.x, initial_center.y)
    body.velocity = Vector2D(0, 0)
    body.angle = 0
    body.angular_velocity = 0
    body.clear_forces()


# 물체 중앙에서 가장 먼 꼭짓점까지 거리
max_radius = max(
    vertex.magnitude()
    for vertex in body.local_vertices
)

# 빛 선언
light = Light(
    light_intensity=10000000,   #10000000
    light_width= 2*max_radius + 100,
    start_distance=1200,
    direction=Vector2D(1,0),
    ray_num=20
    )

reflection_mode = "Specular"


running = True

while running:
    dt = clock.tick(FPS) / 1000.0
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT:
                body.rotate(10, in_radians=False)  # 반시계 방향 10도 회전

            elif event.key == pygame.K_RIGHT:
                body.rotate(-10, in_radians=False)  # 시계 방향 10도 회전

            elif event.key == pygame.K_UP:
                light.ray_num += 30  # 광선 30개 증가

            elif event.key == pygame.K_DOWN:
                light.ray_num = max(1, light.ray_num - 30)  # 최소 1개

            if event.key == pygame.K_1:
                reflection_mode = "Specular"    # 정반사 모드
                reset_body(body, initial_center)

            elif event.key == pygame.K_2:
                reflection_mode = "Lambertian"  # 램버시안 반사 모드
                reset_body(body, initial_center)

            elif event.key in (pygame.K_3, pygame.K_4):
                if event.key == pygame.K_3:
                    shape_mode = "Rectangle"
                else:
                    shape_mode = "Triangle"

                # 물체의 형태를 변경하고 운동 상태 초기화
                body = body_shape(shape_mode)
                initial_center = Vector2D(body.center.x, body.center.y)

                # 새 물체에 맞는 광원 너비 변경
                max_radius = max(
                    vertex.magnitude()
                    for vertex in body.local_vertices
                )
                light.light_width = 2 * max_radius + 100


    # 힘 계산 전 이전 결과 초기화
    body.clear_forces()

    # 광선 생성
    rays = light.generate_rays(body.center)

    # 광선별 교점과 해당 교점에서의 반사, 힘 계산
    for ray in rays:
        point, normal, distance = collide(ray, body)    # 교점과 법선, 광원과 교점 거리

        if point is None:   # 교점이 없을때
            continue

        if reflection_mode == "Specular":   # 정반사에서 반사와 힘 계산
            reflect_direction, force = specular_reflection(ray, normal)
        else:                               # 램버시안 반사에서 반사와 힘 계산
            reflect_direction, force = lambertian_reflection(ray, normal)
        body.add_force(force, point)


    # 모든 광선에 대해 힘 계산 후 업데이트
    body.update(dt)

    # 화면 중심을 물체의 무게 중심으로
    camera_center = body.center

    # 배경화면과 격자
    screen.fill(BLACK)
    draw_grid(screen, camera_center, GRID_SPACING)

    # 갱신된 물체 위치와 각도에 맞춰 광선 계산 -> 
    display_rays = light.generate_rays(body.center)

    # 갱신된 물체에 대해 모든 광선의 표시용 교점과 반사광 계산
    for ray in display_rays:
        point, normal, distance = collide(ray, body)    # 광선 하나 충돌 검사

        # 광선 표시. 충돌, 충돌 X
        draw_source_ray(screen, ray, point, camera_center)

        # 교점이 없는 경우
        if point is None:
            continue

        # 정반사 모드
        if reflection_mode == "Specular":
            reflect_direction, _ = specular_reflection(ray, normal)

            draw_specular_ray(screen, point, reflect_direction, camera_center)  # 반사된 광선 그리기

        # 램버시안 반사 모드
        elif reflection_mode == "Lambertian":
            draw_lambertian_rays(screen, point, normal, camera_center,          # 반사된 광선 그리기
                ray_count=11,   # 난반사 된 광선 표시 개수
                length=200,     # 난반사 된 광선 기본 길이
            )

    # 물체 그리기
    draw_body(screen, body, camera_center)                      # 물체
    draw_force(screen, body, camera_center, force_scale=30)     # 알짜힘
    draw_physics_info(screen, body, font, reflection_mode, light.ray_num)      # 물리 정보

    pygame.display.flip()


pygame.quit()