
class ActionRule:
    def __init__(self, name, condition, estimate_power, effect):
        self.name = name
        self.condition = condition  # Function accepting 4 arguments: The player's card to consider, the invoking player's hand, the top card, the game's tokens
        self.estimate_power = estimate_power  # Function accepting 4 arguments: The invoking player's hand, the other players' hands, the top card, and the AutoRules
        self.effect = effect  # Function accepting 1 argument: Game


def generate_action_rule_draw():
    # Create a rule that just allows the current player to draw a card
    # If the draw pile is empty, try to shuffle discard in
    # If it's impossible to draw, allow continue to the next player
    def condition(card, hand, top, tokens):
        for tname in ("Skip",):
            if tname in tokens.keys():
                if tokens[tname] > 0:
                    return False
        return True

    estimate_power = lambda hand, imagined_hands, top, auto_rules, next_player_func, previous_player_func: 10  # this should basically always be the least good option

    def effect(game):
        if game.draw_pile.get_size() == 0:
            # This can happen if a Player gets stuck and all cards are used up
            if game.discard_pile.get_size() == 1:
                # There are no more cards anywhere! Just skip this turn I guess. Or kill the player? Idk
                #print("This player is stuck!")
                return True
            else:
                #print("Reshuffling draw and discard piles")
                game.reshuffle_draw()
        #print("Drawing card")
        game.current_player.draw_card(game.draw_pile)
        # Broadcast draw triggers
        # Inform all players that this player had to draw a card
        top_card = game.discard_pile.visible()
        for p in range(len(game.players)):
            game.players[p].could_not_play_on(game.current_player, top_card)
            game.players[p].unknown_card_was_gained(game.current_player)
        if "Draw" in game.tokens.keys():
            if game.tokens["Draw"] > 0:
                game.tokens["Draw"] -= 1
        return False
    return ActionRule("Draw", condition, estimate_power, effect)


def generate_action_rule_play_first_same_suit(auto_rules):
    # Create a rule that allows players to play the first card they have that matches the suit of the top card
    def condition(card, hand, top, tokens):
        # See if the player has any cards that have a matching suit
        for tname in ("Skip", "Draw"):
            if tname in tokens.keys():
                if tokens[tname] > 0:
                    return False
        # for card in hand.cards:
        if card.suit == top.suit:
            return True
        return False

    def estimate_power(hand, imagined_hands, top, auto_rules, next_player_func, previous_player_func):
        # Estimate the power if the top card became this player's first matching card
        played_card = None
        for card in hand.cards:
            if card.suit == top.suit:
                played_card = card
        if played_card is None:
            # Someone isn't being careful
            return 0
        # TODO: add some estimates of how other players will be able to react
        #   issue: requires evaluation of all other rules
        #   We need to give the player a way to decide which card to play
        #   For now we can just get the average estimated power of autorules
        avesum = 0
        avecount = 0
        for card in hand.cards:
            for rule in auto_rules:
                if rule.condition(card):
                    avesum = avesum + rule.estimate_power(top, hand, imagined_hands, next_player_func, previous_player_func)
                    avecount += 1
        return 0 if avecount == 0 else avesum / avecount

    def effect(game):
        played_card = None
        for card in game.current_player.my_hand.cards:
            if card.suit == game.discard_pile.visible().suit:
                played_card = game.current_player.my_hand.pop_card(card)
                break
        if played_card is None:
            # Someone isn't being careful
            return True
        game.discard_pile.add_card(played_card)
        for p in range(len(game.players)):
            game.players[p].card_was_played(game.current_player, played_card)
        for rule in auto_rules:
            if rule.condition(played_card):
                #print(f"Rule <{rule.name}> comes into effect")
                rule.effect(game)
        if "Discard" in game.tokens.keys():
            if game.tokens["Discard"] > 0:
                game.tokens["Discard"] -= 1
                return False
        return True

    return ActionRule("Play same suit", condition, estimate_power, effect)


