from typing import Any, List
from collections import defaultdict
import numpy as np
import models as models
import Agent as ag
import datetime

number_of_rounds: int = 3
max_buy_bananas_amount: int = 10
max_buy_promotions_amount: int = 5
buy_price: int = 1
min_sell_price: int = 1
max_sell_price: int = 10

def play_game_match_training_agents(agents: list[ag.Agent]):
    game_rounds = [initialize_first_round(agents)]

    for round_no in range(number_of_rounds):
        actions_by_ids = {}

        for agent in agents:
            action = agent.take_action(game_rounds[round_no])
            actions_by_ids[agent.id] = action

        game_round_result = calculate_game_round(game_rounds[round_no], actions_by_ids)
        
        for agent in agents:
            agent.update_q_table(game_rounds[round_no], actions_by_ids[agent.id], game_round_result, 0)

        game_rounds.append(game_round_result)

    winners = calculate_winners(game_rounds[-1])
    
    for agent in agents:
        reward = -10
        if agent.id in winners:
            reward = 10
        agent.update_q_table_last_round(game_rounds[-1], reward)
    
    return agents, game_rounds, winners

def play_game_match_trained_agents(agents: list[ag.Agent]):
    game_rounds = [initialize_first_round(agents)]

    for round_no in range(number_of_rounds):
        actions_by_ids = {}

        for agent in agents:
            action = agent.take_action(game_rounds[round_no])
            actions_by_ids[agent.id] = action

        game_rounds.append(calculate_game_round(game_rounds[round_no], actions_by_ids))
    
    return agents, game_rounds, calculate_winners(game_rounds[-1])

def initialize_first_round(agents: list[ag.Agent]):
    stores: dict[Any, models.Store] = {}
    for agent in agents:
        stores[agent.id] = models.Store(models.SkipRound(), 10, 10, [], 0)
    return models.GameRound(0, 0, stores)

def calculate_game_round(previous_game_round: models.GameRound, actions):
    game_round_result_stores: dict[Any, models.Store] = {}
    sell_bananas_actions = {}
    updated_stores = get_updated_stores_with_banana_deliveries(previous_game_round.stores)

    for agent_id in actions:
        if(isinstance(actions[agent_id], models.SellBananas)):
            sell_bananas_actions[agent_id] = actions[agent_id]
        else:
            game_round_result_stores[agent_id] = apply_singular_action(actions[agent_id], updated_stores[agent_id])
        
    number_of_customers = int(np.random.uniform(1,50))
    sell_bananas_results = apply_sell_actions(sell_bananas_actions, updated_stores, number_of_customers)
    for agent_id in sell_bananas_results:
        game_round_result_stores[agent_id] = sell_bananas_results[agent_id]
    
    return models.GameRound(previous_game_round.round_number + 1, number_of_customers, game_round_result_stores)

def get_updated_stores_with_banana_deliveries(stores: dict[Any, models.Store]):
    updated_stores = {}

    for agent_id in stores:
        bananas = stores[agent_id].bananas
        deliveries: List[models.BananaDelivery] = []
        for delivery in stores[agent_id].banana_deliveries:
            if delivery.rounds_till_delivery <= 0:
                bananas += delivery.banana_amount
            else:
                rounds = delivery.rounds_till_delivery - 1
                deliveries.append(models.BananaDelivery(rounds, delivery.banana_amount))

        updated_stores[agent_id] = models.Store(
                stores[agent_id].action,
                stores[agent_id].coins,
                bananas,
                deliveries,
                stores[agent_id].promotions)
        
    return updated_stores

def apply_singular_action(action, store: models.Store):
    if isinstance(action, models.BuyBananas):
        amount = action.amount_to_buy
        if amount < 0 or amount > max_buy_bananas_amount or store.coins < amount * buy_price:
            return models.Store(
                models.Invalid(),
                store.coins,
                store.bananas,
                store.banana_deliveries,
                store.promotions)
        else:
            coins = store.coins - amount * buy_price
            deliveries = store.banana_deliveries
            deliveries.append(models.BananaDelivery(1, amount))
            return models.Store(
                models.BuyBananas(amount),
                coins,
                store.bananas,
                deliveries,
                store.promotions)
    elif isinstance(action, models.BuyPromotions):
        amount = action.amount_to_buy
        if amount < 0 or amount > max_buy_promotions_amount or store.coins < amount * buy_price:
            return models.Store(
                models.Invalid(),
                store.coins,
                store.bananas,
                store.banana_deliveries,
                store.promotions)
        else:
            coins = store.coins - amount * buy_price
            return models.Store(
                models.BuyPromotions(amount),
                coins,
                store.bananas,
                store.banana_deliveries,
                amount)
    elif isinstance(action, models.SkipRound):
        return store
    elif isinstance(action, models.Exeption):
        return store
    else:
        return models.Store(
            models.Illegal(),
            store.coins,
            store.bananas,
            store.banana_deliveries,
            store.promotions)

