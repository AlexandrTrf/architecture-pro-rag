import json
import os
import re

INPUT_DIR = "articles"
OUTPUT_DIR = "knowledge_base"
MAPPING_FILE = "terms_map.json"


def load_mapping(path: str) -> dict:
    """
    Load JSON mapping into dict
    """
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return {k: v for item in data for k, v in item.items()}


def build_regex(mapping: dict) -> re.Pattern:
    """
    Build regex matching all keys, longest first
    """
    escaped_keys = sorted(
        (re.escape(k) for k in mapping.keys()),
        key=len,
        reverse=True
    )
    pattern = r"\b(" + "|".join(escaped_keys) + r")\b"
    return re.compile(pattern)


def replace_terms(text: str, mapping: dict, regex: re.Pattern) -> str:
    """
    Replace terms using regex and mapping
    """
    def replacer(match):
        return mapping.get(match.group(0), match.group(0))

    return regex.sub(replacer, text)


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    mapping = load_mapping(MAPPING_FILE)
    regex = build_regex(mapping)

    for filename in os.listdir(INPUT_DIR):
        if not filename.endswith(".txt"):
            continue

        input_path = os.path.join(INPUT_DIR, filename)
        output_path = os.path.join(OUTPUT_DIR, filename)

        with open(input_path, "r", encoding="utf-8") as f:
            text = f.read()

        transformed_text = replace_terms(text, mapping, regex)

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(transformed_text)

        print(f"Processed: {filename}")


if __name__ == "__main__":
    main()
