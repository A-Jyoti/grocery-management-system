import json
import os
from datadog import initialize, api

# Load API Keys
api_key = os.environ.get("DD_API_KEY")
app_key = os.environ.get("DD_APP_KEY")

if not api_key:
    print("❌ Error: DD_API_KEY environment variable not set.")
    exit(1)
if not app_key:
    # App Key is required for creating resources
    print("❌ Error: DD_APP_KEY environment variable not set.")
    print("   Please get an App Key from Datadog > Organization Settings > Application Keys")
    print("   Then run: $env:DD_APP_KEY='your_app_key' ")
    exit(1)

initialize(api_key=api_key, app_key=app_key)

# Load JSON
try:
    with open("datadog_config/slos.json", "r") as f:
        slos = json.load(f)
except FileNotFoundError:
    print("❌ Error: datadog_config/slos.json not found.")
    exit(1)

print(f"🚀 Found {len(slos)} SLOs to create...")

for slo in slos:
    print(f"   Creating '{slo['name']}'...")
    
    # Construct the payload
    # Note: The JSON structure in slos.json needs to map to the API arguments
    # We used a simplified structure in the JSON, so we map it here.
    
    try:
        response = api.ServiceLevelObjective.create(
            type=slo["type"],
            name=slo["name"],
            description=slo["description"],
            tags=slo["tags"],
            thresholds=slo["thresholds"],
            query=slo["query"]
        )
        
        if "data" in response:
            print(f"   ✅ Created! ID: {response['data'][0]['id']}")
        elif "errors" in response:
             print(f"   ❌ Failed: {response['errors']}")
        else:
             print(f"   ⚠️ Unexpected response: {response}")
             
    except Exception as e:
        print(f"   ❌ Exception: {e}")

print("\n✨ Done.")
