import os
import json
import argparse
from typing import Optional
from pydantic import BaseModel, Field
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in the root .env file.")

genai.configure(api_key=GEMINI_API_KEY)

# Define the exact schema from the user's Google Sheet
class HistoricalEvent(BaseModel):
    Year: int = Field(description="The year the event occurred. Use negative numbers for BCE (e.g., -4241).")
    Event: str = Field(description="A concise, factual title/summary of the historical event in Chinese.")
    Place: str = Field(description="BE EXTREMELY SPECIFIC. The exact town, village, or specific geographical feature (not just the country). e.g., 'Waterloo' instead of 'Belgium'.")
    Lat: float = Field(description="The exact latitude coordinate for the specific town or memorial.")
    Lng: float = Field(description="The exact longitude coordinate for the specific town or memorial.")
    Civilization: str = Field(description="The overarching civilization (e.g., 埃及, 罗马, 汉朝).")
    Phase: str = Field(description="The cultural phase (e.g., 前文化时期, 鼎盛期, 晚期).")
    Ethnic_Aspect: str = Field(alias="民族观相", description="Spenglerian ethnic or cultural morphology aspect.")
    Political_Aspect: str = Field(alias="政治观相", description="Political morphological aspect.")
    Economic_Aspect: str = Field(alias="经济观相", description="Economic morphological aspect.")
    Description: str = Field(description="A comprehensive, multi-sentence paragraph detailing the event, aggregating all historical context, cultural significance, and impact into one unified block.")
    Traveling_Spot: str = Field(description="Recommend a specific physical memorial, museum, or exact geographic location associated with this event that a tourist could visit today.")
    Reference: str = Field(description="The book, primary source, or historical author discussing this event.")

class EventList(BaseModel):
    events: list[HistoricalEvent]

# Configure the Gemini Model to enforce our Pydantic schema
model = genai.GenerativeModel(
    "gemini-2.5-flash",
    generation_config=genai.GenerationConfig(
        response_mime_type="application/json",
        response_schema=EventList
    )
)

def generate_events(prompt_text: str, output_file: str):
    """Uses Gemini to generate historical events and append them to a JSON database."""
    print(f"🌍 Querying AI Historian for: '{prompt_text}'...")
    
    system_prompt = """
    You are an expert historian, geographic cartographer, and Spenglerian philosopher.
    The user will give you a rough prompt (e.g., 'Events in 15th Century Europe' or 'I just read about the Fall of Rome').
    Generate an exhaustive, highly accurate list of historical events that match the prompt.
    For EACH event, you MUST provide precise Latitude and Longitude coordinates so it can be plotted on an interactive map.
    Ensure all text fields are in Chinese to match the user's database.
    """
    
    try:
        response = model.generate_content([system_prompt, prompt_text])
        new_data = json.loads(response.text)
        new_events = new_data.get("events", [])
        
        if not new_events:
             print("No events generated.")
             return
             
        # Load existing DB or create new
        existing_events = []
        if os.path.exists(output_file):
            with open(output_file, 'r', encoding='utf-8') as f:
                try:
                    existing_events = json.load(f)
                except json.JSONDecodeError:
                    existing_events = []
                    
        # Append and save
        existing_events.extend(new_events)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(existing_events, f, ensure_ascii=False, indent=4)
            
        print(f"✅ Successfully ingested {len(new_events)} new events into {output_file}!")
        print(f"Example Event Added: {new_events[0]['Event']} (Year: {new_events[0]['Year']}) at [{new_events[0]['Lat']}, {new_events[0]['Lng']}]")
        
    except Exception as e:
        print(f"❌ Error generating events: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AI Historical Event Ingester")
    parser.add_argument("prompt", type=str, help="The historical topic, era, or book you want to ingest.")
    parser.add_argument("--out", type=str, default="data/events.json", help="Path to the JSON database.")
    
    args = parser.parse_args()
    
    # Ensure data directory exists
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    
    generate_events(args.prompt, args.out)
