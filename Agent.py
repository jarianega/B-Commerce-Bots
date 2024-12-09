from typing import Any
import uuid
import models as models
import numpy as np
import pickle

class Agent:
    def __init__(self, name) -> None:
        self.id = uuid.uuid4()
        self.name = name
        self.Q: dict[models.GameRound, dict[Any, float]] = {}
        self.learning_rate = 0.001
        self.exploration_rate = 0.5
        self.discount_factor = 0.9

    def take_action(self, previous_game_round: models.GameRound):
        possible_actions: list[str] = self.get_possible_actions(previous_game_round)
        
        chosen_action = ""
        if np.random.uniform(0, 1) < self.exploration_rate or previous_game_round not in self.Q:
            chosen_action = np.random.choice(possible_actions)
        else:
            q_values = self.Q[previous_game_round]
            empty_q_values = [q_values[action] for action in possible_actions]
            max_q_value = max(empty_q_values)
            max_q_indices = [i for i in range(len(possible_actions)) if empty_q_values[i] == max_q_value]
            max_q_index = np.random.choice(max_q_indices)
            chosen_action = possible_actions[max_q_index]

        return self.get_action_from_string(chosen_action)
    
    def get_possible_actions(self, previous_game_round: models.GameRound):
        own_store = previous_game_round.stores[self.id]
        possible_actions = []
        possible_actions.append(models.SkipRound().to_string())
        if own_store.coins > 0:
            for i in range(1, own_store.coins + 1 if own_store.coins < 10 else 11):
                possible_actions.append(models.BuyBananas(i).to_string())
            for j in range(1, own_store.coins + 1 if own_store.coins < 5 else 6):
                possible_actions.append(models.BuyPromotions(j).to_string())
        if own_store.bananas > 0:
            for k in range(1,11):
                for l in range(own_store.promotions + 1):
                    possible_actions.append(models.SellBananas(k, l).to_string())
        return possible_actions

    def get_action_from_string(self, action: str):
        if action.__contains__("BB"):
            string_list = action.split()
            sell_price_string = string_list[1]
            sell_price = int(sell_price_string)
            return models.BuyBananas(sell_price)
        elif action.__contains__("BP"):
            string_list = action.split()
            sell_price_string = string_list[1]
            sell_price = int(sell_price_string)
            return models.BuyPromotions(sell_price)
        elif action.__contains__("SB"):
            string_list = action.split()
            sell_price_string = string_list[1]
            sell_price = int(sell_price_string)
            use_promotions_string = string_list[2]
            use_promotions = int(use_promotions_string)
            return models.SellBananas(sell_price, use_promotions)
        elif action.__contains__("S"):
            return models.SkipRound()
        elif action.__contains__("E"):
            return models.Exeption()
        elif action.__contains__("In"):
            return models.Invalid()
        elif action.__contains__("Il"):
            return models.Illegal()

    def update_q_table(self, previous_game_round, action, calculated_game_round, reward):
        possible_actions = self.get_possible_actions(previous_game_round)
        default_values = {}
        for possible_action in possible_actions:
            default_values[possible_action] = 0
        default_values[models.Exeption().to_string()] = -1
        default_values[models.Invalid().to_string()] = -1
        default_values[models.Illegal().to_string()] = -1

        q_values = self.Q.get(previous_game_round, default_values)

        next_q_values = self.Q.get(calculated_game_round, default_values)
        max_next_q_value = -999
        for value in next_q_values.values():
            if value > max_next_q_value:
                max_next_q_value = value

        action_stringified = action.to_string()
        q_values[action_stringified] += self.learning_rate * (reward + self.discount_factor * max_next_q_value - q_values[action_stringified])

        self.Q[previous_game_round] = q_values

        self.exploration_rate *= 0.99

    def save_policy(self):
        fw = open('policy_' + str(self.name), 'wb')
        pickle.dump(self.Q, fw)
        fw.close()

    def load_policy(self, file):
        fr = open(file, 'rb')
        self.Q = pickle.load(fr)
        fr.close()