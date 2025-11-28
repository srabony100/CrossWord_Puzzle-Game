import pygame
import sys
import time
pygame.mixer.init()
from levels import ALL_WORDS

# colors
WHITE = (255,255,255)
BLACK = (0,0,0)
GRAY = (128,128,128)
RED = (255,0,0)
light_yellow = (255,255,153)

pygame.init()
pygame.display.set_caption("CrossWord_Puzzle")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None,50)


def generate_grid(word_dict):
    size = word_dict["_size_"]
    height, width = size
    grid = [['_' for _ in range(width)] for _ in range(height)]

    for word, coordinates in word_dict.items():
        if word != "_size_":
            y, x = coordinates
            if y > 0 and x > 0:
                m = len(word)
                for col in range(m):
                    grid[y-1][x-1+col] = '#'

            elif y < 0 and x < 0:
                j = abs(x)
                k = abs(y)
                n = len(word)
                for row in range(n):
                    grid[k-1+row][j-1] = '#'

    return grid


def display_grid(screen, grid, word_dict, current_level, total_levels, wrong_inputs):

    chars = set()
    for word, coordinates in word_dict.items():
        if word != "_size_":
            chars.update(word)

    screen.fill(light_yellow)

    cell_size = 50
    grid_margin_x = (screen.get_width() - len(grid[0]) * cell_size) // 2
    grid_margin_y = (screen.get_height() - len(grid) * cell_size) // 2

    # grid cells
    for y, row in enumerate(grid):
        for x, cell in enumerate(row):
            rect = pygame.Rect(x*cell_size+grid_margin_x, y*cell_size+grid_margin_y, cell_size, cell_size)
            pygame.draw.rect(screen, BLACK, rect, 2)

            if cell == '#' or cell != '_':
                font = pygame.font.SysFont(None, 30)
                text = font.render(cell, True, BLACK)
                text_rect = text.get_rect(center=rect.center)
                screen.blit(text, text_rect)

    # Display current level
    font = pygame.font.SysFont(None, 24)
    level_text = f"Level: {current_level}/{total_levels}"
    text = font.render(level_text, True, BLACK)
    screen.blit(text, (25, 25))

    # Display characters for level
    text = font.render("Characters: " + " ".join(sorted(chars)), True, BLACK)
    screen.blit(text, (screen.get_width()//2 - text.get_width()//2,
                       grid_margin_y + len(grid)*cell_size + 25))

    # Display wrong inputs
    wrong_text = f"No. of wrong inputs: {wrong_inputs}/10"
    text = font.render(wrong_text, True, BLACK)
    screen.blit(text, (25, 50))

    pygame.display.flip()


def update_grid(grid, word_dict, word):
    for word_key, coordinates in word_dict.items():
        if word_key != "_size_" and word_key == word:
            y, x = coordinates
            if y > 0 and x > 0:
                m = len(word)
                for col in range(m):
                    grid[y-1][x-1+col] = word[col]

            elif y < 0 and x < 0:
                j = abs(x)
                k = abs(y)
                n = len(word)
                for row in range(n):
                    grid[k-1+row][j-1] = word[row]


def display_message(screen, message, color, duration):
    font = pygame.font.SysFont(None, 24)
    text = font.render(message, True, color)
    text_rect = text.get_rect(center=(screen.get_width()//2, screen.get_height()//2))
    screen.blit(text, text_rect)
    pygame.display.flip()

    pygame.mixer.music.load('beep.wav')
    pygame.mixer.music.play()

    start_time = pygame.time.get_ticks()
    while pygame.time.get_ticks() - start_time < duration:
        pass


def valid_input(word, word_dict, placed_words):
    if word in word_dict.keys() and word != "_size_" and word not in placed_words:
        return True, ""
    else:
        if word in placed_words:
            return False, "The word is already placed."
        else:
            return False, "Invalid input! Please enter a valid word."


def welcome_screen(screen):
    screen.fill(GRAY)
    bgimg = pygame.image.load("backimg.jpg")
    bgimg = pygame.transform.scale(bgimg, (800, 570)).convert_alpha()
    screen.blit(bgimg, (0,0))
    pygame.display.flip()

    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 30)
    text = font.render("press space bar to continue", True, BLACK)
    text_rect = text.get_rect(center=(screen.get_width()//2, screen.get_height()//1.2))
    screen.blit(text, text_rect)
    pygame.display.flip()

    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    waiting = False


def play_game(ALL_WORDS):

    screen = pygame.display.set_mode((800, 570))
    clock = pygame.time.Clock()

    welcome_screen(screen)

    total_levels = len(ALL_WORDS)
    current_level = 1

    for word_dict in ALL_WORDS:

        print(f"Level {current_level}:")
        grid = generate_grid(word_dict)
        display_grid(screen, grid, word_dict, current_level, total_levels, 0)

        placed_words = set()
        wrong_inputs = 0
        input_word = ''

        while len(placed_words) < len(word_dict) - 1:
            valid_word = False

            while not valid_word:

                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()

                    if event.type == pygame.KEYDOWN:

                        if event.key == pygame.K_ESCAPE:
                            pygame.quit()
                            sys.exit()

                        elif event.key == pygame.K_RETURN:
                            result = valid_input(input_word, word_dict, placed_words)

                            if result[0]:
                                update_grid(grid, word_dict, input_word)
                                display_grid(screen, grid, word_dict, current_level, total_levels, wrong_inputs)
                                placed_words.add(input_word)
                                input_word = ''
                                valid_word = True

                                pygame.mixer.music.load('word_placing.wav')
                                pygame.mixer.music.play()

                            else:
                                wrong_inputs += 1

                                if wrong_inputs > 9:
                                    display_message(screen,
                                                    "Game Over! Too many wrong inputs.",
                                                    RED, 2000)

                                    screen.fill(GRAY)
                                    goverimg = pygame.image.load("over.jpg")
                                    goverimg = pygame.transform.scale(goverimg, (800,570)).convert_alpha()
                                    screen.blit(goverimg, (0,0))
                                    pygame.display.flip()

                                    waiting_for_close = True
                                    while waiting_for_close:
                                        for event in pygame.event.get():
                                            if event.type == pygame.QUIT:
                                                pygame.quit()
                                                sys.exit()
                                            elif event.type == pygame.MOUSEBUTTONDOWN:
                                                mouse_x, mouse_y = pygame.mouse.get_pos()
                                                if 715 <= mouse_x <= 800 and 0 <= mouse_y <= 55:
                                                    pygame.quit()
                                                    sys.exit()
                                                else:
                                                    waiting_for_close = False
                                    return

                                display_message(screen, result[1], RED, 500)

                        elif event.key == pygame.K_BACKSPACE:
                            input_word = input_word[:-1]
                            display_grid(screen, grid, word_dict, current_level, total_levels, wrong_inputs)

                        else:
                            input_word += event.unicode

                font = pygame.font.SysFont(None, 24)
                text = font.render("Enter a word: " + input_word, True, BLACK)
                screen.blit(text, (25, 75))

                pygame.display.flip()
                clock.tick(30)

        print("Congratulations! Level completed.\n")
        current_level += 1
        time.sleep(0.5)

        pygame.mixer.music.load('level.wav')
        pygame.mixer.music.play()

    screen.fill(GRAY)
    goverimg = pygame.image.load("over.jpg")
    goverimg = pygame.transform.scale(goverimg, (800,570)).convert_alpha()
    screen.blit(goverimg, (0,0))
    pygame.display.flip()

    waiting_for_close = True
    while waiting_for_close:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()


play_game(ALL_WORDS)
