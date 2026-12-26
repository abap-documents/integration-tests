"""Read the abaplint configurations: JSON with comments and trailing commas."""
import json,re

STRING=r'"(?:[^"\\]|\\.)*"'

def loads(text):
    # a string is matched first, so that https:// inside one is no comment
    text=re.sub(STRING+r'|//[^\n]*|/\*.*?\*/',lambda m:m[0] if m[0][0]=='"' else ' ',text,flags=re.S)
    text=re.sub(STRING+r'|,(?=\s*[\]}])',lambda m:m[0] if m[0][0]=='"' else '',text,flags=re.S)
    return json.loads(text)
