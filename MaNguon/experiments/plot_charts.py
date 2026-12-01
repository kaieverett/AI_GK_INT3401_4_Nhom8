"""
File: experiments/plot_charts.py
Mô tả: Đọc dữ liệu thực nghiệm từ `results/experiment_summary.json` và vẽ 5 đồ thị
       phục vụ báo cáo và slide thuyết trình.
"""

import json
import os
import sys
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS_DIR = os.path.join(ROOT_DIR, "results")
CHARTS_DIR = os.path.join(RESULTS_DIR, "charts")

# Bảng màu học thuật dịu mắt, dễ đọc khi in hoặc chiếu slide
COLOR_NAVY = "#2B5B84"
COLOR_TEAL = "#2E7D5B"
COLOR_AMBER = "#D9822B"
COLOR_RED = "#C0483E"
COLOR_GRAY = "#7D8790"
COLOR_DARK = "#222831"


def style_axis(ax: Any) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#555555")
    ax.spines["bottom"].set_color("#555555")
    ax.tick_params(colors=COLOR_DARK, labelsize=9.5)
    ax.grid(axis="y", linestyle="--", linewidth=0.6, alpha=0.35, color="#888888")
    ax.set_axisbelow(True)


def save_fig(fig: Any, filename: str) -> str:
    os.makedirs(CHARTS_DIR, exist_ok=True)
    path = os.path.join(CHARTS_DIR, filename)
    fig.savefig(path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  [OK] Đã xuất đồ thị: {path}")
    return path


def generate_all_charts() -> None:
    reconfigure = getattr(sys.stdout, "reconfigure", None)
    if callable(reconfigure):
        try:
            reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    summary_path = os.path.join(RESULTS_DIR, "experiment_summary.json")
    if not os.path.exists(summary_path):
        raise FileNotFoundError(
            f"Không tìm thấy {summary_path}. Hãy chạy run_experiments.py trước."
        )

    with open(summary_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    plt.rcParams["font.sans-serif"] = ["Lato", "Segoe UI", "DejaVu Sans", "Liberation Sans", "Arial"]
    plt.rcParams["axes.unicode_minus"] = False

    # -------------------------------------------------------------------------
    # 1. Đối sánh trực tiếp giữa các thuật toán
    # -------------------------------------------------------------------------
    h2h = data["head_to_head"]
    labels = [
        "MiniMax (d=2)\nvs Random",
        "MCTS cơ bản\nvs Random",
        "MCTS cơ bản\nvs MiniMax (d=2)",
        "MCTS Heuristic\nvs MCTS cơ bản",
        "MCTS Heuristic\nvs MiniMax (d=2)",
    ]
    win_rates = [row["win_rate_pct"] for row in h2h]
    draw_rates = [row["draw_rate_pct"] for row in h2h]
    loss_rates = [row["loss_rate_pct"] for row in h2h]

    x = np.arange(len(labels))
    width = 0.5

    fig, ax = plt.subplots(figsize=(9.2, 4.8))
    ax.bar(x, win_rates, width, label="Thắng (%)", color=COLOR_NAVY)
    ax.bar(x, draw_rates, width, bottom=win_rates, label="Hòa (%)", color=COLOR_AMBER)
    bottom_loss = [w + d for w, d in zip(win_rates, draw_rates)]
    ax.bar(x, loss_rates, width, bottom=bottom_loss, label="Thua (%)", color=COLOR_RED)

    style_axis(ax)
    ax.set_ylabel("Tỷ lệ (%)", fontsize=10.5, color=COLOR_DARK)
    ax.set_title(
        "Kết quả đối đầu trực tiếp giữa các tác nhân (20 ván/cặp, hoán đổi đi trước)",
        fontsize=11.5,
        fontweight="bold",
        color=COLOR_DARK,
        pad=12,
    )
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9.2)
    ax.set_ylim(0, 114)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.02), ncol=3, frameon=False, fontsize=9.5)

    for i in range(len(labels)):
        if win_rates[i] >= 8:
            ax.text(i, win_rates[i] / 2, f"{win_rates[i]:.0f}%", ha="center", va="center", color="white", fontweight="bold", fontsize=9.5)
        elif win_rates[i] > 0:
            ax.text(i, win_rates[i] / 2, f"{win_rates[i]:.0f}%", ha="center", va="center", color="white", fontweight="bold", fontsize=8)
        if draw_rates[i] >= 8:
            ax.text(i, win_rates[i] + draw_rates[i] / 2, f"{draw_rates[i]:.0f}%", ha="center", va="center", color="white", fontweight="bold", fontsize=9)
        if loss_rates[i] >= 8:
            ax.text(i, bottom_loss[i] + loss_rates[i] / 2, f"{loss_rates[i]:.0f}%", ha="center", va="center", color="white", fontweight="bold", fontsize=9.5)

    save_fig(fig, "chart1_head_to_head.png")

    # -------------------------------------------------------------------------
    # 2. Khảo sát tham số UCT c trong {0.5, 1.0, 1.4, 2.0}
    # -------------------------------------------------------------------------
    c_data = data["c_sensitivity"]
    c_vals = [str(row["c"]) for row in c_data]
    c_win = [row["win_rate_pct"] for row in c_data]
    c_loss = [row["loss_rate_pct"] for row in c_data]

    fig, ax = plt.subplots(figsize=(8.2, 4.6))
    x_c = np.arange(len(c_vals))
    w_bar = 0.30

    b_win = ax.bar(x_c - w_bar / 2, c_win, w_bar, label="Tỷ lệ thắng (%)", color=COLOR_TEAL)
    b_loss = ax.bar(x_c + w_bar / 2, c_loss, w_bar, label="Tỷ lệ thua (%)", color=COLOR_RED, alpha=0.88)
    ax.plot(x_c - w_bar / 2, c_win, color="#1B4D38", marker="o", markersize=6, linewidth=1.6, linestyle="--", label="Xu hướng tỷ lệ thắng")

    style_axis(ax)
    ax.set_xlabel("Hằng số khám phá UCT (c)", fontsize=10.5, color=COLOR_DARK)
    ax.set_ylabel("Tỷ lệ (%)", fontsize=10.5, color=COLOR_DARK)
    ax.set_title(
        "Ảnh hưởng của tham số c đến tỷ lệ thắng của MCTS (300 lượt mô phỏng)",
        fontsize=11.5,
        fontweight="bold",
        color=COLOR_DARK,
        pad=12,
    )
    ax.set_xticks(x_c)
    ax.set_xticklabels([f"c = {v}" for v in c_vals], fontsize=10)
    ax.set_ylim(0, 102)
    ax.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="#dddddd", fontsize=9)

    for rect in b_win:
        h = rect.get_height()
        ax.text(rect.get_x() + rect.get_width() / 2.0, h + 1.8, f"{h:.0f}%", ha="center", va="bottom", fontsize=9.5, fontweight="bold", color=COLOR_TEAL)
    for rect in b_loss:
        h = rect.get_height()
        ax.text(rect.get_x() + rect.get_width() / 2.0, h + 1.8, f"{h:.0f}%", ha="center", va="bottom", fontsize=9, color=COLOR_RED)

    save_fig(fig, "chart2_c_sensitivity.png")

    # -------------------------------------------------------------------------
    # 3. Khảo sát số lượt mô phỏng {100, 300, 500}
    # -------------------------------------------------------------------------
    it_data = data["iter_sensitivity"]
    it_vals = [str(row["iterations"]) for row in it_data]
    it_win = [row["win_rate_pct"] for row in it_data]
    it_time_ms = [row["avg_time_a_sec"] * 1000.0 for row in it_data]

    fig, ax1 = plt.subplots(figsize=(8.2, 4.6))
    x_it = np.arange(len(it_vals))

    bars = ax1.bar(x_it - 0.16, it_win, width=0.32, color=COLOR_NAVY, alpha=0.9, label="Tỷ lệ thắng (%)")
    style_axis(ax1)
    ax1.set_xlabel("Số lượt mô phỏng mỗi nước đi (iterations)", fontsize=10.5, color=COLOR_DARK)
    ax1.set_ylabel("Tỷ lệ thắng (%)", color=COLOR_NAVY, fontsize=10.5)
    ax1.tick_params(axis="y", labelcolor=COLOR_NAVY)
    ax1.set_ylim(0, 108)
    ax1.set_xticks(x_it)
    ax1.set_xticklabels([f"{v} lượt" for v in it_vals], fontsize=10)

    for rect in bars:
        h = rect.get_height()
        ax1.text(rect.get_x() + rect.get_width() / 2.0, h + 2.0, f"{h:.0f}%", ha="center", va="bottom", color=COLOR_NAVY, fontweight="bold", fontsize=9.5)

    ax2 = ax1.twinx()
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_color("#555555")
    ax2.plot(x_it + 0.16, it_time_ms, color=COLOR_AMBER, marker="s", markersize=7, linewidth=2.2, label="Thời gian TB/nước (ms)")
    ax2.set_ylabel("Thời gian trung bình mỗi nước (ms)", color=COLOR_AMBER, fontsize=10.5)
    ax2.tick_params(axis="y", labelcolor=COLOR_AMBER, labelsize=9.5)
    ax2.set_ylim(0, max(it_time_ms) * 1.28)

    for i, v in enumerate(it_time_ms):
        ax2.text(x_it[i] + 0.16, v + max(it_time_ms) * 0.04, f"{v:.1f} ms", ha="center", va="bottom", color="#A85D15", fontweight="bold", fontsize=9.2)

    plt.title(
        "Tỷ lệ thắng và thời gian suy luận theo số lượt mô phỏng (c = 1.4)",
        fontsize=11.5,
        fontweight="bold",
        color=COLOR_DARK,
        pad=12,
    )
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left", frameon=True, facecolor="white", edgecolor="#dddddd", fontsize=9)

    save_fig(fig, "chart3_iter_winrate_time.png")

    # -------------------------------------------------------------------------
    # 4. Hiệu quả cắt tỉa Alpha-Beta so với MiniMax thuần (d = 3)
    # -------------------------------------------------------------------------
    ab_data = [row for row in data["alphabeta_pruning"] if row["depth"] == 3]
    preset_labels = ["Khai cuộc", "Trung cuộc", "Chặn chuỗi 4", "Bẫy đôi 3-3"]
    nodes_pure = [row["nodes_pure"] for row in ab_data]
    nodes_ab = [row["nodes_ab"] for row in ab_data]
    reductions = [row["node_reduction_pct"] for row in ab_data]

    fig, ax = plt.subplots(figsize=(8.6, 4.6))
    x_ab = np.arange(len(preset_labels))
    w_ab = 0.34

    r1 = ax.bar(x_ab - w_ab / 2, nodes_pure, w_ab, label="MiniMax không cắt tỉa", color=COLOR_GRAY)
    r2 = ax.bar(x_ab + w_ab / 2, nodes_ab, w_ab, label="MiniMax có cắt tỉa Alpha-Beta", color=COLOR_NAVY)

    style_axis(ax)
    ax.set_ylabel("Số nút phải duyệt", fontsize=10.5, color=COLOR_DARK)
    ax.set_title(
        "Số nút duyệt giữa MiniMax thường và MiniMax Alpha-Beta (độ sâu d = 3)",
        fontsize=11.5,
        fontweight="bold",
        color=COLOR_DARK,
        pad=12,
    )
    ax.set_xticks(x_ab)
    ax.set_xticklabels(preset_labels, fontsize=10)
    ax.set_ylim(0, max(nodes_pure) * 1.24)
    ax.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="#dddddd", fontsize=9.2)

    for i, rect in enumerate(r1):
        h = rect.get_height()
        ax.text(rect.get_x() + rect.get_width() / 2.0, h + 45, f"{h:,}", ha="center", va="bottom", fontsize=9.2, color="#4A5568", fontweight="bold")
    for i, rect in enumerate(r2):
        h = rect.get_height()
        ax.text(rect.get_x() + rect.get_width() / 2.0, h + 45, f"{h:,}\n(-{reductions[i]:.1f}%)", ha="center", va="bottom", fontsize=8.8, color=COLOR_NAVY, fontweight="bold")

    save_fig(fig, "chart4_alphabeta_nodes_time.png")

    # -------------------------------------------------------------------------
    # 5. So sánh MCTS Heuristic Rollout vs Random Rollout (tỷ lệ thắng + thời gian)
    # -------------------------------------------------------------------------
    b2_data = data["bai2_heuristic_rollout"]
    b2_iters = [f"{row['iterations']} lượt" for row in b2_data]
    b2_time_heur = [row["avg_time_a_sec"] * 1000.0 for row in b2_data]
    b2_time_rand = [row["avg_time_b_sec"] * 1000.0 for row in b2_data]
    b2_win_heur = [row["win_rate_pct"] for row in b2_data]

    fig, (ax_l, ax_r) = plt.subplots(1, 2, figsize=(9.4, 4.2))
    x_b2 = np.arange(len(b2_iters))
    w_b2 = 0.36

    # Trái: Tỷ lệ thắng đối đầu trực tiếp (20 ván mỗi mức)
    bh1 = ax_l.bar(x_b2 - w_b2 / 2, b2_win_heur, w_b2, label="Heuristic Rollout", color=COLOR_TEAL)
    bh2 = ax_l.bar(x_b2 + w_b2 / 2, [row["loss_rate_pct"] for row in b2_data], w_b2, label="Random Rollout", color=COLOR_GRAY)
    style_axis(ax_l)
    ax_l.set_title("Tỷ lệ thắng đối đầu (20 ván/mức)", fontsize=10.5, fontweight="bold", color=COLOR_DARK, pad=10)
    ax_l.set_ylabel("Tỷ lệ thắng (%)", fontsize=10, color=COLOR_DARK)
    ax_l.set_xticks(x_b2)
    ax_l.set_xticklabels(b2_iters, fontsize=9.5)
    ax_l.set_ylim(0, 126)
    ax_l.legend(loc="upper center", bbox_to_anchor=(0.5, 1.01), ncol=2, frameon=False, fontsize=8.8)
    for rect in bh1:
        h = rect.get_height()
        ax_l.text(rect.get_x() + rect.get_width() / 2.0, h + 2.5, f"{h:.0f}%", ha="center", va="bottom", fontsize=9.2, fontweight="bold", color=COLOR_TEAL)
    for rect in bh2:
        h = rect.get_height()
        ax_l.text(rect.get_x() + rect.get_width() / 2.0, h + 2.5, f"{h:.0f}%", ha="center", va="bottom", fontsize=9.2, color="#555555")

    # Phải: Đánh đổi thời gian suy luận trung bình mỗi nước
    bt1 = ax_r.bar(x_b2 - w_b2 / 2, b2_time_heur, w_b2, label="Heuristic Rollout", color=COLOR_AMBER)
    bt2 = ax_r.bar(x_b2 + w_b2 / 2, b2_time_rand, w_b2, label="Random Rollout", color=COLOR_GRAY)
    style_axis(ax_r)
    ax_r.set_title("Thời gian suy luận TB / nước (ms)", fontsize=10.5, fontweight="bold", color=COLOR_DARK, pad=10)
    ax_r.set_ylabel("Thời gian (ms)", fontsize=10, color=COLOR_DARK)
    ax_r.set_xticks(x_b2)
    ax_r.set_xticklabels(b2_iters, fontsize=9.5)
    ax_r.set_ylim(0, max(b2_time_heur) * 1.22)
    ax_r.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#dddddd", fontsize=8.5)
    for rect in bt1:
        h = rect.get_height()
        ax_r.text(rect.get_x() + rect.get_width() / 2.0, h + 10, f"{h:.0f}", ha="center", va="bottom", fontsize=9, fontweight="bold", color="#A85D15")
    for rect in bt2:
        h = rect.get_height()
        ax_r.text(rect.get_x() + rect.get_width() / 2.0, h + 10, f"{h:.0f}", ha="center", va="bottom", fontsize=9, color="#555555")

    fig.suptitle("So sánh MCTS Heuristic Rollout và MCTS Random Rollout", fontsize=11.5, fontweight="bold", color=COLOR_DARK, y=1.02)
    fig.tight_layout()
    save_fig(fig, "chart5_bai2_heuristic_rollout.png")


if __name__ == "__main__":
    generate_all_charts()
