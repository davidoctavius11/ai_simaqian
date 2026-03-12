import os
import json
import time
import argparse
from pydantic import BaseModel
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

class DensityEvent(BaseModel):
    Year: int
    Event: str
    Description: str
    Place: str
    Lat: float
    Lng: float
    Traveling_Spot: str
    Civilization: str
    Phase: str
    民族观相: str
    政治观相: str
    经济观相: str
    Reference: str
    Underlying_Tension: float
    Target_Place: str
    Target_Lat: float
    Target_Lng: float

class DensityEventList(BaseModel):
    events: list[DensityEvent]

model = genai.GenerativeModel(
    "gemini-2.5-flash",
    generation_config=genai.GenerationConfig(
        response_mime_type="application/json",
        response_schema=DensityEventList,
        temperature=0.7 # Higher temperature for more procedural creativity
    )
)

def generate_density(era_prompt: str, count: int = 50) -> list:
    system_prompt = f"""
    You are an expert Spenglerian historian, focusing on the quantitative, causal, everyday flow of history.
    I need you to generate exactly {count} MINOR, localized historical events for the following era/region:
    [{era_prompt}]
    
    RULES for MINOR EVENTS:
    1. These are NOT tipping points or major world historical events. Do not give me "Caesar crosses the Rubicon" or "Fall of Constantinople".
    2. Give me quantitative, subsurface events representing everyday tension: a localized grain riot in a specific province, a localized drought, the construction of a specific regional temple, a minor trade dispute, the publication of a local philosophical text, a specific plague outbreak in one city.
    3. They MUST occur within the requested era.
    4. Provide highly specific 'Place' names (a city or specific region) and highly accurate Lat/Lng coordinates.
    5. 'Underlying_Tension' (1.0 to 10.0): Rate the subsurface societal pressure evident in this localized event (e.g. bread riot = 8.5, opening a normal market = 3.0).
    6. If it involves localized movement (e.g. a minor migration or trade caravan), provide Target_Place/Lat/Lng. Otherwise, leave empty string/0.0.
    7. Fill out the Spenglerian fields (Phase, 民族观相, etc.) as they apply to this localized region.
    8. Respond entirely in Chinese.
    """
    
    print(f"Prompting Gemini for {count} minor events in: {era_prompt}...")
    
    retries = 3
    for attempt in range(retries):
        try:
            response = model.generate_content(system_prompt)
            data = json.loads(response.text)
            return data.get("events", [])
        except Exception as e:
            print(f"Error (attempt {attempt+1}/{retries}): {e}")
            time.sleep(10)
    
    return []

def main():
    parser = argparse.ArgumentParser(description="Generate dense minor historical events.")
    parser.add_argument("era", type=str, help="The era/region to generate events for (e.g., 'Roman Republic 100 BCE to 0 CE')")
    parser.add_argument("--count", type=int, default=50, help="Number of minor events to target per API call")
    parser.add_argument("--batches", type=int, default=1, help="Number of batches to run")
    args = parser.parse_args()

    all_events = []
    output_file = 'data/density_events.json'
    
    # Load existing if available to append
    if os.path.exists(output_file):
        with open(output_file, 'r', encoding='utf-8') as f:
            try:
                all_events = json.load(f)
            except json.JSONDecodeError:
                pass

    for b in range(args.batches):
        print(f"\n--- Batch {b+1}/{args.batches} ---")
        new_events = generate_density(args.era, args.count)
        all_events.extend(new_events)
        print(f"Generated {len(new_events)} events.")
        if b < args.batches - 1:
            print("Sleeping for rate limits...")
            time.sleep(15)
            
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_events, f, ensure_ascii=False, indent=4)
        
    print(f"\nTotal density events saved to {output_file}: {len(all_events)}")

if __name__ == "__main__":
    main()
