import json

def get_spengler_civ(civ_str):
    if not civ_str:
        return "Unknown"
    
    c = civ_str.lower()
    
    # 1. Chinese (中华) - Includes Japan per Spengler (Moon culture)
    if any(k in c for k in ["中华", "中国", "汉", "唐", "宋", "明", "清", "秦", "商", "周", "晋", "隋", "元", "日本", "幕府", "明治"]):
        return "中华"
        
    # 2. Classical / Apollinian (古典)
    if any(k in c for k in ["古典", "罗马", "希腊", "雅典", "斯巴达", "马其顿"]):
        return "古典"
        
    # 3. Magian / Arabian / Byzantine / Persian (魔术/马吉安)
    if any(k in c for k in ["魔术", "马吉安", "波斯", "阿拉伯", "拜占庭", "奥斯曼", "伊斯兰", "穆斯林", "萨珊", "安息", "帕提亚"]):
        return "魔术/马吉安"
        
    # 4. Western / Faustian (西方/浮士德)
    if any(k in c for k in ["西方", "浮士德", "欧洲", "法", "英", "德", "美", "俄", "西班牙", "葡萄牙", "荷兰", "百日战争", "拿破仑"]):
        # Wait, Russia is distinct according to user
        if "俄" not in c or ("法" in c or "德" in c): 
            return "西方/浮士德"
            
    # 5. Russian (俄罗斯)
    if any(k in c for k in ["俄", "苏联", "沙皇"]):
        return "俄罗斯"
        
    # 6. Egyptian (埃及)
    if "埃及" in c:
        return "埃及"
        
    # 7. Babylonian / Mesopotamian (巴比伦)
    if any(k in c for k in ["巴比伦", "苏美尔", "美索", "亚述"]):
        return "巴比伦"
        
    # 8. Indian (印度)
    if "印度" in c or "孔雀" in c or "笈多" in c:
        return "印度"
        
    # 9. Andean (安第斯)
    if any(k in c for k in ["安第斯", "印加", "秘鲁", "查文"]):
        return "安第斯"
        
    # 10. Mexican / Mayan (墨西哥)
    if any(k in c for k in ["玛雅", "阿兹特克", "墨西哥", "特奥蒂瓦坎"]):
        return "墨西哥"
        
    if "西方" in c or "欧洲" in c:
        return "西方/浮士德"
        
    return c # fallback

with open('data/consolidated_events.json', 'r') as f:
    events = json.load(f)

for e in events:
    orig = e.get("Civilization", "")
    new_civ = get_spengler_civ(orig)
    e["Civilization"] = new_civ

with open('data/consolidated_events.json', 'w', encoding='utf-8') as f:
    json.dump(events, f, ensure_ascii=False, indent=4)

print("Normalization complete. Japan merged to Chinese, Andean added.")
