from .i18n import T
"""Registrazione dal microfono (Qt Multimedia, niente da installare). Si ferma da sola quando smetti di parlare."""
import io, wave, math, struct
from PySide6.QtCore import QObject, Signal, QTimer
from PySide6.QtMultimedia import QAudioFormat, QAudioSource, QMediaDevices


class Microfono(QObject):
    finito = Signal(bytes)      # WAV pronto
    livello = Signal(float)     # 0..1 per mostrare che sente
    errore = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.src = None
        self.dev_io = None
        self.buf = bytearray()
        self.fmt = None
        self.parlato = False
        self.silenzio_ms = 0
        self.durata_ms = 0
        self.timer = QTimer(self); self.timer.timeout.connect(self._tick)

    @property
    def attivo(self):
        return self.src is not None

    def start(self):
        dev = QMediaDevices.defaultAudioInput()
        if dev.isNull():
            self.errore.emit(T("mic_nessuno"))
            return False
        fmt = QAudioFormat()
        fmt.setSampleRate(16000); fmt.setChannelCount(1); fmt.setSampleFormat(QAudioFormat.SampleFormat.Int16)
        if not dev.isFormatSupported(fmt):
            fmt = dev.preferredFormat()
        self.fmt = fmt
        self.buf = bytearray(); self.parlato = False; self.silenzio_ms = 0; self.durata_ms = 0
        self.src = QAudioSource(dev, fmt, self)
        self.dev_io = self.src.start()
        if self.dev_io is None:
            self.src = None
            self.errore.emit(T("mic_bloccato"))
            return False
        self.timer.start(100)
        return True

    def _rms(self, data):
        sf = self.fmt.sampleFormat()
        ch = max(1, self.fmt.channelCount())
        if sf == QAudioFormat.SampleFormat.Int16:
            n = len(data) // 2
            if not n: return 0.0
            vals = struct.unpack("<%dh" % n, data[:n * 2])[::ch]
            return math.sqrt(sum(v * v for v in vals) / len(vals)) / 32768.0
        if sf == QAudioFormat.SampleFormat.Float:
            n = len(data) // 4
            if not n: return 0.0
            vals = struct.unpack("<%df" % n, data[:n * 4])[::ch]
            return math.sqrt(sum(v * v for v in vals) / len(vals))
        return 0.05

    def _tick(self):
        if not self.dev_io:
            return
        data = bytes(self.dev_io.readAll())
        if data:
            self.buf += data
            lv = self._rms(data)
            self.livello.emit(min(1.0, lv * 8))
            if lv > 0.03:
                self.parlato = True; self.silenzio_ms = 0
            elif self.parlato:
                self.silenzio_ms += 100
        self.durata_ms += 100
        if (self.parlato and self.silenzio_ms >= 1400) or self.durata_ms >= 20000 or (not self.parlato and self.durata_ms >= 8000):
            self.stop()

    def stop(self):
        if not self.src:
            return
        self.timer.stop()
        try:
            if self.dev_io:
                self.buf += bytes(self.dev_io.readAll())
            self.src.stop()
        except Exception:
            pass
        self.src = None; self.dev_io = None
        if not self.parlato:
            self.errore.emit(T("mic_silenzio"))
            return
        self.finito.emit(self._wav())

    def _wav(self):
        """Converte in WAV mono 16 bit."""
        sf = self.fmt.sampleFormat(); ch = max(1, self.fmt.channelCount()); rate = self.fmt.sampleRate()
        data = bytes(self.buf)
        if sf == QAudioFormat.SampleFormat.Float:
            n = len(data) // 4
            vals = struct.unpack("<%df" % n, data[:n * 4])[::ch]
            data = struct.pack("<%dh" % len(vals), *[max(-32768, min(32767, int(v * 32767))) for v in vals])
        elif sf == QAudioFormat.SampleFormat.Int16 and ch > 1:
            n = len(data) // 2
            vals = struct.unpack("<%dh" % n, data[:n * 2])[::ch]
            data = struct.pack("<%dh" % len(vals), *vals)
        elif sf == QAudioFormat.SampleFormat.Int32:
            n = len(data) // 4
            vals = struct.unpack("<%di" % n, data[:n * 4])[::ch]
            data = struct.pack("<%dh" % len(vals), *[v >> 16 for v in vals])
        out = io.BytesIO()
        with wave.open(out, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(data)
        return out.getvalue()
