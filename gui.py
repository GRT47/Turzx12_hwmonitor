"""패널 테마 프로그램 (GUI)"""
import ctypes
import ctypes.wintypes
import os
import sys
import threading
import winreg

from PySide6.QtCore import QObject, QPointF, QRectF, QSize, Qt, QTimer, Signal
from PySide6.QtGui import (QAction, QActionGroup, QColor, QFont, QFontMetrics, QIcon, QImage, QPainter, QPainterPath, QPalette, QPen, QPixmap,
                           QTransform)
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtWidgets import (QAbstractButton, QApplication, QButtonGroup, QCheckBox, QComboBox, QDoubleSpinBox, QFileDialog, QFrame, QGridLayout,
                               QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem, QMenu, QMessageBox, QPushButton, QScrollArea,
                               QSizePolicy, QStackedWidget, QSystemTrayIcon, QVBoxLayout, QWidget)

import blc
import kma
import settings
import updater
import version
from engine import Engine, _log

RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
KEY_PAGES = {"datago": "https://www.data.go.kr/data/15084084/openapi.do", "apihub": "https://apihub.kma.go.kr/"}
PHOTO_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif"}

# ---- 색과 글꼴 ----
C = {"bg": "#0d0f14", "rail": "#0a0c10", "surface": "#151821", "raised": "#1c202b", "hover": "#232837", "line": "#262b38", "line2": "#343a4b",
     "text": "#eceef5", "mute": "#8a91a6", "dim": "#5d6478", "accent": "#7c5cff", "accent2": "#4c8dff", "ok": "#2fd4a0", "warn": "#ffb547",
     "bad": "#ff4d6d", "off": "#5d6478"}
UI = "Malgun Gothic"
NUM = "Bahnschrift"

QSS = f"""
* {{ font-family: '{UI}'; font-size: 13px; color: {C['text']}; outline: 0; }}
QWidget#root {{ background: {C['bg']}; }}
QWidget#rail {{ background: {C['rail']}; border-right: 1px solid {C['line']}; }}
QWidget#header {{ background: {C['bg']}; border-bottom: 1px solid {C['line']}; }}
QScrollArea, QWidget#page, QStackedWidget, QWidget#content {{ background: {C['bg']}; border: 0; }}
QFrame#section {{ background: {C['surface']}; border: 1px solid {C['line']}; border-radius: 14px; }}
QLabel#title {{ font-family: '{NUM}'; font-size: 20px; font-weight: 600; letter-spacing: 1px; }}
QLabel#sub {{ color: {C['dim']}; font-size: 11px; letter-spacing: 1px; }}
QLabel#h1 {{ font-size: 20px; font-weight: 700; }}
QLabel#h2 {{ font-size: 14px; font-weight: 700; }}
QLabel#cap {{ color: {C['mute']}; font-size: 11px; font-weight: 700; letter-spacing: 1px; }}
QLabel#mute {{ color: {C['mute']}; }}
QLabel#big {{ font-size: 17px; font-weight: 700; }}
QLabel#msgok {{ color: {C['ok']}; }} QLabel#msgbad {{ color: {C['bad']}; }}
QPushButton {{ background: {C['raised']}; border: 1px solid {C['line2']}; border-radius: 8px; padding: 8px 14px; }}
QPushButton:hover {{ background: {C['hover']}; border-color: #48506a; }}
QPushButton:pressed {{ background: {C['line']}; }}
QPushButton:focus {{ border-color: {C['accent']}; }}
QPushButton:disabled {{ color: {C['dim']}; background: {C['surface']}; border-color: {C['line']}; }}
QPushButton#ghost {{ background: transparent; border-color: {C['line2']}; padding: 6px 12px; }}
QPushButton#ghost:hover {{ background: {C['raised']}; }}
QPushButton#go {{ font-family: '{NUM}'; font-size: 14px; font-weight: 600; letter-spacing: 1px; padding: 10px 22px; border: 0; border-radius: 10px;
  background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {C['accent']}, stop:1 {C['accent2']}); }}
QPushButton#go:hover {{ background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #8d71ff, stop:1 #619bff); }}
QPushButton#go[on="true"] {{ background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ff4d6d, stop:1 #ff7a45); }}
QPushButton#go:disabled {{ background: {C['raised']}; color: {C['mute']}; }}
QPushButton#nav {{ text-align: left; padding: 11px 14px; border: 0; border-radius: 10px; background: transparent; color: {C['mute']}; font-size: 14px; }}
QPushButton#nav:hover {{ background: {C['surface']}; color: {C['text']}; }}
QPushButton#nav:checked {{ background: {C['raised']}; color: {C['text']}; font-weight: 700; }}
QPushButton#seg {{ border: 0; border-radius: 7px; background: transparent; color: {C['mute']}; padding: 7px 12px; }}
QPushButton#seg:hover {{ color: {C['text']}; }}
QPushButton#seg:checked {{ background: {C['accent']}; color: #ffffff; font-weight: 700; }}
QWidget#segbox {{ background: {C['bg']}; border: 1px solid {C['line2']}; border-radius: 9px; }}
QPushButton#pill {{ background: {C['accent']}; border: 0; border-radius: 9px; padding: 9px 12px; font-weight: 700; color: #fff; }}
QPushButton#pill:hover {{ background: #8d71ff; }}
QPushButton#step {{ padding: 6px 0; min-width: 34px; max-width: 34px; font-size: 15px; font-weight: 700; }}
QLineEdit, QComboBox, QDoubleSpinBox, QListWidget {{ background: {C['bg']}; border: 1px solid {C['line2']}; border-radius: 8px; padding: 7px 10px;
  selection-background-color: {C['accent']}; }}
QLineEdit:focus, QComboBox:focus, QDoubleSpinBox:focus, QListWidget:focus {{ border-color: {C['accent']}; }}
QDoubleSpinBox {{ font-family: '{NUM}'; font-size: 14px; }}
QComboBox::drop-down {{ border: 0; width: 26px; }}
QComboBox QAbstractItemView {{ background: {C['raised']}; border: 1px solid {C['line2']}; selection-background-color: {C['accent']}; padding: 4px; }}
QListWidget {{ padding: 4px; }}
QListWidget::item {{ padding: 8px 8px; border-radius: 6px; }}
QListWidget::item:hover {{ background: {C['raised']}; }}
QListWidget::item:selected {{ background: {C['accent']}; color: #fff; }}
QMenu {{ background: {C['raised']}; border: 1px solid {C['line2']}; padding: 6px; }}
QMenu::item {{ padding: 7px 26px; border-radius: 6px; }} QMenu::item:selected {{ background: {C['hover']}; }}
QMenu::separator {{ height: 1px; background: {C['line2']}; margin: 5px 8px; }}
QToolTip {{ background: {C['raised']}; color: {C['text']}; border: 1px solid {C['line2']}; padding: 6px; }}
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 4px 2px; }}
QScrollBar::handle:vertical {{ background: {C['line2']}; border-radius: 3px; min-height: 40px; }}
QScrollBar::handle:vertical:hover {{ background: #4a5268; }}
QScrollBar::add-line, QScrollBar::sub-line, QScrollBar::add-page, QScrollBar::sub-page {{ width: 0; height: 0; background: transparent; }}
"""


def qc(name, alpha=None):
    c = QColor(C.get(name, name))
    if alpha is not None:
        c.setAlpha(alpha)
    return c


