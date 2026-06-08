import os
from dotenv import load_dotenv

# Ladda miljövariabler fran .env-filen
load_dotenv()

HF_TOKEN = os.getenv("HF_TOKEN", "")
MODEL_NAME = "HuggingFaceTB/SmolLM2-135M-Instruct"
