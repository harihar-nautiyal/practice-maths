path = 'questions.json'
old_str = 'carefully.  "Find EC in (i)".  The'
new_str = 'carefully.  \"Find EC in (i)\".  The'

with open(path, 'r') as f:
    content = f.read()

count = content.count(old_str)
print(f"Found {count} occurrences.")

if count > 0:
    new_content = content.replace(old_str, new_str)
    with open(path, 'w') as f:
        f.write(new_content)
    print("Replaced.")
else:
    print("No occurrences found.")