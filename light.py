import math
from vector import Vector2D


class Light:
    def __init__(self, light_intensity, light_width = 500, start_distance = 1000, direction=Vector2D(1, 0), ray_num=10):

        self.direction = direction.normalize()  # 광선 방향 단위 벡터
        self.light_intensity = light_intensity  # 빛 강도
        self.light_width = light_width  # 광선 배치 범위
        self.ray_num = ray_num  # 광선 배치 개수
        self.start_distance = start_distance # 광선이 시작될 거리 (물체 중심과 광선 사이의 거리)

    def set_direction(self, direction: Vector2D):
        if not direction == Vector2D(0,0):
            self.direction = direction.normalize()

    def generate_rays(self, center: Vector2D):                          # 물체 무게 중심을 향하는 평행한 광선 만들기
        start_center = center - self.direction * self.start_distance    # 광선 시작 범위 중심점
        perpendicular = Vector2D(-self.direction.y, self.direction.x)   # 광선 방향과 수직 방향(광선 배치 방향)(단위벡터)
        ray_width = self.light_width / self.ray_num                     # 광선 하나가 차지하는 너비, 광선 간격. 
        ray_power = self.light_intensity * ray_width                    # 광선 당 빛의 세기(빛이 1초 동안 전달하는 에너지), 단위 간격당 빛 세기를 ray_width에 곱해줌.
        rays = []

        for i in range(self.ray_num):                                   # 각 간격 구간의 중심에서 광선이 나오게 
            offset = -self.light_width / 2 + (i + 0.5) * ray_width      # 빛이 각 광선 범위 중앙에서 나오도록 만들기
            start_point = start_center + perpendicular * offset         # 각 광선의 시작지점. 빛 범위 중앙에서 각 광선 범위 중앙에 가도록 계산.

            ray = Ray(start_point, self.direction, ray_power)           # 광선 선언, 광선 시작점, 방향, 전력
            rays.append(ray)

        return rays

# 광선 선언(원점, 방향, 전력(빛 강도))
class Ray:
    def __init__(self, origin: Vector2D, direction: Vector2D, power: float):
        self.origin = origin
        self.direction = direction
        self.power = power