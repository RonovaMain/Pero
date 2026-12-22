import os, sys
from PyQt6.QtCore import Qt, QTimer, QSettings
from PyQt6.QtGui import QIcon, QFont
from PyQt6.QtWidgets import *
from engine import Typer, pressed

VERSION = "0.1.0"

def resource(name):
    return os.path.join(getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__))), name)

def settings():
    base = os.path.dirname(sys.executable)
    if os.path.exists(os.path.join(base, "portable.flag")):
        return QSettings(os.path.join(base, "settings.ini"), QSettings.Format.IniFormat)
    return QSettings("Ronova", "Pero")

class Main(QWidget):
    def __init__(self):
        super().__init__()
        self.cfg, self.worker, self.keys = settings(), None, {}
        self.setWindowTitle("Pero")
        self.resize(640, 520)
        box = QVBoxLayout(self)
        self.text = QPlainTextEdit(placeholderText="Вставьте сюда текст или код…")
        self.text.setFont(QFont("Consolas", 11))
        self.text.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        box.addWidget(self.text)
        form = QFormLayout()
        def spin(name, label, lo, hi, default, suffix):
            w = QSpinBox(minimum=lo, maximum=hi, suffix=suffix)
            w.setValue(int(self.cfg.value(name, default)))
            form.addRow(label, w)
            return w
        self.cpm = spin("cpm", "Скорость", 30, 2000, 300, " зн/мин")
        self.spread = spin("spread", "Разброс скорости (0 = ровно)", 0, 90, 40, " %")
        self.delay = spin("delay", "Задержка перед стартом", 1, 30, 3, " с")
        self.code = QCheckBox("Редактор кода с авто-отступами")
        self.code.setChecked(self.cfg.value("code", "false") == "true")
        self.top = QCheckBox("Поверх всех окон")
        self.top.toggled.connect(self.on_top)
        form.addRow(self.code)
        form.addRow(self.top)
        box.addLayout(form)
        self.bar = QProgressBar()
        box.addWidget(self.bar)
        self.info = QLabel("F8 старт / пауза, F9 стоп")
        self.info.setWordWrap(True)
        box.addWidget(self.info)
        row = QHBoxLayout()
        for title, fn in (("Старт (F8)", self.toggle), ("Стоп (F9)", self.halt), ("О программе", self.about)):
            b = QPushButton(title)
            b.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            b.clicked.connect(fn)
            row.addWidget(b)
        box.addLayout(row)
        self.timer = QTimer(self, interval=30)
        self.timer.timeout.connect(self.poll)
        self.timer.start()

    def on_top(self, on):
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, on)
        self.show()

    def poll(self):
        for vk, fn in ((0x77, self.toggle), (0x78, self.halt)):
            down = pressed(vk)
            if down and not self.keys.get(vk):
                fn()
            self.keys[vk] = down

    def toggle(self):
        if self.worker and self.worker.isRunning():
            self.worker.paused = not self.worker.paused
            if self.worker.paused:
                self.info.setText("Пауза. F8 продолжить")
            return
        text = self.text.toPlainText()
        if not text:
            return self.info.setText("Сначала вставьте текст")
        self.bar.setRange(0, len(text))
        self.bar.setValue(0)
        self.worker = Typer(text, self.cpm.value(), self.spread.value(), self.delay.value(), self.code.isChecked())
        self.worker.progress.connect(self.bar.setValue)
        self.worker.status.connect(self.info.setText)
        self.worker.start()

    def halt(self):
        if self.worker:
            self.worker.stop.set()

    def about(self):
        m = QMessageBox(self)
        m.setWindowTitle("О программе")
        m.setTextFormat(Qt.TextFormat.RichText)
        m.setText(f"<b>Pero {VERSION}</b><br>Автор: Ronova<br>Лицензия: GPLv3<br><br>"
                  '<a href="https://github.com/RonovaMain">GitHub</a> · '
                  '<a href="https://boosty.to/ronovamain/donate">Поддержать проект</a>')
        m.exec()

    def closeEvent(self, e):
        self.halt()
        if self.worker:
            self.worker.wait(2000)
        for n in ("cpm", "spread", "delay"):
            self.cfg.setValue(n, getattr(self, n).value())
        self.cfg.setValue("code", "true" if self.code.isChecked() else "false")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setWindowIcon(QIcon(resource("icon.ico")))
    w = Main()
    w.show()
    sys.exit(app.exec())
