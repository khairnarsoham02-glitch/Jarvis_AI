from app.config import (
    APP_NAME,
    VERSION,
    DEBUG,
    WAKE_WORD,
    VOICE_RATE,
    VOICE_VOLUME
)


class Settings:

    def __init__(self):
        self.app_name = APP_NAME
        self.version = VERSION
        self.debug = DEBUG
        self.wake_word = WAKE_WORD
        self.voice_rate = VOICE_RATE
        self.voice_volume = VOICE_VOLUME


settings = Settings()