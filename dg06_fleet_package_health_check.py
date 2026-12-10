#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
اسکریپت بررسی سلامت پکیج DG06 Fleet Management - نسخه نهایی
"""

import os
from pathlib import Path
from datetime import datetime

def check_dg06_health():
    root = r"D:\DDV_ERP"
    print(f"\n🔍 بررسی سلامت پکیج DG06 Fleet در مسیر: {root}\n")

    # فایل‌های جدید (نسخه به‌روز)
    new_files = [
        "dg06_fleet_management/models.py",
        "dg06_fleet_management/repository.py",
        "dg06_fleet_management/service.py",
        "dg06_fleet_management/viewmodel.py",
        "dg06_fleet_management/presentation/views/fleet_header.py",
        "dg06_fleet_management/presentation/views/fleet_list_view.py",
        "dg06_fleet_management/presentation/views/fleet_registration_form.py",
        "dg06_fleet_management/presentation/views/fleet_management_view.py",
        "dg06_fleet_management/presentation/views/dg06_dashboard_view.py",
    ]

    # فایل‌های قدیمی (باید حذف شده باشند)
    old_files = [
        "dg06_fleet_management/presentation/views/fleet_management_view.py.bak",
    ]

    print("=" * 95)
    print(f"{'فایل':<70} {'وضعیت':<12} {'آخرین تغییر'}")
    print("=" * 95)

    missing_new = 0
    for rel_path in new_files:
        full_path = os.path.join(root, rel_path)
        exists = os.path.exists(full_path)
        status = "✅ موجود" if exists else "❌ MISSING"
        if not exists:
            missing_new += 1
        mod_time = datetime.fromtimestamp(os.path.getmtime(full_path)).strftime("%Y-%m-%d %H:%M") if exists else "-"
        print(f"{rel_path:<70} {status:<12} {mod_time}")

    print("\n" + "=" * 95)
    if missing_new == 0:
        print("✅ تمام فایل‌های جدید DG06 موجود هستند.")
    else:
        print(f"⚠️ تعداد {missing_new} فایل جدید MISSING است.")

    # بررسی پوشه‌های ساخت
    print("\n" + "=" * 95)
    build_dirs = [
        "_build_dg06_fleet_complete",
        "dg06_fleet_complete_final",
    ]
    for d in build_dirs:
        full = os.path.join(root, d)
        if os.path.exists(full):
            count = len(list(Path(full).rglob("*.py")))
            print(f"✅ {d:<40} → {count} فایل پایتون")
        else:
            print(f"❌ {d:<40} → یافت نشد")

if __name__ == "__main__":
    check_dg06_health()
