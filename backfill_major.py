import os
import json
import time
from pydantic import BaseModel
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

class AugmentResult(BaseModel):
    id: int
    underlying_tension: float
    target_place: str
    target_lat: float
    target_lng: float

class AugmentList(BaseModel):
    results: list[AugmentResult]

model = genai.GenerativeModel(
    "gemini-2.5-flash",
    generation_config=genai.GenerationConfig(
        response_mime_type="application/json",
        response_schema=AugmentList,
        temperature=0.1
    )
)

def augment_batch(batch):
    system_prompt = """
    You are an expert Spenglerian historian and geographer.
    For each historical event provided, you MUST return:
    1. 'underlying_tension' (float 1.0 to 10.0): How much long-term cultural/economic/political subsurface tension or 'pressure' built up before this event? (e.g., French Revolution = 9.5, a peaceful treaty = 2.0).
    2. Spatial movement: If the event involves acute geographic movement (a conquest, migration, exploration, e.g. Alexander invading Persia, Columbus crossing Atlantic), provide 'target_place' (Chinese name), 'target_lat' (float), and 'target_lng' (float). If it is a purely localized event (like an invention or localized riot), return empty string "" for target_place, and 0.0 for target_lat and target_lng.
    
    Return exactly matching the Pydantic schema.
    """
    user_prompt = json.dumps(batch, ensure_ascii=False)
    
    retries = 3
    for attempt in range(retries):
        try:
            response = model.generate_content([system_prompt, user_prompt])
            return json.loads(response.text).get("results", [])
        except Exception as e:
            print(f"Error (attempt {attempt+1}/{retries}): {e}")
            if "429" in str(e):
               time.sleep(30)
            else:
               time.sleep(5)
    return []

def main():
    input_file = 'data/events.json'
    if not os.path.exists(input_file):
        print(f"Error: {input_file} not found.")
        return
        
    with open(input_file, 'r', encoding='utf-8') as f:
        events = json.load(f)
        
    events_to_query = []
    for i, e in enumerate(events):
        if "Underlying_Tension" not in e:
            events_to_query.append({
                "id": i,
                "event": e.get("Event", ""),
                "desc": e.get("Description", ""),
                "politics": e.get("政治观相", ""),
                "culture": e.get("民族观相", ""),
                "place": e.get("Place", "")
            })
            
    print(f"Qualifying {len(events_to_query)} major events for spatial/tension augmentation...")
    
    batch_size = 20
    results_map = {}
    for i in range(0, len(events_to_query), batch_size):
        batch = events_to_query[i:i+batch_size]
        print(f"Processing batch {i//batch_size + 1}/{(len(events_to_query)+batch_size-1)//batch_size}")
        augmented = augment_batch(batch)
        for r in augmented:
            results_map[r["id"]] = r
        time.sleep(2)
        
    for i, e in enumerate(events):
        if i in results_map:
            r = results_map[i]
            e["Underlying_Tension"] = r.get("underlying_tension", 5.0)
            target_place = r.get("target_place", "")
            target_lat = r.get("target_lat", 0.0)
            target_lng = r.get("target_lng", 0.0)
            
            e["Target_Place"] = target_place
            e["Target_Lat"] = target_lat
            e["Target_Lng"] = target_lng
                
    with open('data/events_v2.json', 'w', encoding='utf-8') as f:
        json.dump(events, f, ensure_ascii=False, indent=4)
        print("Saved to data/events_v2.json")
        
if __name__ == "__main__":
    main()
