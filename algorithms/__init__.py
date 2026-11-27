from algorithms.bfs import bfs, CODE as BFS_CODE
from algorithms.dfs import dfs, CODE as DFS_CODE

ALGORITHMS = {
    "BFS": {"func": bfs, "code": BFS_CODE, "structure_name": "Queue"},
    "DFS": {"func": dfs, "code": DFS_CODE, "structure_name": "Stack"},
}