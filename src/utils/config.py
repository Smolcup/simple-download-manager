import os

class Config:
    SEGMENT_COUNT = 4
    CHUNK_SIZE = 8192
    MAX_RETRIES = 3
    RETRY_DELAY = 2
    DB_PATH = "downloads/sdm.db"
    DOWNLOAD_DIR = "downloads"
    
    @classmethod
    def ensure_dirs(cls):
        os.makedirs(cls.DOWNLOAD_DIR, exist_ok=True)
