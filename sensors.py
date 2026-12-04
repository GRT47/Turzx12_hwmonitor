"""센서 수집: Windows(psutil, PDH) + NVIDIA(NVML) + AIDA64 공유 메모리.

값을 못 읽으면 키를 빼고 돌려준다. 화면에는 '--'로 나온다.
"""
import ctypes
import re
import time
from ctypes import wintypes

import psutil

try:
    import win32pdh
except ImportError:
    win32pdh = None

# ---- AIDA64 공유 메모리 (읽기 전용) ----
_k32 = ctypes.WinDLL("kernel32", use_last_error=True)
_k32.OpenFileMappingW.restype = wintypes.HANDLE
_k32.OpenFileMappingW.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.LPCWSTR)
_k32.MapViewOfFile.restype = ctypes.c_void_p
_k32.MapViewOfFile.argtypes = (wintypes.HANDLE, wintypes.DWORD, wintypes.DWORD, wintypes.DWORD, ctypes.c_size_t)
_k32.UnmapViewOfFile.argtypes = (ctypes.c_void_p,)
_k32.CloseHandle.argtypes = (wintypes.HANDLE,)
_ITEM = re.compile(r"<id>([^<]+)</id><label>([^<]*)</label><value>([^<]*)</value>")


def aida_raw():
    """{id: 문자열 값}. 공유 메모리가 꺼져 있으면 None."""
    for name in ("AIDA64_SensorValues", "Global\\AIDA64_SensorValues"):
        h = _k32.OpenFileMappingW(0x0004, False, name)
        if not h:
            continue
        try:
            p = _k32.MapViewOfFile(h, 0x0004, 0, 0, 0)
            if not p:
                continue
            try:
                text = ctypes.string_at(p).decode("mbcs", "replace")
            finally:
                _k32.UnmapViewOfFile(p)
            return {m[0]: m[2] for m in _ITEM.findall(text)}
        finally:
            _k32.CloseHandle(h)
    return None


def _num(v):
    m = re.search(r"-?\d+(?:[.,]\d+)?", v or "")
    return float(m.group().replace(",", ".")) if m else None


# ---- NVML ----
class Nvml:
    class _Mem(ctypes.Structure):
        _fields_ = [("total", ctypes.c_ulonglong), ("free", ctypes.c_ulonglong), ("used", ctypes.c_ulonglong)]

    class _Util(ctypes.Structure):
        _fields_ = [("gpu", ctypes.c_uint), ("memory", ctypes.c_uint)]

    def __init__(self):
        self.h = None
        try:
            self.l = ctypes.WinDLL("nvml.dll")
            if self.l.nvmlInit_v2():
                return
            h = ctypes.c_void_p()
            if self.l.nvmlDeviceGetHandleByIndex_v2(0, ctypes.byref(h)) == 0:
                self.h = h
        except OSError:
            pass

    def read(self):
        out = {}
        if not self.h:
            return out
        mem, util, u = self._Mem(), self._Util(), ctypes.c_uint()
        if self.l.nvmlDeviceGetMemoryInfo(self.h, ctypes.byref(mem)) == 0:
            out.update(VUSED=mem.used / 2**20, VTOTAL=mem.total / 2**20, VLOAD=100 * mem.used / mem.total)
        if self.l.nvmlDeviceGetUtilizationRates(self.h, ctypes.byref(util)) == 0:
            out["GPULOAD"] = util.gpu
        if self.l.nvmlDeviceGetTemperature(self.h, 0, ctypes.byref(u)) == 0:
            out["GPUTEMP"] = u.value
        if self.l.nvmlDeviceGetClockInfo(self.h, 0, ctypes.byref(u)) == 0:
            out["GPUCLOCK"] = u.value
        if self.l.nvmlDeviceGetPowerUsage(self.h, ctypes.byref(u)) == 0:
            out["GPUPWR"] = u.value / 1000
        return out


# ---- CPU 실제 클럭 ----
class CpuClock:
    def __init__(self):
        self.base = psutil.cpu_freq().max if psutil.cpu_freq() else None
        self.q = None
        if win32pdh and self.base:
            try:
                self.q = win32pdh.OpenQuery()
                self.c = win32pdh.AddEnglishCounter(self.q, r"\Processor Information(_Total)\% Processor Performance")
                win32pdh.CollectQueryData(self.q)
            except Exception:
                self.q = None

    def read(self):
        if not self.q:
            return None
        try:
            win32pdh.CollectQueryData(self.q)
            return self.base * win32pdh.GetFormattedCounterValue(self.c, win32pdh.PDH_FMT_DOUBLE)[1] / 100
        except Exception:
            return None


