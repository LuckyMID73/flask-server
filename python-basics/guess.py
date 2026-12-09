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
    print("Я загадал число от 1 до 100. Угадай!")

    while True:
        attempts += 1
        if check_guess(ask_guess(), secret):
            print(f"Попыток: {attempts}")
            break


main()
