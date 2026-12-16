"""Игра «Изгиб Питона» с управлением стрелками клавиатуры."""

from random import choice

import pygame

SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE
CENTER = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
ALL_CELLS = {
    (x * GRID_SIZE, y * GRID_SIZE)
    for x in range(GRID_WIDTH)
    for y in range(GRID_HEIGHT)
}

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)
DIRECTIONS = (UP, DOWN, LEFT, RIGHT)
TURNS = {
    (pygame.K_UP, LEFT): UP,
    (pygame.K_UP, RIGHT): UP,
    (pygame.K_DOWN, LEFT): DOWN,
    (pygame.K_DOWN, RIGHT): DOWN,
    (pygame.K_LEFT, UP): LEFT,
    (pygame.K_LEFT, DOWN): LEFT,
    (pygame.K_RIGHT, UP): RIGHT,
    (pygame.K_RIGHT, DOWN): RIGHT,
}

BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)
SPEED = 20

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
clock = pygame.time.Clock()


class GameObject:
    """Общие свойства и отрисовка ячейки игрового объекта."""

    def __init__(self, body_color=None):
        """Задать цвет объекта и начальную позицию в центре поля."""
        self.position = CENTER
        self.body_color = body_color

    def draw(self):
        """Оставить отрисовку фигуры дочерним классам."""
        pass

    def draw_cell(self, position):
        """Закрасить одну ячейку цветом объекта и обозначить её границы."""
        rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Apple(GameObject):
    """Яблоко занимает одну свободную клетку игрового поля."""

    def __init__(self, occupied=(CENTER,)):
        """Выбрать первую позицию вне тела змейки."""
        super().__init__(APPLE_COLOR)
        self.randomize_position(occupied)

    def randomize_position(self, occupied=(CENTER,)):
        """Поместить яблоко в случайную свободную клетку."""
        free_cells = ALL_CELLS.difference(occupied)
        self.position = choice(tuple(free_cells)) if free_cells else None

    def draw(self):
        """Показать яблоко, если на поле есть место."""
        if self.position is not None:
            self.draw_cell(self.position)


class Snake(GameObject):
    """Змейка хранит координаты сегментов от головы до хвоста."""

    def __init__(self):
        """Начать первую партию с движения вправо."""
        super().__init__(SNAKE_COLOR)
        self.reset(RIGHT)

    def reset(self, direction=None):
        """Вернуть голову в центр и после столкновения выбрать новый курс."""
        self.position = CENTER
        self.positions = [self.position]
        self.length = 1
        self.direction = direction or choice(DIRECTIONS)
        self.next_direction = None
        self.last = None

    def update_direction(self):
        """Применить выбранный поворот один раз перед шагом."""
        if self.next_direction is not None:
            self.direction = self.next_direction
            self.next_direction = None

    def get_head_position(self):
        """Вернуть координаты головы."""
        return self.positions[0]

    def move(self, apple_position=None):
        """Сделать шаг через границы поля и сообщить, съедено ли яблоко."""
        x, y = self.get_head_position()
        dx, dy = self.direction
        self.position = (
            (x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (y + dy * GRID_SIZE) % SCREEN_HEIGHT,
        )
        self.positions.insert(0, self.position)
        ate_apple = self.position == apple_position
        if ate_apple:
            self.length += 1
        self.last = None
        if len(self.positions) > self.length:
            self.last = self.positions.pop()
        return ate_apple

    def draw(self):
        """Стереть прежний хвост и показать голову на новой позиции."""
        if self.last is not None:
            rect = pygame.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            screen.fill(BOARD_BACKGROUND_COLOR, rect)
        self.draw_cell(self.get_head_position())


def handle_keys(game_object):
    """Обработать выход и разрешить один поворот за шаг без разворота."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            return False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return False
            if game_object.next_direction is None:
                key = (event.key, game_object.direction)
                game_object.next_direction = TURNS.get(key)
    return True


def main():
    """Запустить игру и хранить рекорд до закрытия окна."""
    pygame.init()
    snake = Snake()
    apple = Apple(snake.positions)
    record = snake.length
    screen.fill(BOARD_BACKGROUND_COLOR)
    snake.draw()
    apple.draw()
    pygame.display.update()
    while True:
        clock.tick(SPEED)
        if not handle_keys(snake):
            break
        snake.update_direction()
        if snake.move(apple.position):
            record = max(record, snake.length)
            apple.randomize_position(snake.positions)

        # При заполнении всего поля также начинаем новую партию.
        collided = snake.get_head_position() in snake.positions[1:]
        if apple.position is None or collided:
            snake.reset()
            screen.fill(BOARD_BACKGROUND_COLOR)
            if apple.position is None or apple.position == CENTER:
                apple.randomize_position(snake.positions)

        pygame.display.set_caption(
            f'Изгиб Питона | Длина: {snake.length} | Рекорд: {record}'
        )
        snake.draw()
        apple.draw()
        pygame.display.update()
    pygame.quit()


if __name__ == '__main__':
    main()
