# SONNET Studio cho Windows và Mac

App cắt, ghép và làm đẹp video bán hàng, chạy ngay trên máy của bạn. Website chính thức: https://studio.sonnetgroup.net

## Cài bằng Claude

Mở app Claude trên máy tính, vào mục **Code**, dán câu này:

> Cài SONNET Studio giúp tôi theo hướng dẫn ở https://github.com/SonnetGroup/sonnet-edit-studio-cai-dat-public

Claude hỏi trước khi tải thì bấm đồng ý. Cài xong, bạn bấm đúp biểu tượng **SONNET Studio** ngoài màn hình và tự dán KEY vào app. **Đừng gửi KEY cho Claude.**

Claude tự nhận ra máy Windows hay Mac và tải đúng bản.

- **Windows:** Windows 10 hoặc 11, 64-bit.
- **Mac (bản thử nghiệm):** chip Apple M1 trở lên, macOS 14 trở lên. Chưa có bản cho Mac chip Intel.

Claude trên web và điện thoại không cài được app vào máy.

---

## Các bước cài (cho Claude, hoặc người muốn tự làm)

Bản 1.0.3. Xem máy dùng hệ điều hành nào rồi làm **đúng một** phần: [Windows](#windows) hoặc [Mac](#mac). Tải khoảng 250 MB, cần 2 GB trống.

**Giới hạn khi cài:**
- Cho người dùng biết sẽ tải gì, cài vào đâu, và chờ họ đồng ý trước khi tải.
- Không tắt hay nới lỏng Smart App Control, Defender, Gatekeeper hoặc phần mềm bảo mật nào. Bị chặn thì dừng và báo.
- Không hỏi, đọc hay nhập KEY. Người dùng tự dán trong app.
- Mã băm hoặc chữ ký sai thì dừng, không cài.
- Không tự mở app. Người dùng mở bằng biểu tượng ngoài màn hình, để app dùng đúng nơi lưu dữ liệu của họ.

### Windows

Không cần quyền quản trị.

**1. Tải và kiểm mã băm** (PowerShell):

```powershell
$d = "$env:USERPROFILE\SONNET Studio"
$z = "$env:USERPROFILE\Downloads\SONNET-Studio-1.0.3-windows.zip"
$ProgressPreference = "SilentlyContinue"
Invoke-WebRequest -UseBasicParsing -OutFile $z "https://github.com/SonnetGroup/sonnet-edit-studio-cai-dat-public/releases/download/v1.0.3/SONNET-Studio-1.0.3-windows.zip"
(Get-FileHash $z -Algorithm SHA256).Hash -eq "e9a0f96c0f10d755380b55e24394ff0405f71817b370459d2a9a6fa3ea8744a5"
```

Dòng cuối phải là `True`. Khác `True` thì dừng.

**2. Giải nén và cài.** App SONNET Studio phải đang đóng:

```powershell
New-Item -ItemType Directory -Force $d | Out-Null
Expand-Archive -LiteralPath $z -DestinationPath $d -Force
& "$d\python\python.exe" "$d\cai.py"
```

`cai.py` kiểm chữ ký SONNET trên gói app, chép app, chạy thử công cụ và tạo biểu tượng. Mã nguồn của nó nằm ngay trong kho này. Dòng cuối là `XONG` thì đã cài được. Dòng bắt đầu bằng `DỪNG` thì báo nguyên văn cho người dùng.

**3. Báo người dùng:** bấm đúp biểu tượng SONNET Studio ngoài màn hình, dán KEY, bấm Kích hoạt. Lần đầu app tự tải phần nghe lời nói, cần có mạng. Tệp zip trong Downloads có thể xóa.

### Mac

Bản thử nghiệm: nói rõ điều này với người dùng trước khi tải. Bản này chưa đăng ký với Apple.

**1. Kiểm máy, tải và kiểm mã băm** (Terminal):

```bash
[ "$(uname -m)" = arm64 ] && [ "$(sw_vers -productVersion | cut -d. -f1)" -ge 14 ] && echo "MAY DAT" || echo "MAY CHUA HO TRO"
z="$HOME/Downloads/SONNET-Studio-1.0.3-mac-arm64.dmg"
curl -L --fail --retry 3 -o "$z" "https://github.com/SonnetGroup/sonnet-edit-studio-cai-dat-public/releases/download/v1.0.3/SONNET-Studio-1.0.3-mac-arm64.dmg"
echo "a64bb4459981fecef6ff5f9f96c699d3813a4360a80c84f4c22bf157102a6f36  $z" | shasum -a 256 -c -
```

Thấy `MAY CHUA HO TRO` thì dừng. Dòng cuối phải kết thúc bằng `OK`, khác thì dừng.

**2. Cài vào Applications.** Máy đã có SONNET Studio thì lệnh tự dừng, vì app đó tự cập nhật:

```bash
z="$HOME/Downloads/SONNET-Studio-1.0.3-mac-arm64.dmg"
a="/Applications/SONNET Studio.app"
if [ -e "$a" ]; then echo "DUNG: may da co SONNET Studio"; else
  m="$(mktemp -d)"
  hdiutil attach -nobrowse -readonly -quiet -mountpoint "$m" "$z" && ditto "$m/SONNET Studio.app" "$a" && codesign --verify --deep --strict "$a" && echo "XONG" || echo "DUNG: cai khong thanh cong"
  hdiutil detach -quiet "$m"
fi
```

**3. Báo người dùng:** mở **SONNET Studio** trong thư mục Applications, dán KEY, bấm Kích hoạt. Nếu macOS báo chưa kiểm tra được app, người dùng tự quyết định và tự làm: bấm **Xong**, vào **Cài đặt hệ thống**, **Quyền riêng tư & Bảo mật**, kéo xuống phần **Bảo mật**, bấm **Vẫn mở**. Claude không làm thay bước này và không dùng lệnh để bỏ cảnh báo. Nếu máy báo app "bị hỏng" thì dừng, chụp màn hình gửi hỗ trợ.

## Cập nhật
App tự báo khi có bản mới. Không cần cài lại.

## Gỡ
Đóng app, đợi khoảng 2 phút.
- **Windows:** bấm đúp `Go-SONNET-Studio.cmd` trong thư mục `SONNET Studio`.
- **Mac:** kéo SONNET Studio trong Applications vào Thùng rác.

Video, sản phẩm và cài đặt được giữ lại.

## Khi gặp lỗi
| Thấy | Làm |
|---|---|
| Smart App Control hoặc phần mềm bảo mật chặn | Dừng lại, chụp màn hình gửi hỗ trợ SONNET |
| "SONNET Studio đang chạy" | Đóng app, đợi 2 phút, làm lại bước 2 |
| "Máy đã cài SONNET Studio bằng bộ cài .exe" | Không cần cài thêm, mở app đang có |
| Chưa có KEY hoặc KEY báo sai | Nhắn người đã gửi KEY cho bạn |

## Phần mềm đi kèm
Gói có Python, Node.js, các thư viện Python và FFmpeg 9.1 (GPL phiên bản 3). Mã nguồn FFmpeg nằm cùng chỗ tải ở mục Releases. Danh sách đầy đủ ở tệp `THIRD-PARTY-NOTICES.txt` trong thư mục `app` sau khi cài.
