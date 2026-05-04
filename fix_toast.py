import re

with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Remove empty toast calls and their following blank lines
content = re.sub(r'        st\.toast\("", icon="ℹ️"\)\n\n', '', content)

with open('app.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Removed empty toast calls")
