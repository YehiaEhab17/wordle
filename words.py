def _load_words(source_path: str):
    words: list[str] = []
    with open(source_path, "r") as file:
        for line in file:
            line = line.strip().lower()
            if line.isalpha():
                words.append(line)

    return words


def get_word_lists():
    answers = _load_words("data/wordle_answers.txt")
    guesses = answers + _load_words("data/wordle_guesses.txt")
    return answers, guesses


def is_valid_guess(guess: str, guesses: set[str]):
    return len(guess) == 5 and guess in guesses
