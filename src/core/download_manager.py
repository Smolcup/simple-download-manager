import os
import threading
import time
from urllib.parse import urlparse
import requests

from src.core.segment_downloader import SegmentDownloader
from src.core.file_assembler import FileAssembler
from src.utils.database import Database
from src.utils.config import Config

class DownloadManager:
    def __init__(self):
        self.db = Database(Config.DB_PATH)
        self.active_downloads = {}
        Config.ensure_dirs()
    
    def add_download(self, url):
        response = requests.head(url, allow_redirects=True, timeout=10)
        response.raise_for_status()
        
        total_size = int(response.headers.get('content-length', 0))
        filename = os.path.basename(urlparse(url).path) or 'download'
        
        download_id = self.db.add_download(url, filename, total_size, Config.SEGMENT_COUNT)
        return download_id, filename, total_size
    
    def start_download(self, download_id, url, filename, total_size):
        stop_event = threading.Event()
        pause_event = threading.Event()
        
        self.active_downloads[download_id] = {
            'stop_event': stop_event,
            'pause_event': pause_event,
            'paused': False,
            'threads': [],
            'downloaded': 0,
            'start_time': time.time()
        }
        
        segment_size = total_size // Config.SEGMENT_COUNT
        segment_files = []
        threads = []
        lock = threading.Lock()
        
        def progress_callback(bytes_downloaded):
            with lock:
                self.active_downloads[download_id]['downloaded'] += bytes_downloaded
        
        for i in range(Config.SEGMENT_COUNT):
            start = i * segment_size
            end = start + segment_size - 1 if i < Config.SEGMENT_COUNT - 1 else total_size - 1
            
            seg_file = os.path.join(Config.DOWNLOAD_DIR, f"{download_id}_seg_{i}.tmp")
            segment_files.append(seg_file)
            
            thread = SegmentDownloader(
                url, start, end, seg_file, progress_callback, stop_event, pause_event
            )
            threads.append(thread)
            thread.start()
        
        self.active_downloads[download_id]['threads'] = threads
        
        monitor_thread = threading.Thread(
            target=self._monitor_progress,
            args=(download_id, total_size, filename, segment_files),
            daemon=True
        )
        monitor_thread.start()
    
    def _monitor_progress(self, download_id, total_size, filename, segment_files):
        info = self.active_downloads[download_id]
        
        while any(t.is_alive() for t in info['threads']):
            if info['stop_event'].is_set():
                self.db.update_status(download_id, 'cancelled')
                if download_id in self.active_downloads:
                    del self.active_downloads[download_id]
                return
            
            if info['pause_event'].is_set():
                time.sleep(0.5)
                continue
            
            elapsed = time.time() - info['start_time']
            downloaded = info['downloaded']
            progress = (downloaded / total_size) * 100 if total_size > 0 else 0
            speed = downloaded / elapsed if elapsed > 0 else 0
            
            self.db.update_progress(download_id, progress, speed)
            time.sleep(0.5)
        
        if not info['stop_event'].is_set():
            output_path = os.path.join(Config.DOWNLOAD_DIR, filename)
            FileAssembler.assemble(segment_files, output_path)
            self.db.update_status(download_id, 'completed')
        
        if download_id in self.active_downloads:
            del self.active_downloads[download_id]
    
    def pause_download(self, download_id):
        if download_id in self.active_downloads:
            info = self.active_downloads[download_id]
            info['paused'] = True
            info['pause_event'].set()
            self.db.update_status(download_id, 'paused')
    
    def resume_download(self, download_id):
        if download_id in self.active_downloads:
            info = self.active_downloads[download_id]
            info['paused'] = False
            info['pause_event'].clear()
            self.db.update_status(download_id, 'downloading')
    
    def cancel_download(self, download_id):
        if download_id in self.active_downloads:
            info = self.active_downloads[download_id]
            info['stop_event'].set()
            info['pause_event'].clear()
            self.db.update_status(download_id, 'cancelled')
    
    def get_history(self):
        return self.db.get_history()
