
import tkinter as tk
from tkinter import ttk, messagebox

from modules.health_db import HealthRecord as DBRecord
from modules.health_logic import HealthManager, HealthRecord as LogicRecord


class BmiApp:

    def __init__(self, root, db, manager):

        self.root = root
        self.db = db
        self.manager = manager

        # 두 데이터 모델 사이의 ID 및 추가 정보 연결
        self.metadata = {}

        self.selected_id = None

        self.root.title("BMI 건강정보 관리 시스템")
        self.root.geometry("1150x780")
        self.root.minsize(950, 650)

        self.create_widgets()

    # ==================================
    # 1. GUI 화면 구성
    # ==================================

    def create_widgets(self):

        title = ttk.Label(
            self.root,
            text="BMI 건강정보 관리 시스템",
            font=("맑은 고딕", 22, "bold")
        )

        title.pack(pady=15)

        # 입력 영역
        input_frame = ttk.LabelFrame(
            self.root,
            text="건강정보 입력",
            padding=15
        )

        input_frame.pack(
            fill="x",
            padx=20,
            pady=5
        )

        self.entries = {}

        fields = [
            ("이름", "name"),
            ("생년", "birth_year"),
            ("키 (cm)", "height"),
            ("몸무게 (kg)", "weight")
        ]

        for i, (label, key) in enumerate(fields):

            row = i // 2
            col = (i % 2) * 2

            ttk.Label(
                input_frame,
                text=label
            ).grid(
                row=row,
                column=col,
                padx=10,
                pady=8,
                sticky="w"
            )

            entry = ttk.Entry(
                input_frame,
                width=25
            )

            entry.grid(
                row=row,
                column=col + 1,
                padx=10,
                pady=8
            )

            self.entries[key] = entry

        # 성별
        ttk.Label(
            input_frame,
            text="성별"
        ).grid(
            row=2,
            column=0,
            padx=10,
            pady=8,
            sticky="w"
        )

        self.gender_var = tk.StringVar(value="남")

        self.gender_box = ttk.Combobox(
            input_frame,
            textvariable=self.gender_var,
            values=["남", "여"],
            state="readonly",
            width=22
        )

        self.gender_box.grid(
            row=2,
            column=1,
            padx=10,
            pady=8
        )

        # CRUD 버튼
        button_frame = ttk.Frame(input_frame)

        button_frame.grid(
            row=3,
            column=0,
            columnspan=4,
            pady=12
        )

        ttk.Button(
            button_frame,
            text="등록",
            command=self.add_record
        ).pack(side="left", padx=5)

        ttk.Button(
            button_frame,
            text="수정",
            command=self.update_record
        ).pack(side="left", padx=5)

        ttk.Button(
            button_frame,
            text="삭제",
            command=self.delete_record
        ).pack(side="left", padx=5)

        ttk.Button(
            button_frame,
            text="입력 초기화",
            command=self.clear_form
        ).pack(side="left", padx=5)

        # 검색 영역
        search_frame = ttk.LabelFrame(
            self.root,
            text="건강정보 검색",
            padding=10
        )

        search_frame.pack(
            fill="x",
            padx=20,
            pady=8
        )

        self.search_entry = ttk.Entry(
            search_frame,
            width=35
        )

        self.search_entry.pack(
            side="left",
            padx=5
        )

        ttk.Button(
            search_frame,
            text="검색",
            command=self.search_records
        ).pack(side="left", padx=5)

        ttk.Button(
            search_frame,
            text="전체 목록",
            command=self.refresh_table
        ).pack(side="left", padx=5)

        # 건강정보 목록
        table_frame = ttk.LabelFrame(
            self.root,
            text="건강정보 목록",
            padding=10
        )

        table_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=5
        )

        columns = (
            "id", "name", "birth_year", "gender",
            "height", "weight", "bmi", "status"
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse"
        )

        headings = {
            "id": "환자 ID",
            "name": "이름",
            "birth_year": "생년",
            "gender": "성별",
            "height": "키(cm)",
            "weight": "몸무게(kg)",
            "bmi": "BMI",
            "status": "비만도"
        }

        widths = {
            "id": 150,
            "name": 100,
            "birth_year": 80,
            "gender": 60,
            "height": 100,
            "weight": 110,
            "bmi": 90,
            "status": 170
        }

        for col in columns:

            self.tree.heading(
                col,
                text=headings[col]
            )

            self.tree.column(
                col,
                width=widths[col],
                anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(
            yscrollcommand=scrollbar.set
        )

        self.tree.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        self.tree.bind(
            "<<TreeviewSelect>>",
            self.select_record
        )

        # 파일 및 통계 영역
        bottom_frame = ttk.Frame(self.root)

        bottom_frame.pack(
            fill="x",
            padx=20,
            pady=12
        )

        ttk.Button(
            bottom_frame,
            text="통계 확인",
            command=self.show_statistics
        ).pack(side="left", padx=5)

        ttk.Label(
            bottom_frame,
            text="파일 형식:"
        ).pack(side="left", padx=5)

        self.format_var = tk.StringVar(value="json")

        ttk.Combobox(
            bottom_frame,
            textvariable=self.format_var,
            values=["json", "csv", "txt", "pkl"],
            state="readonly",
            width=10
        ).pack(side="left", padx=5)

        ttk.Button(
            bottom_frame,
            text="파일 저장",
            command=self.save_data
        ).pack(side="left", padx=5)

        ttk.Button(
            bottom_frame,
            text="파일 불러오기",
            command=self.load_data
        ).pack(side="left", padx=5)

        self.count_label = ttk.Label(
            bottom_frame,
            text="총 등록 인원: 0명",
            font=("맑은 고딕", 11, "bold")
        )

        self.count_label.pack(
            side="right",
            padx=10
        )

    # ==================================
    # 2. 데이터 모델 변환 및 연결
    # ==================================

    def sync_db(self):
        """
        두 번째 파일의 HealthRecord 데이터를
        첫 번째 파일의 HealthRecord 데이터로 변환
        """

        converted_records = []

        for record in self.manager.get_all_records():

            info = self.metadata[record.record_id]

            db_record = DBRecord(
                record_id=info["id"],
                name=record.name,
                birth_year=info["birth_year"],
                gender=info["gender"],
                height=record.height_cm,
                weight=record.weight_kg
            )

            converted_records.append(db_record)

        self.db.records = converted_records

    def load_records_to_manager(self, db_records):
        """
        첫 번째 파일에서 읽은 데이터를
        두 번째 파일의 HealthRecord로 변환
        """

        logic_records = []

        new_metadata = {}

        for index, record in enumerate(db_records, start=1):

            logic_record = LogicRecord(
                record_id=index,
                name=record.name,
                height_cm=record.height,
                weight_kg=record.weight
            )

            logic_records.append(logic_record)

            new_metadata[index] = {
                "id": record.id,
                "birth_year": record.birth_year,
                "gender": record.gender
            }

        self.manager.load_records(
            logic_records,
            replace=True
        )

        self.metadata = new_metadata

    # ==================================
    # 3. 입력값 검사
    # ==================================

    def validate_form(self):

        data = {
            key: entry.get().strip()
            for key, entry in self.entries.items()
        }

        try:

            if not data["name"]:
                raise ValueError("이름을 입력하세요.")

            if (
                len(data["birth_year"]) != 4
                or not data["birth_year"].isdigit()
            ):
                raise ValueError("생년은 4자리 숫자로 입력하세요.")

            birth_year = int(data["birth_year"])

            if birth_year <= 0:
                raise ValueError("올바른 생년을 입력하세요.")

            height = float(data["height"])
            weight = float(data["weight"])

            if height <= 0 or weight <= 0:
                raise ValueError("키와 몸무게는 0보다 커야 합니다.")

            return {
                "name": data["name"],
                "birth_year": birth_year,
                "gender": self.gender_var.get(),
                "height": height,
                "weight": weight
            }

        except ValueError as e:

            messagebox.showwarning(
                "입력 오류",
                str(e),
                parent=self.root
            )

            return None

    # ==================================
    # 4. CRUD 기능
    # ==================================

    def add_record(self):

        data = self.validate_form()

        if data is None:
            return

        try:

            # 두 번째 파일의 HealthManager 사용
            record = self.manager.add_record(
                name=data["name"],
                height_cm=data["height"],
                weight_kg=data["weight"]
            )

            # 첫 번째 파일에서 사용하는 ID 생성
            patient_id = self.db.generate_id()

            self.metadata[record.record_id] = {
                "id": patient_id,
                "birth_year": data["birth_year"],
                "gender": data["gender"]
            }

            # 첫 번째 파일의 DB에도 반영
            self.sync_db()

            self.refresh_table()
            self.clear_form()

            messagebox.showinfo(
                "등록 완료",
                f"건강정보가 등록되었습니다.\nID: {patient_id}",
                parent=self.root
            )

        except Exception as e:

            messagebox.showerror(
                "등록 오류",
                str(e),
                parent=self.root
            )

    def update_record(self):

        if self.selected_id is None:

            messagebox.showwarning(
                "선택 오류",
                "수정할 데이터를 선택하세요.",
                parent=self.root
            )

            return

        data = self.validate_form()

        if data is None:
            return

        try:

            record = self.manager.update_record(
                record_id=self.selected_id,
                name=data["name"],
                height_cm=data["height"],
                weight_kg=data["weight"]
            )

            if record is None:
                raise ValueError("데이터를 찾을 수 없습니다.")

            self.metadata[self.selected_id]["birth_year"] = (
                data["birth_year"]
            )

            self.metadata[self.selected_id]["gender"] = (
                data["gender"]
            )

            self.sync_db()

            self.refresh_table()
            self.clear_form()

            messagebox.showinfo(
                "수정 완료",
                "건강정보가 수정되었습니다.",
                parent=self.root
            )

        except Exception as e:

            messagebox.showerror(
                "수정 오류",
                str(e),
                parent=self.root
            )

    def delete_record(self):

        if self.selected_id is None:

            messagebox.showwarning(
                "선택 오류",
                "삭제할 데이터를 선택하세요.",
                parent=self.root
            )

            return

        answer = messagebox.askyesno(
            "삭제 확인",
            "선택한 건강정보를 삭제하시겠습니까?",
            parent=self.root
        )

        if not answer:
            return

        if self.manager.delete_record(self.selected_id):

            del self.metadata[self.selected_id]

            self.sync_db()

            self.refresh_table()
            self.clear_form()

            messagebox.showinfo(
                "삭제 완료",
                "건강정보가 삭제되었습니다.",
                parent=self.root
            )

    # ==================================
    # 5. 목록 표시 및 검색
    # ==================================

    def refresh_table(self):

        self.display_records(
            self.manager.get_all_records()
        )

    def display_records(self, records):

        for item in self.tree.get_children():
            self.tree.delete(item)

        for record in records:

            info = self.metadata[record.record_id]

            self.tree.insert(
                "",
                "end",
                iid=str(record.record_id),
                values=(
                    info["id"],
                    record.name,
                    info["birth_year"],
                    info["gender"],
                    record.height_cm,
                    record.weight_kg,
                    record.bmi,
                    record.bmi_status
                )
            )

        self.count_label.config(
            text=f"총 등록 인원: {len(records)}명"
        )

        self.selected_id = None

    def select_record(self, event):

        selected = self.tree.selection()

        if not selected:
            return

        self.selected_id = int(selected[0])

        record = self.manager.get_record_by_id(
            self.selected_id
        )

        info = self.metadata[self.selected_id]

        self.clear_entries()

        self.entries["name"].insert(0, record.name)

        self.entries["birth_year"].insert(
            0,
            str(info["birth_year"])
        )

        self.entries["height"].insert(
            0,
            str(record.height_cm)
        )

        self.entries["weight"].insert(
            0,
            str(record.weight_kg)
        )

        self.gender_var.set(info["gender"])

    def search_records(self):

        keyword = self.search_entry.get().strip()

        if not keyword:
            self.refresh_table()
            return

        # 두 번째 파일의 검색 기능 활용
        results = self.manager.search_records(keyword)

        # 첫 번째 파일의 P 형식 ID 검색도 지원
        for record in self.manager.get_all_records():

            info = self.metadata[record.record_id]

            if keyword.lower() in info["id"].lower():

                if record not in results:
                    results.append(record)

        self.display_records(results)

    # ==================================
    # 6. 입력 초기화
    # ==================================

    def clear_entries(self):

        for entry in self.entries.values():
            entry.delete(0, tk.END)

        self.gender_var.set("남")

    def clear_form(self):

        self.clear_entries()

        self.search_entry.delete(0, tk.END)

        self.selected_id = None

        for item in self.tree.selection():
            self.tree.selection_remove(item)

    # ==================================
    # 7. 통계 기능
    # ==================================

    def show_statistics(self):

        # 두 번째 파일의 통계 메서드 사용
        stats = self.manager.get_statistics()

        if stats["count"] == 0:

            messagebox.showinfo(
                "통계",
                "등록된 데이터가 없습니다.",
                parent=self.root
            )

            return

        def make_text(title, data, unit):

            return (
                f"[{title}]\n"
                f"평균: {data['mean']} {unit}\n"
                f"표준편차: {data['std']} {unit}\n"
                f"최솟값: {data['min']} {unit}\n"
                f"최댓값: {data['max']} {unit}\n\n"
            )

        result = (
            f"전체 등록 인원: {stats['count']}명\n\n"
            + make_text("몸무게 통계", stats["weight"], "kg")
            + make_text("키 통계", stats["height"], "cm")
            + make_text("BMI 통계", stats["bmi"], "")
        )

        messagebox.showinfo(
            "건강정보 통계",
            result,
            parent=self.root
        )

    # ==================================
    # 8. 파일 저장 및 불러오기
    # ==================================

    def save_data(self):

        file_format = self.format_var.get()

        try:

            self.sync_db()

            save_method = getattr(
                self.db,
                f"save_{file_format}"
            )

            success = save_method()

            if not success:
                raise RuntimeError("파일 저장에 실패했습니다.")

            messagebox.showinfo(
                "저장 완료",
                f"{file_format.upper()} 파일 저장 완료",
                parent=self.root
            )

        except Exception as e:

            messagebox.showerror(
                "저장 오류",
                str(e),
                parent=self.root
            )

    def load_data(self):

        file_format = self.format_var.get()

        try:

            load_method = getattr(
                self.db,
                f"load_{file_format}"
            )

            db_records = load_method()

            if not db_records and not messagebox.askyesno(
                "데이터 없음",
                "불러온 데이터가 없습니다. 현재 목록을 비울까요?",
                parent=self.root
            ):
                return

            # 첫 번째 파일의 데이터를 두 번째 파일 형식으로 변환
            self.load_records_to_manager(db_records)

            self.clear_form()
            self.refresh_table()

            messagebox.showinfo(
                "불러오기 완료",
                f"총 {len(db_records)}건을 불러왔습니다.",
                parent=self.root
            )

        except Exception as e:

            messagebox.showerror(
                "불러오기 오류",
                str(e),
                parent=self.root
            )

