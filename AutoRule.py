import random


class AutoRule:
    def __init__(self, name, condition, estimate_power, effect):
        self.name = name
        self.condition = condition  # Function that takes one arg: the card played
        self.estimate_power = estimate_power  # Function that takes no args and returns a power score value (more negative is better)
        self.effect = effect  # Function that takes one arg: a Game object


def generate_auto_rule_skip_on_queen():
    # Generate an AutoRule that causes Queens to add Skip tokens
    def condition(played_card):
        if played_card.rank == "Q":
            return True
        return False

    def estimate_power(top_card, my_hand, imagined_hands, get_next_player, get_previous_player):
        # The power of a skip depends on the likelihood that the player being skipped would have been able to discard a card with their current hand
        next_player = get_next_player()
        next_player_ih = None
        for ih in imagined_hands:
            if ih.player is next_player:
                next_player_ih = ih
        if next_player_ih is None:
            # Something's wrong. Just return a default value
            return -0.5
        # TODO: Incorporate ActionRule conditions to determine the likelihood of the next player actually being able to play
        return -1.0 / next_player_ih.get_size()

    def effect(game):
        if "Skip" not in game.token_buffer.keys():
            game.token_buffer["Skip"] = 0
        game.token_buffer["Skip"] += 1

    return AutoRule("Skip on Queens", condition, estimate_power, effect)


def generate_auto_rule_reverse_on_ace():
    # Generate an AutoRule that causes the game's direction to reverse when an Ace is played
    def condition(played_card):
        if played_card.rank == "1":
            return True
        return False

    def estimate_power(top_card, my_hand, imagined_hands, get_next_player, get_previous_player):
        # The power of a skip depends on the likelihood that the next player would have been able to play a card, and the likelihood that the previous player will be able to
        next_player = get_next_player()
        next_player_ih = None
        for ih in imagined_hands:
            if ih.player is next_player:
                next_player_ih = ih
        if next_player_ih is None:
            # Something's wrong. Just return a default value
            return 0
        antinext_player = get_previous_player()
        antinext_player_ih = None
        for ih in imagined_hands:
            if ih.player is antinext_player:
                antinext_player_ih = ih
        if antinext_player_ih is None:
            # Something's wrong. Just return a default value
            return 0
        # TODO: Incorporate ActionRule conditions to determine the likelihood of the next player actually being able to play
        return -1.0 / next_player_ih.get_size() + 1.0 / antinext_player_ih.get_size()

    def effect(game):
        game.order_of_turns = -game.order_of_turns

    return AutoRule("Reverse on Aces", condition, estimate_power, effect)


def generate_auto_rule_draw_n_on_n(n):
    # Generate an AutoRule that causes 2s to add Draw tokens
    if str(n) not in [str(i) for i in range(1,11)]:
        print("Unable to construct rule")
        exit(1)

    def condition(played_card):
        if played_card.rank == str(n):  # n had better be an actual integer number
            return True
        return False

    def estimate_power(top_card, my_hand, imagined_hands, get_next_player, get_previous_player):
        # The power depends on how close the receiving player is to losing
        next_player = get_next_player()
        next_player_ih = None
        for ih in imagined_hands:
            if ih.player is next_player:
                next_player_ih = ih
        if next_player_ih is None:
            # Something's wrong. Just return a default value
            return -n * 0.75
        return n * (1 - (next_player_ih.get_size()+3)/(next_player_ih.get_size()+1))

    def effect(game):
        if "Draw" not in game.token_buffer.keys():
            game.token_buffer["Draw"] = 0
        game.token_buffer["Draw"] += n

    return AutoRule(f"Draw {n} on {n}", condition, estimate_power, effect)


