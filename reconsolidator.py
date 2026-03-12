import os
import json
import time
from pydantic import BaseModel
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

class ReconsolidateResult(BaseModel):
    id: str  # We will use a unique string ID to map back
    event_type: str # MUST be "Quantitative" or "Qualitative"
    justification: str

class ReconsolidateList(BaseModel):
    results: list[ReconsolidateResult]

model = genai.GenerativeModel(
    "gemini-2.5-flash",
    generation_config=genai.GenerationConfig(
        response_mime_type="application/json",
        response_schema=ReconsolidateList,
        temperature=0.1
    )
)

def reconsolidate_batch(batch):
    system_prompt = """
    You are Sima Qian, the Grand Historian, armed with Oswald Spengler's philosophy of history.
    I am providing you with a batch of historical events. Some are major historical shifts; others are localized, minor events (riots, droughts, local construction).
    
    Your task is to autonomously evaluate EACH event and strip away any human assumptions. You must classify each event's 'event_type' as exactly one of the following:
    
    1. "Quantitative": This event represents Causality—the slow, subsurface accumulation of pressure, everyday life, and localized background noise. It is the water building up behind the dam. (Examples: a local grain riot, the building of a specific temple, a localized drought, a normal trade treaty).
    
    2. "Qualitative": This event represents Destiny—an acute, world-altering tipping point where the built-up tension explodes into a new morphological phase or significant spatial movement. The dam breaking. (Examples: Caesar crossing the Rubicon, the Fall of Constantinople, the conquests of Alexander).
    
    You must also provide a brief 1-sentence 'justification' (in Chinese) explaining your Spenglerian reasoning for the classification.
    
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
    major_file = 'data/events_v2.json'
    minor_file = 'data/density_events.json'
    consolidation_file = 'data/consolidated_events.json'
    
    all_events = []
    
    # 1. Load Major Events
    if os.path.exists(major_file):
        with open(major_file, 'r', encoding='utf-8') as f:
            major_data = json.load(f)
            for i, e in enumerate(major_data):
                e['_engine_id'] = f"major_{i}"
                all_events.append(e)
                
    # 2. Load Minor Density Events
    if os.path.exists(minor_file):
        with open(minor_file, 'r', encoding='utf-8') as f:
            minor_data = json.load(f)
            for i, e in enumerate(minor_data):
                e['_engine_id'] = f"minor_{i}"
                all_events.append(e)
                
    print(f"Total Combined Events to Sima Qian AI: {len(all_events)}")
    
    # 3. Filter to events needing classification
    events_to_query = []
    for e in all_events:
        if "Event_Type" not in e and "Event" in e:
            events_to_query.append({
                "id": e['_engine_id'],
                "event": e.get("Event", ""),
                "desc": e.get("Description", ""),
                "politics": e.get("政治观相", ""),
                "culture": e.get("民族观相", ""),
                "place": e.get("Place", "")
            })
            
    print(f"Qualifying {len(events_to_query)} events for Sima Qian reconsolidation...")
    
    batch_size = 20
    results_map = {}
    
    for i in range(0, len(events_to_query), batch_size):
        batch = events_to_query[i:i+batch_size]
        print(f"Processing batch {i//batch_size + 1}/{(len(events_to_query)+batch_size-1)//batch_size}")
        augmented = reconsolidate_batch(batch)
        for r in augmented:
            results_map[r["id"]] = r
        time.sleep(2)
        
    quantitative_count = 0
    qualitative_count = 0
    
    # 4. Map back results
    for e in all_events:
        if e['_engine_id'] in results_map:
            r = results_map[e['_engine_id']]
            e_type = r.get("event_type", "Quantitative")
            
            # Formatting enforcement
            if "Qualitative" in str(e_type):
                e["Event_Type"] = "Qualitative"
                qualitative_count += 1
            else:
                e["Event_Type"] = "Quantitative"
                quantitative_count += 1
                
            e["AI_Justification"] = r.get("justification", "")
            
        # Cleanup internal ID
        if '_engine_id' in e:
            del e['_engine_id']
            
    # 5. Save consolidated output
    with open(consolidation_file, 'w', encoding='utf-8') as f:
        json.dump(all_events, f, ensure_ascii=False, indent=4)
        
    print(f"\nSaved Sima Qian reconsolidation to {consolidation_file}")
    print(f"AI Streamlined Narrative Results:")
    print(f"-> Quantitative (Subsurface/Heatmap): {quantitative_count}")
    print(f"-> Qualitative (Tipping Point Nodes): {qualitative_count}")

if __name__ == "__main__":
    main()
