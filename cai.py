"""Cài SONNET Studio từ gói đã giải nén. Chạy bằng Python có sẵn trong gói:
    python\\python.exe cai.py            cài hoặc cài lại
    python\\python.exe cai.py kiem       chỉ kiểm tra máy và chữ ký, không cài
    python\\python.exe cai.py go         gỡ (Go-SONNET-Studio.cmd gọi lệnh này)
Việc làm: kiểm chữ ký SONNET trên gói app, chép app vào thư mục này, chạy thử công cụ, tạo biểu tượng ngoài màn hình.
KHÔNG: cần quyền quản trị, sửa Registry, đổi cài đặt bảo mật, đọc hay hỏi KEY, đụng dữ liệu video. Không gửi gì ra mạng."""
import base64, ctypes, hashlib, json, os, shutil, subprocess, sys, urllib.request, uuid, zipfile
from pathlib import Path, PurePosixPath

GOC = Path(__file__).resolve().parent
KHOA_CONG_KHAI = "6YeSZ9LsxIpuBytAMNH_CwZVXhLgCwEjgwLdvizMoAA"      # khóa công khai ký bản phát hành SONNET Studio
CONG = int(os.environ.get("SONNET_PORT_BASE") or 8780)
AN = 0x08000000


class Dung(Exception):
    pass


