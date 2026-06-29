
# I kind of changed by mind
# It's easier and makes more sense for each card to keep track of what assumptions have to be associated with it
# Technically by doing that we lose the sense that all cards in an Assumption are equally likely or unlikely to have a characteristic
# But we don't really exploit that anyways

class NegativeAssumption:
    def __init__(self, suits, ranks, cards):
        # This Assumption implies that the cards do NOT have the suits or ranks included
        self.suits = suits  # set of strings
        self.ranks = ranks  # set of strings
        self.cards = cards  # list of Cards
        self.defunct = False

    def add_card(self, card):
        self.cards.append(card)

    def remove_card(self, card):
        # Maybe should check for an ID or UUID or something?
        self.cards.remove(card)

    def compatible(self, card):
        if card.suit in self.suits or card.rank in self.ranks:
            return False
        return True

    def absorb(self, assumption):
        # Adopt all negative-assumed suits and ranks into this assumption, along with all cards
        self.suits = self.suits.union(assumption.suits)
        self.ranks = self.suits.union(assumption.ranks)
        for card in assumption.cards:
            if card not in self.cards:
                card.assumptions.remove(assumption)
                card.assumptions.append(self)
                self.cards.append(card)

    def __str__(self):
        s = "<Not"
        for suit in self.suits:
            s += " " + suit + ","
        for rank in self.ranks:
            s += " " + rank + ","
        if s[-1] == ",":
            s = s[:-1]
        return s + ">"

    def __eq__(self, other_assumption):
        # Determine if two assumptions limit cards to the same extent
        if len(self.suits.difference(other_assumption.suits)) != 0:
            return False
        if len(self.ranks.difference(other_assumption.ranks)) != 0:
            return False
        return True