from random import choice

import words


class Game:
    def __init__(self, target: str | None = None):
        self._answers, self._guesses = words.get_word_lists()
        self._target = target or choice(self._answers)
        self._guess_set = set(self._guesses)

    @property
    def target(self):
        return self._target

    @property
    def possible_answers(self):
        return self._answers

    @property
    def possible_guesses(self):
        return self._guesses

    def new_game(self, target: str | None = None):
        self._target = target or choice(self._answers)

    def guess(self, guess: str):
        if not words.is_valid_guess(guess, self._guess_set):
            raise ValueError("not a valid guess")

        if guess == self._target:
            return ["G"] * len(self._target)

        result: list[str] = ["B"] * len(self._target)
        remaining = list(self._target)
        for i, char in enumerate(guess):
            if char == remaining[i]:
                result[i] = "G"
                remaining[i] = ""

        for i, char in enumerate(guess):
            if result[i] == "B" and char in remaining:
                result[i] = "Y"
                remaining[remaining.index(char)] = ""

        return result
