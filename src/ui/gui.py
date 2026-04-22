import tkinter as tk
from tkinter import ttk, messagebox
import threading

from src.core.download_manager import DownloadManager

class DownloadManagerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Simple Download Manager")
        self.root.geometry("800x600")
        
        self.dm = DownloadManager()
        self.setup_ui()
        self.refresh_ui()
    
    def setup_ui(self):
        frame = ttk.Frame(self.root, padding=10)
        frame.pack(fill='x')
        
        ttk.Label(frame, text="URL:").pack(side='left')
        self.url_entry = ttk.Entry(frame, width=60)
        self.url_entry.pack(side='left', padx=5, fill='x', expand=True)
        ttk.Button(frame, text="Add Download", 
                   command=self.add_download).pack(side='left')
        
        columns = ('ID', 'Filename', 'Progress', 'Speed', 'Status')
        self.tree = ttk.Treeview(self.root, columns=columns, show='headings')
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120)
        self.tree.pack(fill='both', expand=True, padx=10, pady=10)
        
        btn_frame = ttk.Frame(self.root, padding=10)
        btn_frame.pack(fill='x')
        
        ttk.Button(btn_frame, text="Pause", 
                   command=self.pause_download).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Resume", 
                   command=self.resume_download).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Cancel", 
                   command=self.cancel_download).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="History", 
                   command=self.show_history).pack(side='left', padx=5)
        
        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(self.root, textvariable=self.status_var).pack(pady=5)
    
    def refresh_ui(self):
        for item in self.tree.get_children():
            values = self.tree.item(item, 'values')
            download_id = int(values[0])
            history = self.dm.get_history()
            for row in history:
                if row[0] == download_id:
                    self.tree.item(item, values=(
                        row[0], row[2], f"{row[5]:.1f}%", 
                        f"{row[6]:.1f} B/s", row[4]
                    ))
        self.root.after(1000, self.refresh_ui)
    
    def add_download(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("Error", "Please enter a URL")
            return
        
        def download_task():
            try:
                download_id, filename, total_size = self.dm.add_download(url)
                
                self.root.after(0, lambda: self.tree.insert(
                    '', 'end', iid=str(download_id),
                    values=(download_id, filename, "0%", "0 B/s", "Starting")
                ))
                
                self.dm.start_download(download_id, url, filename, total_size)
                
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", str(e)))
        
        threading.Thread(target=download_task, daemon=True).start()
        self.url_entry.delete(0, 'end')
    
    def pause_download(self):
        selected = self.tree.selection()
        if selected:
            download_id = int(selected[0])
            self.dm.pause_download(download_id)
            self.status_var.set(f"Paused download {download_id}")
    
    def resume_download(self):
        selected = self.tree.selection()
        if selected:
            download_id = int(selected[0])
            self.dm.resume_download(download_id)
            self.status_var.set(f"Resumed download {download_id}")
    
    def cancel_download(self):
        selected = self.tree.selection()
        if selected:
            download_id = int(selected[0])
            self.dm.cancel_download(download_id)
            self.status_var.set(f"Cancelled download {download_id}")
    
    def show_history(self):
        history = self.dm.get_history()
        win = tk.Toplevel(self.root)
        win.title("Download History")
        win.geometry("700x400")
        
        cols = ('ID', 'URL', 'File', 'Size', 'Status', 'Progress', 'Created')
        tree = ttk.Treeview(win, columns=cols, show='headings')
        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, width=90)
        tree.pack(fill='both', expand=True, padx=10, pady=10)
        
        for row in history:
            tree.insert('', 'end', values=(
                row[0], row[1][:30], row[2], row[3], 
                row[4], f"{row[5]:.1f}%", row[8]
            ))

def main():
    root = tk.Tk()
    app = DownloadManagerGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
