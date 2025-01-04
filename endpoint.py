from fastapi import FastAPI, HTTPException
import models as models
import Agent as Agent

app = FastAPI()

@app.post("/take-action")
def take_action(game_round: models.GameRound):
    agent = Agent.Agent("Q-learning bot")
    agent.load_policy("policy_1")
    action = agent.take_action(game_round)
    return {action}

# filen skal nok hedde main, men skal ikke bruges