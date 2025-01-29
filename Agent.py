from typing import Any
import uuid
import models as models
import numpy as np
import pickle
# import msgspec
# import keras
# import marshal
# from keras import layers

class Agent:
    def __init__(self, id) -> None:
        self.id = id
        #self.Q: dict[tuple[int, int, tuple[Any, ...]], dict[Any, float]] = {} # round_number, number_of_customers, store_tuples
        #self.Q: dict[tuple[tuple[Any, ...]], dict[Any, float]] = {} # store_tuples
        #self.Q: dict[tuple[int, tuple[Any, ...]], dict[Any, float]] = {} # round_number, store_tuples
        #self.Q: dict[tuple[int, int, tuple[Any, ...], int], dict[Any, float]] = {} # own_store_tuple -action
        self.Q: dict[tuple[int, int, int], dict[Any, float]] = {} # own_store_tuple -action, deliveries
        #self.Q: dict[int, dict[Any, float]] = {} # round_no
        self.learning_rate = 0.2
        self.exploration_rate = 0.3
        self.discount_factor = 0.9

    def take_action(self, previous_game_round: models.GameRound):
        possible_actions: list[str] = self.get_possible_actions(previous_game_round)
        game_round_tuple = self.get_game_round_tuple(previous_game_round)
        
        chosen_action = ""
        if np.random.uniform(0, 1) < self.exploration_rate or game_round_tuple not in self.Q:
            chosen_action = np.random.choice(possible_actions)
        else:
            action_q_values = self.Q[game_round_tuple]
            q_values = [action_q_values[action] for action in possible_actions]
            max_q_value = max(q_values)
            max_q_indices = [i for i in range(len(possible_actions)) if q_values[i] == max_q_value]
            max_q_index = np.random.choice(max_q_indices)
            chosen_action = possible_actions[max_q_index]

        return self.get_action_from_string(chosen_action)
    
    def update_q_table(self, previous_game_round, action, calculated_game_round, reward):
        #possible_actions = self.get_possible_actions(previous_game_round)
        #possible_actions_next_round = self.get_possible_actions(calculated_game_round)
        previous_game_round_tuple = self.get_game_round_tuple(previous_game_round)
        calculated_game_round_tuple = self.get_game_round_tuple(calculated_game_round)

        # default_values = {}
        # for possible_action in possible_actions:
        #     default_values[possible_action] = 0
        # default_values[models.Exeption().to_string()] = -1
        # default_values[models.Invalid().to_string()] = -1
        # default_values[models.Illegal().to_string()] = -1

        if previous_game_round_tuple not in self.Q:
            self.Q[previous_game_round_tuple] = self.get_default_values()

        # default_values_next_round = {}
        # for possible_action_next_round in possible_actions_next_round:
        #     default_values_next_round[possible_action_next_round] = 0
        # default_values_next_round[models.Exeption().to_string()] = -1
        # default_values_next_round[models.Invalid().to_string()] = -1
        # default_values_next_round[models.Illegal().to_string()] = -1

        if calculated_game_round_tuple not in self.Q:
            self.Q[calculated_game_round_tuple] = self.get_default_values()

        current_state_q_values = self.Q[previous_game_round_tuple]
        next_state_q_values = self.Q[calculated_game_round_tuple]
        action_stringified = action.to_string()

        current_q_value = current_state_q_values[action_stringified]
        max_future_q = max(next_state_q_values.values())
        new_q_value = current_q_value + self.learning_rate * (reward + self.discount_factor * max_future_q - current_q_value)

        self.Q[previous_game_round_tuple][action_stringified] = round(new_q_value, 3)

        self.exploration_rate *= 0.99

    def update_q_table_last_round(self, previous_game_round, reward):
        previous_game_round_tuple = self.get_game_round_tuple(previous_game_round)

        current_state_q_values = self.Q[previous_game_round_tuple]
        action_stringified = previous_game_round.stores[self.id].action.to_string()

        current_q_value = current_state_q_values[action_stringified]
        new_q_value = current_q_value + self.learning_rate * (reward - current_q_value)

        self.Q[previous_game_round_tuple][action_stringified] = round(new_q_value, 3)
    
    # def get_game_round_tuple(self, previous_game_round: models.GameRound):
    #     store_tuples = []
    #     for agent_id in previous_game_round.stores:
    #         store = previous_game_round.stores[agent_id]

    #         delivery_tuples = []
    #         for delivery in store.banana_deliveries:
    #             delivery_tuples.append((delivery.rounds_till_delivery, delivery.banana_amount))

    #         store_tuple = (agent_id, store.action.to_string(), store.coins, store.bananas, tuple(delivery_tuples), store.promotions)
    #         store_tuples.append(store_tuple)

    #     game_round_tuple = (previous_game_round.round_number, previous_game_round.number_of_customers, tuple(store_tuples))
    #     return game_round_tuple

    # def get_game_round_tuple(self, previous_game_round: models.GameRound):
    #     store_tuples = []
    #     for agent_id in previous_game_round.stores:
    #         store = previous_game_round.stores[agent_id]

    #         delivery_tuples = []
    #         for delivery in store.banana_deliveries:
    #             delivery_tuples.append((delivery.rounds_till_delivery, delivery.banana_amount))

    #         store_tuple = (agent_id, store.action.to_string(), store.coins, store.bananas, tuple(delivery_tuples), store.promotions)
    #         store_tuples.append(store_tuple)

    #     game_round_tuple = (tuple(store_tuples))
    #     return game_round_tuple

    # def get_game_round_tuple(self, previous_game_round: models.GameRound):
    #     store_tuples = []
    #     for agent_id in previous_game_round.stores:
    #         store = previous_game_round.stores[agent_id]

    #         delivery_tuples = []
    #         for delivery in store.banana_deliveries:
    #             delivery_tuples.append((delivery.rounds_till_delivery, delivery.banana_amount))

    #         store_tuple = (agent_id, store.action.to_string(), store.coins, store.bananas, tuple(delivery_tuples), store.promotions)
    #         store_tuples.append(store_tuple)

    #     game_round_tuple = (previous_game_round.round_number, tuple(store_tuples))
    #     return game_round_tuple

    def get_game_round_tuple(self, previous_game_round: models.GameRound):
        for agent_id in previous_game_round.stores:
            if(agent_id == self.id):
                store = previous_game_round.stores[agent_id]

                # delivery_tuples = []
                # for delivery in store.banana_deliveries:
                #     delivery_tuples.append((delivery.rounds_till_delivery, delivery.banana_amount))

                store_tuple = (store.coins, store.bananas, store.promotions)
        return store_tuple

    # def get_game_round_tuple(self, previous_game_round: models.GameRound):
    #     return previous_game_round.round_number
    
    def get_possible_actions(self, previous_game_round: models.GameRound):
        own_store = previous_game_round.stores[self.id]
        possible_actions = []
        possible_actions.append(models.SkipRound().to_string())
        if own_store.coins > 0:
            for i in range(1, min(own_store.coins, 3) + 1):
                possible_actions.append(models.BuyBananas(i).to_string())
            for j in range(1, min(own_store.coins, 3) + 1):
                possible_actions.append(models.BuyPromotions(j).to_string())
        if own_store.bananas > 0:
            for k in range(1,4):
                for l in range(min(own_store.promotions, 3) + 1):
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
        
    def get_default_values(self):
        actions = []
        actions.append(models.SkipRound().to_string())
        for i in range(1, 4):
            actions.append(models.BuyBananas(i).to_string())
        for j in range(1, 4):
            actions.append(models.BuyPromotions(j).to_string())
        for k in range(1, 4):
            for l in range(4):
                actions.append(models.SellBananas(k, l).to_string())

        default_values: dict[Any, float] = {}
        for action in actions:
            default_values[action] = 0
        default_values[models.Exeption().to_string()] = -1
        default_values[models.Invalid().to_string()] = -1
        default_values[models.Illegal().to_string()] = -1

        return default_values

    def save_policy(self):
        print(["saving", self.id])
        fw = open('policy_' + str(self.id), 'wb')
        pickle.dump(self.Q, fw)
        fw.close()

    def load_policy(self, file):
        fr = open(file, 'rb')
        self.Q = pickle.load(fr)
        fr.close()

    # def model(self):
    #     print("model")

    #     x_table = self.map_q_x_table()
    #     x_train = np.array(x_table[:round(x_table.__len__()*0.8)])
    #     x_test = np.array(x_table[-round(x_table.__len__()*0.2):])

    #     y_table = self.map_q_y_table()
    #     y_train = np.array(y_table[:round(x_table.__len__()*0.8)])
    #     y_test = np.array(y_table[-round(x_table.__len__()*0.2):])

    #     model = keras.Sequential()
    #     model.add(layers.Dense(units=64, activation='relu'))
    #     model.add(layers.Dense(units=3, activation='softmax'))

    #     # print("compile")
    #     # model.compile(
    #     #     loss=keras.losses.categorical_crossentropy,
    #     #     optimizer=keras.optimizers.SGD(learning_rate=self.learning_rate, momentum=0.9, nesterov=True),
    #     #     metrics=[
    #     #         keras.metrics.Accuracy
    #     #     ],
    #     # )
        
    #     print("fit")
    #     model.fit(x_train, y_train, epochs=5, batch_size=32)

    #     loss_and_metrics = model.evaluate(x_test, y_test, batch_size=128)
    #     print("loss_and_metrics", loss_and_metrics)

    #     classes = model.predict(x_test, batch_size=128)
    #     print(["classes", classes])

    # def map_q_x_table(self):
    #     x_table = []

    #     for game_round in self.Q:
    #         game_round_table = []

    #         game_round_table.append(game_round.round_number)

    #         action_types = [models.SkipRound, models.BuyBananas, models.BuyPromotions, models.SellBananas]
    #         for type in action_types:
    #             game_round_table.append(self.action_type_ratio(type, game_round.stores))

    #         game_round_table.append(self.average_bananas(game_round.stores))

    #         own_store: models.Store | None = None
    #         for agent_id in game_round.stores:
    #             if agent_id == self.id:
    #                 own_store = game_round.stores[agent_id]

    #         if not own_store:
    #            raise ValueError("could not find own store")

    #         game_round_table.append(own_store.bananas)
    #         game_round_table.append(own_store.coins)
    #         game_round_table.append(own_store.promotions)

    #         pending_bananas = 0
    #         deliveries = 0
    #         for delivery in own_store.banana_deliveries:
    #             pending_bananas += delivery.banana_amount
    #             deliveries += 1

    #         game_round_table.append(pending_bananas)
    #         game_round_table.append(deliveries)

    #         for no in self.map_action(own_store.action):
    #             game_round_table.append(no)

    #         x_table.append(game_round_table)
    #         # print(["game_round_table appended", game_round_table])

    #     print("x_table: " + str(x_table.__len__()))
    #     return x_table

    # def action_type_ratio(self, action_type, stores: dict[Any, models.Store]):
    #     count = 0
    #     for agent_id in stores:
    #         if isinstance(stores[agent_id].action, action_type):
    #             count += 1
        
    #     return count / stores.__len__()

    # def average_bananas(self, stores: dict[Any, models.Store]):
    #     count = 0
    #     for agent_id in stores:
    #         count += stores[agent_id].bananas
        
    #     return count / stores.__len__()

    # def map_q_y_table(self):
    #     y_table = []

    #     for pairs in self.Q.values():
    #         max = -999
    #         max_action: Any
    #         for action in pairs:
    #             if pairs[action] > max:
    #                 max = pairs[action]
    #                 max_action = action

    #         if not max_action:
    #             raise ValueError()
            
    #         y_table.append(self.map_action(self.get_action_from_string(max_action)))
        
    #     print("y_table: " + str(y_table.__len__()))
    #     return y_table

    # def map_action(self, action: object):
    #     if isinstance(action, models.SkipRound):
    #         return [0, 0, 0]
    #     elif isinstance(action, models.BuyBananas):
    #         return [1, action.amount_to_buy, 0]
    #     elif isinstance(action, models.BuyPromotions):
    #         return [2, action.amount_to_buy, 0]
    #     elif isinstance(action, models.SellBananas):
    #         return [3, action.sell_price, action.use_promotions]
    #     else:
    #         raise TypeError("invalid instance: " + str(action))