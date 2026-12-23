import re

p = "backend/app/main.py"
s = open(p, encoding="utf-8").read()
s = re.sub(r"^<<<<<<< .*?\n(.*?)^=======\n.*?^>>>>>>> [^\n]*(?:\n|\Z)", r"\1", s, flags=re.M | re.S)
s = s.replace("from .rules import run_audit",
    "from .rules import run_audit\nfrom tts.router import router as tts_router\n"
    "from dotenv import load_dotenv\nload_dotenv()")
s = s.replace('version="2.0.0",\n)', 'version="2.0.0",\n)\napp.include_router(tts_router)')
s = s.replace('"gemini-2.5-flash"', '"gemini-3.8-flash"').replace("            temperature=0,\n", "")
open(p, "w", encoding="utf-8").write(s)