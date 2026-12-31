
import os
for name in ("GROQ_API_KEY", "GOOGLE_API_KEY"):
    os.environ.setdefault(name, "not-used-by-tests")   # tests never call a provider