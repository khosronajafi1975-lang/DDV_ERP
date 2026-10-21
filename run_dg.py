# -*- coding: utf-8 -*-
"""راه‌انداز مستقل ماژول‌های DG.

    python run_dg.py --list
    python run_dg.py DG16

این تنها اسکریپت راه‌انداز ماژول است؛ جایگزین ۲۲ اسکریپت تکراری
``run_dg01.py`` ... ``run_dg21.py`` شد.
"""

from __future__ import annotations

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from src.module_runner import main

if __name__ == "__main__":
    sys.exit(main())
