from game import Game

if __name__ == "__main__":
    game = Game()

    while True:
        print("new game")
        game.new_game()
        while True:
            guess = input("what is your guess?")

            try:
                fb = game.guess(guess)
                print(fb)
                if set(fb) == {"G"}:
                    print("you win!")
                    break

            except ValueError as e:
                print(e)