def apply_sell_actions(sell_bananas_actions, stores: dict[Any, models.Store], number_of_customers: int):
    sell_bananas_result_stores: dict[Any, models.Store] = {}
    valid_sell_bananas: dict[Any, models.Store] = {}

    for agent_id in sell_bananas_actions:
        sell_price = sell_bananas_actions[agent_id].sell_price
        promotions_to_use = sell_bananas_actions[agent_id].use_promotions
        bananas = stores[agent_id].bananas
        if bananas <= 0 or sell_price < min_sell_price or sell_price > max_sell_price or promotions_to_use > stores[agent_id].promotions:
            sell_bananas_result_stores[agent_id] = models.Store(
                models.Invalid(),
                stores[agent_id].coins,
                stores[agent_id].bananas,
                stores[agent_id].banana_deliveries,
                stores[agent_id].promotions)
        else:
            valid_sell_bananas[agent_id] = models.Store(
                sell_bananas_actions[agent_id],
                stores[agent_id].coins,
                stores[agent_id].bananas,
                stores[agent_id].banana_deliveries,
                stores[agent_id].promotions)

    groups_by_actual_price = group_by_actual_price(valid_sell_bananas)
    number_of_customers_left = number_of_customers

    for price in groups_by_actual_price:
        sales_distribution: dict[Any, int] = distribute_sales_between_agents(number_of_customers_left, groups_by_actual_price[price])
        for agent_id in sales_distribution:
            number_of_customers_for_this_agent = sales_distribution[agent_id]
            sell_bananas_result_stores[agent_id] = get_updated_store(valid_sell_bananas[agent_id], number_of_customers_for_this_agent)
            number_of_customers_left -= number_of_customers_for_this_agent

    return sell_bananas_result_stores

def group_by_actual_price(valid_sell_bananas):
    groups_by_actual_price: dict[int, dict[Any, int]] = {}
    for agent_id in valid_sell_bananas:
        actual_sell_price = valid_sell_bananas[agent_id].action.sell_price - valid_sell_bananas[agent_id].action.use_promotions
        if actual_sell_price in groups_by_actual_price:
            groups_by_actual_price[actual_sell_price][agent_id] = valid_sell_bananas[agent_id].bananas
        else:
            groups_by_actual_price[actual_sell_price] = {agent_id: valid_sell_bananas[agent_id].bananas}
    return groups_by_actual_price

def distribute_sales_between_agents(number_of_customers_left: int, group: dict[Any, int]):
    banana_pool = []
    for agent_id in group:
        for _ in range(int(group[agent_id])):
            banana_pool.append(agent_id)

    bananas_sold_by_agent_id: dict[Any, int] = {}
    for _ in range(number_of_customers_left):
        banana_pool_count = banana_pool.__len__()
        if banana_pool_count == 0:
            return bananas_sold_by_agent_id
        
        random_index = int(np.random.uniform(0, banana_pool_count))
        picked_agent_id = banana_pool[random_index]
        if picked_agent_id in bananas_sold_by_agent_id:
            bananas_sold_by_agent_id[picked_agent_id] += 1
        else:
            bananas_sold_by_agent_id[picked_agent_id] = 1
        banana_pool.pop(random_index)

    for agent_id in group:
        if agent_id not in bananas_sold_by_agent_id:
            bananas_sold_by_agent_id[agent_id] = 0

    return bananas_sold_by_agent_id

def get_updated_store(store: models.Store, number_of_customers_for_this_agent: int):
    bananas = store.bananas - number_of_customers_for_this_agent
    coins_earned = store.action.sell_price * number_of_customers_for_this_agent
    coins = store.coins + coins_earned
    promotions = store.promotions - store.action.use_promotions
    return models.Store(
        store.action,
        coins,
        bananas,
        store.banana_deliveries,
        promotions)