def glyph(kind, color=None, size=20):
    """간단한 선 아이콘"""
    pm = QPixmap(size * 2, size * 2)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    p.scale(size * 2 / 24, size * 2 / 24)
    col = QColor(color or C["mute"])
    pen = QPen(col, 1.8, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
    p.setPen(pen)
    p.setBrush(Qt.NoBrush)
    if kind == "theme":
        for x, y in ((3, 3), (13, 3), (3, 13), (13, 13)):
            p.drawRoundedRect(QRectF(x, y, 8, 8), 2, 2)
    elif kind == "weather":
        p.drawEllipse(QPointF(9, 9), 3.5, 3.5)
        for a, b in (((9, 2), (9, 3.5)), ((2, 9), (3.5, 9)), ((4, 4), (5, 5)), ((14, 4), (13, 5))):
            p.drawLine(QPointF(*a), QPointF(*b))
        path = QPainterPath()
        path.moveTo(8, 20)
        path.arcTo(QRectF(5, 13, 7, 7), 270, -180)
        path.arcTo(QRectF(9, 9, 10, 10), 160, -200)
        path.arcTo(QRectF(15, 13, 6, 7), 90, -180)
        path.closeSubpath()
        p.setBrush(qc("bg"))
        p.drawPath(path)
    elif kind == "photo":
        p.drawRoundedRect(QRectF(3, 4, 18, 16), 3, 3)
        p.drawEllipse(QPointF(9, 10), 1.8, 1.8)
        p.drawPolyline([QPointF(4, 18), QPointF(10, 13), QPointF(14, 16), QPointF(17, 13), QPointF(20, 16)])
    elif kind == "vehicle":
        p.drawRoundedRect(QRectF(2.5, 6.5, 16.5, 11), 2.5, 2.5)
        p.drawLine(QPointF(20.8, 10), QPointF(20.8, 14))
        p.drawPolyline([QPointF(11.8, 8.8), QPointF(8.8, 12.2), QPointF(11.8, 12.2), QPointF(9.8, 15.2)])
    elif kind == "display":
        p.drawRoundedRect(QRectF(2, 6, 20, 10), 2, 2)
        p.drawLine(QPointF(9, 20), QPointF(15, 20))
        p.drawLine(QPointF(12, 16), QPointF(12, 20))
    elif kind == "app":
        p.drawEllipse(QPointF(12, 12), 3, 3)
        for i in range(8):
            t = QTransform().translate(12, 12).rotate(i * 45)
            p.drawLine(t.map(QPointF(0, -6.5)), t.map(QPointF(0, -9)))
        p.drawEllipse(QPointF(12, 12), 6.5, 6.5)
    elif kind == "play":
        p.setBrush(col)
        p.drawPolygon([QPointF(8, 5), QPointF(19, 12), QPointF(8, 19)])
    elif kind == "stop":
        p.setBrush(col)
        p.drawRoundedRect(QRectF(6, 6, 12, 12), 2, 2)
    elif kind == "refresh":
        p.drawArc(QRectF(4, 4, 16, 16), 40 * 16, 280 * 16)
        p.drawPolyline([QPointF(17, 3), QPointF(18.5, 7.5), QPointF(14, 8)])
    elif kind == "folder":
        p.drawPolyline([QPointF(3, 7), QPointF(3, 19), QPointF(21, 19), QPointF(21, 9), QPointF(11, 9), QPointF(9, 6), QPointF(3, 6), QPointF(3, 7)])
    elif kind == "search":
        p.drawEllipse(QPointF(10.5, 10.5), 6, 6)
        p.drawLine(QPointF(15, 15), QPointF(20, 20))
    p.end()
    return QIcon(pm)


def make_placeholder_preview(name, tid):
    pm = QPixmap(640, 240)
    pm.fill(qc("raised"))
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    p.fillRect(0, 0, 640, 5, qc("accent"))
    p.fillRect(320, 0, 320, 5, qc("ok"))
    f = QFont(UI, 22, QFont.Bold)
    p.setFont(f)
    p.setPen(qc("text"))
    p.drawText(pm.rect().adjusted(20, 20, -20, -60), Qt.AlignCenter | Qt.TextWordWrap, name)
    p.setFont(QFont(NUM, 14))
    p.setPen(qc("mute"))
    p.drawText(pm.rect().adjusted(20, 150, -20, -20), Qt.AlignCenter, tid)
    p.end()
    return pm


def make_icon(on=False):
    pm = QPixmap(64, 64)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    path = QPainterPath()
    path.addRoundedRect(4, 14, 56, 36, 8, 8)
    p.fillPath(path, QColor("#232338"))
    for i, (h, c) in enumerate(((14, "#8f7bff"), (22, "#ff5f98"), (18, "#35c9dc"))):
        p.fillRect(14 + i * 14, 44 - h, 9, h, QColor(c if on else "#6d6e85"))
    p.end()
    return QIcon(pm)


def autostart_cmd():
    if getattr(sys, "frozen", False):
        return f'"{sys.executable}" --tray'
    pyw = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
    return f'"{pyw}" "{os.path.abspath(__file__)}" --tray'


def autostart_get():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as k:
            return bool(winreg.QueryValueEx(k, settings.APP)[0])
    except OSError:
        return False


def autostart_set(on):
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as k:
        if on:
            winreg.SetValueEx(k, settings.APP, 0, winreg.REG_SZ, autostart_cmd())
        else:
            try:
                winreg.DeleteValue(k, settings.APP)
            except OSError:
                pass


class Bridge(QObject):
    tested = Signal(str, bool)
    blc_tested = Signal(str, bool)
    stopped = Signal()
    resumed = Signal()
    upd_found = Signal(object, bool)
    upd_msg = Signal(str, str)
    upd_ready = Signal(str)
    th_msg = Signal(str, str, object)


def label(text, name="", wrap=False):
    w = QLabel(text)
    if name:
        w.setObjectName(name)
    w.setWordWrap(wrap)
    return w


# ---- 위젯 ----
class Toggle(QCheckBox):
    """켜고 끄는 스위치 (QCheckBox와 같은 신호와 메서드)"""

    def __init__(self, text, hint=""):
        super().__init__(text)
        self.hint = hint
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumHeight(52 if hint else 34)

    def sizeHint(self):
        fm = QFontMetrics(self.font())
        return QSize(60 + fm.horizontalAdvance(self.text()), 52 if self.hint else 34)

    def hitButton(self, pos):
        return self.rect().contains(pos)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        on = self.isChecked()
        h = self.height()
        track = QRectF(self.width() - 46, h / 2 - 12, 44, 24)
        p.setPen(Qt.NoPen)
        p.setBrush(qc("accent") if on else qc("line2"))
        p.drawRoundedRect(track, 12, 12)
        p.setBrush(QColor("#ffffff") if on else qc("mute"))
        p.drawEllipse(QPointF(track.right() - 12 if on else track.left() + 12, track.center().y()), 9, 9)
        if self.hasFocus():
            p.setPen(QPen(qc("accent"), 1.5))
            p.setBrush(Qt.NoBrush)
            p.drawRoundedRect(track.adjusted(-3, -3, 3, 3), 15, 15)
        tw = self.width() - 62
        if self.hint:
            p.setPen(qc("text"))
            p.setFont(QFont(UI, 10, QFont.Bold))
            p.drawText(QRectF(0, 6, tw, 22), Qt.AlignLeft | Qt.AlignVCenter, self.text())
            p.setPen(qc("mute"))
            p.setFont(QFont(UI, 9))
            p.drawText(QRectF(0, 26, tw, 20), Qt.AlignLeft | Qt.AlignVCenter, QFontMetrics(p.font()).elidedText(self.hint, Qt.ElideRight, int(tw)))
        else:
            p.setPen(qc("text"))
            p.setFont(self.font())
            p.drawText(QRectF(0, 0, tw, h), Qt.AlignLeft | Qt.AlignVCenter, self.text())


class Segmented(QWidget):
    """한 개만 고르는 버튼 묶음 (QComboBox처럼 addItem/currentData/findData)"""
    currentIndexChanged = Signal(int)

    def __init__(self):
        super().__init__()
        self.setObjectName("segbox")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.lay = QHBoxLayout(self)
        self.lay.setContentsMargins(3, 3, 3, 3)
        self.lay.setSpacing(2)
        self.group = QButtonGroup(self)
        self.group.setExclusive(True)
        self.data = []
        self.group.idClicked.connect(self.currentIndexChanged.emit)

    def addItem(self, text, data=None):
        b = QPushButton(text)
        b.setObjectName("seg")
        b.setCheckable(True)
        b.setCursor(Qt.PointingHandCursor)
        self.group.addButton(b, len(self.data))
        self.lay.addWidget(b, 1)
        self.data.append(data)
        if len(self.data) == 1:
            b.setChecked(True)

    def count(self):
        return len(self.data)

    def itemData(self, i):
        return self.data[i]

    def findData(self, d):
        return self.data.index(d) if d in self.data else -1

    def currentIndex(self):
        return max(0, self.group.checkedId())

    def currentData(self):
        return self.data[self.currentIndex()] if self.data else None

    def setCurrentIndex(self, i):
        b = self.group.button(i)
        if b and not b.isChecked():
            b.setChecked(True)
            self.currentIndexChanged.emit(i)


class StatusChip(QWidget):
    """상태 표시: 색 점 + 이름 + 값"""
    TONES = {"ok": "ok", "warn": "warn", "bad": "bad", "off": "off"}

    def __init__(self, name):
        super().__init__()
        self.name, self.value, self.tone = name, "대기", "off"
        self.setFixedHeight(40)
        self.setMinimumWidth(110)
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)

    def set(self, value, tone):
        if (value, tone) != (self.value, self.tone):
            self.value, self.tone = value, tone
            self.setToolTip(f"{self.name}: {value}")
            self.update()

    def sizeHint(self):
        return QSize(170, 40)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        p.setPen(QPen(qc("line"), 1))
        p.setBrush(qc("surface"))
        p.drawRoundedRect(r, 10, 10)
        col = qc(self.TONES.get(self.tone, "off"))
        glow = QColor(col)
        glow.setAlpha(60)
        p.setPen(Qt.NoPen)
        p.setBrush(glow)
        p.drawEllipse(QPointF(18, r.center().y()), 7, 7)
        p.setBrush(col)
        p.drawEllipse(QPointF(18, r.center().y()), 3.5, 3.5)
        p.setPen(qc("mute"))
        p.setFont(QFont(UI, 8, QFont.Bold))
        p.drawText(QRectF(32, 4, r.width() - 40, 15), Qt.AlignLeft | Qt.AlignVCenter, self.name)
        p.setPen(qc("text"))
        f = QFont(UI, 9)
        p.setFont(f)
        p.drawText(QRectF(32, 19, r.width() - 40, 17), Qt.AlignLeft | Qt.AlignVCenter, QFontMetrics(f).elidedText(self.value, Qt.ElideRight, int(r.width() - 42)))


