import re
import json
import os
from typing import Any, Dict, List, Optional

def load_json(path: str) -> Any:
    if not os.path.exists(path):
        raise FileNotFoundError(f"File not found: {path}")
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_json(path: str, data: Any):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def is_cyrillic(text: str) -> bool:
    return bool(re.search('[а-яА-ЯёЁ]', text))

WHITELIST_TAGS = {
    "halal", "quick", "budget", "family", "diet", "pp", "kids", 
    "baked", "fried", "boiled", "spicy", "sweet", "no_oven", "uzbek", "vegetarian"
}

WHITELIST_UNITS = {"g", "ml", "pcs", "tsp", "tbsp", None}
