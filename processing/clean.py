import os
import re

RAW_DIR = "data/raw"
CLEAN_DIR = "data/cleaned"

def clean_text(text: str) -> str:
    """Clean text by removing noise while preserving meaningful content"""
    
    # Remove URLs
    text = re.sub(r'https?://\S+', '', text)
    
    # Remove anchor references (e.g., #section-name, #boot-features-xxx)
    text = re.sub(r'#[\w.-]+', '', text)
    
    # Remove file references with anchors (e.g., actuator-api#audit-events)
    text = re.sub(r'[\w-]+#[\w.-]+', '', text)
    
    # Remove gradle-plugin# and maven-plugin# references
    text = re.sub(r'(gradle-plugin|maven-plugin|native-image)#[\w.-]+', '', text)
    
    # Remove HTML entities
    text = re.sub(r'&[a-zA-Z]+;', ' ', text)
    
    # Remove excessive punctuation sequences
    text = re.sub(r'[#@]{2,}', '', text)
    
    # Normalize whitespace but preserve paragraph breaks
    text = re.sub(r'[ \t]+', ' ', text)  # Multiple spaces to single
    text = re.sub(r'\n{3,}', '\n\n', text)  # Max 2 newlines
    text = re.sub(r' *\n *', '\n', text)  # Clean around newlines
    
    # Remove lines that are just navigation/metadata
    lines = text.split('\n')
    cleaned_lines = []
    for line in lines:
        line = line.strip()
        # Skip lines that are mostly symbols or very short navigation text
        if len(line) > 10 and not re.match(r'^[\s#@.\-_]+$', line):
            cleaned_lines.append(line)
    
    text = '\n'.join(cleaned_lines)
    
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
