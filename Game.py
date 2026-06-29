from Player import Player
from Hand import Hand
from ActionRule import *
from Card import Card
from AutoRule import *
import matplotlib.pyplot as plt
import numpy as np


class Game:
    def __init__(self, num_players, starting_cards, action_rules, auto_rules):
        # Create a Game with Players
        # Please don't make num_players * starting_cards > 52 please
        self.action_rules = action_rules  # list of ActionRules
        self.auto_rules = auto_rules  # list of AutoRules

        self.draw_pile = Hand.standard_deck()
        self.draw_pile.shuffle()
        self.discard_pile = Hand.empty()

        self.discard_pile.faceup = True
        self.discard_pile.add_card(self.draw_pile.draw_card())

        self.tokens = {}  # Dict of {"Token Name": Number of tokens} pairs
        self.token_buffer = {}  # Dict like self.tokens. Used to update self.tokens between turns

        self.turns = 0

        self.players = []
        # Create players
        for p in range(num_players):
            self.players.append(Player())
            for i in range(starting_cards):
                self.players[p].draw_card(self.draw_pile)
        # The number of players can't change now

        # Initialize players
        for p1 in range(num_players):
            for p2 in range(num_players):
                if p1 != p2:
                    self.players[p1].imagined_hands.append(Hand.unknown_player_hand(self.players[p2], starting_cards))

        self.order_of_turns = 1
        self.current_player_idx = 0
        self.current_player = self.players[0]

    def print_game_state(self):
        # Print out the state of the game in a human-readable way
        # Must include every players hand and all of their imagined hands
        # Print top card on discard pile
        print(f"Top card of discard pile: {self.discard_pile.visible()}")
        print(f"{self.draw_pile.get_size()} cards in draw pile")
        print(f"{self.discard_pile.get_size()} cards in discard pile")
        print(f"Tokens in play: {', '.join([str(key) + ': ' + str(item) for key, item in self.tokens.items()])}")
        # Print each player's hand
        for player in self.players:
            print(f"Player {player.name}: {str(player.my_hand)}")
            # Print all the other players' imagined hands
            for other_player in self.players:
                if player != other_player:
                    print(f"\t{other_player.name} thinks: {str(other_player.get_imagined_hand_for(player))}")

    def next_player(self):
        self.current_player_idx += self.order_of_turns
        if self.current_player_idx >= len(self.players):
            self.current_player_idx = 0
        if self.current_player_idx < 0:
            self.current_player_idx = len(self.players)-1
        self.current_player = self.players[self.current_player_idx]
        self.turns += 1
        # Update tokens
        for key in self.token_buffer.keys():
            if key not in self.tokens.keys():
                self.tokens[key] = 0
            self.tokens[key] += self.token_buffer[key]
        self.token_buffer = {}

    def get_next_player(self):
        # Get the expected next player, but don't switch the current player
        next_idx = self.current_player_idx + self.order_of_turns
        if next_idx >= len(self.players):
            next_idx = 0
        if next_idx < 0:
            next_idx = len(self.players)-1
        return self.players[next_idx]

    def get_previous_player(self):
        # Get the expected previous player based on the turn order, but don't switch the current player or anything
        previous_idx = self.current_player_idx - self.order_of_turns
        if previous_idx >= len(self.players):
            previous_idx = 0
        if previous_idx < 0:
            previous_idx = len(self.players) - 1
        return self.players[previous_idx]

    def get_player_after(self, player):
        # Get the player that would be after the given player in the turn order, assuming no changes
        # Find the given player in our list of players
        player_idx = -1
        for p in range(len(self.players)):
            if self.players[p] == player:
                player_idx = p
        if player_idx == -1:
            # Erm we have no player
            return None
        next_idx = player_idx + self.order_of_turns
        if next_idx >= len(self.players):
            next_idx = 0
        if next_idx < 0:
            next_idx = len(self.players)-1
        return self.players[next_idx]

    def get_player_before(self, player):
        # Get the player that would be before the given player in the turn order, assuming no changes
        # Find the given player in our list of players
        player_idx = -1
        for p in range(len(self.players)):
            if self.players[p] == player:
                player_idx = p
        if player_idx == -1:
            # Erm we have no player
            return None
        previous_idx = player_idx - self.order_of_turns
        if previous_idx >= len(self.players):
            previous_idx = 0
        if previous_idx < 0:
            previous_idx = len(self.players) - 1
        return self.players[previous_idx]

    def reshuffle_draw(self):
        # Reshuffle the discard pile into the draw pile
        top_card = self.discard_pile.pop_card(self.discard_pile.visible())
        self.draw_pile = self.discard_pile
        self.discard_pile = Hand.empty()
        self.discard_pile.add_card(top_card)
        self.draw_pile.faceup = False
        self.discard_pile.faceup = True
        self.draw_pile.shuffle()

    def run_turn_hardcoded(self):
        # A generic shedding-type game with no additional rules
        # Go through one player's turn
        # Broadcast start of turn
        print(f"{self.current_player.name}'s turn (turn {self.turns})")
        top_card = self.discard_pile.visible()

        cards_can_play = self.current_player.cards_can_play(top_card)
        if self.current_player.strategic and len(cards_can_play) > 1:
            # This player can strategize a bit
            # Calculate immediate deltas of all players
            # If the next player has a high immediate delta compared to other players, try to disrupt them
            # Look at estimated immediate deltas on the next player for all cards that this player can play
            # We could go further and assume that the suit or rank of the top card won't change unless we change it
            print(f"{self.current_player.name} can strategize!")
            next_player_ih = self.current_player.get_imagined_hand_for(self.get_next_player())
            card_plays = []
            for card in cards_can_play:
                card_plays.append(next_player_ih.estimate_plays(card))
            card_idx_best = min(range(len(card_plays)), key=lambda x: card_plays[x])
            player_card = self.current_player.my_hand.pop_card(cards_can_play[card_idx_best])

        elif len(cards_can_play) > 0:  # Also if player is not strategic
            # This player just has to play the card that they can
            print(f"{self.current_player.name} only has one option")
            player_card = self.current_player.play_on(top_card)

        else:
            print(f"{self.current_player.name} has no playable cards")

            while not len(self.current_player.cards_can_play(top_card)):
                if self.draw_pile.get_size() == 0:
                    # This can happen if a Player gets stuck and all cards are used up
                    if self.discard_pile.get_size() == 1:
                        # There are no more cards anywhere! Just skip this turn I guess. Or kill the player? Idk
                        print("This player is stuck!")
                        self.next_player()
                        return
                    else:
                        print("Reshuffling draw and discard piles")
                        self.reshuffle_draw()
                print("Drawing card")
                self.current_player.draw_card(self.draw_pile)
                # Broadcast draw triggers
                # Inform all players that this player had to draw a card
                for p in range(len(self.players)):
                    self.players[p].could_not_play_on(self.current_player, top_card)
                    self.players[p].unknown_card_was_gained(self.current_player)

            player_card = self.current_player.play_on(top_card)

        print(f"{self.current_player.name} played {str(player_card)} onto {str(top_card)}")
        if player_card is not None:
            self.discard_pile.add_card(player_card)
            for p in range(len(self.players)):
                self.players[p].card_was_played(self.current_player, player_card)
        # Broadcast play trigger
        # Broadcast end of turn
        self.next_player()

    def run_turn(self):
        # Go through one player's turn (until the next call to next_player())
        #print(f"{self.current_player.name}'s turn (turn {self.turns})")
        top_card = self.discard_pile.visible()

        if "Reverse" in self.tokens.keys():
            if self.tokens["Reverse"] > 0:
                self.tokens["Reverse"] -= 1
                self.order_of_turns = -self.order_of_turns

        while True:
            # Go through all Rules and see which ones this player can play
            valid_rules = []  # List of 2-tuples: (rule, expected power)
            for card in self.current_player.my_hand.cards:
                for rule in self.action_rules:
                    if rule.condition(card, self.current_player.my_hand, top_card, self.tokens):
                        valid_rules.append((rule.generate_action(card), rule.estimate_power(self.current_player.my_hand, self.current_player.imagined_hands, top_card, self.auto_rules, self.get_next_player, self.get_previous_player)))
            if len(valid_rules) == 0:
                # There are no valid rules. Skip this turn!
                if "Skip" in self.tokens.keys():
                    if self.tokens["Skip"] > 0:
                        self.tokens["Skip"] -= 1
                continue
            # Find the best available rule (most negative score)
            if not player.strategic:
                valid_rules = [(v[0], max(5,v[1])) for v in valid_rules]
            random.shuffle(valid_rules)
            rule_idx_best = min(range(len(valid_rules)), key=lambda x: valid_rules[x][1])
            if len(valid_rules) > 1 and valid_rules[rule_idx_best][0].name == "Draw":
                self.print_game_state()
                print(f"Valid rules: {[(v[0].name, v[1]) for v in valid_rules]}")
                input()
            #print(f"Playing rule <{valid_rules[rule_idx_best][0].name}>")
            ready_to_break = valid_rules[rule_idx_best][0].effect(self)
            if ready_to_break:
                break
        self.next_player()

    def game_over(self):
        # Return True if any of the players have no cards
        for player in self.players:
            if player.my_hand.get_size() == 0:
                return True
        return False


