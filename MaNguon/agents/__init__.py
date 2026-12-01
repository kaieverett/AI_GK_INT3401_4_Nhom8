"""
Module agents: Cài đặt các tác nhân AI chơi cờ Caro 9x9:
- RandomAgent: Chọn nước đi hợp lệ ngẫu nhiên.
- MiniMaxAgent: MiniMax kết hợp cắt tỉa Alpha-Beta.
- MCTSAgent: Monte Carlo Tree Search kết hợp UCT (Random Rollout).
- MCTSHeuristicAgent: MCTS mở rộng sử dụng Heuristic Rollout.
"""

from .base_agent import BaseAgent
from .random_agent import RandomAgent
from .minimax_agent import MiniMaxAgent
from .mcts_agent import MCTSAgent, MCTSNode
from .mcts_heuristic_agent import MCTSHeuristicAgent

__all__ = [
    "BaseAgent",
    "RandomAgent",
    "MiniMaxAgent",
    "MCTSAgent",
    "MCTSNode",
    "MCTSHeuristicAgent",
]
