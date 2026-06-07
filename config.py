import os
import logging
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Configuration Variables
_mock_mode_str = os.getenv("MOCK_MODE", "True").strip().lower()
MOCK_MODE = _mock_mode_str in ("true", "1", "yes", "on")

# API Keys
APOLLO_API_KEY = os.getenv("APOLLO_API_KEY", "").strip()
PROSPEO_API_KEY = os.getenv("PROSPEO_API_KEY", "").strip()
BREVO_API_KEY = os.getenv("BREVO_API_KEY", "").strip()

# Brevo Config
BREVO_SENDER_EMAIL = os.getenv("BREVO_SENDER_EMAIL", "contact@saradhatech.xyz").strip()
BREVO_SENDER_NAME = os.getenv("BREVO_SENDER_NAME", "Saradha Tech").strip()

# Check if any key is missing and adjust mock mode dynamically if key is empty
# (to ensure the user gets a working demo if they run without filling .env)
if not MOCK_MODE:
    missing_keys = []
    if not APOLLO_API_KEY:
        missing_keys.append("APOLLO_API_KEY")
    if not PROSPEO_API_KEY:
        missing_keys.append("PROSPEO_API_KEY")
    if not BREVO_API_KEY:
        missing_keys.append("BREVO_API_KEY")

    if missing_keys:
        print(f"\n[!] Warning: Missing API keys: {', '.join(missing_keys)}. Defaulting to MOCK_MODE = True for safety.")
        MOCK_MODE = True

# API URL Base Endpoints (overridable via environment if needed)
APOLLO_API_URL = os.getenv("APOLLO_API_URL", "https://api.apollo.io/v1").strip()
PROSPEO_API_URL = os.getenv("PROSPEO_API_URL", "https://api.prospeo.io").strip()
BREVO_API_URL = os.getenv("BREVO_API_URL", "https://api.brevo.com/v3").strip()

# Logger setup
LOG_FILE = "outreach_pipeline.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] [%(name)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        # We don't stream everything to console to keep the interactive CLI extremely clean,
        # but we do keep it configured in file.
    ]
)

logger = logging.getLogger("OutreachPipeline")

def get_logger(name: str):
    """Returns a logger for a specific module."""
    return logging.getLogger(f"OutreachPipeline.{name}")

# Log initial configuration state
logger.info(f"Configuration loaded. MOCK_MODE={MOCK_MODE}")
if MOCK_MODE:
    logger.info("Application is running in MOCK (simulation) mode.")
else:
    logger.info("Application is running in LIVE mode using external APIs.")
