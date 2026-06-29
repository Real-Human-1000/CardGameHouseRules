from Hand import Hand
from Card import Card
import random

class Player:
    # Names are handy for distinguishing different instances, so I'm just gonna stick a bunch of them in here
    names = ["Abel", "Abby", "Alex",
             "Brittany", "Balthazar", "Bridget",
             "Caine", "Cathy", "Cal",
             "Derek", "Don", "Dee",
             "Edward", "Emily", "Elle",
             "Francis", "Finn", "Fernando",
             "Grant", "Grace", "George",
             "Henry", "Helen", "Hallie",
             "Irene", "Isaac", "Isabel",
             "James", "Jack", "Jill",
             "Kate", "Kit", "Kris",
             "Larry", "Lily", "Lucille",
             "Mary", "Mark", "Mattie",
             "Noelle", "Nina", "Nicholas",
             "Owen", "Oscar", "Olivia",
             "Pat", "Perry", "Peter",
             "Quentin", "Quinn",
             "Ralph", "Raphael", "Riley",
             "Susie", "Sally", "Sam",
             "Trevor", "Tess", "Titus",
             "Ulysses",
             "Victor", "Vicky", "Valentine",
             "Wyatt", "Wes", "Willow",
             "Xenia",
             "Yvette", "Yui", "Yael",
             "Zack", "Zelda", "Zephyr"]

    def __init__(self):
        self.my_hand = Hand.empty()
        self.imagined_hands = []
        #random.shuffle(Player.names)
        #self.name = Player.names.pop()
        self.name = random.choice(Player.names)
        self.strategic = True

    def get_imagined_hand_for(self, other_player):
        # Get the hand that this player imagines that another player has
        for ih in self.imagined_hands:
            if ih.player == other_player:
                return ih
        print(f"Couldn't find an imagined hand for {other_player.name}")
        return None

    def draw_card(self, hand):
        # Draw a Card from the given Hand, removing it from that Hand and giving it to this Player's my_hand
        self.my_hand.add_card(hand.draw_card())

    def play_on(self, card):
        # Return a Card (popped off of this Player's Hand) that can be played on this Card
        for c in range(self.my_hand.get_size()):
            if card.compatible(self.my_hand[c]):
                return self.my_hand.pop_card(self.my_hand[c])
        # Oops we couldn't play anything at all
        return None

    def unknown_card_was_gained(self, player):
        # Opposite of card_was_played. Update imagined hand
        # Passive voice = it was someone else
        for ih in self.imagined_hands:
            if ih.player is player:
                ih.add_card(Card.unknown())

    def known_card_was_gained(self, player, card):
        # Opposite of card_was_played. Update imagined hand
        # Passive voice = it was someone else
        for ih in self.imagined_hands:
            if ih.player is player:
                ih.add_card(card)

    def card_was_revealed(self, player, card):
        # Player revealed a card in their hand
        # Passive voice = it was someone else
        for ih in self.imagined_hands:
            if ih.player is player:
                # We either already know about this card or it's an unknown card
                # We will assume that there exist no duplicate cards in this game
                # First, we will see if we already know about this card
                like_scores = []  # We will rank all unknown cards
                for ih_card in ih.cards:
                    if not ih_card.unknown and ih_card == card:
                        # We already know about this card
                        return
                    # This card isn't an exact match
                    score = 0
                    if not ih_card.unknown:
                        score -= 100
                    if card.suit in ih_card.possible_suits:
                        score += 1
                    if card.rank in ih_card.possible_ranks:
                        score += 1
                    if card.suit in ih_card.impossible_suits:
                        score -= 1
                    if card.rank in ih_card.impossible_ranks:
                        score -= 1
                    like_scores.append(score)
                best_score_idx = max(range(len(like_scores)), key=lambda a: like_scores[a])
                ih.cards[best_score_idx] = card.copy()

    def hand_was_revealed(self, player, hand):
        # Player revealed their entire hand
        # In theory you could run card_was_revealed like a billion times but this is much more efficient
        for ih in self.imagined_hands:
            if ih.player is player:
                # We can basically just scrap all the cards we knew about previously for this player
                ih.cards = [card.copy() for card in hand.cards]

    def card_was_played(self, player, card):
        # A card was played. Find the imagined hand corresponding to that Player and update any assumptions
        # Passive voice = it was someone else
        for ih in self.imagined_hands:
            if ih.player is player:
                ih.pop_card(card)

    def could_not_play_on(self, player, card):
        # A player couldn't play on the given card; Update assumptions to capture this information
        # Passive voice = it was someone else
        for ih in self.imagined_hands:
            if ih.player is player:
                ih.full_hand_negative_assumption(card)

    def swap_hands_with(self, other_player):
        # Safely swap hands with the given player and update assumptions/knowledge
        # Get their hands
        player_hand = self.my_hand
        copy_player_hand = player_hand.copy()
        other_player_hand = other_player.my_hand
        copy_other_player_hand = other_player_hand.copy()
        # Swap the cards of the hands
        player_hand.cards = [card.copy() for card in copy_other_player_hand.cards]
        other_player_hand.cards = [card.copy() for card in copy_player_hand.cards]
        # Place the full knowledge of the current player's original cards into the current player's imagined hand for the next player
        ih_for_other = self.get_imagined_hand_for(other_player)
        ih_for_other.cards = [card.copy() for card in copy_player_hand.cards]
        # Place the full knowledge of the next player's original cards into the next player's imagined hand for the current player
        ih_for_current = other_player.get_imagined_hand_for(self)
        ih_for_current.cards = [card.copy() for card in copy_other_player_hand.cards]