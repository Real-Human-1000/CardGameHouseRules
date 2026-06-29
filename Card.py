

class Card:
    def __init__(self, unknown=True, suit=None, rank=None):
        self.unknown = unknown  # bool
        self.suit = suit  # string
        self.rank = rank  # string

        self.possible_suits = set()  # set of strings
        self.possible_ranks = set()  # set of strings
        self.impossible_suits = set()  # set of strings
        self.impossible_ranks = set()  # set of strings

    @classmethod
    def known(cls, suit, rank):
        return cls(unknown=False, suit=suit, rank=rank)

    @classmethod
    def unknown(cls):
        return cls(unknown=True, suit=None, rank=None)

    def copy(self):
        # Copy (deep copy) of the card
        card = Card(unknown=self.unknown, suit=self.suit, rank=self.rank)
        card.possible_ranks = self.possible_ranks
        card.impossible_ranks = self.impossible_ranks
        card.impossible_suits = self.impossible_suits
        card.possible_suits = self.possible_suits
        return card

    def __eq__(self, other_card):
        return (not self.unknown) and (not other_card.unknown) and (self.suit == other_card.suit) and (self.rank == other_card.rank)

    def __str__(self):
        # String representation
        if self.unknown:
            s = "[Unknown; "
            if len(self.possible_suits) != 0:
                s = s + "Possible suits: " + ', '.join(list(self.possible_suits)) + "; "
            if len(self.possible_ranks) != 0:
                s = s + "Possible ranks: " + ', '.join(list(self.possible_ranks)) + "; "
            if len(self.impossible_suits) != 0:
                s = s + "Impossible suits: " + ', '.join(list(self.impossible_suits)) + "; "
            if len(self.impossible_ranks) != 0:
                s = s + "Impossible ranks: " + ', '.join(list(self.impossible_ranks)) + "; "
            s = s.rstrip()
            if s[-1] == ";":
                s = s[:-1]
            s = s + "]"
            return s
        return f"[{self.rank} of {self.suit}]"