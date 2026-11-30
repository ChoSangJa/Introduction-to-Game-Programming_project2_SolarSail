import math
from vector import Vector2D


class Body():
    def __init__(self, x, y, mass = 1, name = None,):
        self.mass = mass
        self.center = Vector2D(x, y)
        self.angle = 0    
        self.name = name
        self.shape_type = None
        self.velocity = Vector2D(0, 0)
        self.angular_velocity = 0
        # 추가
        self.torque = 0
        self.force = Vector2D(0, 0)
        
        self.inertia = None
        # 원본의 스태틱, 바운스 삭제


    ### 힘에 따른 물리 
    def clear_forces(self):     # 계산 전 초기화
        self.force = Vector2D(0, 0)
        self.torque = 0

    def add_force(self, force: Vector2D, point=None): # 받은 힘 더하기
        self.force = self.force.add(force)  # 힘

        if point is not None:   # 토크
            r = point - self.center # 중심에서 작용점까지 벡터(반지름)
            self.torque += r.cross(force)

    def update(self, dt):
        if dt > 0:
            acceleration = self.force/self.mass
            self.velocity = self.velocity.add(acceleration*dt)  # 속도 업데이트
            self.center = self.center.add(self.velocity*dt) # 위치 업데이트
            angular_acceleration = self.torque/self.inertia # 각가속도
            self.angular_velocity = self.angular_velocity + angular_acceleration*dt    # 각속도
            self.angle = self.angle + self.angular_velocity*dt  # 회전 업데이트

            


class Rectangle(Body):
    def __init__(self, x, y, width, height, mass = 1, name = None):
        super().__init__(x, y, mass, name)
        self.width = width
        self.height = height
        self.shape_type = "Polygon"
        half_width = self.width / 2
        half_height = self.height / 2

        self.local_vertices = [
            Vector2D(-half_width, -half_height),
            Vector2D(half_width, -half_height),
            Vector2D(half_width, half_height),
            Vector2D(-half_width, half_height)
        ]
        
        self.inertia = (1 / 12) * mass * (width * width + height * height) # 관성 모먼트 설정, 원본의 스태틱은 삭제


    def get_vertices(self):
        return [vertex.rotate(self.angle).add(self.center) for vertex in self.local_vertices]

    def rotate(self, angle, in_radians=True):
        if not in_radians:
            angle = math.radians(angle)
        self.angle += angle



class Polygon(Body):
    def __init__(self, x, y, vertices: list[Vector2D, list, tuple], mass=1, name=None):
        super().__init__(x, y, mass, name)
        centroid = (
            sum(vertex[0] for vertex in vertices) / len(vertices),
            sum(vertex[1] for vertex in vertices) / len(vertices),
        )

        self.local_vertices = [Vector2D(vertex[0] - centroid[0], vertex[1] - centroid[1]) for vertex in vertices]


        self.shape_type = "Polygon"
        self.inertia = self.calculate_inertia()

    def get_vertices(self):
        return [vertex.rotate(self.angle).add(self.center) for vertex in self.local_vertices]


    def calculate_inertia(self):
        area = 0
        center = Vector2D(0, 0)
        mmoi = 0

        prev = len(self.local_vertices) - 1
        for index in range(len(self.local_vertices)):
            a = self.local_vertices[prev]
            b = self.local_vertices[index]

            area_step = a.cross(b) / 2
            center_step = (a + b) / 3
            mmoi_step = area_step * (a.dot(a) + b.dot(b) + a.dot(b)) / 6

            center = (center * area + center_step * area_step) / (area + area_step)
            area += area_step
            mmoi += mmoi_step

            prev = index

        density = self.mass / area
        mmoi *= density
        mmoi -= self.mass * center.dot(center)

        return mmoi

    def rotate(self, angle, in_radians=True):
        if not in_radians:
            angle = math.radians(angle)
        self.angle += angle


class Circle(Body):
    def __init__(self, x, y, radius, mass=1, name=None):
        super().__init__(x, y, mass, name)
        self.radius = radius
        self.shape_type = "Circle"
        self.inertia = (1 / 2) * mass * radius * radius

    def rotate(self, angle, in_radians=True):
        if not in_radians:
            angle = math.radians(angle)
        self.angle += angle