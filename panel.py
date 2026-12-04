"""TURZX 12.3" (1CBE:0123) USB 패널에 화면 프레임을 보내는 최소 드라이버.

동기(10)와 JPEG 프레임(101) 명령만 사용한다. 저장, 설정, 재시작 명령은 없다.
프로토콜 참고: https://github.com/mathoudebine/turing-smart-screen-python
"""
import struct
import time

import libusb_package
import usb.core
import usb.util
from Crypto.Cipher import DES

VID, PID = 0x1CBE, 0x0123
WIDTH, HEIGHT = 720, 1920  # 물리 패널은 세로 방향
MAX_FRAME = 1024 * 1024
_KEY = b"slv3tuzx"


class PanelBusy(RuntimeError):
    """다른 프로그램(AIDA64 Turing LCD, TURZX 앱)이 패널을 쓰고 있다."""


def _packet(cmd, size=None):
    p = bytearray(504)
    p[0], p[2], p[3] = cmd, 0x1A, 0x6D
    t = time.localtime()
    ms = (t.tm_hour * 3600 + t.tm_min * 60 + t.tm_sec) * 1000
    p[4:8] = struct.pack("<I", ms)
    if size is not None:
        p[8:12] = struct.pack(">I", size)
    out = bytearray(512)
    out[:504] = DES.new(_KEY, DES.MODE_CBC, _KEY).encrypt(bytes(p))
    out[510], out[511] = 161, 26
    return bytes(out)


class Panel:
    def __init__(self):
        self.dev = usb.core.find(idVendor=VID, idProduct=PID, backend=libusb_package.get_libusb1_backend())
        self.out = self.inp = None
        if self.dev is None:
            raise RuntimeError("12.3인치 패널(1CBE:0123)을 찾지 못했습니다.")
        try:
            intf = self.dev.get_active_configuration()[(0, 0)]
            usb.util.claim_interface(self.dev, 0)
            d = usb.util.endpoint_direction
            self.out = usb.util.find_descriptor(intf, custom_match=lambda e: d(e.bEndpointAddress) == usb.util.ENDPOINT_OUT)
            self.inp = usb.util.find_descriptor(intf, custom_match=lambda e: d(e.bEndpointAddress) == usb.util.ENDPOINT_IN)
            if self.out is None or self.inp is None:
                raise RuntimeError("패널 USB 엔드포인트를 찾을 수 없습니다.")
            self._drain()
        except Exception as e:
            usb.util.dispose_resources(self.dev)
            self.dev = self.out = self.inp = None
            if isinstance(e, (usb.core.USBError, NotImplementedError)):
                raise PanelBusy(f"패널을 열 수 없습니다: {e}") from e
            raise

    def _drain(self, limit=64):
        """밀린 응답과 빈 패킷(ZLP)을 비운다."""
        for _ in range(limit):
            try:
                self.inp.read(512, timeout=20)
            except usb.core.USBError:
                return

    def _send(self, data, timeout=2000):
        n = self.out.write(data, timeout)
        if n != len(data):
            raise IOError(f"부분 전송: {n}/{len(data)}")
        end = time.monotonic() + timeout / 1000
        while True:
            rem = int((end - time.monotonic()) * 1000)
            if rem <= 0:
                break
            r = bytes(self.inp.read(512, max(50, rem)))
            if r:  # 응답 뒤에 오는 빈 패킷은 건너뛴다
                return r
        raise IOError("패널 응답 없음")

    def sync(self):
        return self._send(_packet(10))

    def jpeg(self, data):
        if len(data) > MAX_FRAME:
            raise ValueError("프레임이 1MB를 넘습니다.")
        return self._send(_packet(101, len(data)) + data)

    def close(self, reset=False):
        if self.dev is None:
            return
        try:
            usb.util.release_interface(self.dev, 0)
        except usb.core.USBError:
            pass
        if reset:
            try:
                self.dev.reset()
            except Exception:
                pass
        try:
            usb.util.dispose_resources(self.dev)
        except Exception:
            pass
        self.dev = self.out = self.inp = None
