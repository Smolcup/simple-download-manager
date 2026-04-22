import requests
import threading
import time

class SegmentDownloader(threading.Thread):
    def __init__(self, url, start_byte, end_byte, segment_file, 
                 progress_callback, stop_event, pause_event, retry_count=3):
        super().__init__(daemon=True)
        self.url = url
        self.start_byte = start_byte
        self.end_byte = end_byte
        self.segment_file = segment_file
        self.progress_callback = progress_callback
        self.stop_event = stop_event
        self.pause_event = pause_event
        self.retry_count = retry_count
        self.downloaded = 0
        self.total = end_byte - start_byte + 1
    
    def run(self):
        headers = {'Range': f'bytes={self.start_byte}-{self.end_byte}'}
        
        for attempt in range(self.retry_count):
            try:
                response = requests.get(
                    self.url, headers=headers, stream=True, timeout=30
                )
                response.raise_for_status()
                
                with open(self.segment_file, 'ab') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        if self.stop_event.is_set():
                            return
                        
                        while self.pause_event.is_set():
                            time.sleep(0.2)
                            if self.stop_event.is_set():
                                return
                        
                        if chunk:
                            f.write(chunk)
                            self.downloaded += len(chunk)
                            self.progress_callback(len(chunk))
                
                return
            
            except Exception as e:
                if attempt == self.retry_count - 1:
                    raise e
                time.sleep(2 ** attempt)
