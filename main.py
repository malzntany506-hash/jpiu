import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QLineEdit, QPushButton, 
                             QMessageBox, QStackedWidget, QTableWidget, 
                             QTableWidgetItem, QFileDialog, QHeaderView,
                             QDialog, QFormLayout, QTextEdit, QComboBox)
from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QDesktopServices
from database import (login_user, add_document, get_all_documents, 
                      search_documents, init_db, delete_document)

# Modern QSS Stylesheet
STYLESHEET = """
QMainWindow, QWidget {
    background-color: #f8f9fa;
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
}

#LoginCard {
    background-color: white;
    border-radius: 15px;
    border: 1px solid #e0e0e0;
}

#LoginTitle {
    color: #2c3e50;
    font-size: 28px;
    font-weight: bold;
    margin-bottom: 10px;
}

QLineEdit {
    padding: 12px;
    border: 2px solid #e0e0e0;
    border-radius: 8px;
    background-color: #ffffff;
    font-size: 14px;
    color: #2c3e50;
}

QLineEdit:focus {
    border: 2px solid #3498db;
    background-color: #fcfcfc;
}

QPushButton {
    padding: 12px;
    border-radius: 8px;
    font-weight: bold;
    font-size: 14px;
}

#PrimaryButton {
    background-color: #3498db;
    color: white;
    border: none;
}

#PrimaryButton:hover {
    background-color: #2980b9;
}

#SuccessButton {
    background-color: #27ae60;
    color: white;
    border: none;
}

#SuccessButton:hover {
    background-color: #219150;
}

#DangerButton {
    background-color: #e74c3c;
    color: white;
    border: none;
}

#DangerButton:hover {
    background-color: #c0392b;
}

QTableWidget {
    background-color: white;
    border-radius: 10px;
    gridline-color: #f1f2f6;
    border: 1px solid #e0e0e0;
    outline: none;
}

QHeaderView::section {
    background-color: #f8f9fa;
    padding: 12px;
    border: none;
    border-bottom: 2px solid #e0e0e0;
    font-weight: bold;
    color: #7f8c8d;
}

QTableWidget::item {
    padding: 10px;
    border-bottom: 1px solid #f1f2f6;
}

QTableWidget::item:selected {
    background-color: #e3f2fd;
    color: #2980b9;
}

#HeaderBar {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #2c3e50, stop:1 #34495e);
    color: white;
    padding: 20px;
    border-bottom-left-radius: 0px;
    border-bottom-right-radius: 0px;
}

#Sidebar {
    background-color: #ffffff;
    border-right: 1px solid #e0e0e0;
}
"""

class AddDocumentDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("إضافة وثيقة جديدة")
        self.setFixedWidth(500)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        title_label = QLabel("بيانات الوثيقة الجديدة")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #2c3e50;")
        layout.addWidget(title_label)

        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("مثلاً: عقد توريد 2024")
        
        self.category_input = QComboBox()
        self.category_input.addItems(["إداري", "مالي", "قانوني", "تقني", "أخرى"])
        self.category_input.setStyleSheet("padding: 10px; border: 2px solid #e0e0e0; border-radius: 8px;")
        
        self.desc_input = QTextEdit()
        self.desc_input.setPlaceholderText("وصف مختصر للوثيقة...")
        self.desc_input.setMaximumHeight(80)
        self.desc_input.setStyleSheet("padding: 10px; border: 2px solid #e0e0e0; border-radius: 8px;")
        
        self.file_path_label = QLabel("لم يتم اختيار ملف بعد")
        self.file_path_label.setStyleSheet("color: #7f8c8d; font-style: italic;")
        self.file_path = ""
        
        select_file_btn = QPushButton("📂 اختيار الملف")
        select_file_btn.setObjectName("PrimaryButton")
        select_file_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        select_file_btn.clicked.connect(self.select_file)
        
        form_layout.addRow("العنوان:", self.title_input)
        form_layout.addRow("التصنيف:", self.category_input)
        form_layout.addRow("الوصف:", self.desc_input)
        form_layout.addRow("الملف:", select_file_btn)
        form_layout.addRow("", self.file_path_label)
        
        layout.addLayout(form_layout)

        buttons_layout = QHBoxLayout()
        save_btn = QPushButton("حفظ الوثيقة")
        save_btn.setObjectName("SuccessButton")
        save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        save_btn.clicked.connect(self.accept)
        
        cancel_btn = QPushButton("إلغاء")
        cancel_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        cancel_btn.clicked.connect(self.reject)
        
        buttons_layout.addWidget(save_btn)
        buttons_layout.addWidget(cancel_btn)
        
        layout.addLayout(buttons_layout)

    def select_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "اختر ملفاً")
        if file_path:
            self.file_path = file_path
            self.file_path_label.setText(os.path.basename(file_path))
            if not self.title_input.text():
                self.title_input.setText(os.path.basename(file_path))

    def get_data(self):
        return {
            "title": self.title_input.text(),
            "category": self.category_input.currentText(),
            "description": self.desc_input.toPlainText(),
            "file_path": self.file_path
        }