AIDA_MAP = {  # 화면 키: AIDA64 항목 후보(앞에서부터 사용)
    "CPUTEMP": ("TCPUDIO", "TCPUPKG", "TCPU"),
    "CPUPWR": ("PCPUPKG",),
    "CPUFAN": ("FCPU",),
    "HOT": ("TGPU1HOT",),
    "VTEMP": ("TGPU1MEM",),
    "HDDTEMP": ("THDD1",),
    "VRM": ("TVRM",), "BOARD": ("TMOBO",), "FAN1": ("FCHA1",), "FAN2": ("FCHA2",), "GPUFAN": ("FGPU1",),
    "CPUV": ("VCPU",), "GPUV": ("VGPU1",), "DIMMV": ("VDIMM",), "MEMCLK": ("SMEMCLK",), "GPUMCLK": ("SGPU1MEMCLK",), "TDP": ("PGPU1TDPP",),
}


class Sensors:
    def __init__(self):
        self.nv, self.clk = Nvml(), CpuClock()
        psutil.cpu_percent()
        psutil.cpu_percent(percpu=True)
        self.disk = psutil.disk_io_counters()
        self.parts = [p.mountpoint for p in psutil.disk_partitions() if p.fstype and 'fixed' in p.opts][:6]
        self.drives, self.drives_at = [], -60
        self.net, self.t = psutil.net_io_counters(), time.monotonic()
        self.aida_ok = False

    def read(self):
        d = {"CPULOAD": psutil.cpu_percent()}
        c = self.clk.read()
        if c:
            d["CPUCLOCK"] = c
        m = psutil.virtual_memory()
        d.update(RAMLOAD=m.percent, RUSED=(m.total - m.available) / 2**20, RFREE=m.available / 2**20, RTOTAL=m.total / 2**20)
        d["DRVLOAD"] = psutil.disk_usage("C:\\").percent
        n, t = psutil.net_io_counters(), time.monotonic()
        dt = max(0.05, t - self.t)
        d["DOWN"] = max(0, n.bytes_recv - self.net.bytes_recv) / dt / 1024
        d["UP"] = max(0, n.bytes_sent - self.net.bytes_sent) / dt / 1024
        self.net, self.t = n, t
        k = psutil.disk_io_counters()
        d["DREAD"] = max(0, k.read_bytes - self.disk.read_bytes) / dt / 2**20
        d["DWRITE"] = max(0, k.write_bytes - self.disk.write_bytes) / dt / 2**20
        self.disk = k
        d["cores"] = psutil.cpu_percent(percpu=True)
        if t - self.drives_at > 30:  # 드라이브 사용량은 천천히 변한다
            self.drives, self.drives_at = [], t
            for m in self.parts:
                try:
                    self.drives.append([m[0], psutil.disk_usage(m).percent])
                except OSError:
                    pass
        d["drives"] = self.drives
        up = int(time.time() - psutil.boot_time())
        d["uptime"] = f"{up // 86400}일 {up % 86400 // 3600}시간" if up >= 86400 else f"{up // 3600}시간 {up % 3600 // 60:02d}분"
        d.update(self.nv.read())
        a = aida_raw()
        self.aida_ok = a is not None
        if a:
            for key, ids in AIDA_MAP.items():
                for i in ids:
                    v = _num(a.get(i))
                    if v is not None:
                        d[key] = v
                        break
            dimm = [v for k, s in a.items() if k.startswith("TDIMM") and (v := _num(s)) is not None and v > 0]
            if dimm:
                d["RTEMP"] = max(dimm)  # 여러 모듈이면 가장 뜨거운 값
        return d


if __name__ == "__main__":
    s = Sensors()
    time.sleep(1)
    v = s.read()
    print("AIDA64 공유 메모리:", "켜짐" if s.aida_ok else "꺼짐")
    for k in sorted(v):
        print(f"  {k:9} {v[k]}")
    print("  없음:", [k for k in list(AIDA_MAP) + ["RTEMP"] if k not in v])
