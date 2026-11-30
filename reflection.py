from vector import Vector2D
from light import Ray



LIGHT_SPEED = 299792458 # m/s 

# 실제로 빛이 가하는 힘은 F = P / c * (입사 벡터 - 반사 벡터) |  F는 물체가 받는 힘, P는 빛이 1초 동안 전달하는 에너지(일률), c는 빛의 속도 (m/s)
# ray.power/LIGHT_SPEED가 빛이 가하는 힘 (빛이 초당 운반하는 운동량)

def specular_reflection(ray: Ray, normal:Vector2D):   # 정반사: 법선과 광선사이 각도와 같은 각도로 같은 세기의 광선 반사
    reflect_direction = ray.direction - 2 * (ray.direction.dot(normal) * normal )   # 반사광 벡터 (광선 방향, 노말 벡터는 단위벡터)

    force = (ray.power/LIGHT_SPEED)*(ray.direction - reflect_direction)    # 빛이 물체에 가하는 힘의 방향과 크기 구하기

    return reflect_direction, force


# 램버시안 반사
# 반사된 빛의 세기 = 광원 * 난반사 계수(2/3) * normal  / 3차원 램버시안 반사의 평균 방향 벡터는 (2/3) * normal

def lambertian_reflection(ray: Ray, normal: Vector2D):
    reflect_direction = 2/3 * normal    # 램버시안 반사(난반사) 반사광 방향 벡터의 평균을 단순화 / 정규화 금지

    force = (ray.power/LIGHT_SPEED)*(ray.direction - reflect_direction)

    return reflect_direction, force