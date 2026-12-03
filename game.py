"""game.py - all game rules and state (no drawing code here)."""
from characters import CHARACTERS, category_label


class Game:
    def __init__(self):
        self.reset()

    def reset(self):
        """Start a brand new game."""
        self.current = 1                      # whose turn it is (1 or 2)
        self.secrets = {1: None, 2: None}     # index of each player's secret character
        self.flipped = {1: set(), 2: set()}   # each player has their OWN flipped cards
        self.questions = {1: 0, 2: 0}         # questions asked by each player
        self.question_asked = False           # True once the current player has asked
        self.last_question = None             # dict describing the question + answer
        self.winner = None
        self.guesser = None
        self.guessed_index = None
        self.guess_correct = False

    @staticmethod
    def opponent(player):
        return 2 if player == 1 else 1

    def set_secret(self, player, index):
        self.secrets[player] = index

    def ask(self, key, value):
        """Ask about the opponent's secret. Returns True/False, or None if not allowed."""
        if self.question_asked or self.winner is not None:
            return None
        secret = CHARACTERS[self.secrets[self.opponent(self.current)]]
        answer = secret[key] == value
        self.question_asked = True
        self.questions[self.current] += 1
        self.last_question = {"key": key, "label": category_label(key),
                              "value": value, "answer": answer}
        return answer

    def toggle_flip(self, index):
        """Flip / restore a card on the CURRENT player's board only."""
        board = self.flipped[self.current]
        if index in board:
            board.remove(index)
        else:
            board.add(index)

    def end_turn(self):
        """Pass the turn. Only allowed after a question was asked."""
        if not self.question_asked or self.winner is not None:
            return False
        self.current = self.opponent(self.current)
        self.question_asked = False
        self.last_question = None
        return True

    def make_guess(self, index):
        """Final guess. Correct -> guesser wins, wrong -> opponent wins."""
        self.guesser = self.current
        self.guessed_index = index
        self.guess_correct = index == self.secrets[self.opponent(self.current)]
        self.winner = self.guesser if self.guess_correct else self.opponent(self.guesser)
        return self.guess_correct