class PreviewFrame(QWidget):
    """1920×720 화면을 그대로 보여 주는 패널 모양 틀"""

    def __init__(self):
        super().__init__()
        self.pm, self.live = QPixmap(), False
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setMinimumHeight(160)

    def set_frame(self, pm, live):
        self.pm, self.live = pm, live
        self.update()

    def resizeEvent(self, e):
        super().resizeEvent(e)
        h = min(272, round((self.width() - 24) * 720 / 1920) + 44)
        if h != self.height():
            self.setFixedHeight(h)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        sh = r.height() - 44
        sw = min(r.width() - 24, sh * 1920 / 720)
        sh = sw * 720 / 1920
        scr = QRectF(r.center().x() - sw / 2, r.top() + 32, sw, sh)
        p.setPen(QPen(qc("line2"), 1))
        p.setBrush(QColor("#05060a"))
        p.drawRoundedRect(scr.adjusted(-12, -32, 12, 12), 16, 16)  # 화면 크기에 맞춘 패널 테두리
        clip = QPainterPath()
        clip.addRoundedRect(scr, 6, 6)
        p.save()
        p.setClipPath(clip)
        if not self.pm.isNull():
            p.drawPixmap(scr.toRect(), self.pm)
        else:
            p.fillRect(scr, qc("surface"))
        p.restore()
        y = r.top() + 16
        x = scr.left() + 2
        p.setPen(Qt.NoPen)
        p.setBrush(qc("bad") if self.live else qc("dim"))
        p.drawEllipse(QPointF(x + 4, y), 4, 4)
        p.setFont(QFont(NUM, 8, QFont.Bold))
        p.setPen(qc("text") if self.live else qc("mute"))
        p.drawText(QRectF(x + 14, y - 9, 200, 18), Qt.AlignLeft | Qt.AlignVCenter, "LIVE  ·  패널에 나가는 화면" if self.live else "PREVIEW  ·  테마 미리보기")
        p.setPen(qc("dim"))
        p.drawText(QRectF(scr.right() - 200, y - 9, 198, 18), Qt.AlignRight | Qt.AlignVCenter, "1920 × 720")


class ThemeCard(QAbstractButton):
    """테마 카드: 큰 미리보기, 이름, 설명, 사용 중 표시"""

    def __init__(self, tid, meta, pm):
        super().__init__()
        self.tid, self.meta, self.pm = tid, meta, pm
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setAccessibleName(meta["name"])
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        desc = meta.get("description") or ""
        self.setToolTip(f"{meta['name']} ({tid})" + (f"\n{desc}" if desc else ""))
        self.setAttribute(Qt.WA_Hover, True)

    def heightFor(self, w):
        return round((w - 24) * 720 / 1920) + 86

    def resizeEvent(self, e):
        super().resizeEvent(e)
        h = self.heightFor(self.width())
        if h != self.height():
            self.setFixedHeight(h)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        on, hov = self.isChecked(), self.underMouse()
        r = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        p.setPen(QPen(qc("accent") if on else qc("#48506a") if hov else qc("line"), 2 if on else 1))
        p.setBrush(qc("raised") if (on or hov) else qc("surface"))
        p.drawRoundedRect(r, 14, 14)
        th = QRectF(r.left() + 11, r.top() + 11, r.width() - 22, (r.width() - 22) * 720 / 1920)
        clip = QPainterPath()
        clip.addRoundedRect(th, 9, 9)
        p.save()
        p.setClipPath(clip)
        if not self.pm.isNull():
            src = QRectF(self.pm.rect())
            k = max(th.width() / src.width(), th.height() / src.height())
            sw, sh = th.width() / k, th.height() / k
            p.drawPixmap(th, self.pm, QRectF(src.center().x() - sw / 2, src.center().y() - sh / 2, sw, sh))
        if not on and not hov:
            p.fillRect(th, QColor(0, 0, 0, 40))
        p.restore()
        if on:
            f = QFont(UI, 8, QFont.Bold)
            t = "사용 중"
            tr = QRectF(th.left() + 8, th.top() + 8, QFontMetrics(f).horizontalAdvance(t) + 20, 22)
            p.setPen(Qt.NoPen)
            p.setBrush(qc("accent"))
            p.drawRoundedRect(tr, 11, 11)
            p.setFont(f)
            p.setPen(QColor("#ffffff"))
            p.drawText(tr, Qt.AlignCenter, t)
        y = th.bottom() + 12
        p.setPen(qc("text"))
        f = QFont(UI, 10, QFont.Bold)
        p.setFont(f)
        name_w = r.width() - 22
        badges = (["사진"] if self.meta.get("photo") else []) + (["차량"] if self.meta.get("vehicle") else []) + ([] if self.meta.get("external", True) else ["내장"])
        bf = QFont(UI, 7, QFont.Bold)
        bx = r.right() - 11
        for b in reversed(badges):
            bw = QFontMetrics(bf).horizontalAdvance(b) + 14
            br = QRectF(bx - bw, y + 2, bw, 18)
            p.setPen(QPen(qc("line2"), 1))
            p.setBrush(Qt.NoBrush)
            p.drawRoundedRect(br, 9, 9)
            p.setFont(bf)
            p.setPen(qc("mute"))
            p.drawText(br, Qt.AlignCenter, b)
            bx -= bw + 6
            name_w -= bw + 6
        p.setFont(f)
        p.setPen(qc("text"))
        p.drawText(QRectF(r.left() + 12, y, name_w, 22), Qt.AlignLeft | Qt.AlignVCenter, QFontMetrics(f).elidedText(self.meta["name"], Qt.ElideRight, int(name_w)))
        desc = self.meta.get("description") or self.tid
        f2 = QFont(UI, 8)
        p.setFont(f2)
        p.setPen(qc("mute"))
        p.drawText(QRectF(r.left() + 12, y + 24, r.width() - 24, 20), Qt.AlignLeft | Qt.AlignVCenter, QFontMetrics(f2).elidedText(desc, Qt.ElideRight, int(r.width() - 24)))
        if self.hasFocus():
            p.setPen(QPen(qc("accent"), 1.5, Qt.DashLine))
            p.setBrush(Qt.NoBrush)
            p.drawRoundedRect(r.adjusted(3, 3, -3, -3), 12, 12)


def section(title="", hint=""):
    f = QFrame()
    f.setObjectName("section")
    v = QVBoxLayout(f)
    v.setContentsMargins(20, 18, 20, 20)
    v.setSpacing(12)
    if title:
        v.addWidget(label(title, "h2"))
    if hint:
        v.addWidget(label(hint, "mute", True))
    return f, v


def stepper(spin):
    w = QWidget()
    h = QHBoxLayout(w)
    h.setContentsMargins(0, 0, 0, 0)
    h.setSpacing(6)
    spin.setButtonSymbols(QDoubleSpinBox.NoButtons)
    spin.setAlignment(Qt.AlignCenter)
    spin.setMinimumWidth(90)
    for t, d in (("−", -1), (None, 0), ("+", 1)):
        if t is None:
            h.addWidget(spin)
            continue
        b = QPushButton(t)
        b.setObjectName("step")
        b.setAutoRepeat(True)
        b.setAccessibleName("줄이기" if d < 0 else "늘리기")
        b.clicked.connect(lambda _=False, d=d: spin.stepBy(d))
        h.addWidget(b)
    h.addStretch()
    return w


def row(label_text, widget, hint=""):
    w = QWidget()
    h = QHBoxLayout(w)
    h.setContentsMargins(0, 0, 0, 0)
    h.setSpacing(16)
    v = QVBoxLayout()
    v.setSpacing(2)
    v.addWidget(label(label_text, "h2"))
    if hint:
        v.addWidget(label(hint, "mute", True))
    h.addLayout(v, 1)
    h.addWidget(widget)
    return w


