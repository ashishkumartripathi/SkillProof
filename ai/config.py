import os


# ============================================================
# AI MODEL CONFIGURATION
# ============================================================

AI_BASE_URL = os.getenv(
    "SKILLPROOF_AI_BASE_URL",
    "http://localhost:1234/v1",
)

AI_MODEL_NAME = os.getenv(
    "SKILLPROOF_AI_MODEL",
    "google/gemma-4-12b-qat",
)

AI_API_KEY = os.getenv(
    "SKILLPROOF_AI_API_KEY",
    "lm-studio",
)


# ============================================================
# MODEL BEHAVIOUR
# ============================================================

AI_TEMPERATURE = float(
    os.getenv(
        "SKILLPROOF_AI_TEMPERATURE",
        "0",
    )
)


# ============================================================
# VERSIONING
# ============================================================

AI_MODEL_VERSION = os.getenv(
    "SKILLPROOF_AI_MODEL_VERSION",
    "ai-matcher-v1",
)