def generate_auto_rule_swap_on_7():
    # Generate an AutoRule that causes 7s to force the player to swap hands with the next player
    # TODO: allow the player to choose who to swap with
    # Swapping hands has significant effects on the game's information economy
    # The two players who swap hands now know the others' hand exactly
    # Information about other players' hands is unchanged
    def condition(played_card):
        if played_card.rank == "7":
            return True
        return False

    def estimate_power(top_card, my_hand, imagined_hands, get_next_player, get_previous_player):
        # The power depends on how many cards this player has vs how many cards the next player has
        next_player = get_next_player()
        next_player_ih = None
        for ih in imagined_hands:
            if ih.player is next_player:
                next_player_ih = ih
        if next_player_ih is None:
            # Something's wrong. Just return a default value
            return 0
        # TODO: Incorporate ActionRule and AutoRule conditions to see how valuable our estimate of another hand is
        return -1.0 / next_player_ih.get_size() + 1.0 / my_hand.get_size()


    def effect(game):
        # Swap hands between the current and next player
        next_player = game.get_next_player()
        game.current_player.swap_hands_with(next_player)
        # Update all player info so their imagined hands are accurate
        for player in game.players:
            if player is not game.current_player and player is not next_player:
                current_player_ih = player.get_imagined_hand_for(game.current_player)
                next_player_ih = player.get_imagined_hand_for(next_player)
                temp_current_player_ih_cards = [card.copy() for card in current_player_ih.cards]
                current_player_ih.cards = [card.copy() for card in next_player_ih.cards]
                next_player_ih.cards = temp_current_player_ih_cards

    return AutoRule("Swap on 7", condition, estimate_power, effect)


def generate_auto_rule_all_swap_on_10():
    # Generate an AutoRule that causes 10s to force all players to give their hand to the next player and accept the hand of the previous player
    def condition(played_card):
        if played_card.rank == "10":
            return True
        return False

    def estimate_power(top_card, my_hand, imagined_hands, get_next_player, get_previous_player):
        # The power depends on how much power this player is yielding by giving their hand to the next player, and how much this player will have to accept from the antinext player
        # If this player's hand is very small, we should be extremely strongly prevented from playing this card
        # If the antinext player's hand is very small, we should be strongly incentivized to play the card. Even moreso if we know a lot about that hand
        antinext_player = get_previous_player()
        antinext_player_ih = None
        for ih in imagined_hands:
            if ih.player is antinext_player:
                antinext_player_ih = ih
        if antinext_player_ih is None:
            # Something's wrong. Just return a default value
            return 0
        # TODO: Incorporate ActionRule and AutoRule conditions to see how valuable our estimate of another hand is
        return -1.0 / antinext_player_ih.get_size() + 1.0 / my_hand.get_size()

    def effect(game):
        # Swap hands circularly in the direction of the turn order
        # Create a list of doubles [(player, original hand), (player, original hand)]
        interim_list = []
        player = game.current_player
        force_iter = True
        while force_iter or player != game.current_player:
            force_iter = False
            interim_list.append((player, player.my_hand.copy()))
            other_player = game.get_player_after(player)
            player = other_player
        # For each player, their hand becomes the hand of the player before them and the imagined hand of the player after them becomes their hand
        for p in range(len(interim_list)):
            this_player = interim_list[p][0]
            this_player.my_hand.cards = [card.copy() for card in interim_list[(p-1) % len(interim_list)][1].cards]
            new_imagined_hands = []  # Destination list for all the IH. This way we don't mutate while we're operating, only after
            ih = this_player.get_imagined_hand_for(interim_list[(p+1) % len(interim_list)][0]).copy()
            ih.cards = [card.copy() for card in interim_list[p][1].cards]
            new_imagined_hands.append(ih)
            # For all players who are not a given player or the player after them, update imagined hands
            for ih in this_player.imagined_hands:
                if ih.player is not interim_list[(p+1) % len(interim_list)][0]:  # if this is not the IH of the player who we just gave our cards to
                    new_source_player = game.get_player_before(ih.player)  # The player whose current ih will become this player's ih
                    ih_new_source_player = this_player.get_imagined_hand_for(new_source_player)
                    ih.cards = [card.copy() for card in ih_new_source_player.cards]
                    new_imagined_hands.append(ih)
            # Replace this player's imagined hands with the new ones
            this_player.imagined_hands = new_imagined_hands

    return AutoRule("All swap on 10", condition, estimate_power, effect)


