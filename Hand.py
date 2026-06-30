from Card import Card
import random

class Hand:
    def __init__(self, player, cards, faceup=False):
        self.cards = []
        if cards is not None:
            self.cards = cards
        self.faceup = faceup  # If true, the most-recently-added card is visible
        self.player = player  # The player whose hand this Hand represents; might not actually be who controls this Hand
        # Player might be None for the draw or discard piles

    @classmethod
    def standard_deck(cls):
        cards = []
        for suit in ("Clubs", "Diamonds", "Hearts", "Spades"):
            for rank in ("1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"):
                cards.append(Card.known(suit, rank))
        return cls(None, cards)

    @classmethod
    def uno_deck(cls):
        cards = []
        for i in range(2):
            for suit in ("Red", "Yellow", "Green", "Blue"):
                for rank in ("+2", "S", "R", "9", "8", "7", "6", "5", "4", "3", "2", "1"):
                    cards.append(Card.known(suit, rank))
        for suit in ("Red", "Yellow", "Green", "Blue"):
            cards.append(Card.known(suit, "0"))
        for i in range(4):
            cards.append(Card.known("Any", "+4"))
        for i in range(4):
            cards.append(Card.known("Any", "W"))
        return cls(None, cards)

    @classmethod
    def empty(cls):
        return cls(None, [])

    @classmethod
    def unknown_player_hand(cls, player, num_cards):
        # Create a hand representing another Player who is known to have some number of cards of unknown suit/rank
        cards = []
        for i in range(num_cards):
            cards.append(Card.unknown())
        return cls(player, cards)

    def shuffle(self):
        random.shuffle(self.cards)

    def add_card(self, card):
        self.cards.append(card)

    def visible(self):
        # If this Hand is faceup, get the top-most card that would be visible
        if self.faceup:
            return self.cards[-1]
        else:
            return Card.unknown()  # This might be better as None

    def draw_card(self):
        return self.cards.pop()

    def get_size(self):
        return len(self.cards)

    def get_cards(self):
        return self.cards

    def __str__(self):
        return ' '.join([str(card) for card in self.cards])

    def pop_card(self, card):
        # Remove the specified card from this hand and return it
        # If this card is one of the known cards, just remove it
        # If this card isn't one of the known cards, find an unknown card whose assumptions are compatible and remove it
        # Worth noting that the unknown card that is removed might be the WRONG card, no guarantees!
        for c in range(len(self.cards)):
            if self.cards[c] == card:
                return self.cards.pop(c)
        # A direct match was not found; look for unknown cards that are likely to be our card of interest
        for c in range(len(self.cards)):
            if self.cards[c].unknown:
                likely = False
                if card.suit in self.cards[c].possible_suits or card.rank in self.cards[c].possible_ranks:
                    likely = True
                if likely:
                    return self.cards.pop(c)
        # There are no likely cards; look for unknown cards that could possibly be our card of interest
        for c in range(len(self.cards)):
            if self.cards[c].unknown:
                assumption_compatible = True
                if card.suit in self.cards[c].impossible_suits or card.rank in self.cards[c].impossible_ranks:
                    assumption_compatible = False
                if assumption_compatible:
                    return self.cards.pop(c)
        # Uhhh there are no possible cards here
        return None

    def full_hand_negative_assumption(self, no_match_card):
        # All of the current cards in this hand cannot match the given card in suit or rank
        # TODO: Incorporate additional possible assumptions based on game-specific rules
        #   i.e. if a rule allows for Queens to be played anytime, this can't be a Queen either
        for card in self.cards:
            if card.unknown:
                if no_match_card.suit in card.possible_suits:
                    card.possible_suits.remove(no_match_card.suit)
                if no_match_card.rank in card.possible_ranks:
                    card.possible_ranks.remove(no_match_card.rank)
                card.impossible_suits.add(no_match_card.suit)
                card.impossible_ranks.add(no_match_card.rank)

    def estimate_plays(self, card_to_play_on):
        # Estimate the number of cards that could be played on this card
        # All known cards can easily be added, if they're compatible
        cumsum = 0
        if card_to_play_on.unknown:
            # Unhelpful
            return cumsum
        for card in self.cards:
            if not card.unknown:
                if card.compatible(card_to_play_on):
                    cumsum = cumsum + 1
            else:
                if card_to_play_on.suit in card.impossible_suits:
                    continue
                if card_to_play_on.rank in card.impossible_ranks:
                    continue
                if card_to_play_on.rank not in card.possible_ranks and card_to_play_on.suit not in card.possible_suits:
                    cumsum += 0.25
                    continue
                if card_to_play_on.suit in card.possible_suits:
                    cumsum += 0.5
                if card_to_play_on.rank in card.possible_ranks:
                    cumsum += 0.5
        return cumsum

    def copy(self):
        # Return a deep copy of this hand
        return Hand(player=self.player, cards=[card.copy() for card in self.cards], faceup=self.faceup)

    def __getitem__(self, i):
        if len(self.cards) > i:
            return self.cards[i]
        return None
