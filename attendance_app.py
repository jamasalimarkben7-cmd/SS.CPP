import os
import sys
import sqlite3

os.environ["QT_LOGGING_RULES"] = "qt.qpa.fonts=false"

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QTextEdit, QGroupBox, QComboBox,
    QFrame
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont


class AttendanceApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.db = None
        self.initDatabase()
        self.initUI()

    def initDatabase(self):
        self.db = sqlite3.connect("attendance.db")
        cursor = self.db.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                status TEXT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        self.db.commit()

    def initUI(self):
        self.setWindowTitle("Attendance Management System")
        self.setGeometry(100, 100, 700, 650)

        centralWidget = QWidget(self)
        self.setCentralWidget(centralWidget)
        mainLayout = QVBoxLayout(centralWidget)

        titleLabel = QLabel("Attendance Management System")
        titleFont = QFont("Arial", 16, QFont.Bold)
        titleLabel.setFont(titleFont)
        titleLabel.setAlignment(Qt.AlignCenter)
        mainLayout.addWidget(titleLabel)

        line1 = QFrame()
        line1.setFrameShape(QFrame.HLine)
        mainLayout.addWidget(line1)

        markGroup = QGroupBox("Mark Attendance")
        markLayout = QVBoxLayout()

        idLayout = QHBoxLayout()
        idLayout.addWidget(QLabel("Student ID:"))
        self.inputStudentID = QLineEdit()
        self.inputStudentID.setMaximumWidth(200)
        idLayout.addWidget(self.inputStudentID)
        idLayout.addStretch()
        markLayout.addLayout(idLayout)

        nameLayout = QHBoxLayout()
        nameLayout.addWidget(QLabel("Student Name:"))
        self.inputStudentName = QLineEdit()
        self.inputStudentName.setMaximumWidth(200)
        nameLayout.addWidget(self.inputStudentName)
        nameLayout.addStretch()
        markLayout.addLayout(nameLayout)

        statusLayout = QHBoxLayout()
        statusLayout.addWidget(QLabel("Status:"))
        self.statusCombo = QComboBox()
        self.statusCombo.addItems(["Present", "Absent"])
        self.statusCombo.setMaximumWidth(200)
        statusLayout.addWidget(self.statusCombo)
        statusLayout.addStretch()
        markLayout.addLayout(statusLayout)

        buttonLayout = QHBoxLayout()
        btnMark = QPushButton("Mark Attendance")
        btnClear = QPushButton("Clear")
        buttonLayout.addWidget(btnMark)
        buttonLayout.addWidget(btnClear)
        buttonLayout.addStretch()
        markLayout.addLayout(buttonLayout)

        markGroup.setLayout(markLayout)
        mainLayout.addWidget(markGroup)

        searchGroup = QGroupBox("Search Attendance")
        searchLayout = QHBoxLayout()
        searchLayout.addWidget(QLabel("Search by ID:"))
        self.inputSearchID = QLineEdit()
        self.inputSearchID.setMaximumWidth(200)
        searchLayout.addWidget(self.inputSearchID)
        btnSearch = QPushButton("Search")
        searchLayout.addWidget(btnSearch)
        searchLayout.addStretch()
        searchGroup.setLayout(searchLayout)
        mainLayout.addWidget(searchGroup)

        line2 = QFrame()
        line2.setFrameShape(QFrame.HLine)
        mainLayout.addWidget(line2)

        mainLayout.addWidget(QLabel("Attendance Records:"))
        self.outputText = QTextEdit()
        self.outputText.setReadOnly(True)
        mainLayout.addWidget(self.outputText)

        btnViewAll = QPushButton("View All Records")
        mainLayout.addWidget(btnViewAll)

        btnMark.clicked.connect(self.onMarkAttendance)
        btnClear.clicked.connect(self.onClear)
        btnSearch.clicked.connect(self.onSearch)
        btnViewAll.clicked.connect(self.onViewAll)

    def onMarkAttendance(self):
        studentID = self.inputStudentID.text()
        studentName = self.inputStudentName.text()
        status = self.statusCombo.currentText()

        if not studentID or not studentName:
            self.outputText.append("Error: Please enter Student ID and Name.")
            return

        if not self.db:
            self.outputText.append("Error: Database is not connected.")
            return

        try:
            cursor = self.db.cursor()
            cursor.execute(
                "INSERT OR REPLACE INTO attendance (id, name, status) VALUES (?, ?, ?)",
                (studentID, studentName, status)
            )
            self.db.commit()
            self.outputText.append(f"✓ Attendance marked for {studentName} ({studentID}) - {status}")
            self.inputStudentID.clear()
            self.inputStudentName.clear()
            self.statusCombo.setCurrentIndex(0)
        except Exception as e:
            self.outputText.append(f"Error: Failed to save attendance record ({e}).")

    def onClear(self):
        self.inputStudentID.clear()
        self.inputStudentName.clear()
        self.statusCombo.setCurrentIndex(0)

    def onSearch(self):
        searchID = self.inputSearchID.text()
        if not searchID:
            self.outputText.append("Error: Please enter a Student ID to search.")
            return

        if not self.db:
            self.outputText.append("Error: Database is not connected.")
            return

        try:
            cursor = self.db.cursor()
            cursor.execute("SELECT name, status FROM attendance WHERE id = ?", (searchID,))
            row = cursor.fetchone()

            if row:
                name, status = row
                self.outputText.append("\n--- Search Result ---")
                self.outputText.append(f"Student ID: {searchID}")
                self.outputText.append(f"Name: {name}")
                self.outputText.append(f"Status: {status}")
                self.outputText.append("-------------------\n")
            else:
                self.outputText.append(f"No record found for Student ID: {searchID}")
        except Exception as e:
            self.outputText.append(f"Error searching records ({e}).")

    def onViewAll(self):
        if not self.db:
            self.outputText.append("Error: Database is not connected.")
            return

        try:
            cursor = self.db.cursor()
            cursor.execute("SELECT id, name, status FROM attendance ORDER BY timestamp DESC")
            records = cursor.fetchall()

            if not records:
                self.outputText.setText("No attendance records yet.")
                return

            self.outputText.clear()
            self.outputText.append("=========== ALL ATTENDANCE RECORDS ===========")
            self.outputText.append("")

            for i, (student_id, name, status) in enumerate(records, 1):
                self.outputText.append(f"{i}. ID: {student_id} | Name: {name} | Status: {status}")

            self.outputText.append("")
            self.outputText.append("==============================================")
            self.outputText.append(f"Total Records: {len(records)}")
        except Exception as e:
            self.outputText.append(f"Error retrieving records ({e}).")

    def closeEvent(self, event):
        if self.db:
            self.db.close()
        super().closeEvent(event)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = AttendanceApp()
    window.show()
    sys.exit(app.exec_())