def calculate_winners(previous_round: models.GameRound):
    stores: dict = previous_round.stores

    max_coins = 0
    for store_values in stores.values():
        if store_values.coins > max_coins:
            max_coins = store_values.coins
    
    winners = []
    for agent_id in stores:
        if stores[agent_id].coins == max_coins:
            winners.append(agent_id)

    return winners

if __name__ == "__main__":
    bot_agent = ag.Agent("3ac77c15-4b42-4d94-b41e-4443bdab872c")
    agent1 = ag.Agent("17")
    agent2 = ag.Agent("18")

    agents = [
        #bot_agent,
        agent1, 
        agent2
    ]

    # print("training...")
    # for i in range(50000000):
    #     play_game_match_training_agents(agents)
    #     if(i % 100 == 0):
    #         print(i)
    
    # for agent in agents:
    #     agent.save_policy()

    for agent in agents:
        print(f"loading poliy for agent {agent.id} (timestamp {datetime.datetime.now()})")
        agent.load_policy("policy_" + str(agent.id))
        print(f"loaded poliy for agent {agent.id} (timestamp {datetime.datetime.now()})")

        state_count = 0
        q_value_count = 0
        q_value_not_default_count = 0
        for state in agent.Q:
            state_count += 1
            for action in agent.Q[state]:
                q_value_count += 1
                if agent.Q[state][action] != 0 and agent.Q[state][action] != -1 and agent.Q[state][action] != 10 and agent.Q[state][action] != -10:# and agent.Q[state][action] != 2 and agent.Q[state][action] != -2:
                    q_value_not_default_count += 1
        print(f"state count: {state_count}")
        print(f"q value count: {q_value_count}")
        print(f"q value not default count: {q_value_not_default_count}")

        # values = []
        # for av in agent.Q.values():
        #     for v in av.values():
        #         values.append(v)
        #         # if v != 0 and v != -1 and v != 2 and v != -2:
        #         #     print(v)
        # print(values)

    # import more_itertools
    # from more_itertools import take
    # # n_items: list[tuple[tuple[int, tuple[Any, ...]], dict[Any, float]]] = take(1000, bot_agent.Q.items())
    # # n_values: list[float] = []
    # # for list in n_items:
    # #     for tuple_or_dict in list:
    # #         if isinstance(tuple_or_dict, dict):
    # #             for action in tuple_or_dict:
    # #                 n_values.append(tuple_or_dict[action])
    # # print(n_values)
    # n_items = take(1000, agent2.Q.items())
    # print(n_items)

    # agent.model()
    # print("model called")

    # game_match = play_game_match_trained_agents(agents)
    # agents_from_match = game_match[0]
    # game_rounds_from_match = game_match[1]
    # winners = game_match[2]

    # for round in game_rounds_from_match:
    #     print("Game round no: " + str(round.round_number))
    #     print("\tNumber of customers: " + str(round.number_of_customers))
    #     print("\tStores:")
    #     for agent_id in round.stores:
    #         print("\t\tAgent ID: " + str(agent_id))
    #         print("\t\t\tAction: " + str(round.stores[agent_id].action))
    #         if isinstance(round.stores[agent_id].action, models.BuyBananas) or isinstance(round.stores[agent_id].action, models.BuyPromotions):
    #             print("\t\t\t\tAmount to buy: " + str(round.stores[agent_id].action.amount_to_buy))
    #         elif isinstance(round.stores[agent_id].action, models.SellBananas):
    #             print("\t\t\t\tSell price and promotrions used: " + str(round.stores[agent_id].action.sell_price) + ", " + str(round.stores[agent_id].action.use_promotions))
    #         print("\t\t\tCoins: " + str(round.stores[agent_id].coins))
    #         print("\t\t\tBananas: " + str(round.stores[agent_id].bananas))
    #         print("\t\t\tBanana deliveries:")
    #         for delivery in round.stores[agent_id].banana_deliveries:
    #             print("\t\t\t\tDelivery rounds and amount: " + str(delivery.rounds_till_delivery) + ", " + str(delivery.banana_amount))
    #         print("\t\t\tPromotions: " + str(round.stores[agent_id].promotions))
    # print("Winners:")
    # for agent_id in winners:
    #     print(agent_id)