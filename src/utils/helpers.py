import os
from urllib.parse import urlparse

def extract_filename(url):
    filename = os.path.basename(urlparse(url).path)
    return filename if filename else 'download'