class LoginWindow(QWidget):
    def __init__(self, switch_to_main):
        super().__init__()
        self.switch_to_main = switch_to_main
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("تسجيل الدخول - منظومة الأرشفة")
        self.setFixedSize(900, 600)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)

        # Main Layout (Horizontal to split image/form)
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Left side: Decorative/Brand
        brand_side = QWidget()
        brand_side.setObjectName("HeaderBar")
        brand_layout = QVBoxLayout(brand_side)
        brand_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        logo_label = QLabel("📂")
        logo_label.setStyleSheet("font-size: 80px; background: transparent; color: white;")
        brand_layout.addWidget(logo_label)
        
        brand_title = QLabel("الأرشيف الذكي")
        brand_title.setStyleSheet("font-size: 32px; font-weight: bold; color: white; background: transparent;")
        brand_layout.addWidget(brand_title)
        
        brand_subtitle = QLabel("نظام إدارة وأرشفة الوثائق الإلكترونية")
        brand_subtitle.setStyleSheet("font-size: 16px; color: #bdc3c7; background: transparent;")
        brand_layout.addWidget(brand_subtitle)
        
        main_layout.addWidget(brand_side, 1)

        # Right side: Login Form
        form_side = QWidget()
        form_layout = QVBoxLayout(form_side)
        form_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        card = QWidget()
        card.setObjectName("LoginCard")
        card.setFixedWidth(350)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(30, 40, 30, 40)
        card_layout.setSpacing(15)

        title = QLabel("مرحباً بك")
        title.setObjectName("LoginTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(title)

        subtitle = QLabel("يرجى تسجيل الدخول للمتابعة")
        subtitle.setStyleSheet("color: #7f8c8d; margin-bottom: 10px;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(subtitle)

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("اسم المستخدم")
        card_layout.addWidget(self.username_input)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("كلمة المرور")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        card_layout.addWidget(self.password_input)

        login_btn = QPushButton("تسجيل الدخول")
        login_btn.setObjectName("PrimaryButton")
        login_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        login_btn.clicked.connect(self.handle_login)
        card_layout.addWidget(login_btn)

        form_layout.addWidget(card)
        main_layout.addWidget(form_side, 1)

    def handle_login(self):
        username = self.username_input.text()
        password = self.password_input.text()

        user = login_user(username, password)
        if user:
            self.switch_to_main()
        else:
            QMessageBox.warning(self, "خطأ", "اسم المستخدم أو كلمة المرور غير صحيحة")

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("منظومة الأرشفة الإلكترونية الذكية")
        self.resize(1100, 750)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)

        # Central Widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Header Bar
        header = QWidget()
        header.setObjectName("HeaderBar")
        header.setFixedHeight(80)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(30, 0, 30, 0)

        title_layout = QVBoxLayout()
        header_title = QLabel("إدارة الأرشيف الإلكتروني")
        header_title.setStyleSheet("font-size: 22px; font-weight: bold; background: transparent; color: white;")
        title_layout.addWidget(header_title)
        
        header_subtitle = QLabel("لوحة التحكم الإدارية")
        header_subtitle.setStyleSheet("font-size: 13px; background: transparent; color: #bdc3c7;")
        title_layout.addWidget(header_subtitle)
        header_layout.addLayout(title_layout)

        header_layout.addStretch()
        
        user_info = QLabel("المسؤول: admin 👤")
        user_info.setStyleSheet("background: rgba(255,255,255,0.1); padding: 8px 15px; border-radius: 20px; color: white;")
        header_layout.addWidget(user_info)
        
        main_layout.addWidget(header)

        # Content Area
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(30, 30, 30, 30)
        content_layout.setSpacing(20)

        # Actions Bar
        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(15)
        
        search_container = QWidget()
        search_layout = QHBoxLayout(search_container)
        search_layout.setContentsMargins(0, 0, 0, 0)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 بحث في الأرشيف (العنوان، التصنيف، الوصف)...")
        self.search_input.setFixedWidth(400)
        self.search_input.textChanged.connect(self.load_data)
        search_layout.addWidget(self.search_input)
        actions_layout.addWidget(search_container)

        actions_layout.addStretch()

        add_btn = QPushButton("➕ إضافة وثيقة")
        add_btn.setObjectName("SuccessButton")
        add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        add_btn.setFixedWidth(150)
        add_btn.clicked.connect(self.show_add_dialog)
        actions_layout.addWidget(add_btn)

        delete_btn = QPushButton("🗑️ حذف المحددة")
        delete_btn.setObjectName("DangerButton")
        delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        delete_btn.setFixedWidth(150)
        delete_btn.clicked.connect(self.delete_selected)
        actions_layout.addWidget(delete_btn)
        
        content_layout.addLayout(actions_layout)

        # Table Container
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["المعرف", "عنوان الوثيقة", "التصنيف", "تاريخ الأرشفة", "مسار الملف"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setShowGrid(False)
        self.table.setAlternatingRowColors(True)
        self.table.doubleClicked.connect(self.open_file)
        
        content_layout.addWidget(self.table)
        main_layout.addWidget(content_widget)

        self.load_data()

    def load_data(self):
        query = self.search_input.text()
        if query:
            docs = search_documents(query)
        else:
            docs = get_all_documents()
        
        self.table.setRowCount(0)
        for row_number, row_data in enumerate(docs):
            self.table.insertRow(row_number)
            # Row data: (id, title, category, file_path, upload_date, description)
            self.table.setItem(row_number, 0, QTableWidgetItem(str(row_data[0])))
            self.table.setItem(row_number, 1, QTableWidgetItem(row_data[1]))
            self.table.setItem(row_number, 2, QTableWidgetItem(row_data[2]))
            self.table.setItem(row_number, 3, QTableWidgetItem(row_data[4]))
            self.table.setItem(row_number, 4, QTableWidgetItem(row_data[3]))

    def show_add_dialog(self):
        dialog = AddDocumentDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            if data["file_path"] and data["title"]:
                add_document(data["title"], data["category"], data["file_path"], data["description"])
                self.load_data()
                QMessageBox.information(self, "نجاح", "تمت أرشفة الملف بنجاح")
            else:
                QMessageBox.warning(self, "تنبيه", "يرجى تعبئة جميع الحقول المطلوبة")

    def open_file(self):
        selected_row = self.table.currentRow()
        if selected_row >= 0:
            file_path = self.table.item(selected_row, 4).text()
            if os.path.exists(file_path):
                QDesktopServices.openUrl(QUrl.fromLocalFile(file_path))
            else:
                QMessageBox.critical(self, "خطأ", "لم يتم العثور على الملف في المسار المحدد")

    def delete_selected(self):
        selected_row = self.table.currentRow()
        if selected_row >= 0:
            doc_id = self.table.item(selected_row, 0).text()
            confirm = QMessageBox.question(self, "تأكيد الحذف", "هل أنت متأكد من حذف هذه الوثيقة؟",
                                         QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if confirm == QMessageBox.StandardButton.Yes:
                delete_document(doc_id)
                self.load_data()
                QMessageBox.information(self, "نجاح", "تم حذف الوثيقة بنجاح")
        else:
            QMessageBox.warning(self, "تنبيه", "يرجى تحديد وثيقة لحذفها")

class AppController:
    def __init__(self):
        self.stacked_widget = QStackedWidget()
        self.stacked_widget.setStyleSheet(STYLESHEET)
        
        self.login_window = LoginWindow(self.show_main)
        self.main_window = MainWindow()
        
        self.stacked_widget.addWidget(self.login_window)
        self.stacked_widget.addWidget(self.main_window)
        
        self.stacked_widget.setCurrentWidget(self.login_window)
        self.stacked_widget.show()

    def show_main(self):
        self.stacked_widget.setCurrentWidget(self.main_window)

if __name__ == "__main__":
    init_db() # Ensure DB is ready
    import os
    app = QApplication(sys.argv)
    controller = AppController()
    sys.exit(app.exec())
