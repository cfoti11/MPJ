"""Livello trasparente sopra lo schermo: disegna l'illuminazione sul tasto da cliccare."""
import math, time
from PySide6.QtCore import Qt, QTimer, QRectF, QPointF
from PySide6.QtGui import QPainter, QColor, QPen, QFont, QPainterPath, QFontMetrics, QGuiApplication
from PySide6.QtWidgets import QWidget
import win32gui, win32con

ACCENT = QColor(0, 229, 255)      # azzurro neon
ACCENT2 = QColor(255, 64, 200)    # fucsia (secondo bersaglio: dove trascinare)


class Overlay(QWidget):
    def __init__(self):
        super().__init__(None)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool |
                            Qt.WindowTransparentForInput | Qt.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        geo = QRectF()
        for s in QGuiApplication.screens():
            geo = geo.united(QRectF(s.geometry()))
        self.setGeometry(geo.toRect())
        self.target = None       # (l,t,r,b) in pixel fisici
        self.target2 = None
        self.label = ""
        self.mode = "click"      # click | double | drag | look
        self.t0 = time.time()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update)
        self.timer.start(33)

    def showEvent(self, ev):
        super().showEvent(ev)
        try:
            h = int(self.winId())
            ex = win32gui.GetWindowLong(h, win32con.GWL_EXSTYLE)
            ex |= win32con.WS_EX_LAYERED | win32con.WS_EX_TRANSPARENT | win32con.WS_EX_NOACTIVATE | win32con.WS_EX_TOOLWINDOW
            win32gui.SetWindowLong(h, win32con.GWL_EXSTYLE, ex)
        except Exception:
            pass

    def keep_on_top(self):
        try:
            win32gui.SetWindowPos(int(self.winId()), win32con.HWND_TOPMOST, 0, 0, 0, 0,
                                  win32con.SWP_NOMOVE | win32con.SWP_NOSIZE | win32con.SWP_NOACTIVATE)
        except Exception:
            pass

    def set_target(self, rect, label="", mode="click", rect2=None):
        if rect != self.target or rect2 != self.target2:
            self.t0 = time.time()
        self.target, self.target2, self.label, self.mode = rect, rect2, label, mode

    def clear(self):
        self.target = self.target2 = None
        self.label = ""

    # pixel fisici -> coordinate Qt (logiche) relative a questa finestra
    def _map(self, rect):
        l, t, r, b = rect
        cx, cy = (l + r) / 2, (t + b) / 2
        scr = None
        for s in QGuiApplication.screens():
            g = s.geometry(); dpr = s.devicePixelRatio()
            if g.x() * dpr <= cx < (g.x() + g.width()) * dpr and g.y() * dpr <= cy < (g.y() + g.height()) * dpr:
                scr = s; break
        dpr = scr.devicePixelRatio() if scr else self.devicePixelRatioF()
        q = QRectF(l / dpr, t / dpr, (r - l) / dpr, (b - t) / dpr)
        return q.translated(-self.geometry().x(), -self.geometry().y())

    def _glow(self, p, rect, color, phase):
        q = self._map(rect).adjusted(-5, -5, 5, 5)
        pulse = 0.5 + 0.5 * math.sin(phase * 4.0)
        # alone esterno
        for i in range(7, 0, -1):
            c = QColor(color); c.setAlpha(int(18 + 10 * pulse) if i > 1 else 255)
            p.setPen(QPen(c, 2 + i * 2.2 if i > 1 else 3))
            p.setBrush(Qt.NoBrush)
            p.drawRoundedRect(q.adjusted(-i, -i, i, i), 7 + i, 7 + i)
        fill = QColor(color); fill.setAlpha(int(30 + 30 * pulse))
        p.setPen(Qt.NoPen); p.setBrush(fill)
        p.drawRoundedRect(q, 7, 7)
        # anello che si espande (richiama l'occhio)
        ring = (phase * 0.9) % 1.0
        c = QColor(color); c.setAlpha(int(200 * (1 - ring)))
        p.setPen(QPen(c, 2)); p.setBrush(Qt.NoBrush)
        g = 6 + ring * 26
        p.drawRoundedRect(q.adjusted(-g, -g, g, g), 10 + g / 2, 10 + g / 2)
        return q

    def paintEvent(self, ev):
        if not self.target:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        phase = time.time() - self.t0
        q = self._glow(p, self.target, ACCENT, phase)
        q2 = None
        if self.target2:
            q2 = self._glow(p, self.target2, ACCENT2, phase + 0.5)
            # freccia animata dal primo al secondo bersaglio
            a, b = q.center(), q2.center()
            pen = QPen(QColor(255, 255, 255, 220), 3, Qt.DashLine)
            pen.setDashOffset(-phase * 30)
            p.setPen(pen)
            p.drawLine(a, b)
            ang = math.atan2(b.y() - a.y(), b.x() - a.x())
            tip = b - QPointF(math.cos(ang) * 14, math.sin(ang) * 14)
            p.setBrush(QColor(255, 255, 255, 230)); p.setPen(Qt.NoPen)
            path = QPainterPath(tip)
            path.lineTo(tip - QPointF(math.cos(ang - 0.45) * 18, math.sin(ang - 0.45) * 18))
            path.lineTo(tip - QPointF(math.cos(ang + 0.45) * 18, math.sin(ang + 0.45) * 18))
            path.closeSubpath()
            p.drawPath(path)
        if self.label:
            self._bubble(p, q, self.label)
        p.end()

    def _bubble(self, p, q, text):
        f = QFont("Segoe UI", 11); f.setBold(True)
        p.setFont(f)
        fm = QFontMetrics(f)
        maxw = 340
        br = fm.boundingRect(0, 0, maxw, 1000, Qt.TextWordWrap, text)
        w, h = br.width() + 24, br.height() + 18
        W, H = self.width(), self.height()
        # posizione: a destra per voci di menu e bersagli stretti sulla sinistra, altrimenti sotto/sopra
        if self.mode == "sopra" and q.top() - h - 18 > 8:
            x = min(max(q.center().x() - w / 2, 8), W - w - 8)
            box = QRectF(x, q.top() - h - 18, w, h)
            p.setPen(QPen(ACCENT, 2)); p.setBrush(QColor(12, 16, 28, 235)); p.drawRoundedRect(box, 10, 10)
            p.setPen(QColor(255, 255, 255)); p.drawText(box.adjusted(12, 9, -12, -9), Qt.TextWordWrap, text)
            return
        side = self.mode == "menu" or (q.width() < 260 and q.center().x() < W * 0.4 and q.height() < 120)
        if side and q.right() + 24 + w < W:
            x = q.right() + 24
            y = min(max(q.center().y() - h / 2, 8), H - h - 8)
        else:
            x = min(max(q.center().x() - w / 2, 8), W - w - 8)
            y = q.bottom() + 18
            if y + h > H - 8:
                y = q.top() - h - 18
            if y < 8:
                y = min(max(q.center().y() - h / 2, 8), H - h - 8)
                x = q.right() + 18 if q.right() + 18 + w < W else q.left() - w - 18
        box = QRectF(x, y, w, h)
        p.setPen(QPen(ACCENT, 2))
        p.setBrush(QColor(12, 16, 28, 235))
        p.drawRoundedRect(box, 10, 10)
        p.setPen(QColor(255, 255, 255))
        p.drawText(box.adjusted(12, 9, -12, -9), Qt.TextWordWrap, text)
