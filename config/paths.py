# D:\DDV_ERP\config\paths.py - MODIFIED

import os
from pathlib import Path

class Paths:
    def __init__(self):
        self.root_dir: Path = Path(__file__).resolve().parent.parent.parent
        self.src_dir: Path = self.root_dir / "src"
        # توجه: این فرض می‌کند DDV_ERP ریشه پکیج Python است.
        self.config_dir: Path = self.root_dir / "DDV_ERP" / "config" 
        self.storage_dir: Path = self.root_dir / "storage"
        self.logs_dir: Path = self.storage_dir / "logs"
        self.temp_dir: Path = self.storage_dir / "temp"
        self.locales_dir: Path = self.src_dir / "assets" / "locales"
        
        # حذف شد: self.ensure_directories()
        
    # حذف شد: 
    # def ensure_directories(self) -> None:
    #     os.makedirs(self.storage_dir, exist_ok=True)
    #     os.makedirs(self.logs_dir, exist_ok=True)
    #     os.makedirs(self.temp_dir, exist_ok=True)

paths = Paths()