def generate_action_rule_play_first_same_rank(auto_rules):
    # Create a rule that allows players to play the first card they have that matches the suit of the top card
    def condition(card, hand, top, tokens):
        # See if the player has any cards that have a matching suit
        for tname in ("Skip", "Draw"):
            if tname in tokens.keys():
                if tokens[tname] > 0:
                    return False
        # for card in hand.cards:
        if card.rank == top.rank:
            return True
        return False

    def estimate_power(hand, imagined_hands, top, auto_rules, next_player_func, previous_player_func):
        # Estimate the power if the top card became this player's first matching card
        played_card = None
        for card in hand.cards:
            if card.rank == top.rank:
                played_card = card
        if played_card is None:
            # Someone isn't being careful
            return 0
        # TODO: add some estimates of how other players will be able to react
        #   issue: requires evaluation of all other rules
        avesum = 0
        avecount = 0
        for card in hand.cards:
            for rule in auto_rules:
                if rule.condition(card):
                    avesum = avesum + rule.estimate_power(top, hand, imagined_hands, next_player_func, previous_player_func)
                    avecount += 1
        return 0 if avecount == 0 else avesum / avecount

    def effect(game):
        played_card = None
        for card in game.current_player.my_hand.cards:
            if card.rank == game.discard_pile.visible().rank:
                played_card = game.current_player.my_hand.pop_card(card)
                break
        if played_card is None:
            # Someone isn't being careful
            return True
        game.discard_pile.add_card(played_card)
        for p in range(len(game.players)):
            game.players[p].card_was_played(game.current_player, played_card)
        for rule in auto_rules:
            if rule.condition(played_card):
                #print(f"Rule <{rule.name}> comes into effect")
                rule.effect(game)
        if "Discard" in game.tokens.keys():
            if game.tokens["Discard"] > 0:
                game.tokens["Discard"] -= 1
                return False
        return True

    return ActionRule("Play same rank", condition, estimate_power, effect)


def generate_action_rule_can_always_play_specific(auto_rules, rule_card):
    # Create a rule that allows players to play the first card they have that matches the suit of the top card
    def condition(card, hand, top, tokens):
        # See if the player has any cards that have a matching suit
        for tname in ("Skip", "Draw"):
            if tname in tokens.keys():
                if tokens[tname] > 0:
                    return False
        # for card in hand.cards:
        if card == rule_card:
            return True
        return False

    def estimate_power(hand, imagined_hands, top, auto_rules, next_player_func, previous_player_func):
        # Estimate the power if the top card became this player's first matching card
        played_card = None
        for card in hand.cards:
            if card == rule_card:
                played_card = card
        if played_card is None:
            # Someone isn't being careful
            return 0
        # TODO: add some estimates of how other players will be able to react
        #   issue: requires evaluation of all other rules
        avesum = 0
        avecount = 0
        for card in hand.cards:
            for rule in auto_rules:
                if rule.condition(card):
                    avesum = avesum + rule.estimate_power(top, hand, imagined_hands, next_player_func, previous_player_func)
                    avecount += 1
        return 0 if avecount == 0 else avesum / avecount

    def effect(game):
        played_card = None
        for card in game.current_player.my_hand.cards:
            if card == rule_card:
                played_card = game.current_player.my_hand.pop_card(card)
        if played_card is None:
            # Someone isn't being careful
            return True
        game.discard_pile.add_card(played_card)
        for p in range(len(game.players)):
            game.players[p].card_was_played(game.current_player, played_card)
        for rule in auto_rules:
            if rule.condition(played_card):
                #print(f"Rule <{rule.name}> comes into effect")
                rule.effect(game)
        if "Discard" in game.tokens.keys():
            if game.tokens["Discard"] > 0:
                game.tokens["Discard"] -= 1
                return False
        return True

    return ActionRule(f"Can always play {str(rule_card)}", condition, estimate_power, effect)