# ---- kiểm chữ ký Ed25519 (RFC 8032), chỉ dùng thư viện chuẩn
_p = 2 ** 255 - 19; _q = 2 ** 252 + 27742317777372353535851937790883648493
_d = -121665 * pow(121666, _p - 2, _p) % _p; _I = pow(2, (_p - 1) // 4, _p)


def _x(y, dau):
    if y >= _p: return None
    x2 = (y * y - 1) * pow(_d * y * y + 1, _p - 2, _p) % _p
    if x2 == 0: return None if dau else 0
    x = pow(x2, (_p + 3) // 8, _p)
    if (x * x - x2) % _p: x = x * _I % _p
    if (x * x - x2) % _p: return None
    return _p - x if (x & 1) != dau else x


_gy = 4 * pow(5, _p - 2, _p) % _p; _G = (_x(_gy, 0), _gy, 1, _x(_gy, 0) * _gy % _p)


def _cong(P, Q):
    A, B = (P[1] - P[0]) * (Q[1] - Q[0]) % _p, (P[1] + P[0]) * (Q[1] + Q[0]) % _p
    C, D = 2 * P[3] * Q[3] * _d % _p, 2 * P[2] * Q[2] % _p
    E, F, G, H = B - A, D - C, D + C, B + A
    return E * F % _p, G * H % _p, F * G % _p, E * H % _p


def _nhan(s, P):
    Q = (0, 1, 1, 0)
    while s:
        if s & 1: Q = _cong(Q, P)
        P = _cong(P, P); s >>= 1
    return Q


def _diem(b):
    y = int.from_bytes(b, "little"); dau, y = y >> 255, y & ((1 << 255) - 1); x = _x(y, dau)
    return None if x is None else (x, y, 1, x * y % _p)


def dung_chu_ky(khoa, loi, ky):
    if len(khoa) != 32 or len(ky) != 64: return False
    A, R, s = _diem(khoa), _diem(ky[:32]), int.from_bytes(ky[32:], "little")
    if A is None or R is None or s >= _q: return False
    h = int.from_bytes(hashlib.sha512(ky[:32] + khoa + loi).digest(), "little") % _q
    P, Q = _nhan(s, _G), _cong(R, _nhan(h, A))
    return (P[0] * Q[2] - Q[0] * P[2]) % _p == 0 and (P[1] * Q[2] - Q[1] * P[2]) % _p == 0


def b64(s):
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


# ---- các bước
def so(v):
    return tuple(int(x) for x in v.strip().split("."))


def app_dang_chay():
    for c in range(CONG, CONG + 10):
        try:
            with urllib.request.urlopen("http://127.0.0.1:%d/api/ping" % c, timeout=0.4) as r:
                if json.load(r).get("app") == "sonnet-studio": return True
        except Exception:  # cổng không có gì trả lời
            pass
    return False


def kiem_may():
    if sys.getwindowsversion().major < 10 or sys.maxsize < 2 ** 32: raise Dung("Cần Windows 10 hoặc 11, bản 64-bit.")
    if any(x.lower() == "appdata" for x in GOC.parts): raise Dung("Không cài trong thư mục AppData. Hãy giải nén vào %USERPROFILE%\\SONNET Studio.")
    cu = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "SONNET Studio" / "app" / "VERSION"
    if cu.is_file(): raise Dung("Máy đã cài SONNET Studio bằng bộ cài .exe. App đó tự cập nhật, không cần cài thêm.")
    if app_dang_chay(): raise Dung("SONNET Studio đang chạy. Lưu việc, đóng app, đợi khoảng 2 phút rồi làm lại.")
    if shutil.disk_usage(GOC).free < 1 << 30: raise Dung("Ổ đĩa còn dưới 1 GB trống.")


def mo_goi():
    """Kiểm chữ ký, rồi từng tệp trong gói app theo danh sách đã ký. Trả (danh sách, tệp zip)."""
    try:
        m = json.loads((GOC / "goi" / "manifest.json").read_text(encoding="utf-8")); ky = b64((GOC / "goi" / "manifest.sig").read_text(encoding="ascii").strip())
    except (OSError, ValueError): raise Dung("Gói cài thiếu hoặc hỏng. Hãy tải lại.")
    loi = json.dumps(m, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    if not dung_chu_ky(b64(KHOA_CONG_KHAI), loi, ky): raise Dung("Chữ ký SONNET không đúng. KHÔNG cài gói này.")
    if "windows" not in m.get("platforms", []) or m.get("type") != "full": raise Dung("Gói này không dành cho Windows.")
    try:
        z = zipfile.ZipFile(GOC / "goi" / "app.zip"); ten = [i.filename for i in z.infolist() if not i.is_dir()]
        if len(ten) != len(set(ten)) or set(ten) != {f["path"] for f in m["files"]}: raise Dung("Gói app không khớp danh sách đã ký. KHÔNG cài gói này.")
        for f in m["files"]:
            pp = PurePosixPath(f["path"])
            if pp.is_absolute() or ".." in pp.parts or "\\" in f["path"] or ":" in f["path"]: raise Dung("Gói app có đường dẫn lạ. KHÔNG cài gói này.")
            i = z.getinfo(f["path"])
            if i.file_size != f["size"] or hashlib.sha256(z.read(i)).hexdigest() != f["sha256"]: raise Dung("Tệp %s không khớp chữ ký. KHÔNG cài gói này." % f["path"])
    except (OSError, zipfile.BadZipFile): raise Dung("Gói app hỏng. Hãy tải lại.")
    return m, z


def chep_app(m, z):
    app, moi, cu = GOC / "app", GOC / "app.moi", GOC / "app.cu"
    if (app / "VERSION").is_file() and so((app / "VERSION").read_text()) > so(m["version"]):
        print("App trong máy đang mới hơn gói này: giữ nguyên bản đang có."); return (app / "VERSION").read_text().strip()
    for d in (moi, cu):
        if d.exists(): shutil.rmtree(d)
    for f in m["files"]:
        d = moi / f["path"]; d.parent.mkdir(parents=True, exist_ok=True); d.write_bytes(z.read(f["path"]))
    for f in (GOC / "nen-app").iterdir(): shutil.copy2(f, moi / f.name)
    if app.exists(): app.rename(cu)
    try: moi.rename(app)
    except OSError:
        if cu.exists(): cu.rename(app)
        raise
    shutil.rmtree(cu, ignore_errors=True)
    return m["version"]


def thu_cong_cu():
    """Chạy thử đúng những thứ app dùng. Bị Windows chặn thì báo, không tìm cách vượt."""
    t = GOC / "tools"; hong = []
    for ten, lenh in (("FFmpeg", [t / "ffmpeg/bin/ffmpeg.exe", "-version"]), ("FFprobe", [t / "ffmpeg/bin/ffprobe.exe", "-version"]), ("Node", [t / "node/node.exe", "--version"]),
                      ("Thư viện Python", [GOC / "python/python.exe", "-c", "import numpy,PIL.Image,av,ctranslate2,onnxruntime,tokenizers,yaml,cffi,clr_loader,pystray,webview,faster_whisper"])):
        try:
            r = subprocess.run([str(x) for x in lenh], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180, creationflags=AN)
            if r.returncode: hong.append("%s: %s" % (ten, (r.stderr or r.stdout).strip()[-300:]))
        except (OSError, subprocess.TimeoutExpired) as e: hong.append("%s: %s" % (ten, e))
    if hong: raise Dung("App đã chép xong nhưng máy không chạy được:\n  " + "\n  ".join(hong) + "\nNếu là do Smart App Control hoặc phần mềm bảo mật chặn: DỪNG LẠI, đừng tắt bảo mật, chụp màn hình gửi hỗ trợ SONNET.")


def man_hinh():
    if os.environ.get("SONNET_THU_DESKTOP"): return Path(os.environ["SONNET_THU_DESKTOP"])      # chỉ để thử
    p = ctypes.c_wchar_p(); gid = (ctypes.c_byte * 16).from_buffer_copy(uuid.UUID("B4BFCC3A-DB2C-424C-B029-7FE99A87C641").bytes_le)
    if ctypes.windll.shell32.SHGetKnownFolderPath(ctypes.byref(gid), 0, None, ctypes.byref(p)): raise Dung("Không tìm được thư mục màn hình Desktop.")
    return Path(p.value)


def bieu_tuong():
    """Tạo lối tắt bằng giao diện Unicode của Windows (tên người dùng có dấu vẫn đúng)."""
    o = ctypes.windll.ole32; gid = lambda s: (ctypes.c_byte * 16).from_buffer_copy(uuid.UUID(s).bytes_le); W = ctypes.c_wchar_p; P = ctypes.c_void_p
    def goi(vat, so_thu_tu, kieu, *a):
        bang = ctypes.cast(ctypes.cast(vat, ctypes.POINTER(P))[0], ctypes.POINTER(P))
        kq = ctypes.WINFUNCTYPE(ctypes.c_long, P, *kieu)(bang[so_thu_tu])(vat, *a)
        if kq < 0: raise Dung("Không tạo được biểu tượng (mã 0x%08X)." % (kq & 0xFFFFFFFF))
    o.CoInitialize(None); lk, tep = P(), P(); dich = man_hinh() / "SONNET Studio.lnk"
    if o.CoCreateInstance(ctypes.byref(gid("00021401-0000-0000-C000-000000000046")), None, 1, ctypes.byref(gid("000214F9-0000-0000-C000-000000000046")), ctypes.byref(lk)) < 0: raise Dung("Không tạo được biểu tượng.")
    goi(lk, 20, [W], str(GOC / "python" / "pythonw.exe"))                  # SetPath
    goi(lk, 11, [W], '"%s"' % (GOC / "app" / "shell.py"))                 # SetArguments
    goi(lk, 9, [W], str(GOC / "app"))                                     # SetWorkingDirectory
    goi(lk, 17, [W, ctypes.c_int], str(GOC / "sonnet.ico"), 0)            # SetIconLocation
    goi(lk, 0, [P, P], ctypes.cast(gid("0000010B-0000-0000-C000-000000000046"), P), ctypes.cast(ctypes.byref(tep), P))      # lấy IPersistFile
    goi(tep, 6, [W, ctypes.c_int], str(dich), 1)                          # Save
    goi(tep, 2, []); goi(lk, 2, [])
    return dich


def cai():
    kiem_may(); m, z = mo_goi(); print("1/4 Chữ ký SONNET đúng, bản %s, %d tệp." % (m["version"], len(m["files"])), flush=True)
    with z: v = chep_app(m, z)
    print("2/4 Đã chép app bản %s." % v, flush=True)
    thu_cong_cu(); print("3/4 Công cụ dựng video chạy được trên máy này.", flush=True)
    print("4/4 Đã tạo biểu tượng: %s" % bieu_tuong())
    print("XONG. Người dùng tự bấm đúp biểu tượng SONNET Studio ngoài màn hình để mở, rồi tự nhập KEY trong app.")


def go():
    if not (GOC / "app" / ".ban-cai").is_file(): raise Dung("Không thấy SONNET Studio ở %s." % GOC)
    if app_dang_chay(): raise Dung("SONNET Studio đang chạy. Lưu việc, đóng app, đợi khoảng 2 phút rồi làm lại.")
    (man_hinh() / "SONNET Studio.lnk").unlink(missing_ok=True)
    for d in ("app", "app.moi", "app.cu", "tools", "goi", "nen-app"): shutil.rmtree(GOC / d, ignore_errors=True)
    print("Đã gỡ app. Video, sản phẩm và cài đặt của bạn vẫn giữ nguyên.")


if __name__ == "__main__":
    for s in (sys.stdout, sys.stderr): s.reconfigure(encoding="utf-8", errors="replace")
    viec = sys.argv[1] if len(sys.argv) > 1 else "cai"
    try:
        if viec == "kiem": kiem_may(); m, z = mo_goi(); z.close(); print("Đạt: chữ ký SONNET đúng, bản %s. Chưa cài gì." % m["version"])
        elif viec in ("cai", "go"): {"cai": cai, "go": go}[viec]()
        else: raise Dung("Lệnh không có: %s" % viec)
    except Dung as e: print("DỪNG: %s" % e); sys.exit(2)
    except OSError as e: print("DỪNG: không ghi hoặc đọc được tệp (%s)." % e); sys.exit(3)
