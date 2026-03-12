import os
import json
import time
from pydantic import BaseModel
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

class PhysiognomyProfile(BaseModel):
    phase_name: str
    travel_architecture: str
    media_literature: str
    daily_observation: str
    sartorial_style: str

class PhysiognomyList(BaseModel):
    profiles: list[PhysiognomyProfile]

model = genai.GenerativeModel(
    "gemini-2.5-flash",
    generation_config=genai.GenerationConfig(
        response_mime_type="application/json",
        response_schema=PhysiognomyList,
        temperature=0.7 # Need creative styling recommendations
    )
)

def generate_profiles(phases):
    system_prompt = """
    You are the "AI Stylist" powered by the mind of Sima Qian and Oswald Spengler.
    Your goal is to provide pragmatic, modern-day, actionable "Immersion Profiles" for someone wanting to experience the 'soul' or 'Physiognomy' of specific historical phases.
    
    For each historical phase provided, you must return a profile containing the following actionable advice for a modern person:
    1. 'travel_architecture': Name specific ruins, street layouts, or museums in the real world they should visit today to literally feel the spatial mathematics of this era.
    2. 'media_literature': Name 1-2 specific books, movies, or pieces of music that perfectly capture the psychological tension of this morphological phase.
    3. 'daily_observation': How can the user recognize echoes of this exact historical phase in modern-day news, economic structures, or day-to-day life right now?
    4. 'sartorial_style': What kind of personal clothing style (e.g. "minimalist brutalism", "flowing classical", "ornate baroque") embodies the attitude of this phase, providing a direct link to the 'AI Stylist' physical aspect?
    
    Respond entirely in Chinese. Return exactly matching the Pydantic schema.
    """
    
    user_prompt = json.dumps(phases, ensure_ascii=False)
    
    retries = 3
    for attempt in range(retries):
        try:
            response = model.generate_content([system_prompt, user_prompt])
            return json.loads(response.text).get("profiles", [])
        except Exception as e:
            print(f"Error (attempt {attempt+1}/{retries}): {e}")
            if "429" in str(e):
               time.sleep(30)
            else:
               time.sleep(5)
    return []

def main():
    # We will generate reusable profiles for the major Spenglerian phases 
    # to avoid calling the API for every single event on the dashboard.
    core_phases = [
        "古典文明 - 青春期 (例如: 早期希腊城邦)",
        "古典文明 - 夏秋期 (例如: 雅典黄金时代至亚历山大)",
        "古典文明 - 寒冬期 (例如: 罗马帝国晚期)",
        "西方文明 - 青春期 (例如: 中世纪盛期/哥特时代)",
        "西方文明 - 夏秋期 (例如: 文艺复兴与启蒙运动)",
        "西方文明 - 寒冬期 (例如: 工业革命至现代晚期资本主义)",
        "中华文明 - 青春期 (例如: 商周时期)",
        "中华文明 - 夏秋期 (例如: 春秋战国至百家争鸣)",
        "中华文明 - 寒冬期 (例如: 秦汉大一统及之后的帝国循环)",
        "阿拉伯文明 - 青春期 (例如: 早期伊斯兰扩张)",
        "印度文明 - 宗教凝结期 (例如: 核心吠陀及佛教改革时期)",
        "古埃及文明 - 巨石时代 (例如: 古王国金字塔建设期)"
    ]
    
    print(f"Prompting AI Stylist to generate {len(core_phases)} core Physiognomy profiles...")
    
    profiles = generate_profiles(core_phases)
    
    output_file = 'data/physiognomy_profiles.json'
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(profiles, f, ensure_ascii=False, indent=4)
        
    print(f"Saved AI Stylist Physiognomy profiles to {output_file}")

if __name__ == "__main__":
    main()
