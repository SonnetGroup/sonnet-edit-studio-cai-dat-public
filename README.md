# SONNET Studio cho Windows

App cắt, ghép và làm đẹp video bán hàng, chạy ngay trên máy của bạn. Website chính thức: https://studio.sonnetgroup.net

## Cài bằng Claude

Mở app Claude trên máy tính, vào mục **Code**, dán câu này:

> Cài SONNET Studio giúp tôi theo hướng dẫn ở https://github.com/SonnetGroup/sonnet-edit-studio-cai-dat-public

Claude hỏi trước khi tải thì bấm đồng ý. Cài xong, bạn bấm đúp biểu tượng **SONNET Studio** ngoài màn hình và tự dán KEY vào app. **Đừng gửi KEY cho Claude.**

Claude trên web và điện thoại không cài được app vào máy. Bản này chưa dùng cho máy Mac.

---

## Các bước cài (cho Claude, hoặc người muốn tự làm)

Bản 1.0.3. Tải khoảng 257 MB, cần 2 GB trống. Không cần quyền quản trị.

**Giới hạn khi cài:**
- Cho người dùng biết sẽ tải gì, cài vào đâu, và chờ họ đồng ý trước khi tải.
- Không tắt hay nới lỏng Smart App Control, Defender hoặc phần mềm bảo mật nào. Bị chặn thì dừng và báo.
- Không hỏi, đọc hay nhập KEY. Người dùng tự dán trong app.
- Mã băm hoặc chữ ký sai thì dừng, không cài.
- Không tự mở app. Người dùng mở bằng biểu tượng ngoài màn hình, để app dùng đúng nơi lưu dữ liệu của họ.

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

## Cập nhật
App tự báo khi có bản mới. Không cần cài lại.

## Gỡ
Đóng app, đợi khoảng 2 phút, rồi bấm đúp `Go-SONNET-Studio.cmd` trong thư mục `SONNET Studio`. Video, sản phẩm và cài đặt được giữ lại.

## Khi gặp lỗi
| Thấy | Làm |
|---|---|
| Smart App Control hoặc phần mềm bảo mật chặn | Dừng lại, chụp màn hình gửi hỗ trợ SONNET |
| "SONNET Studio đang chạy" | Đóng app, đợi 2 phút, làm lại bước 2 |
| "Máy đã cài SONNET Studio bằng bộ cài .exe" | Không cần cài thêm, mở app đang có |
| Chưa có KEY hoặc KEY báo sai | Nhắn người đã gửi KEY cho bạn |

## Phần mềm đi kèm
Gói có Python, Node.js, các thư viện Python và FFmpeg 9.1 (GPL phiên bản 3). Mã nguồn FFmpeg nằm cùng chỗ tải ở mục Releases. Danh sách đầy đủ ở tệp `THIRD-PARTY-NOTICES.txt` trong thư mục `app` sau khi cài.
