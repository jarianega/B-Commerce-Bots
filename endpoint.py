from fastapi import FastAPI
import models as models
import Agent as Agent
import datetime
from typing import Any

app = FastAPI()
agent = Agent.Agent("3ac77c15-4b42-4d94-b41e-4443bdab872c")
print(f"loading poliy for agent {agent.id} (timestamp {datetime.datetime.now()})")
agent.load_policy("policy_3ac77c15-4b42-4d94-b41e-4443bdab872c")
print(f"loaded poliy for agent {agent.id} (timestamp {datetime.datetime.now()})")

@app.get("/")
def read_root():
    return {"Hello": "World"}

import time
@app.post("/take-action")
def take_action(body: dict):
    start = time.time_ns()
    previous_game_round = deserialize_game_round(body)
    action = agent.take_action(previous_game_round)
    action_json = serialize_action(action)
    end = time.time_ns()
    print(f"Time taken to run the code was {end-start} seconds")
    return action_json

def deserialize_game_round(game_round):
    stores: dict[Any, models.Store] = {}
    for store_id in game_round["stores"]:
        stores[store_id] = deserialize_store(game_round["stores"][store_id])
    return models.GameRound(game_round["roundNumber"], game_round["numberOfCustomers"], stores)

def deserialize_store(store):
    action = deserialize_action(store["actionResult"])
    coins = store["coinCount"]
    bananas = store["bananaCount"]
    banana_deliveries = []
    for delivery in store["bananaDeliveries"]:
        banana_deliveries.append(models.BananaDelivery(delivery["roundsTillDelivery"], delivery["amountOfBananas"]))
    promotions = store["promotionCount"]
    return models.Store(action, coins, bananas, banana_deliveries, promotions)

def deserialize_action(action_result):
    if action_result["typeDiscriminator"] == 7:
        return models.SkipRound()
    elif action_result["typeDiscriminator"] == 1:
        action = action_result["action"]
        return models.BuyBananas(action["amountToBuy"])
    elif action_result["typeDiscriminator"] == 2:
        action = action_result["action"]
        return models.BuyPromotions(action["amountToBuy"])
    elif action_result["typeDiscriminator"] == 6:
        action = action_result["action"]
        return models.SellBananas(action["sellPrice"], action["numberOfPromotionsUsed"])
    elif action_result["typeDiscriminator"] == 5:
        return models.Invalid()
    elif action_result["typeDiscriminator"] == 4:
        return models.Illegal()
    elif action_result["typeDiscriminator"] == 3:
        return models.Exeption()
    else:
        raise Exception("Unknown action type")
    
def serialize_action(action: models.Any):
    if isinstance(action, models.SkipRound):
        return {"typeDiscriminator": 7, "action": {"typeDiscriminator": 7}}
    elif isinstance(action, models.BuyBananas):
        return {"typeDiscriminator": 1, "action": {"typeDiscriminator": 1, "amountToBuy": {action.amount_to_buy}}}
    elif isinstance(action, models.BuyPromotions):
        return {"typeDiscriminator": 2, "action": {"typeDiscriminator": 2, "amountToBuy": {action.amount_to_buy}}}
    elif isinstance(action, models.SellBananas):
        return {"typeDiscriminator": 6, "action": {"typeDiscriminator": 6, "sellPrice": {action.sell_price}, "numberOfPromotionsUsed": {action.use_promotions}}}
    elif isinstance(action, models.Invalid):
        return {"typeDiscriminator": 5, "action": {"typeDiscriminator": 5}}
    elif isinstance(action, models.Illegal):
        return {"typeDiscriminator": 4, "action": {"typeDiscriminator": 4}}
    elif isinstance(action, models.Exeption):
        return {"typeDiscriminator": 3, "action": {"typeDiscriminator": 3}}
    else:
        raise Exception("Unknown action type")
    
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)