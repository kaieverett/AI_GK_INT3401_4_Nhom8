# Bài tập lớn giữa kỳ: Tác nhân chơi cờ Caro 9×9 (MiniMax Alpha-Beta & MCTS UCT)

- **Học phần:** Trí tuệ nhân tạo (Năm học 2026 – 2027)
- **Mã lớp học phần:** INT3401 4
- **Nhóm thực hiện:** Nhóm 8
- **Đề tài:** Xây dựng và đánh giá tác nhân chơi cờ Caro 9×9 với **MiniMax kết hợp cắt tỉa Alpha-Beta**, **Monte Carlo Tree Search (MCTS) kết hợp UCT**, và mở rộng cải tiến pha mô phỏng bằng **Heuristic Rollout**.

---

## 1. Giới thiệu bài toán

Trò chơi cờ Caro trên bàn cờ kích thước **9×9** (81 ô):
- Hai người chơi **X** (đi trước, `+1`) và **O** (đi sau, `-1`) lần lượt đặt quân vào ô trống (`0`).
- Thắng ngay khi tạo được **ít nhất 5 quân liên tiếp** theo hàng ngang, cột dọc hoặc hai đường chéo (không áp dụng luật cấm chuỗi dài hơn 5 quân và không xét luật chặn hai đầu).
- Hòa khi cả 81 ô đã được đánh mà chưa bên nào thắng.

---

## 2. Cấu trúc thư mục

```text
.
├── BaoCao/
│   ├── BaoCao_BTL_AI_INT3401_4_Nhom8.pdf     # Báo cáo bài tập lớn (PDF)
│   └── BaoCao_BTL_AI_INT3401_4_Nhom8.docx    # Bản Word chỉnh sửa được
├── Slide/
│   ├── Slide_BTL_AI_INT3401_4_Nhom8.pptx     # Slide thuyết trình PowerPoint (11 slide 16:9)
│   └── Slide_BTL_AI_INT3401_4_Nhom8.pdf      # Slide PDF xuất đồng bộ từ PPTX
├── MaNguon/
│   ├── main.py                               # Điểm khởi chạy chính (GUI / CLI / --exp / --plot)
│   ├── run_windows.bat                       # Khởi chạy nhanh 1-click trên Windows
│   ├── README.md                             # Hướng dẫn chi tiết cài đặt & sử dụng
│   ├── requirements.txt                      # Thư viện tùy chọn để vẽ lại biểu đồ
│   ├── core/
│   │   ├── board.py                          # Lõi bàn cờ 9×9, kiểm tra thắng cục bộ, lọc ứng viên
│   │   └── evaluator.py                      # Hàm đánh giá trạng thái & sắp xếp nước đi
│   ├── agents/
│   │   ├── base_agent.py                     # Lớp cơ sở BaseAgent
│   │   ├── random_agent.py                   # Tác nhân đi ngẫu nhiên
│   │   ├── minimax_agent.py                  # MiniMax + cắt tỉa Alpha-Beta
│   │   ├── mcts_agent.py                     # MCTS + UCT 4 giai đoạn
│   │   └── mcts_heuristic_agent.py           # Mở rộng MCTS với Epsilon-Greedy Heuristic Rollout
│   ├── ui/
│   │   ├── gui.py                            # Giao diện đồ họa Tkinter
│   │   └── cli.py                            # Giao diện dòng lệnh CLI
│   ├── experiments/
│   │   ├── run_experiments.py                # Chạy tự động thực nghiệm đối sánh (SEED = 2026)
│   │   └── plot_charts.py                    # Vẽ 5 đồ thị PNG từ kết quả CSV/JSON
│   └── results/                              # Dữ liệu CSV, JSON và 5 biểu đồ PNG
└── README.md
```

---

## 3. Hướng dẫn chạy chương trình

Toàn bộ trò chơi, các thuật toán AI và bộ chạy thực nghiệm chỉ dùng **thư viện chuẩn của Python 3** (không cần cài thêm gói ngoài).

- **Trên Windows:** Mở thư mục `MaNguon/` và nhấp đúp `run_windows.bat`, hoặc chạy qua Command Prompt / PowerShell:

```bash
cd MaNguon

# Chạy giao diện đồ họa Tkinter (mặc định)
python main.py          # hoặc python3 main.py trên Linux/macOS

# Chạy giao diện dòng lệnh (CLI)
python main.py --cli

# Chạy lại toàn bộ thực nghiệm đối sánh (SEED = 2026)
python main.py --exp

# Vẽ lại 5 biểu đồ PNG (cần pip install -r requirements.txt)
python main.py --plot
```

---

## 4. Tóm tắt kết quả thực nghiệm

Mỗi cặp đối đầu chạy **20 ván** (10 thế khai cuộc 2 nước cân bằng ở trung tâm, hoán đổi đi trước X và đi sau O), cố định `RANDOM_SEED = 2026`:

| Tác nhân A | Tác nhân B | Thắng - Hòa - Thua (A) | Tỷ lệ thắng (A) | Thời gian TB/nước (A) |
| :--- | :--- | :---: | :---: | :---: |
| MiniMax Alpha-Beta (d=2) | Random | 20 - 0 - 0 | 100.0% | 1.7 ms |
| MCTS cơ bản (c=1.4, 300 lượt) | Random | 20 - 0 - 0 | 100.0% | 39.2 ms |
| MCTS cơ bản (c=1.4, 300 lượt) | MiniMax Alpha-Beta (d=2) | 0 - 0 - 20 | 0.0% | 33.9 ms |
| MCTS Heuristic (c=1.4, 300 lượt) | MCTS cơ bản (c=1.4, 300 lượt) | 20 - 0 - 0 | 100.0% | 306.7 ms |
| MCTS Heuristic (c=1.4, 300 lượt) | MiniMax Alpha-Beta (d=2) | 1 - 2 - 17 | 5.0% | 372.9 ms |

---

## 5. Danh sách thành viên Nhóm 8

| STT | Họ và tên | Mã sinh viên | Phần việc chính | Tỷ lệ |
| :---: | :--- | :---: | :--- | :---: |
| 1 | Bùi Thế Trung Kiên | 24020187 | Lõi bàn cờ 9×9, hàm lượng giá và MiniMax Alpha-Beta | 25% |
| 2 | Nguyễn Hải Anh | 24020015 | MCTS kết hợp UCT và mở rộng Heuristic Rollout | 25% |
| 3 | Vũ Thu Huyền | 22025531 | Kịch bản thực nghiệm, thu thập số liệu và vẽ đồ thị | 25% |
| 4 | Kiều Văn Tùng | 22026549 | Giao diện Tkinter/CLI, kiểm thử thế cờ, tổng hợp báo cáo | 25% |