class Window(QWidget):
    PAGES = (("theme", "테마"), ("weather", "날씨"), ("photo", "사진 프레임"), ("vehicle", "차량 배터리"), ("display", "화면"), ("app", "프로그램"))

    def __init__(self, use_panel=True):
        super().__init__()
        self.setObjectName("root")
        self.setWindowTitle("패널 테마")
        self.setWindowIcon(make_icon(True))
        self.setMinimumSize(1060, 700)
        self.resize(1280, 840)
        self.cfg, self.key, self.blc_cred = settings.load(), settings.load_key(), settings.load_blc_cred()
        self.engine, self.regions, self.really_quit, self.busy = Engine(use_panel), kma.load_regions(), False, False
        self.bridge = Bridge()
        self.bridge.tested.connect(self.on_tested)
        self.bridge.blc_tested.connect(self.on_blc_tested)
        self.bridge.stopped.connect(self.on_stopped)
        self.bridge.resumed.connect(self._on_resume_done)
        self.bridge.upd_found.connect(self._on_update_found)
        self.bridge.upd_msg.connect(self._on_update_msg)
        self.bridge.upd_ready.connect(self._on_update_ready)
        self.bridge.th_msg.connect(self._on_theme_msg)
        self.theme_upd, self._th_busy = None, False
        self.update_rel, self._upd_busy = None, False
        self._resume_restart = False
        self._user_stopped = False
        self._resume_timer = QTimer(self, interval=3500, singleShot=True, timeout=self._on_power_resume)
        self._theme_reset_timer = QTimer(self, interval=2500, singleShot=True, timeout=lambda: self.theme_count.setText(f"{len(self.theme_catalog)}개"))
        self.loading = True
        self._build()
        self._tray()
        self.rebuild_themes()
        self._fill()
        self.winId()
        self.loading = False
        self.timer = QTimer(self, interval=200, timeout=self.tick)
        self.timer.start()
        self.save_timer = QTimer(self, interval=500, singleShot=True, timeout=self.apply)
        # 업데이트 확인: 켠 뒤 8초, 그다음 6시간마다
        self.upd_timer = QTimer(self, interval=6 * 3600 * 1000, timeout=lambda: self.check_update(False))
        self.upd_timer.start()
        QTimer.singleShot(8000, lambda: self.check_update(False))
        self.tick()

    # ---- 화면 구성 ----
    def _build(self):
        outer = QHBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        rail = QWidget()
        rail.setObjectName("rail")
        rail.setAttribute(Qt.WA_StyledBackground, True)
        rail.setFixedWidth(212)
        rv = QVBoxLayout(rail)
        rv.setContentsMargins(14, 20, 14, 18)
        rv.setSpacing(4)
        brand = QHBoxLayout()
        logo = QLabel()
        logo.setPixmap(make_icon(True).pixmap(34, 34))
        brand.addWidget(logo)
        bt = QVBoxLayout()
        bt.setSpacing(0)
        bt.addWidget(label("PANEL THEME", "title"))
        bt.addWidget(label("TURZX 12.3\" · 1920×720", "sub"))
        brand.addLayout(bt, 1)
        rv.addLayout(brand)
        rv.addSpacing(22)
        self.nav = QButtonGroup(self)
        self.nav_btn = {}
        for i, (k, t) in enumerate(self.PAGES):
            b = QPushButton(t)
            b.setObjectName("nav")
            b.setCheckable(True)
            b.setCursor(Qt.PointingHandCursor)
            b.setIcon(glyph(k, C["mute"]))
            b.setIconSize(QSize(20, 20))
            self.nav.addButton(b, i)
            self.nav_btn[k] = b
            rv.addWidget(b)
        self.nav.idClicked.connect(self.show_page)
        rv.addStretch(1)
        self.upd_pill = QPushButton("")
        self.upd_pill.setObjectName("pill")
        self.upd_pill.setCursor(Qt.PointingHandCursor)
        self.upd_pill.clicked.connect(lambda: self.show_page(len(self.PAGES) - 1))
        self.upd_pill.hide()
        rv.addWidget(self.upd_pill)
        rv.addSpacing(8)
        rv.addWidget(label(f"v{version.__version__}  ·  창을 닫아도 트레이에서 계속 실행됩니다.", "sub", True))
        outer.addWidget(rail)

        main = QWidget()
        main.setObjectName("content")
        mv = QVBoxLayout(main)
        mv.setContentsMargins(0, 0, 0, 0)
        mv.setSpacing(0)
        outer.addWidget(main, 1)

        header = QWidget()
        header.setObjectName("header")
        header.setAttribute(Qt.WA_StyledBackground, True)
        hv = QHBoxLayout(header)
        hv.setContentsMargins(26, 16, 26, 16)
        hv.setSpacing(10)
        self.st = {}
        for k, t in (("panel", "패널"), ("aida", "AIDA64"), ("weather", "날씨"), ("fps", "화면")):
            self.st[k] = StatusChip(t)
            hv.addWidget(self.st[k], 3 if k in ("panel", "weather") else 2)
        hv.addSpacing(8)
        self.go = QPushButton("패널에 표시")
        self.go.setObjectName("go")
        self.go.setCursor(Qt.PointingHandCursor)
        self.go.setIconSize(QSize(16, 16))
        self.go.setMinimumWidth(156)
        self.go.clicked.connect(self.toggle)
        hv.addWidget(self.go)
        mv.addWidget(header)

        body = QWidget()
        body.setObjectName("content")
        bv = QVBoxLayout(body)
        bv.setContentsMargins(26, 22, 26, 0)
        bv.setSpacing(18)
        self.preview = PreviewFrame()
        bv.addWidget(self.preview)
        self.stack = QStackedWidget()
        for maker in (self._page_theme, self._page_weather, self._page_photo, self._page_vehicle, self._page_display, self._page_app):
            area = QScrollArea(widgetResizable=True)
            area.setFrameShape(QFrame.NoFrame)
            area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
            page = QWidget()
            page.setObjectName("page")
            pv = QVBoxLayout(page)
            pv.setContentsMargins(0, 0, 6, 24)
            pv.setSpacing(16)
            maker(pv)
            pv.addStretch(1)
            area.setWidget(page)
            self.stack.addWidget(area)
        bv.addWidget(self.stack, 1)
        mv.addWidget(body, 1)
        self.show_page(0)

    def page_head(self, v, title, hint, *buttons):
        h = QHBoxLayout()
        h.setSpacing(8)
        t = QVBoxLayout()
        t.setSpacing(2)
        t.addWidget(label(title, "h1"))
        t.addWidget(label(hint, "mute", True))
        h.addLayout(t, 1)
        for b in buttons:
            h.addWidget(b, 0, Qt.AlignBottom)
        v.addLayout(h)

    def _page_theme(self, v):
        b_reload = QPushButton(" 새로고침")
        b_reload.setObjectName("ghost")
        b_reload.setIcon(glyph("refresh", C["text"], 16))
        b_reload.clicked.connect(self.reload_themes)
        b_open = QPushButton(" 테마 폴더")
        b_open.setObjectName("ghost")
        b_open.setIcon(glyph("folder", C["text"], 16))
        b_open.clicked.connect(self.open_themes_dir)
        self.theme_count = label("", "cap")
        self.page_head(v, "테마", "카드를 누르면 바로 바뀝니다. 패널에 표시 중일 때도 적용됩니다.", self.theme_count, b_reload, b_open)
        self.theme_grid_host = QWidget()
        self.theme_grid = QGridLayout(self.theme_grid_host)
        self.theme_grid.setContentsMargins(0, 2, 0, 0)
        self.theme_grid.setSpacing(14)
        self.themes, self.theme_catalog = {}, {}
        v.addWidget(self.theme_grid_host)

    def _page_weather(self, v):
        self.page_head(v, "날씨", "기상청 자료를 하단바에 표시합니다. 10분마다 갱신합니다.")
        f, s = section()
        self.w_on = Toggle("하단바에 날씨 표시", "끄면 날씨 자리가 비고 다른 항목이 넓어집니다")
        self.w_on.toggled.connect(self.changed)
        s.addWidget(self.w_on)
        v.addWidget(f)

        f, s = section("지역")
        self.w_region = label("", "big", True)
        s.addWidget(self.w_region)
        self.search = QLineEdit(placeholderText="동 이름으로 검색 (예: 강남 역삼, 해운대 우동)")
        self.search.addAction(glyph("search", C["mute"], 16), QLineEdit.LeadingPosition)
        self.search.setClearButtonEnabled(True)
        self.search.textChanged.connect(self.do_search)
        s.addWidget(self.search)
        self.results = QListWidget()
        self.results.setFixedHeight(170)
        self.results.itemClicked.connect(lambda it: self.set_region(it.data(Qt.UserRole)))
        self.results.itemActivated.connect(lambda it: self.set_region(it.data(Qt.UserRole)))
        self.results.hide()
        s.addWidget(self.results)
        self.search.returnPressed.connect(lambda: self.results.count() and self.results.item(0).data(Qt.UserRole) and self.set_region(self.results.item(0).data(Qt.UserRole)))
        s.addWidget(label("또는 직접 고르기", "cap"))
        r = QHBoxLayout()
        r.setSpacing(8)
        self.combos = [QComboBox(), QComboBox(), QComboBox()]
        for c, n in zip(self.combos, ("시도", "시군구", "동")):
            c.setAccessibleName(n)
            c.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
            c.setMinimumContentsLength(4)
            r.addWidget(c, 1)
        self.combos[0].activated.connect(lambda: self.fill_combos(1))
        self.combos[1].activated.connect(lambda: self.fill_combos(2))
        self.combos[2].activated.connect(lambda: self.set_region(self.combos[2].currentData()))
        s.addLayout(r)
        v.addWidget(f)

        f, s = section("자료 출처", "무료 인증키를 넣으면 정식 API의 현재 관측값을 씁니다. 비워 두면 동네예보 RSS를 쓰는데, 중단 공지된 서비스라 언제든 끊길 수 있습니다.")
        self.w_provider = Segmented()
        self.w_provider.addItem("공공데이터포털", "datago")
        self.w_provider.addItem("기상청 API허브", "apihub")
        self.w_provider.currentIndexChanged.connect(self.changed)
        s.addWidget(self.w_provider)
        kr = QHBoxLayout()
        kr.setSpacing(8)
        self.w_key = QLineEdit(placeholderText="인증키 붙여넣기 (비워 두면 RSS)")
        self.w_key.setEchoMode(QLineEdit.Password)
        self.w_key.setAccessibleName("기상청 인증키")
        self.w_key.editingFinished.connect(self.changed)
        kr.addWidget(self.w_key, 1)
        eye = QPushButton("보기")
        eye.setObjectName("ghost")
        eye.setCheckable(True)
        eye.toggled.connect(lambda on: (self.w_key.setEchoMode(QLineEdit.Normal if on else QLineEdit.Password), eye.setText("숨기기" if on else "보기")))
        kr.addWidget(eye)
        s.addLayout(kr)
        br = QHBoxLayout()
        self.w_test = QPushButton("날씨 시험")
        self.w_test.clicked.connect(self.test_weather)
        b = QPushButton("인증키 발급 페이지")
        b.setObjectName("ghost")
        b.clicked.connect(lambda: os.startfile(KEY_PAGES[self.w_provider.currentData()]))
        br.addWidget(self.w_test)
        br.addWidget(b)
        br.addStretch()
        s.addLayout(br)
        self.w_msg = label("", "mute", True)
        self.w_msg.hide()
        s.addWidget(self.w_msg)
        v.addWidget(f)

    def _page_photo(self, v):
        self.page_head(v, "사진 프레임", "사진을 쓰는 테마(카드에 '사진' 표시)에 사진이나 GIF를 띄웁니다. 폴더를 고르면 슬라이드쇼가 됩니다.")
        f, s = section()
        h = QHBoxLayout()
        h.setSpacing(20)
        self.p_thumb = QLabel(alignment=Qt.AlignCenter)
        self.p_thumb.setFixedSize(176, 220)
        self.p_thumb.setStyleSheet(f"background:{C['bg']}; border:1px solid {C['line2']}; border-radius:12px; color:{C['dim']};")
        h.addWidget(self.p_thumb)
        rv = QVBoxLayout()
        rv.setSpacing(10)
        rv.addWidget(label("현재 선택", "cap"))
        self.p_label = label("", "big", True)
        rv.addWidget(self.p_label)
        self.p_path = label("", "mute", True)
        self.p_path.setTextInteractionFlags(Qt.TextSelectableByMouse)
        rv.addWidget(self.p_path)
        rv.addStretch(1)
        br = QHBoxLayout()
        br.setSpacing(8)
        for t, fn, ob in (("사진 선택", self.pick_photo, ""), ("폴더 선택", self.pick_photo_dir, ""), ("기본 사진으로", self.clear_photo, "ghost")):
            b = QPushButton(t)
            if ob:
                b.setObjectName(ob)
            b.clicked.connect(fn)
            br.addWidget(b)
        br.addStretch()
        rv.addLayout(br)
        h.addLayout(rv, 1)
        s.addLayout(h)
        v.addWidget(f)
        f, s = section()
        self.p_int = QDoubleSpinBox(minimum=3, maximum=300, singleStep=1, decimals=0, suffix=" 초")
        self.p_int.valueChanged.connect(self.changed)
        s.addWidget(row("전환 간격", stepper(self.p_int), "폴더를 골랐을 때 다음 사진으로 넘어가는 간격"))
        v.addWidget(f)

    def _page_vehicle(self, v):
        self.page_head(v, "차량 배터리", "LG에너지솔루션 B-Lifecare 계정을 연동해 전기차 SoC · 주행가능거리 · SOHC · BMS 정보를 차량 테마에 표시합니다.")
        f, s = section("연동 모드", "직접 연동 시 X.509 RSA 공개키(PKCS#1 v1.5)로 암호화해 로그인하며, 비밀번호는 Windows DPAPI로 안전하게 저장됩니다.")
        self.b_mode = Segmented()
        self.b_mode.addItem("B-Lifecare 직접 연동", "live")
        self.b_mode.addItem("데모 데이터", "demo")
        self.b_mode.addItem("사용 안 함", "off")
        self.b_mode.currentIndexChanged.connect(self.changed)
        s.addWidget(self.b_mode)
        v.addWidget(f)

        f, s = section("B-Lifecare 계정", "evcockpit(EV 배터리 · PC 콕핏) 등 '차량' 배지가 붙은 테마에서 동작합니다. 비밀번호 5회 오류 시 계정이 잠기므로 실패 시 자동 재시도하지 않습니다.")
        self.b_user = QLineEdit(placeholderText="B-Lifecare 아이디")
        self.b_user.setAccessibleName("B-Lifecare 아이디")
        self.b_user.editingFinished.connect(self.changed)
        s.addWidget(row("아이디", self.b_user))

        pr = QHBoxLayout()
        pr.setSpacing(8)
        self.b_pass = QLineEdit(placeholderText="비밀번호 (DPAPI 암호화 저장)")
        self.b_pass.setEchoMode(QLineEdit.Password)
        self.b_pass.setAccessibleName("B-Lifecare 비밀번호")
        self.b_pass.editingFinished.connect(self.changed)
        pr.addWidget(self.b_pass, 1)
        b_eye = QPushButton("보기")
        b_eye.setObjectName("ghost")
        b_eye.setCheckable(True)
        b_eye.toggled.connect(lambda on: (self.b_pass.setEchoMode(QLineEdit.Normal if on else QLineEdit.Password), b_eye.setText("숨기기" if on else "보기")))
        pr.addWidget(b_eye)
        pw_wrap = QWidget()
        pw_wrap.setLayout(pr)
        pr.setContentsMargins(0, 0, 0, 0)
        s.addWidget(row("비밀번호", pw_wrap))

        s.addWidget(row("조회 간격", label("15분 고정", "big"), "차량 SoC·주행 상태는 15분마다, BMS·인증서 상세는 30분마다 갱신합니다"))

        br = QHBoxLayout()
        self.b_test = QPushButton("연결 테스트")
        self.b_test.clicked.connect(self.test_blc)
        br.addWidget(self.b_test)
        br.addStretch()
        s.addLayout(br)
        self.b_msg = label("", "mute", True)
        self.b_msg.hide()
        s.addWidget(self.b_msg)
        v.addWidget(f)

    def _page_display(self, v):
        self.page_head(v, "화면", "패널에 그리는 방식을 정합니다.")
        f, s = section()
        self.v_anim = Toggle("애니메이션", "끄면 1초마다 한 번만 그려 CPU를 덜 씁니다")
        self.v_flip = Toggle("화면 180° 뒤집기", "패널이 거꾸로 보이면 켭니다")
        for c in (self.v_anim, self.v_flip):
            c.toggled.connect(self.changed)
            s.addWidget(c)
        v.addWidget(f)
        f, s = section()
        self.v_int = QDoubleSpinBox(minimum=1, maximum=10, singleStep=1, decimals=0, suffix=" 초")
        self.v_int.valueChanged.connect(self.changed)
        s.addWidget(row("숫자 바뀌는 간격", stepper(self.v_int), "숫자가 정신없으면 늘립니다. 게이지와 그래프는 계속 부드럽게 움직입니다"))
        self.v_smooth = Segmented()
        for t, val in (("차분하게", 0.2), ("보통", 0.4), ("빠르게", 0.7), ("그대로", 1.0)):
            self.v_smooth.addItem(t, val)
        self.v_smooth.setFixedWidth(360)
        self.v_smooth.currentIndexChanged.connect(self.changed)
        s.addWidget(row("값 반응", self.v_smooth, "튀는 값을 얼마나 완만하게 보여 줄지"))
        v.addWidget(f)

    def _page_app(self, v):
        self.page_head(v, "프로그램", "켜지는 방식과 테마 파일을 관리합니다.")
        f, s = section()
        self.a_run = Toggle("프로그램을 켜면 바로 패널에 표시", "트레이로 시작하면 5초 뒤에 표시합니다")
        self.a_run.toggled.connect(self.changed)
        self.a_boot = Toggle("Windows 시작 시 트레이로 실행", "현재 사용자 계정에만 등록합니다")
        self.a_boot.setChecked(autostart_get())
        self.a_boot.toggled.connect(self.set_boot)
        s.addWidget(self.a_run)
        s.addWidget(self.a_boot)
        v.addWidget(f)
        f, s = section("업데이트", f"GitHub({version.REPO})에 올라온 새 버전을 받아 설치합니다. 설정과 직접 추가한 테마는 그대로 남습니다.")
        hv = QHBoxLayout()
        hv.setSpacing(12)
        vv = QVBoxLayout()
        vv.setSpacing(2)
        vv.addWidget(label("현재 버전", "cap"))
        vv.addWidget(label(f"v{version.__version__}", "big"))
        hv.addLayout(vv)
        hv.addSpacing(18)
        self.u_msg = label("아직 확인하지 않았습니다.", "mute", True)
        hv.addWidget(self.u_msg, 1)
        s.addLayout(hv)
        br = QHBoxLayout()
        br.setSpacing(8)
        self.u_check = QPushButton(" 업데이트 확인")
        self.u_check.setIcon(glyph("refresh", C["text"], 16))
        self.u_check.clicked.connect(lambda: self.check_update(True))
        self.u_install = QPushButton("지금 설치")
        self.u_install.setObjectName("pill")
        self.u_install.clicked.connect(self.install_update)
        self.u_install.hide()
        self.u_notes = QPushButton("바뀐 점 보기")
        self.u_notes.setObjectName("ghost")
        self.u_notes.clicked.connect(lambda: self.update_rel and self.update_rel.page and os.startfile(self.update_rel.page))
        self.u_notes.hide()
        for b in (self.u_check, self.u_install, self.u_notes):
            br.addWidget(b)
        br.addStretch()
        s.addLayout(br)
        s.addSpacing(6)
        th = QHBoxLayout()
        th.setSpacing(12)
        tv = QVBoxLayout()
        tv.setSpacing(2)
        tv.addWidget(label("테마", "cap"))
        self.t_ver = label("", "big")
        tv.addWidget(self.t_ver)
        th.addLayout(tv)
        th.addSpacing(18)
        self.t_msg = label("아직 확인하지 않았습니다.", "mute", True)
        th.addWidget(self.t_msg, 1)
        self.t_install = QPushButton("테마 업데이트")
        self.t_install.setObjectName("pill")
        self.t_install.clicked.connect(self.install_themes)
        self.t_install.hide()
        th.addWidget(self.t_install)
        s.addLayout(th)
        self.u_auto = Toggle("자동으로 확인", "켤 때와 6시간마다 프로그램과 테마의 새 버전을 확인하고 알려 줍니다. 설치는 직접 누를 때만 합니다")
        self.u_auto.toggled.connect(self.changed)
        s.addWidget(self.u_auto)
        v.addWidget(f)

        f, s = section("파일 위치")
        for t, path in (("설정", settings.CONFIG), ("테마 폴더", settings.THEMES_DIR)):
            w = label(f"<span style='color:{C['mute']}'>{t}</span>&nbsp;&nbsp;{path}", wrap=True)
            w.setTextInteractionFlags(Qt.TextSelectableByMouse)
            s.addWidget(w)
        b = QPushButton(" 테마 폴더 열기")
        b.setIcon(glyph("folder", C["text"], 16))
        b.clicked.connect(self.open_themes_dir)
        s.addWidget(b, 0, Qt.AlignLeft)
        v.addWidget(f)

    def show_page(self, i):
        self.stack.setCurrentIndex(i)
        for k, b in self.nav_btn.items():
            on = list(self.nav_btn).index(k) == i
            b.setChecked(on)
            b.setIcon(glyph(k, C["text"] if on else C["mute"]))

    def _tray(self):
        self.tray = QSystemTrayIcon(make_icon(), self)
        m = QMenu()
        self.t_go = m.addAction("패널에 표시", self.toggle)
        m.addSeparator()
        self.t_group, self.t_themes = QActionGroup(self), {}
        self._tray_sep_bot = m.addSeparator()
        m.addAction("테마 새로고침", self.reload_themes)
        m.addAction("설정 열기", self.show_up)
        m.addAction("종료", self.quit)
        self.menu = m
        self.tray.setContextMenu(m)
        self.tray.setToolTip("패널 테마")
        self.tray.activated.connect(lambda r: r in (QSystemTrayIcon.Trigger, QSystemTrayIcon.DoubleClick) and self.show_up())
        self.tray.show()

    # ---- 테마 ----
    def layout_themes(self):
        cards = [b for b, _ in self.themes.values()]
        while self.theme_grid.count():
            self.theme_grid.takeAt(0)
        cols = self.theme_cols()
        for i, b in enumerate(cards):
            self.theme_grid.addWidget(b, i // cols, i % cols)
        for c in range(4):
            self.theme_grid.setColumnStretch(c, 1 if c < cols else 0)
        self._cols = cols

    def theme_cols(self):
        w = self.stack.widget(0).viewport().width() if self.stack.count() else 900
        return max(2, min(4, (w + 14) // 290))

    def rebuild_themes(self):
        self.theme_catalog = settings.discover_themes()
        self.theme_count.setText(f"{len(self.theme_catalog)}개")
        for b, _ in self.themes.values():
            b.deleteLater()
        for a in self.t_themes.values():
            self.t_group.removeAction(a)
            self.menu.removeAction(a)
            a.deleteLater()
        self.themes.clear()
        self.t_themes.clear()
        if hasattr(self, "p_label"):
            QTimer.singleShot(0, self.sync_photo)
        for k, meta in self.theme_catalog.items():
            name = meta["name"]
            pm = QPixmap(meta["preview_path"]) if meta.get("preview_path") else QPixmap()
            if pm.isNull():
                pm = make_placeholder_preview(name, k)
            b = ThemeCard(k, meta, pm)
            b.clicked.connect(lambda _=False, k=k: self.set_theme(k))
            self.themes[k] = (b, pm)
            a = QAction(name, self, checkable=True)
            a.triggered.connect(lambda _=False, k=k: self.set_theme(k))
            self.t_group.addAction(a)
            self.menu.insertAction(self._tray_sep_bot, a)
            self.t_themes[k] = a
        self.layout_themes()
        cur = self.cfg.get("theme", "h5")
        if cur not in self.themes:
            cur = "h5" if "h5" in self.themes else next(iter(self.themes), "")
            self.cfg["theme"] = cur
        self._check_theme(cur)

    def _check_theme(self, k):
        for t, (b, _) in self.themes.items():
            b.setChecked(t == k)
        if k in self.t_themes:
            self.t_themes[k].setChecked(True)

    def reload_themes(self):
        prev = self.cfg.get("theme")
        self.rebuild_themes()
        if self.cfg.get("theme") != prev:
            try:
                settings.save(self.cfg)
            except Exception:
                pass
        self.engine.configure(self.cfg, self.key, self.blc_cred)
        self.tick()
        self.theme_count.setText(f"{len(self.theme_catalog)}개 · 새로고침됨")
        self._theme_reset_timer.start()

    def open_themes_dir(self):
        os.makedirs(settings.THEMES_DIR, exist_ok=True)
        os.startfile(settings.THEMES_DIR)

    def _fill(self):
        c, w, p, b = self.cfg, self.cfg["weather"], self.cfg["photo"], self.cfg["blc"]
        self._check_theme(c["theme"])
        self.w_on.setChecked(w["enabled"])
        self.w_provider.setCurrentIndex(max(0, self.w_provider.findData(w["provider"])))
        self.w_key.setText(self.key)
        self.p_int.setValue(p["interval"])
        self.sync_photo()
        self.b_mode.setCurrentIndex(max(0, self.b_mode.findData(b.get("mode", "demo"))))
        self.b_user.setText(b.get("user_id", ""))
        self.b_pass.setText(self.blc_cred.get("password", ""))
        self.v_anim.setChecked(c["animate"])
        self.v_flip.setChecked(c["rotate"] == 270)
        self.v_int.setValue(c["number_interval"])
        self.v_smooth.setCurrentIndex(min(range(4), key=lambda i: abs(self.v_smooth.itemData(i) - c["smooth"])))
        self.a_run.setChecked(c["autorun_panel"])
        self.u_auto.setChecked(c["update"]["auto_check"])
        self._show_theme_ver()
        self.combos[0].addItems(sorted({r["sido"] for r in self.regions}))
        self.sync_region()

    # ---- 사진 프레임 ----
    def sync_photo(self):
        p = self.cfg["photo"]["path"].strip()
        first = ""
        cat = getattr(self, "theme_catalog", {}) or {}
        meta = cat.get(self.cfg.get("theme"))
        if not (meta and meta.get("default_photo")):
            meta = next((m for m in cat.values() if m.get("default_photo")), None)
        default = meta.get("default_photo", "") if meta else ""
        if not p or not os.path.exists(p):
            if default:
                self.p_label.setText(f"기본 사진 · {meta['name']}")
                self.p_path.setText(("지정한 경로를 찾을 수 없어 테마에 들어 있는 기본 사진을 씁니다: " + p) if p else "테마에 들어 있는 사진입니다. 다른 사진을 고르면 그것으로 바뀝니다.")
                first = default
            elif not p:
                self.p_label.setText("기본 아트워크")
                self.p_path.setText("사진을 고르지 않았습니다.")
            else:
                self.p_label.setText("경로를 찾을 수 없음")
                self.p_path.setText(p)
        elif os.path.isfile(p):
            self.p_label.setText(os.path.basename(p))
            self.p_path.setText(p)
            first = p
        elif os.path.isdir(p):
            names = sorted((n for n in os.listdir(p) if os.path.splitext(n)[1].lower() in PHOTO_EXTS and os.path.isfile(os.path.join(p, n))), key=str.lower)
            self.p_label.setText(f"{os.path.basename(p) or p} · {len(names)}장")
            self.p_path.setText(p)
            first = os.path.join(p, names[0]) if names else ""
        pm = QPixmap(first) if first else QPixmap()
        if pm.isNull():
            self.p_thumb.setPixmap(QPixmap())
            self.p_thumb.setText("사진 없음")
        else:
            t = self.p_thumb.size()
            pm = pm.scaled(t, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
            pm = pm.copy((pm.width() - t.width()) // 2, (pm.height() - t.height()) // 2, t.width(), t.height())
            out = QPixmap(t)
            out.fill(Qt.transparent)
            q = QPainter(out)
            q.setRenderHint(QPainter.Antialiasing)
            path = QPainterPath()
            path.addRoundedRect(QRectF(out.rect()), 12, 12)
            q.setClipPath(path)
            q.drawPixmap(0, 0, pm)
            q.end()
            self.p_thumb.setPixmap(out)

    def pick_photo(self):
        cur = self.cfg["photo"]["path"]
        start = cur if os.path.isdir(cur) else os.path.dirname(cur) if cur else ""
        fp, _ = QFileDialog.getOpenFileName(self, "사진 / GIF 선택", start, "이미지 / GIF (*.png *.jpg *.jpeg *.webp *.bmp *.gif)")
        if fp:
            self.cfg["photo"]["path"] = fp
            self.sync_photo()
            self.changed()

    def pick_photo_dir(self):
        cur = self.cfg["photo"]["path"]
        start = cur if os.path.isdir(cur) else os.path.dirname(cur) if cur else ""
        dp = QFileDialog.getExistingDirectory(self, "사진 폴더 선택", start)
        if dp:
            self.cfg["photo"]["path"] = dp
            self.sync_photo()
            self.changed()

    def clear_photo(self):
        if self.cfg["photo"]["path"]:
            self.cfg["photo"]["path"] = ""
            self.sync_photo()
            self.changed()

    # ---- 지역 ----
    def sync_region(self):
        r = self.cfg["weather"]["region"]
        self.w_region.setText(kma.region_name(r))
        self.combos[0].setCurrentText(r["sido"])
        self.fill_combos(1, r["sigungu"], r["dong"])

    def fill_combos(self, level, sigungu=None, dong=None):
        s = self.combos[0].currentText()
        if level == 1:
            self.combos[1].clear()
            self.combos[1].addItems(sorted({r["sigungu"] for r in self.regions if r["sido"] == s}))
            if sigungu:
                self.combos[1].setCurrentText(sigungu)
        g = self.combos[1].currentText()
        self.combos[2].clear()
        if dong is None:
            self.combos[2].addItem("동 선택", None)
        for r in sorted((r for r in self.regions if r["sido"] == s and r["sigungu"] == g), key=lambda r: r["dong"]):
            self.combos[2].addItem(r["dong"], r)
        if dong:
            self.combos[2].setCurrentText(dong)

    def do_search(self, text):
        self.results.clear()
        for r in kma.search_regions(self.regions, text):
            it = QListWidgetItem(kma.region_name(r))
            it.setData(Qt.UserRole, r)
            self.results.addItem(it)
        if text.strip() and not self.results.count():
            it = QListWidgetItem("찾는 지역이 없습니다")
            it.setFlags(Qt.NoItemFlags)
            self.results.addItem(it)
        self.results.setVisible(bool(text.strip()))

    def set_region(self, r):
        if not r:
            return
        self.cfg["weather"]["region"] = dict(r)
        self.search.clear()
        self.sync_region()
        self.changed()

    # ---- 설정 ----
    def set_theme(self, k):
        if k not in self.themes:
            return
        self.cfg["theme"] = k
        self._check_theme(k)
        self.changed()

    def changed(self, *_):
        if not self.loading:
            self.save_timer.start()

    def apply(self):
        c, w, p, b = self.cfg, self.cfg["weather"], self.cfg["photo"], self.cfg["blc"]
        c.update(animate=self.v_anim.isChecked(), rotate=270 if self.v_flip.isChecked() else 90, number_interval=int(self.v_int.value()),
                 smooth=self.v_smooth.currentData(), autorun_panel=self.a_run.isChecked())
        w.update(enabled=self.w_on.isChecked(), provider=self.w_provider.currentData())
        p.update(interval=int(self.p_int.value()))
        b.update(mode=self.b_mode.currentData(), user_id=self.b_user.text().strip())
        c["update"]["auto_check"] = self.u_auto.isChecked()
        try:
            settings.save(c)
            if self.w_key.text().strip() != self.key:
                self.key = self.w_key.text().strip()
                settings.save_key(self.key)
            new_pwd = self.b_pass.text().strip()
            if new_pwd != self.blc_cred.get("password", "") or (new_pwd and not self.blc_cred.get("uuid")):
                self.blc_cred = settings.save_blc_cred(new_pwd, self.blc_cred.get("uuid", ""))
        except Exception as e:
            QMessageBox.warning(self, "설정 저장", f"설정을 저장하지 못했습니다.\n{e}")
        self.engine.configure(c, self.key, self.blc_cred)

    def set_boot(self, on):
        try:
            autostart_set(on)
        except OSError as e:
            QMessageBox.warning(self, "자동 실행", f"등록하지 못했습니다.\n{e}")

    def test_weather(self):
        self.w_test.setEnabled(False)
        self.w_msg.setObjectName("mute")
        self.w_msg.setStyleSheet("")
        self.w_msg.setText("확인 중…")
        self.w_msg.show()
        args = (dict(self.cfg["weather"]["region"]), self.w_provider.currentData(), self.w_key.text().strip())

        def job():
            try:
                v = kma.fetch(*args)
                self.bridge.tested.emit(f"{args[0]['dong']} {v['text']} {v['temp']:.1f}°, 습도 {v['reh']}%" + (f", 강수 {v['pop']}%" if v["pop"] is not None else "") + f" ({v['source']})", True)
            except kma.WeatherError as e:
                self.bridge.tested.emit(str(e), False)
            except Exception as e:
                self.bridge.tested.emit(f"날씨 처리 오류: {type(e).__name__}", False)
        threading.Thread(target=job, daemon=True).start()

    def on_tested(self, text, ok):
        self.w_test.setEnabled(True)
        self.w_msg.setText(("정상: " if ok else "실패: ") + text)
        self.w_msg.setStyleSheet(f"color:{C['ok'] if ok else C['bad']};")

    def test_blc(self):
        self.b_test.setEnabled(False)
        self.b_msg.setObjectName("mute")
        self.b_msg.setStyleSheet("")
        self.b_msg.setText("확인 중…")
        self.b_msg.show()
        mode = self.b_mode.currentData()
        uid = self.b_user.text().strip()
        pwd = self.b_pass.text().strip()
        uuid = self.blc_cred.get("uuid", "")
        region = dict(self.cfg["weather"]["region"])

        def job():
            try:
                summary = blc.test_connection(mode, uid, pwd, region, uuid)
                self.bridge.blc_tested.emit(summary, True)
            except blc.BlcError as e:
                self.bridge.blc_tested.emit(str(e), False)
            except Exception as e:
                self.bridge.blc_tested.emit(f"연결 오류: {type(e).__name__}", False)
        threading.Thread(target=job, daemon=True).start()

    def on_blc_tested(self, text, ok):
        self.b_test.setEnabled(True)
        self.b_msg.setText(("정상: " if ok else "실패: ") + text)
        self.b_msg.setStyleSheet(f"color:{C['ok'] if ok else C['bad']};")

    # ---- 업데이트 ----
    def check_update(self, manual):
        if self._upd_busy or (not manual and not self.cfg["update"]["auto_check"]):
            return
        self._upd_busy = True
        self.u_check.setEnabled(False)
        self.u_msg.setText("확인 중…")

        def job():
            try:
                rel = updater.check()
                if rel:
                    self.bridge.upd_found.emit(rel, manual)
                else:
                    self.bridge.upd_msg.emit(f"최신 버전입니다 (v{version.__version__}).", "ok")
            except updater.UpdateError as e:
                self.bridge.upd_msg.emit(str(e), "bad" if manual else "mute")
            except Exception as e:
                self.bridge.upd_msg.emit(f"업데이트 확인 오류: {type(e).__name__}", "bad")
        threading.Thread(target=job, daemon=True).start()
        self.check_themes(manual)

    def _show_theme_ver(self):
        loc = updater.theme_local()
        self.t_ver.setText((loc.get("date", "")[:10] or loc.get("sha", "")[:7]) if loc else "기본")

    def check_themes(self, manual):
        if self._th_busy:
            return
        if os.path.exists(os.path.join(settings.THEMES_DIR, ".git")):
            self.t_ver.setText("git")
            self.t_msg.setText("테마 폴더를 git(themes 브랜치)으로 관리 중입니다. git pull로 갱신하세요.")
            return
        self._th_busy = True
        self.t_msg.setText("확인 중…")

        def job():
            try:
                info = updater.theme_check()
                if info:
                    self.bridge.th_msg.emit(f"새 테마가 있습니다 ({info['date'][:10]}): {info['message']}", "found", info)
                else:
                    self.bridge.th_msg.emit("테마가 최신입니다.", "ok", None)
            except updater.UpdateError as e:
                self.bridge.th_msg.emit(str(e), "bad" if manual else "mute", None)
            except Exception as e:
                self.bridge.th_msg.emit(f"테마 확인 오류: {type(e).__name__}", "bad", None)
        threading.Thread(target=job, daemon=True).start()

    def _on_theme_msg(self, text, tone, info):
        self._th_busy = False
        if tone == "found":
            ok, why = updater.can_update_themes()
            self.theme_upd = info
            self.t_install.setVisible(ok)
            self.t_install.setEnabled(True)
            text += "" if ok else f" ({why})"
            tone = "text" if ok else "warn"
        elif tone == "done":
            self.t_install.hide()
            self.theme_upd = None
            self._show_theme_ver()
            self.reload_themes()
            tone = "ok"
        self.t_msg.setText(text)
        self.t_msg.setStyleSheet(f"color:{C.get(tone, C['mute'])};")

    def install_themes(self):
        info = self.theme_upd
        if not info or self._th_busy:
            return
        self._th_busy = True
        self.t_install.setEnabled(False)
        self.t_msg.setText("테마 받는 중…")

        def job():
            try:
                done, skipped = updater.theme_install(info)
                msg = f"테마 {len(done)}개를 업데이트했습니다" + (f": {', '.join(done)}" if done else "")
                if skipped:
                    msg += ". 건너뜀: " + ", ".join(f"{n}({w})" for n, w in skipped)
                _log(f"themes updated to {info['sha'][:7]}: {done} skipped={skipped}")
                self.bridge.th_msg.emit(msg, "done", None)
            except updater.UpdateError as e:
                self.bridge.th_msg.emit(str(e), "bad", None)
            except Exception as e:
                self.bridge.th_msg.emit(f"테마 업데이트 오류: {type(e).__name__}", "bad", None)
        threading.Thread(target=job, daemon=True).start()

    def _on_update_msg(self, text, tone):
        self._upd_busy = False
        self.u_check.setEnabled(True)
        self.u_install.setEnabled(True)
        self.u_msg.setText(text)
        self.u_msg.setStyleSheet(f"color:{C.get(tone, C['mute'])};")

    def _on_update_found(self, rel, manual):
        self._upd_busy = False
        self.u_check.setEnabled(True)
        self.update_rel = rel
        ok, why = updater.can_update()
        self.u_msg.setText(f"새 버전 v{rel.version}이 있습니다." + ("" if ok else f" {why}"))
        self.u_msg.setStyleSheet(f"color:{C['text'] if ok else C['warn']};")
        self.u_install.setVisible(ok)
        self.u_install.setText(f"v{rel.version} 설치")
        self.u_notes.setVisible(bool(rel.page))
        self.upd_pill.setText(f"업데이트 v{rel.version}")
        self.upd_pill.show()
        if not manual and self.cfg["update"].get("skip") != rel.version:
            self.tray.showMessage("패널 테마 업데이트", f"새 버전 v{rel.version}이 있습니다. 설정 창의 '프로그램'에서 설치하세요.", make_icon(True), 8000)
            self.cfg["update"]["skip"] = rel.version  # 같은 버전은 한 번만 알린다
            self.changed()

    def install_update(self):
        rel = self.update_rel
        if not rel or self._upd_busy:
            return
        ok, why = updater.can_update()
        if not ok:
            QMessageBox.information(self, "업데이트", why)
            return
        if QMessageBox.question(self, "업데이트", f"v{rel.version}을 내려받아 설치합니다.\n설치하는 동안 패널 표시가 잠시 멈추고 프로그램이 다시 시작됩니다.") != QMessageBox.Yes:
            return
        self._upd_busy = True
        self.u_install.setEnabled(False)
        self.u_check.setEnabled(False)

        def job():
            try:
                path = updater.download(rel, lambda got, total: self.bridge.upd_msg.emit(f"내려받는 중… {got * 100 // total if total else 0}%  ({got // 2**20}MB)", "text"))
                self.bridge.upd_msg.emit("파일 확인 완료, 설치 준비 중…", "text")
                self.bridge.upd_ready.emit(updater.stage(path))
            except updater.UpdateError as e:
                self.bridge.upd_msg.emit(str(e), "bad")
            except Exception as e:
                self.bridge.upd_msg.emit(f"설치 준비 오류: {type(e).__name__}", "bad")
        threading.Thread(target=job, daemon=True).start()

    def _on_update_ready(self, staged):
        was_on = self.engine.running
        self.u_msg.setText("설치를 시작합니다. 프로그램이 곧 다시 열립니다.")
        _log(f"installing update from {staged}")
        try:
            self.save_timer.stop()
            self.apply()
            args = " ".join(a for a in (("--resume-panel" if was_on else ""), ("" if self.isVisible() else "--tray")) if a)
            self.engine.stop(6)
            updater.launch_apply(staged, args)
        except Exception as e:
            self._on_update_msg(f"설치를 시작하지 못했습니다: {e}", "bad")
            if was_on:
                self.engine.start()
            return
        self.really_quit = True
        self.tray.hide()
        QApplication.quit()

    # ---- 실행 ----
    def toggle(self):
        if self.busy:
            return
        if self.engine.running:
            self._user_stopped = True
            self._resume_restart = False
            self._resume_timer.stop()
            self.busy = True
            threading.Thread(target=lambda: (self.engine.stop(), self.bridge.stopped.emit()), daemon=True).start()
        else:
            self._user_stopped = False
            self.save_timer.stop()
            self.apply()
            self.engine.start()
        self.tick()

    def on_stopped(self):
        self.busy = False
        self.tick()

    def _start_if_needed(self):
        if self.really_quit or self.busy or self.engine.running or self._user_stopped:
            return
        self.save_timer.stop()
        self.apply()
        self.engine.start()
        self.tick()

    def _on_resume_done(self):
        self.busy = False
        if not self.really_quit and not self._user_stopped:
            self._start_if_needed()
        else:
            self.tick()

    def _on_power_resume(self):
        if self.really_quit or self.busy or self._user_stopped or not (self._resume_restart or self.engine.running or self.cfg.get("autorun_panel")):
            return
        self._resume_restart = False
        self.busy = True
        self.tick()

        def restart():
            self.engine.stop(5)
            self.bridge.resumed.emit()
        threading.Thread(target=restart, daemon=True).start()

    def nativeEvent(self, eventType, message):
        if eventType in (b"windows_generic_MSG", b"windows_dispatcher_MSG"):
            try:
                msg = ctypes.wintypes.MSG.from_address(int(message))
                if msg.message == 0x0218:  # WM_POWERBROADCAST
                    if msg.wParam == 0x0004:  # PBT_APMSUSPEND
                        if not self._user_stopped and (self.engine.running or self.cfg.get("autorun_panel")):
                            self._resume_restart = True
                            _log("system suspending, releasing panel")
                            self.engine.stop(2)
                            self.tick()
                    elif msg.wParam in (0x0012, 0x0007):  # PBT_APMRESUMEAUTOMATIC / PBT_APMRESUMESUSPEND
                        _log("system resumed, scheduling panel restart")
                        self._resume_timer.start(3500)
            except Exception:
                pass
        return super().nativeEvent(eventType, message)

    def tick(self):
        s, on = self.engine.status, self.engine.running
        text = "중지하는 중…" if self.busy else "표시 중지" if on else "패널에 표시"
        if self.go.text().strip() != text or self.go.property("on") != str(on).lower():
            self.go.setText("  " + text)
            self.go.setIcon(glyph("stop" if on else "play", "#ffffff", 16))
            self.go.setProperty("on", str(on).lower())
            self.go.style().unpolish(self.go)
            self.go.style().polish(self.go)
            self.t_go.setText(text)
            self.tray.setIcon(make_icon(on))
        self.go.setEnabled(not self.busy)
        pv = s["panel"] if on else ("오류: " + s["error"]) if s["error"] else "꺼짐"
        self.st["panel"].set(pv, "ok" if pv == "연결됨" else "bad" if ("오류" in pv or "사용 중" in pv) else "warn" if on else "off")
        self.st["aida"].set("연결됨" if s["aida"] else "공유 메모리 꺼짐" if s["aida"] is False else "대기", "ok" if s["aida"] else "bad" if s["aida"] is False else "off")
        wv = s["weather"] or "대기"
        self.st["weather"].set(wv, "off" if not on or wv in ("대기", "사용 안 함") else "ok" if "·" in wv else "warn" if "받는 중" in wv else "bad")
        fps = s["fps"]
        self.st["fps"].set(f"{fps:.0f} fps" if on else "대기", "off" if not on else "ok" if fps >= 20 or not self.cfg.get("animate") else "warn")
        if not self.isVisible():
            return
        frame = self.engine.last_frame if on else None
        if frame:
            im = QImage.fromData(frame, "JPEG")
            pm = QPixmap.fromImage(im.transformed(QTransform().rotate(-90 if self.engine.cfg["rotate"] == 90 else 90)))
        else:
            entry = self.themes.get(self.cfg["theme"]) or next(iter(self.themes.values()), None)
            pm = entry[1] if entry else QPixmap()
        self.preview.set_frame(pm, bool(frame))

    def resizeEvent(self, e):
        super().resizeEvent(e)
        QTimer.singleShot(0, self._relayout)

    def _relayout(self):
        if self.themes and self.theme_cols() != getattr(self, "_cols", 0):
            self.layout_themes()

    def showEvent(self, e):
        super().showEvent(e)
        QTimer.singleShot(0, self._relayout)

    def show_up(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def closeEvent(self, e):
        if self.really_quit:
            e.accept()
            return
        e.ignore()
        self.hide()

    def quit(self):
        self.really_quit = True
        if self.save_timer.isActive():
            self.save_timer.stop()
            self.apply()
        self.tray.hide()
        self.hide()
        self.engine.stop()
        QApplication.quit()


def selftest(path):
    """설치 확인용: 패널에는 보내지 않고 8초간 돌린 결과를 파일로 남긴다."""
    import json
    import time

    import libusb_package
    import usb.core
    out = {"version": version.__version__, "regions": len(kma.load_regions())}
    try:
        out["usb"] = usb.core.find(idVendor=0x1CBE, idProduct=0x0123, backend=libusb_package.get_libusb1_backend()) is not None
        e = Engine(False)
        e.start()
        time.sleep(8)
        out["status"], out["frame"] = dict(e.status), len(e.last_frame or b"")
        e.stop()
        out["stopped"] = not e.running
    except Exception as x:
        out["error"] = repr(x)
    with open(path, "w", encoding="utf8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    return 0


def setup_app(app):
    app.setStyle("Fusion")
    app.setStyleSheet(QSS)
    pal = app.palette()
    for role, col in ((QPalette.Window, C["bg"]), (QPalette.Base, C["bg"]), (QPalette.Text, C["text"]), (QPalette.WindowText, C["text"]),
                      (QPalette.Button, C["raised"]), (QPalette.ButtonText, C["text"]), (QPalette.Highlight, C["accent"]), (QPalette.Accent, C["accent"]),
                      (QPalette.ToolTipBase, C["raised"]), (QPalette.ToolTipText, C["text"]), (QPalette.PlaceholderText, C["dim"])):
        pal.setColor(role, QColor(col))
    app.setPalette(pal)


def update_cli(run_args):
    """창 없이 업데이트 (시험·관리용): 확인 → 내려받기 → 설치 시작"""
    try:
        rel = updater.check()
        if not rel:
            print("최신 버전")
            return 0
        updater.launch_apply(updater.stage(updater.download(rel)), run_args)
        print("설치 시작", rel.version)
        return 0
    except updater.UpdateError as e:
        print("업데이트 실패:", e)
        return 1


def main():
    if "--selftest" in sys.argv:
        return selftest(sys.argv[sys.argv.index("--selftest") + 1])
    if "--update-now" in sys.argv:
        i = sys.argv.index("--update-now")
        return update_cli(" ".join(sys.argv[i + 1:]))
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    setup_app(app)
    # 이미 켜져 있으면 그 창을 띄우고 끝낸다
    name = "PanelTheme-" + os.environ.get("USERNAME", "user")
    s = QLocalSocket()
    s.connectToServer(name)
    if s.waitForConnected(300):
        s.write(b"show")
        s.waitForBytesWritten(300)
        return 0
    QLocalServer.removeServer(name)
    server = QLocalServer()
    server.listen(name)
    w = Window("--no-panel" not in sys.argv)
    server.newConnection.connect(lambda: (server.nextPendingConnection(), w.show_up()))
    if "--tray" not in sys.argv:
        w.show()
    if w.cfg["autorun_panel"] or "--resume-panel" in sys.argv:
        if "--tray" in sys.argv:
            QTimer.singleShot(5000, w._start_if_needed)
        else:
            w.toggle()
    app.commitDataRequest.connect(lambda _: w.engine.stop(4))
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
