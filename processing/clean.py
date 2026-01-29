import os
import re

RAW_DIR = "data/raw"
CLEAN_DIR = "data/cleaned"

def clean_text(text: str) -> str:
    # Replace multiple spaces/newlines with a single space
    text = re.sub(r"\s+", " ", text)

    # Trim leading and trailing whitespace
    return text.strip()

def main():
    os.makedirs(CLEAN_DIR, exist_ok=True)

    for filename in os.listdir(RAW_DIR):
        if not filename.endswith(".txt"):
            continue

        with open(os.path.join(RAW_DIR, filename), "r", encoding="utf-8") as f:
            raw_text = f.read()

        cleaned_text = clean_text(raw_text)
        output_path = os.path.join(CLEAN_DIR, filename)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(cleaned_text)
            
if __name__ == "__main__":
    main()
