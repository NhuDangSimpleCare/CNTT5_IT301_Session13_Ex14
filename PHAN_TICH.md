# Phân tích và thiết kế: ghép chuyến đi chung

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `match_v1(requests)` | `requests: list[tuple[str, str, str]]` — danh sách yêu cầu `(mã_khách, điểm_đón, điểm_đến)` (không làm thay đổi list gốc) | `tuple[list[tuple[str, str]], list[str]]` gồm `(pairs, waiting)`: `pairs` là danh sách cặp `(khách_chờ, khách_mới)` theo thứ tự ghép; `waiting` là danh sách mã khách còn chờ theo thứ tự đặt | **Bẫy 1 (chiều ngược):** `(X, Y)` và `(Y, X)` là 2 tuple khác nhau nên không ghép.<br>**Bẫy 2 (viết khác kiểu):** chuẩn hóa bằng `route_of` nên `"mỹ đình "` và `"Mỹ Đình"` khớp nhau.<br>**Bẫy 3 (tự ghép):** cùng khách gửi lại trên tuyến đang chờ thì bỏ qua yêu cầu mới, không tự ghép và giữ nguyên vị trí chờ.<br>**Bẫy 4 (rỗng / hết chờ):** `requests = []` trả `([], [])`; ghép hết trả `(pairs, [])`.<br>**Bẫy 5 (lớn):** đúng trên mọi dữ liệu nhưng chạy chậm $O(n^2)$ khi nhiều tuyến. |
| `match_v2(requests)` | `requests: list[tuple[str, str, str]]` (không làm thay đổi list gốc) | `tuple[list[tuple[str, str]], list[str]]` — cho kết quả giống hệt `match_v1` trên mọi đầu vào | Xử lý đầy đủ các bẫy 1–4 giống hệt `match_v1`.<br>**Bẫy 5 (100.000 yêu cầu):** dùng bảng băm `dict` đạt $O(n)$ trung bình, xử lý xong 100.000 yêu cầu dưới 1 giây. |
| `match_lines(requests)` | `requests: list[tuple[str, str, str]]` | `list[str]`: mỗi cặp ghép là một dòng `"Ghép <A> + <B>"`, dòng cuối là `"Còn chờ: <danh sách cách nhau bởi ', '>"` | **Bẫy 4 (rỗng / không ai còn chờ):** dòng cuối là `"Còn chờ: không có"` (với `requests = []` trả `["Còn chờ: không có"]`).<br>**Bẫy 5 (100.000 yêu cầu):** gọi `match_v2` nên hoàn thành trong < 1 giây. |

## 2. Giải pháp 1

**Ý tưởng:**
Lưu hàng chờ dưới dạng một danh sách (`list`) các cặp `(tuyến, mã_khách)` theo đúng thứ tự đặt. Khi có yêu cầu mới, duyệt tuyến tính từ đầu danh sách chờ để tìm xem đã có khách chờ trên cùng tuyến chuẩn hóa hay chưa: nếu có và khác mã khách thì ghép cặp rồi xóa khách chờ khỏi danh sách; nếu trùng mã khách thì bỏ qua; nếu không thấy thì thêm vào cuối danh sách.

**Minh họa trên ví dụ ở mục 1:**
- `KH01` đặt `Mỹ Đình → Nội Bài`: hàng chờ rỗng → thêm `(("MỸ ĐÌNH", "NỘI BÀI"), "KH01")`.
- `KH03` đặt `mỹ đình  → nội bài`: chuẩn hóa thành `("MỸ ĐÌNH", "NỘI BÀI")`, duyệt thấy khớp `KH01` (khác `KH03`) → ghép `("KH01", "KH03")`, xóa `KH01` khỏi hàng chờ.
- `KH04` đặt `Nội Bài → Mỹ Đình`: chuẩn hóa thành `("NỘI BÀI", "MỸ ĐÌNH")`, hàng chờ không có tuyến này → thêm `(("NỘI BÀI", "MỸ ĐÌNH"), "KH04")`.

**Mã giả:**
```text
HÀM match_v1(requests):
    pairs ← []
    waiting_list ← []
    VỚI MỖI (customer, pickup, dropoff) TRONG requests:
        route ← route_of(pickup, dropoff)
        tìm vị trí idx đầu tiên trong waiting_list có wait_route == route
        NẾU tìm thấy idx:
            waiting_customer ← waiting_list[idx].customer
            NẾU waiting_customer != customer:
                thêm (waiting_customer, customer) vào pairs
                xóa phần tử tại idx khỏi waiting_list
        NGƯỢC LẠI:
            thêm (route, customer) vào cuối waiting_list
    TRẢ VỀ (pairs, danh sách customer trong waiting_list)
```

## 3. Giải pháp 2