def generate_auto_rule_next_discard_on_jack():
    # Generate an AutoRule that causes Jacks to add Discard tokens
    def condition(played_card):
        if played_card.rank == "J":
            return True
        return False

    def estimate_power(top_card, my_hand, imagined_hands, get_next_player, get_previous_player):
        # This is a challenging rule. The power depends on how many cards the next player has. If they have a lot of cards, this play is basically neutral. If they have very few cards, that's bad
        next_player = get_next_player()
        next_player_ih = None
        for ih in imagined_hands:
            if ih.player is next_player:
                next_player_ih = ih
        if next_player_ih is None:
            # Something's wrong. Just return a default value
            return 1
        # TODO: Incorporate ActionRule and AutoRule conditions to see how valuable our estimate of another hand is
        return 1.0 / next_player_ih.get_size()

    def effect(game):
        if "Discard" not in game.token_buffer.keys():
            game.token_buffer["Discard"] = 0
        game.token_buffer["Discard"] += 1

    return AutoRule("Next discards on Jacks", condition, estimate_power, effect)


def generate_auto_rule_go_again_on_king():
    # Generate an AutoRule that lets you take another turn when you discard a King
    def condition(played_card):
        if played_card.rank == "K":
            return True
        return False

    def estimate_power(top_card, my_hand, imagined_hands, get_next_player, get_previous_player):
        # The power depends on how well we'd be able to play our next card on this one. If we can't play on a king, then that's not useful
        # TODO: Incorporate ActionRules to determine whether we would be able to follow up on this play
        # We can generally say that this play becomes more and more useful if our hand is small
        return -1 - 1.0 / my_hand.get_size()

    def effect(game):
        if "Discard" not in game.tokens.keys():
            game.tokens["Discard"] = 0
        game.tokens["Discard"] += 1

    return AutoRule("Discard on King", condition, estimate_power, effect)


def generate_auto_rule_step_back_on_9():
    # Generate an AutoRule that causes 9s to force the direction of turns to reverse, but ONLY for the next turn
    def condition(played_card):
        if played_card.rank == "9":
            return True
        return False

    def estimate_power(top_card, my_hand, imagined_hands, get_next_player, get_previous_player):
        # The power depends on how small the antinext player's hand is. If they have very few cards, this play is hazardous
        antinext_player = get_previous_player()
        antinext_player_ih = None
        for ih in imagined_hands:
            if ih.player is antinext_player:
                antinext_player_ih = ih
        if antinext_player_ih is None:
            # Something's wrong. Just return a default value
            return -0.5
        return -1 + 1.0 / antinext_player_ih.get_size()

    def effect(game):
        if "Reverse" not in game.token_buffer.keys():
            game.token_buffer["Reverse"] = 0
        game.token_buffer["Reverse"] += 1
        game.order_of_turns = -game.order_of_turns

    return AutoRule("Step back on 9", condition, estimate_power, effect)


def generate_auto_rule_reveal_random_card_on_3():
    # Generate an AutoRule that causes 3s to force the player to reveal a random card to all other players
    def condition(played_card):
        if played_card.rank == "3":
            return True
        return False

    def estimate_power(top_card, my_hand, imagined_hands, get_next_player, get_previous_player):
        # The power of this card really depends on how much this player thinks the other players know about their hand
        # The smaller this player's hand is, the more powerful this card is for other players
        return 1.0 / my_hand.get_size()

    def effect(game):
        chosen_card = random.choice(game.current_player.my_hand.cards)
        for p in range(len(game.players)):
            game.players[p].card_was_revealed(game.current_player, chosen_card)

    return AutoRule("Reveal random card on 3", condition, estimate_power, effect)


def generate_auto_rule_reveal_hand_on_5():
    # Generate an AutoRule that causes 4s to force the player to reveal their entire hand to all other players
    def condition(played_card):
        if played_card.rank == "5":
            return True
        return False

    def estimate_power(top_card, my_hand, imagined_hands, get_next_player, get_previous_player):
        # The power of this card really depends on how much this player thinks the other players know about their hand
        # This is kind of universally bad, regardless of hand size
        return 1.0

    def effect(game):
        for p in range(len(game.players)):
            game.players[p].hand_was_revealed(game.current_player, game.current_player.my_hand)

    return AutoRule("Reveal hand on 5", condition, estimate_power, effect)