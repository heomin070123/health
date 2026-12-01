import tkinter as tk
from tkinter import messagebox
import os

from modules.health_db import HealthDBManager
from modules.health_logic import HealthManager
from modules.health_gui import BmiApp


def main():

    root = tk.Tk()

    # 1. 첫 번째 파일의 데이터 관리자 생성
    db = HealthDBManager(data_dir="data")

    # 2. 두 번째 파일의 건강정보 관리자 생성
    manager = HealthManager()

    # 3. 기존 JSON 데이터 확인
    json_path = os.path.join(
        db.data_dir,
        "health_data.json"
    )

    if os.path.exists(json_path):

        try:

            records = db.load_json()

            # 4. GUI를 통해 두 데이터 구조 연결
            app = BmiApp(root, db, manager)

            app.load_records_to_manager(records)
            app.refresh_table()

        except Exception as e:

            messagebox.showerror(
                "데이터 불러오기 오류",
                str(e),
                parent=root
            )

            app = BmiApp(root, db, manager)

    else:

        # 저장된 데이터가 없으면 빈 프로그램으로 시작
        app = BmiApp(root, db, manager)

    root.mainloop()


if __name__ == "__main__":
    main()