**Ý tưởng:**
Nhận xét rằng trên mỗi tuyến tại một thời điểm có **tối đa một khách đang chờ** (vì khách thứ hai khác mã đến sẽ lập tức được ghép cặp và giải phóng tuyến). Do đó ta dùng bảng băm (`dict`) ánh xạ trực tiếp `tuyến -> mã_khách` để kiểm tra, thêm và xóa khách chờ với chi phí trung bình $O(1)$; đồng thời `dict` trong Python 3.7+ bảo toàn đúng thứ tự chèn nên `list(waiting_by_route.values())` cho ra đúng thứ tự đặt của các khách còn chờ.

**Minh họa trên ví dụ ở mục 1:**
- `KH01` đặt `Mỹ Đình → Nội Bài`: tuyến chưa có trong `dict` → gán `waiting[("MỸ ĐÌNH", "NỘI BÀI")] = "KH01"`.
- `KH03` đặt `mỹ đình  → nội bài`: chuẩn hóa thành `("MỸ ĐÌNH", "NỘI BÀI")`, tra `dict` thấy `"KH01"` (khác `"KH03"`) → ghép `("KH01", "KH03")`, xóa khóa `("MỸ ĐÌNH", "NỘI BÀI")` khỏi `dict`.
- `KH04` đặt `Nội Bài → Mỹ Đình`: khóa `("NỘI BÀI", "MỸ ĐÌNH")` chưa có trong `dict` → gán `waiting[("NỘI BÀI", "MỸ ĐÌNH")] = "KH04"`.

**Mã giả:**
```text
HÀM match_v2(requests):
    pairs ← []
    waiting_by_route ← {}
    VỚI MỖI (customer, pickup, dropoff) TRONG requests:
        route ← route_of(pickup, dropoff)
        NẾU route CÓ TRONG waiting_by_route:
            waiting_customer ← waiting_by_route[route]
            NẾU waiting_customer != customer:
                thêm (waiting_customer, customer) vào pairs
                xóa khóa route khỏi waiting_by_route
        NGƯỢC LẠI:
            waiting_by_route[route] ← customer
    TRẢ VỀ (pairs, danh sách giá trị của waiting_by_route)
```

## 4. Đo thời gian và số thao tác

Kịch bản đo: $n$ yêu cầu trên $n$ tuyến hoàn toàn khác nhau (không có cặp nào được ghép — trường hợp xấu nhất cho duyệt tuyến tính). Đo thời gian bằng `timeit` (lấy trung bình 3 lần chạy với GP1, 10 lần chạy với GP2).

| Kích thước ($n$) | Giải pháp 1 (giây) | Giải pháp 2 (giây) | Số thao tác GP1 (so sánh tuyến) | Số thao tác GP2 (tra cứu bảng băm) |
|---|---|---|---|---|
| `2.000` | `0.122338` | `0.000865` | `1.999.000` | `2.000` |
| `4.000` | `0.598456` | `0.001518` | `7.998.000` | `4.000` |
| `8.000` | `2.590044` | `0.004153` | `31.996.000` | `8.000` |

**Phiên bản Python và máy đo:**
- Python: `3.14.6`
- Hệ điều hành: `Windows 11 (10.0.26300)`
- CPU: `13th Gen Intel(R) Core(TM) i5-13500HX`

**Nhận xét số đo:** Khi $n$ tăng gấp đôi (`2.000 → 4.000 → 8.000`), số phép so sánh của GP1 tăng gấp ~4 lần theo công thức $\frac{n(n-1)}{2}$ và thời gian tăng từ `0.12s` lên `2.59s`. Trong khi đó GP2 chỉ tăng tuyến tính ~2 lần; tại $n = 8.000$, GP2 nhanh hơn GP1 hơn **620 lần** (`0.004s` so với `2.59s`).

## 5. So sánh

| Tiêu chí | Giải pháp 1 (`list` duyệt tuyến tính) | Giải pháp 2 (`dict` bảng băm) |
|---|---|---|
| Thời gian (Big-O) | $O(n^2)$ trong trường hợp xấu nhất (nhiều tuyến khác nhau); $O(n)$ nếu luôn ghép ngay | $O(n)$ trung bình (mỗi thao tác tra cứu/thêm/xóa là $O(1)$ trung bình); $O(n^2)$ xấu nhất lý thuyết khi va chạm băm toàn bộ |
| Bộ nhớ phụ (Big-O) | $O(n)$ (lưu tối đa $n$ phần tử trong `waiting_list` và `pairs`) | $O(n)$ (lưu tối đa $n$ cặp khóa–giá trị trong `waiting_by_route` và `pairs`, hệ số hằng lớn hơn `list` một chút) |
| Kết quả đo | Rất chậm khi $n$ lớn: `2.59s` ở $n = 8.000$ (ước tính > 5 phút ở $n = 100.000$) | Rất nhanh: `0.004s` ở $n = 8.000$ và xử lý 100.000 yêu cầu dưới 1 giây |
| Dễ đọc, dễ bảo trì | Dễ hiểu nhưng cần vòng lặp phụ tìm chỉ số và xử lý `pop(idx)` | Ngắn gọn, trực quan hơn (`route in waiting_by_route`, `del`), dễ bảo trì |
| Phù hợp với bối cảnh | Không phù hợp giờ cao điểm (100.000 yêu cầu, hàng chục nghìn tuyến sẽ gây nghẽn) | Rất phù hợp với hệ thống điều phối thời gian thực của Xanh SM |

