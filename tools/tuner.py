import json
import random

INPUT_FILE = "questions.json"
OUTPUT_FILE = "questions_updated.json"

def main():
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    for q in data:
        # 1. Set time limit
        q["time_limit"] = 560

        # 2. Randomize options
        options = q["options"]
        correct_key = q["answer"]
        correct_value = options[correct_key]

        # Convert to list and shuffle
        items = list(options.items())
        random.shuffle(items)

        # Build new shuffled dict with new labels A/B/C/D
        new_options = {}
        new_answer = None
        labels = ["A", "B", "C", "D"]

        for label, (old_key, value) in zip(labels, items):
            new_options[label] = value
            if value == correct_value:
                new_answer = label

        q["options"] = new_options
        q["answer"] = new_answer

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

    print(f"Updated dataset saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
