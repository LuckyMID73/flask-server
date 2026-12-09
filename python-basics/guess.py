import random
import os


def best_path():
    """Возвращает путь к best.txt рядом со скриптом."""
    return os.path.join(os.path.dirname(__file__), "best.txt")


def load_best():
    """Читает рекорд из файла; если файла нет — возвращает None."""
    path = best_path()
    if not os.path.exists(path):
        return None
    with open(path) as f:
        text = f.read().strip()
    if not text:
        return None
    return int(text)


def save_best(best):
    """Записывает рекорд в файл."""
    with open(best_path(), "w") as f:
        f.write(str(best))


def ask_guess():
    """Просит число; при вводе не-числа переспрашивает."""
    while True:
        try:
            return int(input("Твоя догадка: "))
        except ValueError:
            print("Это не число. Вводи цифры!")


def check_guess(guess, secret):
    """Сравнивает догадку с загаданным; True — если угадано."""
    if guess < secret:
        print("Больше!")
        if abs(guess - secret) <= 5:
            print("Очень горячо!")
        elif abs(guess - secret) <= 15:
            print("Горячо!")
        else:
            print("Холодно...")
        return False
    elif guess > secret:
        print("Меньше!")
        if abs(guess - secret) <= 5:
            print("Очень горячо!")
        elif abs(guess - secret) <= 15:
            print("Горячо!")
        else:
            print("Холодно...")
        return False
    else:
        print(f"Угадал! Это было {secret}.")
        return True


def main():
    secret = random.randint(1, 100)
    attempts = 0
    history = []
    best = load_best()
    if best is not None:
        print(f"Текущий рекорд: {best} попыток.")
    print("Я загадал число от 1 до 100. Угадай!")

    while True:
        guess = ask_guess()
        attempts += 1
        history.append(guess)

        if check_guess(guess, secret):
            print(f"Попыток: {attempts}")
            if best is None:
                print(f"Первый рекорд: {attempts} попыток!")
                save_best(attempts)
            elif attempts < best:
                print(f"Новый рекорд! Было {best}, стало {attempts}.")
                save_best(attempts)
                best = attempts
            else:
                print(f"Рекорд пока не побит: {best}.")
            print("Все догадки:", history)
            break

    higher = 0
    for g in history:
        if g > secret:
            higher += 1
    print(f"Догадок больше загаданного: {higher}")


main()