**Giải pháp được chọn và lý do:**
Chọn **Giải pháp 2 (`match_v2`)** cho hàm hiển thị `match_lines`. Dựa trên bảng so sánh: cả hai giải pháp cùng có bộ nhớ phụ $O(n)$, nhưng Giải pháp 2 vượt trội hoàn toàn về thời gian chạy ($O(n)$ trung bình so với $O(n^2)$), nhanh hơn trên 620 lần ở $n = 8.000$, đáp ứng chặt chẽ yêu cầu xử lý 100.000 yêu cầu trên 50.000 tuyến trong dưới 1 giây của giờ cao điểm sân bay, đồng thời mã nguồn ngắn gọn và dễ bảo trì hơn.

## 6. Chạy tay

Ký hiệu viết tắt tuyến chuẩn hóa:
- `MĐ→NB`: `("MỸ ĐÌNH", "NỘI BÀI")`
- `HK→NB`: `("HOÀN KIẾM", "NỘI BÀI")`
- `NB→MĐ`: `("NỘI BÀI", "MỸ ĐÌNH")`
- `CG→HĐ`: `("CẦU GIẤY", "HÀ ĐÔNG")`

| Yêu cầu | Giải pháp 1 (hàng chờ `waiting_list`) | Giải pháp 2 (hàng chờ `waiting_by_route`) | Cặp đã ghép (`pairs`) |
|---|---|---|---|
| 1. `("KH01", "Mỹ Đình", "Nội Bài")` | `[(MĐ→NB, KH01)]` *(0 so sánh)* | `{MĐ→NB: KH01}` *(1 tra cứu)* | `[]` |
| 2. `("KH02", "Hoàn Kiếm", "Nội Bài")` | `[(MĐ→NB, KH01), (HK→NB, KH02)]` *(1 so sánh)* | `{MĐ→NB: KH01, HK→NB: KH02}` *(1 tra cứu)* | `[]` |
| 3. `("KH03", "mỹ đình ", "nội bài")` | `[(HK→NB, KH02)]` *(1 so sánh, khớp vị trí 0)* | `{HK→NB: KH02}` *(1 tra cứu, khớp)* | `[("KH01", "KH03")]` |
| 4. `("KH04", "Nội Bài", "Mỹ Đình")` | `[(HK→NB, KH02), (NB→MĐ, KH04)]` *(1 so sánh)* | `{HK→NB: KH02, NB→MĐ: KH04}` *(1 tra cứu)* | `[("KH01", "KH03")]` |
| 5. `("KH05", "Hoàn Kiếm", "Nội Bài")` | `[(NB→MĐ, KH04)]` *(1 so sánh, khớp vị trí 0)* | `{NB→MĐ: KH04}` *(1 tra cứu, khớp)* | `[("KH01", "KH03"), ("KH02", "KH05")]` |
| 6. `("KH06", "Mỹ Đình", "Nội Bài")` | `[(NB→MĐ, KH04), (MĐ→NB, KH06)]` *(1 so sánh)* | `{NB→MĐ: KH04, MĐ→NB: KH06}` *(1 tra cứu)* | `[("KH01", "KH03"), ("KH02", "KH05")]` |
| 7. `("KH06", "Mỹ Đình", "Nội Bài")` | `[(NB→MĐ, KH04), (MĐ→NB, KH06)]` *(2 so sánh, trùng KH06 nên bỏ qua)* | `{NB→MĐ: KH04, MĐ→NB: KH06}` *(1 tra cứu, trùng KH06 nên bỏ qua)* | `[("KH01", "KH03"), ("KH02", "KH05")]` |
| 8. `("KH07", "Cầu Giấy", "Hà Đông")` | `[(NB→MĐ, KH04), (MĐ→NB, KH06), (CG→HĐ, KH07)]` *(2 so sánh)* | `{NB→MĐ: KH04, MĐ→NB: KH06, CG→HĐ: KH07}` *(1 tra cứu)* | `[("KH01", "KH03"), ("KH02", "KH05")]` |

Số phép so sánh: giải pháp 1 là **9 phép so sánh tuyến** (`0 + 1 + 1 + 1 + 1 + 1 + 2 + 2`), giải pháp 2 là **8 phép tra cứu bảng băm** (mỗi yêu cầu 1 phép tra cứu $O(1)$).
