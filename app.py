import pygame
pygame.init()

WIDTH = 800
HEIGHT = 600

def find_linear_equation(x1, y1, x2, y2):
    m = (y1 - y2) / (x1 - x2) ## acount for 0 later
    b = y1 - m * x1
    return [m, b, min(x1, x2), max(x1, x2)]  # Return the slope, y-intercept, and the range of x values

class Object:
    def __init__(self):
        self.vertices = []
        self.polygon_centroid_coord = [0, 0]
        self.closed = False
        self.edges = []
        self.lowest_y = 0
        self.highest_y = 0

    def x_range(self):
        xs = [v[0] for v in self.vertices]
        return min(xs), max(xs)
    
    def add_vertex(self, x, y):
        self.vertices.append((x, y))
        print(f"Vertex added: ({x}, {y})")
    
    def draw_object(self):
        if not self.closed:
            for vertex in self.vertices:
                pygame.draw.circle(screen, (255, 255, 255), vertex, 5)
        if self.closed:
            for i in range(len(self.vertices)):
                start_vertex = self.vertices[i]
                end_vertex = self.vertices[(i + 1) % len(self.vertices)]  # Wrap around to the first vertex

                edge = find_linear_equation(start_vertex[0], start_vertex[1], end_vertex[0], end_vertex[1])
                self.edges.append(edge)
                
                pygame.draw.line(screen, (255, 255, 255), start_vertex, end_vertex, 2)

    def close(self):
        if len(self.vertices) < 3:
            return
        self.closed = True
        self.build_edges()
        self.calculate_centroid_coord()

    def build_edges(self):
        self.edges = []
        for i in range(len(self.vertices)):
            start_vertex = self.vertices[i]
            end_vertex = self.vertices[(i + 1) % len(self.vertices)]  # Wrap around to the first vertex
            edge = find_linear_equation(start_vertex[0], start_vertex[1], end_vertex[0], end_vertex[1])
            self.edges.append(edge)

    def bottom_at(self, x):
        """Lowest point of the shape on screen (largest y) at this x, or None."""
        ys = [m * x + b for m, b, x_min, x_max in self.edges
              if x_min <= x <= x_max]
        return max(ys) if ys else None
        
    def calculate_centroid_coord(self):
        if not self.vertices:
            return (0, 0)
        # Calculate Polygon Centroid
        A = 0
        for i in range(len(self.vertices)):
            x0, y0 = self.vertices[i]
            x1, y1 = self.vertices[(i + 1) % len(self.vertices)]  # Wrap around to the first vertex
            A += (x0 * y1 - x1 * y0)
        A *= .5

        C_x = 0
        C_y = 0

        for i in range(len(self.vertices)):
            x0, y0 = self.vertices[i]
            x1, y1 = self.vertices[(i + 1) % len(self.vertices)]  # Wrap around to the first vertex
            C_x += (x0 + x1) * (x0 * y1 - x1 * y0)
            C_y += (y0 + y1) * (x0 * y1 - x1 * y0)
        C_x /= (6 * A)
        C_y /= (6 * A)

        self.polygon_centroid_coord = [C_x, C_y]

    def draw_balance(self, screen, guesser):
        if self.closed and self.polygon_centroid_coord and guesser.guessed:
            cx = int(self.polygon_centroid_coord[0])
            # triangle fulcrum with its tip at the bottom of the shape
            # find connection point at specific x

            bottom = self.bottom_at(cx)

            """
            # two lowest vertices on screen (largest y)
            bottom_vertex1, bottom_vertex2 = sorted(self.vertices, key=lambda v: v[1], reverse=True)[:2]

            # find y that corresponds with cx
            if bottom_vertex1[0] == bottom_vertex2[0]:
                bottom = max(bottom_vertex1[1], bottom_vertex2[1])
            else:
                m = (bottom_vertex1[1] - bottom_vertex2[1]) / (bottom_vertex1[0] - bottom_vertex2[0])
                b = bottom_vertex1[1] - m * bottom_vertex1[0]
                bottom = m*cx + b + 3
            """ 

            tip = (cx, bottom)
            left = (cx - 20, bottom + 40)
            right = (cx + 20, bottom + 40)
            pygame.draw.polygon(screen, (0, 0, 100), [tip, left, right])


class Guesser:
    def __init__(self):
        self.guessing = False
        self.guessed = False
        self.guesses = 0
        self.guess = 0
        self.correct = False

    def draw_guessing(self, screen, object):
        if self.guessing:
            mouse_x = pygame.mouse.get_pos()[0]
            x_min, x_max = object.x_range()

            if mouse_x < x_min:
                mouse_x = x_min
            elif mouse_x > x_max:
                mouse_x = x_max

            bottom = object.bottom_at(mouse_x) + 3

            tip = (mouse_x, bottom)
            left = (mouse_x - 20, bottom + 40)
            right = (mouse_x + 20, bottom + 40)
            pygame.draw.polygon(screen, (100, 0, 0), [tip, left, right])

    def draw_guessed(self, screen, object):
        mouse_x = self.guess
        if self.guessed:
            bottom_vertex1, bottom_vertex2 = sorted(object.vertices, key=lambda v: v[1], reverse=True)[:2]


            bottom = object.bottom_at(self.guess)
            
            
            tip = (mouse_x, bottom)
            left = (mouse_x - 20, bottom + 40)
            right = (mouse_x + 20, bottom + 40)
            if mouse_x > object.polygon_centroid_coord[0] - 15 and mouse_x < object.polygon_centroid_coord[0] + 15:
                pygame.draw.polygon(screen, (0, 255, 0), [tip, left, right])
            else:
                pygame.draw.polygon(screen, (255, 0, 0), [tip, left, right])

            

            



clock = pygame.time.Clock()
object = Object()
guesser = Guesser()
run = True
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Balance Equillibrium Finder")
while run: 
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
           run = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and not object.closed:
                object.add_vertex(*event.pos)
            elif event.button == 1 and guesser.guessing:
                guesser.guessing = False
                guesser.guessed = True
                guesser.guess = pygame.mouse.get_pos()[0]


        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                object.close()
            if event.key == pygame.K_g and object.closed:
                guesser.guessing = True
                guesser.guesses += 1

    screen.fill((0, 0, 0))
    object.draw_object()
    object.draw_balance(screen, guesser)
    guesser.draw_guessing(screen, object)
    guesser.draw_guessed(screen, object)
    pygame.display.flip()
    clock.tick(60)
pygame.quit()