if __name__ == "__main__":

    # Create the general Rules of shedding-type games
    auto_rules = [
        generate_auto_rule_skip_on_queen(),
        generate_auto_rule_reverse_on_ace(),
        generate_auto_rule_draw_n_on_n(2),
        generate_auto_rule_draw_n_on_n(4)
        #generate_auto_rule_swap_on_7(),
        #generate_auto_rule_all_swap_on_10(),
        #generate_auto_rule_next_discard_on_jack(),
        #generate_auto_rule_step_back_on_9(),
        #generate_auto_rule_reveal_random_card_on_3()
        #generate_auto_rule_reveal_hand_on_4()
    ]

    action_rules = [
        generate_action_rule_draw(),  # Draw if no options
        generate_action_rule_play_first_same_suit(auto_rules),  # Play on card with same suit
        generate_action_rule_play_first_same_rank(auto_rules),  # Play on card with same rank
        generate_action_rule_can_always_play_specific(auto_rules, Card(unknown=False, suit="Spades", rank="8")),  # Crazy Eights
        generate_action_rule_can_always_play_specific(auto_rules, Card(unknown=False, suit="Clubs", rank="8")),
        generate_action_rule_can_always_play_specific(auto_rules, Card(unknown=False, suit="Diamonds", rank="8")),
        generate_action_rule_can_always_play_specific(auto_rules, Card(unknown=False, suit="Hearts", rank="8")),
        generate_action_rule_can_always_play_specific(auto_rules, Card(unknown=False, suit="Spades", rank="4")),  # Uno, can play +4 on anything
        generate_action_rule_can_always_play_specific(auto_rules, Card(unknown=False, suit="Clubs", rank="4")),
        generate_action_rule_can_always_play_specific(auto_rules, Card(unknown=False, suit="Diamonds", rank="4")),
        generate_action_rule_can_always_play_specific(auto_rules, Card(unknown=False, suit="Hearts", rank="4"))
    ]

    histogram = {}
    num_games = 50000
    player_hand_sizes = []
    for iter in range(num_games):
        player_hand_sizes = []
        print(f"Running game {iter} ({100 * iter/num_games}%)")
        # Create a game
        game = Game(num_players=3, starting_cards=5, action_rules=action_rules, auto_rules=auto_rules)
        # Being strategic doesn't seem to change anything
        for player in game.players:
           player.strategic = False
        while True:
            #input()
            player_hand_sizes.append([player.my_hand.get_size() for player in game.players])
            #game.print_game_state()
            #print("\nRunning turn:\n")
            game.run_turn()
            #print("\nTurn done\n")
            if game.game_over():
                #game.print_game_state()
                #print("Game is over!")
                break
            if game.turns > 300:
                # This game has gone on for too long. Cut it off
                break
        print(f"The game ran for {game.turns} turns!")
        if game.turns not in histogram.keys():
            histogram[game.turns] = 0
        histogram[game.turns] += 1

    h = list(zip(*[(key, item) for key, item in histogram.items()]))
    fig, ax = plt.subplots()
    ax.bar(h[0], h[1])
    plt.title(f"Simulating {num_games} games")
    ax.text(0.95, 0.95, f"RULES:\n{'\n'.join(rule.name for rule in action_rules + auto_rules)}",
            horizontalalignment='right',
            verticalalignment='top',
            transform=ax.transAxes)
    plt.xlabel("Number of turns in game")
    plt.ylabel("Number of games")
    plt.show()

    # Create a stacked bar chart for the last game
    plt.close()
    fig, ax = plt.subplots()
    bottom = np.zeros(len(player_hand_sizes))

    turn_data = np.arange(1,len(player_hand_sizes)+1)
    hand_size_data = np.array(player_hand_sizes).T

    for p in range(hand_size_data.shape[0]):
        ax.bar(turn_data, hand_size_data[p,:], bottom=bottom)
        bottom = bottom + hand_size_data[p,:]

    ax.set_title("Sizes of hands per turn")
    plt.xlabel("Turn")
    plt.ylabel("Size of hand by player")

    plt.show()

    # TODO:
    #   Improve player decision making abilities using info
    #   Bare minimum is to make decisions card-based instead of hand-based
    #   i.e. Players can choose which card to play specifically instead of just which ActionRule to apply
    #   Determining the real effect of certain ActionRules and AutoRules is still an open question, but at least this way they'll be more strategic
    #   Further work to be done trying to figure out why the Uno ruleset is so tail-heavy
