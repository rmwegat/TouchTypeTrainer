import json
import os

files = ["lexicon_english.txt", "lexikon_deutsch.txt", "lexicon_english.json", "lexikon_deutsch.json"]

for file in files:
    try:
        if not os.path.exists(file):
            continue
        
        with open(file, "r", encoding="utf-8") as f:
            text = f.read().strip()
            
        is_array = text.startswith("[") and text.endswith("]")
        parse_text = text if is_array else f"[{text}]"
            
        words = json.loads(parse_text)
        filtered_words = [w for w in words if len(w) >= 3]
        result_text = json.dumps(filtered_words, ensure_ascii=False, separators=(", ", ":"))
        
        if not is_array:
            result_text = result_text[1:-1]
            
        with open(file, "w", encoding="utf-8") as f:
            f.write(result_text)
            
        print(f"Processed {file}")
    except Exception as e:
        print(f"Failed {file}: {e}")

