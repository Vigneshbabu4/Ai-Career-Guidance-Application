"""
AI Certificate Verification System
Secure Version (No hardcoded API keys)
"""

import os
import sys
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path
from datetime import datetime

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# ✅ Secure: Read from environment variables
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GROQ_API_KEY   = os.getenv("GROQ_API_KEY")

GROQ_MODEL = "llama3-70b-8192"

# ==============================
# Terminal Styling
# ==============================
class C:
    RESET = "\033[0m"
    GREEN = "\033[92m"
    RED = "\033[91m"
    YELLOW = "\033[93m"
    CYAN = "\033[96m"

def info(msg): print(f"{C.CYAN}[INFO]{C.RESET} {msg}")
def ok(msg): print(f"{C.GREEN}[OK]{C.RESET} {msg}")
def err(msg): print(f"{C.RED}[ERROR]{C.RESET} {msg}")

# ==============================
# STEP 1: Gemini OCR
# ==============================
def gemini_analyze_certificate(image_path):
    import google.generativeai as genai

    if not GEMINI_API_KEY:
        err("Missing GEMINI_API_KEY in .env")
        sys.exit(1)

    genai.configure(api_key=GEMINI_API_KEY)

    with open(image_path, "rb") as f:
        image_data = f.read()

    model = genai.GenerativeModel("gemini-1.5-flash")

    prompt = """
Extract all text and key details from this certificate.
Return JSON only with:
- certificate_holder_name
- issuing_organization
- issue_date
- certificate_id
"""

    response = model.generate_content([
        prompt,
        {"mime_type": "image/jpeg", "data": image_data}
    ])

    raw = response.text.strip()

    try:
        return json.loads(re.search(r'\{.*\}', raw, re.DOTALL).group())
    except:
        return {"raw_text": raw}


# ==============================
# STEP 2: Web Search
# ==============================
def search_organization(org):
    try:
        url = f"https://api.duckduckgo.com/?q={urllib.parse.quote(org)}&format=json"
        with urllib.request.urlopen(url) as r:
            data = json.loads(r.read().decode())

        return data.get("Abstract", "No info found")
    except:
        return "Search failed"


# ==============================
# STEP 3: Groq Verification
# ==============================
def groq_verify(data):
    if not GROQ_API_KEY:
        err("Missing GROQ_API_KEY in .env")
        sys.exit(1)

    payload = json.dumps({
        "model": GROQ_MODEL,
        "messages": [
            {"role": "user", "content": f"Verify this certificate data:\n{json.dumps(data)}"}
        ]
    }).encode()

    req = urllib.request.Request(
        "https://api.groq.com/openai/v1/chat/completions",
        data=payload,
        headers={
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }
    )

    with urllib.request.urlopen(req) as r:
        res = json.loads(r.read().decode())

    return res["choices"][0]["message"]["content"]


# ==============================
# MAIN FUNCTION
# ==============================
def verify(image_path):
    if not os.path.exists(image_path):
        err("File not found")
        sys.exit(1)

    info("Running OCR...")
    gemini_data = gemini_analyze_certificate(image_path)
    ok("OCR complete")

    info("Searching organization...")
    web_data = search_organization(gemini_data.get("issuing_organization", ""))
    ok("Search complete")

    info("Verifying with AI...")
    result = groq_verify(gemini_data)
    ok("Verification complete")

    print("\n========== RESULT ==========")
    print(result)

    # Save JSON
    output_file = Path(image_path).stem + "_report.json"
    with open(output_file, "w") as f:
        json.dump({
            "ocr": gemini_data,
            "web": web_data,
            "verification": result
        }, f, indent=2)

    ok(f"Saved report: {output_file}")


# ==============================
# ENTRY POINT
# ==============================
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python certificate_verifier.py <image>")
        sys.exit(0)

    verify(sys.argv[1])