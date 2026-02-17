import requests
import json

# Replace with the slug from your browser URL
EVENT_SLUG = "eurovision-winner-2026"

def discover_all_markets(slug):
    # Events contain a list of specific 'markets' (price targets)
    url = f"https://gamma-api.polymarket.com/events?slug={slug}"
    response = requests.get(url).json()
    
    if not response:
        print(f"❌ Could not find event: {slug}")
        return

    markets = response[0].get('markets', [])
    print(f"\n--- Found {len(markets)} Targets for this Event ---")

    for m in markets:
        # Question is the specific price target, e.g., "$110,000"
        print(f"\nTarget: {m.get('question')}")
        ids = m.get('clobTokenIds')
        
        # Ensure we handle the list format correctly
        token_ids = json.loads(ids) if isinstance(ids, str) else ids
        
        if token_ids and len(token_ids) >= 2:
            print(f"✅ YES_TOKEN_ID = {token_ids[0]}")
            print(f"✅ NO_TOKEN_ID  = {token_ids[1]}")
        else:
            print("⚠️ No Token IDs found for this target.")

discover_all_markets(EVENT_SLUG)