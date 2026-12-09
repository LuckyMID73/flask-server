import random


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
        return False
    elif guess > secret:
        print("Меньше!")
        return False
    else:
        print(f"Угадал! Это было {secret}.")
        return True


def main():
    secret = random.randint(1, 100)
    attempts = 0
    history = []
    best = None
    print("Я загадал число от 1 до 100. Угадай!")

    while True:
        guess = ask_guess()
        attempts += 1
        history.append(guess)

        if check_guess(guess, secret):
            print(f"Попыток: {attempts}")
            if best is None or attempts < best:
                best = attempts
                print("Новый рекорд!")
            print("Все догадки:", history)
            break

    higher = 0
    for g in history:
        if g > secret:
            higher += 1
    print(f"Догадок больше загаданного: {higher}")


main()
