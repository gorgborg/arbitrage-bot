import os
import json
import asyncio
import websockets
from dotenv import load_dotenv
from py_clob_client.client import ClobClient
from py_clob_client.clob_types import ApiCreds, BalanceAllowanceParams, AssetType

# 1. SETUP
load_dotenv()
PROXY_FUNDER_ADDRESS = "0x2783038F2ce907Be393Dad02473D824bF3e1Ab48"
YES_TOKEN_ID = "61211199009850659437097329968336500341695370512799422911434231740081805092088"
NO_TOKEN_ID = "110860936872815000345558402861857135355835642620197742452822525888817640666436"

# Configuration
REINVEST_PERCENT = 0.30
PROFIT_THRESHOLD = 0.98

# Initialize REST Client for Trading
creds = ApiCreds(os.getenv("POLY_API_KEY"), os.getenv("POLY_SECRET"), os.getenv("POLY_PASSPHRASE"))
client = ClobClient("https://clob.polymarket.com", key=os.getenv("PRIVATE_KEY"), funder=PROXY_FUNDER_ADDRESS, chain_id=137, creds=creds, signature_type=2)

# Global variables to store the latest "live" prices
latest_prices = {YES_TOKEN_ID: 0.0, NO_TOKEN_ID: 0.0}

async def price_listener():
    """Listens to the live WebSocket for instant price pushes."""
    uri = "wss://ws-subscriptions-clob.polymarket.com/ws/"
    async with websockets.connect(uri) as ws:
        # Subscribe to both Token IDs
        subscribe_msg = {
            "type": "subscribe",
            "assets_ids": [YES_TOKEN_ID, NO_TOKEN_ID],
            "channel": "market"
        }
        await ws.send(json.dumps(subscribe_msg))
        print("📡 Real-time WebSocket Connected. Listening...")

        while True:
            # The script pauses here until the server sends a message
            message = await ws.recv()
            data = json.loads(message)
            
            # Update our price records the millisecond they change
            if "price" in data and "asset_id" in data:
                latest_prices[data["asset_id"]] = float(data["price"])
                check_for_arbitrage()

def check_for_arbitrage():
    """Calculates gap immediately whenever a price moves."""
    yes = latest_prices[YES_TOKEN_ID]
    no = latest_prices[NO_TOKEN_ID]
    
    if yes > 0 and no > 0:
        total = yes + no
        if total < PROFIT_THRESHOLD:
            print(f"🔥 REAL-TIME GAP FOUND: {total:.4f} | YES: {yes} | NO: {no}")
            # Trade execution logic would be called here
        else:
            # We don't print "No Gap" here because it would spam the screen 100x a second
            pass

async def main():
    # Run the listener in the background
    await price_listener()

if __name__ == "__main__":
    asyncio.run(main())