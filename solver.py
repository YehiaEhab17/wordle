from collections import Counter
from random import Random, choice
from string import ascii_lowercase
from time import perf_counter

from game import Game


class Solver:
    def __init__(self, game: Game):
        self._game = game
        self._set_values()

    @property
    def found_word(self) -> str | None:
        letters_in_position: list[set[str]] = list(self._char_dict.values())
        for s in letters_in_position:
            if len(s) > 1:
                return None

        return "".join(next(iter(s)) for s in letters_in_position)

    def _set_values(self):
        self._char_dict = {n: set(ascii_lowercase) for n in range(5)}
        self._min_counts = dict.fromkeys(ascii_lowercase, 0)
        self._max_counts = dict.fromkeys(ascii_lowercase, 5)
        self._tried: set[str] = set()
        self._greens: set[str] = set()

    def _handle_black(self, letter: str, position: int, count: int):
        self._max_counts[letter] = count

        if count == 0:
            for possible_letters in self._char_dict.values():
                if len(possible_letters) > 1:
                    possible_letters.discard(letter)
        else:
            self._char_dict[position].discard(letter)

    def _handle_yellow(self, letter: str, position: int):
        self._char_dict[position].discard(letter)

    def _handle_green(self, letter: str, position: int):
        self._char_dict[position] = set(letter)
        self._greens.add(letter)

    def _is_possible(self, word: str):
        if word in self._tried:
            return False

        for i, letter in enumerate(word):
            if letter not in self._char_dict[i]:
                return False

        for letter in set(word):
            count = word.count(letter)
            if count > self._max_counts[letter] or count < self._min_counts[letter]:
                return False

        return True

    def _parse_feedback(self, guess: str, feedback: list[str]):
        counts: dict[str, int] = {}

        for i, letter_fb in enumerate(feedback):
            if letter_fb == "G":
                counts[guess[i]] = counts.get(guess[i], 0) + 1
            if letter_fb == "Y":
                counts[guess[i]] = counts.get(guess[i], 0) + 1

        for i, letter_fb in enumerate(feedback):
            self._min_counts[guess[i]] = max(
                self._min_counts[guess[i]], counts.get(guess[i], 0)
            )
            if letter_fb == "G":
                self._handle_green(guess[i], i)
            elif letter_fb == "Y":
                self._handle_yellow(guess[i], i)
            elif letter_fb == "B":
                self._handle_black(guess[i], i, counts.get(guess[i], 0))

    def _pick(self, candidates: list[str]) -> str:
        raise NotImplementedError

    def solve(self, seed: str, target: str) -> int:
        self._set_values()
        self._game.new_game(target)

        candidates = self._game.possible_answers[:]
        attempts = 0
        guess = seed or choice(candidates)

        while True:
            fb = self._game.guess(guess)
            attempts += 1
            if set(fb) == {"G"}:
                return attempts

            self._tried.add(guess)
            self._parse_feedback(guess, fb)

            candidates = [word for word in candidates if self._is_possible(word)]
            guess = self._pick(candidates)


class SmartBogo(Solver):
    """Attempts to solve wordle by guessing random words. Doesn't guess impossible words"""

    def _pick(self, candidates: list[str]) -> str:
        return choice(candidates)


class Greedy(Solver):
    """Attempts to solve wordle by scoring what is the most frequent letter in the candidates
    and choosing the word that has the highest score"""

    def __init__(self, game: Game, threshold: int = 100):
        super().__init__(game)
        self.threshold = threshold

    def _pick(self, candidates: list[str]) -> str:
        self._score_letters(candidates)

        pool = (
            candidates
            if len(candidates) < self.threshold
            else self._game.possible_guesses
        )

        source = [w for w in pool if w not in self._tried]

        return self.found_word or max(source, key=self._score_word)

    def _score_letters(self, candidates: list[str]):
        all_letters = (letter for word in candidates for letter in word)
        self._letter_scores = Counter(all_letters)

    def _score_word(self, word: str):
        return sum(
            self._letter_scores[letter]
            for letter in set(word)
            if letter not in self._greens
        )


def benchmark(
    solver: type[Solver] | Solver,
    seeds: list[str] | None = None,
    targets: list[str] | None = None,
    iterations: int = 1,
):
    attempts: dict[str, float] = {}
    times: dict[str, float] = {}
    game = Game()

    if not isinstance(solver, Solver):
        solver = solver(game)

    if seeds is None:
        seeds = Random(67).sample(game.possible_guesses, 500)

    if targets is None:
        targets = Random(69).sample(game.possible_answers, 200)

    t0 = perf_counter()
    for word in seeds:
        word_attempts: list[int] = []
        word_times: list[float] = []

        for target in targets:
            for _ in range(iterations):
                start = perf_counter()
                word_attempts.append(solver.solve(word, target))
                word_times.append(perf_counter() - start)

        print("\n\n-----------")
        print(word)
        attempts[word] = sum(word_attempts) / len(word_attempts)
        times[word] = sum(word_times) / len(word_times)
        print(attempts[word])
        print(times[word])

    tf = perf_counter() - t0
    print("\n\n-----SUMMARY------\n")

    print("average attempts: ")
    print(sum(attempts.values()) / len(attempts))

    print("average time: ")
    print(sum(times.values()) / len(times))

    best = min(attempts, key=lambda w: attempts[w])
    print("best word:", best, attempts[best])

    print("total time: ", tf)
