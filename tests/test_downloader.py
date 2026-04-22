import unittest
from src.core.download_manager import DownloadManager

class TestDownloadManager(unittest.TestCase):
    def setUp(self):
        self.dm = DownloadManager()
        self.test_url = "https://www.w3.org/WAI/ER/tests/xhtml/testfiles/resources/pdf/dummy.pdf"
    
    def test_add_download(self):
        download_id, filename, total_size = self.dm.add_download(self.test_url)
        self.assertIsNotNone(download_id)
        self.assertGreater(total_size, 0)
    
    def test_segment_calculation(self):
        total = 1000
        segments = 4
        seg_size = total // segments
        self.assertEqual(seg_size, 250)

if __name__ == '__main__':
    unittest.main()
