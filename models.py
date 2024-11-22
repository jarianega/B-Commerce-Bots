from typing import Any

class BananaDelivery:
    def __init__(self, rounds_till_delivery: int, banana_amount: int) -> None:
        self.rounds_till_delivery = rounds_till_delivery
        self.banana_amount = banana_amount

class Store:
    def __init__(self, agent_id: Any, action: Any, coins: int, bananas: int, banana_deliveries: list[BananaDelivery], promotions: int) -> None:
        self.agent_id = agent_id
        self.action = action
        self.coins = coins
        self.bananas = bananas
        self.banana_deliveries = banana_deliveries
        self.promotions = promotions

class GameRound:
    def __init__(self, round_number: int, number_of_customers: int, stores: dict[Any,Store]) -> None:
        self.round_number = round_number
        self.number_of_customers = number_of_customers
        self.stores = stores

class SkipRound:
    def __init__(self) -> None:
        pass

    def to_string(self):
        return "S"

class BuyBananas:
    def __init__(self, amount_to_buy) -> None:
        self.amount_to_buy = amount_to_buy

    def to_string(self):
        return "BB " + str(self.amount_to_buy)

class BuyPromotions:
    def __init__(self, amount_to_buy) -> None:
        self.amount_to_buy = amount_to_buy

    def to_string(self):
        return "BP " + str(self.amount_to_buy)

class SellBananas:
    def __init__(self, sell_price, use_promotions = 0) -> None:
        self.sell_price = sell_price
        self.use_promotions = use_promotions

    def to_string(self):
        return f"SB {self.sell_price} {self.use_promotions}"

class Invalid:
    def __init__(self) -> None:
        pass

    def to_string(self):
        return "In"

class Illegal:
    def __init__(self) -> None:
        pass

    def to_string(self):
        return "Il"

class Exeption:
    def __init__(self) -> None:
        pass

    def to_string(self):
        return "E"