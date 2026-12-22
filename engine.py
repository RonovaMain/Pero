import ctypes as C, random, threading
from ctypes import wintypes as W
from PyQt6.QtCore import QThread, pyqtSignal

u32 = C.WinDLL("user32", use_last_error=True)
u32.GetForegroundWindow.restype = W.HWND
PTR = C.c_size_t

class KI(C.Structure):
    _fields_ = [("vk", W.WORD), ("scan", W.WORD), ("flags", W.DWORD), ("time", W.DWORD), ("extra", PTR)]
class MI(C.Structure):
    _fields_ = [("dx", W.LONG), ("dy", W.LONG), ("data", W.DWORD), ("flags", W.DWORD), ("time", W.DWORD), ("extra", PTR)]
class U(C.Union):
    _fields_ = [("ki", KI), ("mi", MI)]
class INPUT(C.Structure):
    _fields_ = [("type", W.DWORD), ("u", U)]

ENTER, TAB, SHIFT, BACK, ESC, HOME = 0x0D, 0x09, 0x10, 0x08, 0x1B, 0x24

def pressed(vk):
    return bool(u32.GetAsyncKeyState(vk) & 0x8000)

def send(vk=0, scan=0, flags=0):
    item = INPUT(1, U(ki=KI(vk, scan, flags, 0, 0)))
    if u32.SendInput(1, C.byref(item), C.sizeof(INPUT)) != 1:
        raise OSError("Windows заблокировала ввод. Если окно запущено от администратора, запустите Pero так же.")

def key(vk):
    ext = 1 if vk == HOME else 0
    send(vk, u32.MapVirtualKeyW(vk, 0), ext)
    send(vk, u32.MapVirtualKeyW(vk, 0), ext | 2)

def char(ch):
    raw = ch.encode("utf-16-le", "surrogatepass")
    for i in range(0, len(raw), 2):
        code = int.from_bytes(raw[i:i + 2], "little")
        send(0, code, 4)
        send(0, code, 6)

def shift_home():
    send(SHIFT)
    try:
        key(HOME); key(HOME)
    finally:
        send(SHIFT, 0, 2)

class Typer(QThread):
    progress = pyqtSignal(int)
    status = pyqtSignal(str)

    def __init__(self, text, cpm, spread, delay, code_mode):
        super().__init__()
        self.text = text.replace("\r\n", "\n")
        self.cpm, self.spread, self.delay, self.code_mode = cpm, spread / 100, delay, code_mode
        self.stop = threading.Event()
        self.paused = False

    def run(self):
        try:
            for s in range(self.delay, 0, -1):
                self.status.emit(f"Кликните в нужное поле… {s}")
                if self.stop.wait(1):
                    return self.status.emit("Остановлено")
            target, tempo = u32.GetForegroundWindow(), 1.0
            for i, ch in enumerate(self.text):
                if u32.GetForegroundWindow() != target and not self.paused:
                    self.paused = True
                    self.status.emit("Окно сменилось: пауза. Вернитесь в поле и нажмите F8")
                while (self.paused or any(map(pressed, (0x11, 0x12, 0x5B)))) and not self.stop.is_set():
                    self.stop.wait(0.05)
                    if not self.paused:
                        continue
                    target = None
                if self.stop.is_set():
                    return self.status.emit("Остановлено")
                if target is None:
                    target = u32.GetForegroundWindow()
                self.status.emit("Печатаю… F8 пауза, F9 стоп")
                self.type_one(ch)
                self.progress.emit(i + 1)
                # темп плавно «гуляет», плюс разброс на каждый символ
                s = self.spread
                tempo = min(1 + s, max(1 - s * 0.7, tempo + random.uniform(-s, s) * 0.15))
                pause = 60 / self.cpm * tempo * random.uniform(1 - s * 0.6, 1 + s * 0.6)
                if s:
                    if ch in ".,;:!?":
                        pause *= random.uniform(1.3, 1 + 3 * s)
                    elif ch == "\n":
                        pause += random.uniform(0.1, 1.2) * s
                    elif ch == " " and random.random() < 0.03:
                        pause += random.uniform(0.3, 1.5) * s
                self.stop.wait(pause)
            self.status.emit("Готово")
        except OSError as e:
            self.status.emit(str(e))

    def type_one(self, ch):
        if ch == "\n":
            if self.code_mode:
                key(ESC)          # закрыть подсказки автодополнения
            key(ENTER)
            if self.code_mode:    # убрать авто-отступ редактора
                self.stop.wait(0.08)
                char("x")
                shift_home()
                key(BACK)
        elif ch == "\t":
            key(TAB)
        else:
            char(ch)
