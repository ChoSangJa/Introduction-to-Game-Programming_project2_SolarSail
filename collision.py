from vector import Vector2D
from body import Body, Polygon, Rectangle, Circle
from light import Ray

def collide(ray: Ray, body: Body):
    if body.shape_type == "Polygon":
        point, normal, distance = ray_polygons_collision(ray, body) # 광선당 가장 가까운 교점, 단위법선, 거리, 
    else:
        return None, None, None

    if point is None:       # 충돌 안함
        return None, None, None

    return point, normal, distance


def ray_polygons_collision(ray: Ray, polygon: Polygon):
    vertices = polygon.get_vertices()

    closest_point = None        # 광선과 물체의 교점 중 가장 가까운 점
    closest_normal = None       # 해당 교점이 있는 면의 법선단위벡터
    closest_distance = float("inf")

    for i in range(len(vertices)):      # 폴리곤의 각 점들에 대해서 차례대로 반복
        a = vertices[i]
        b = vertices[(i+1)%len(vertices)]

        point, distance = ray_segments_intersection(ray, a, b)  # point, t 반환 됨.

        if point is None:
            continue

        if distance < closest_distance:
            edge = b - a
            normal = Vector2D(edge.y, -edge.x).normalize()

            closest_point = point
            closest_normal = normal
            closest_distance = distance

    if closest_point is None:
        return None, None, None

    return closest_point, closest_normal, closest_distance



def ray_circles_collision(ray: Ray, circle: Circle):
    pass


def ray_segments_intersection(ray: Ray, a: Vector2D, b: Vector2D):  # 광선과 ab 선분의 교점, 거리 구하기
    edge = b - a    # ab선분 벡터

    to_start = a - ray.origin   # 광선의 원점에서 a까지 벡터

    ray_edge_cross = ray.direction.cross(edge)  # 광선 방향과 선분 외적
    if ray_edge_cross == 0:     # 평행 확인
        return None, None

    t = to_start.cross(edge) / ray_edge_cross           # 광선 시작부터 선분까지 거리
    u = to_start.cross(ray.direction) / ray_edge_cross  # a로부터 교점까지의 선분 위 비율. u = 0일떄 a, 1일때 b

    if t< 0 or u < 0 or u > 1:      # 광선 시작점 뒤에 있거나 선분을 연장한 선과 광선의 교점이 선분 위에 있지 않음
        return None, None
    
    point = ray.origin + ray.direction * t  # 교점
    return point, t


