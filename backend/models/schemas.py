"""
数据模型定义
使用Pydantic进行数据验证
"""

from pydantic import BaseModel, Field, field_validator
from typing import List, Optional, Literal
from enum import Enum


class Position(BaseModel):
    """位置坐标"""
    model_config = {"frozen": True}  # 使模型不可变，从而可哈希
    
    x: int = Field(ge=0, description="X坐标（列）")
    y: int = Field(ge=0, description="Y坐标（行）")

    def __hash__(self):
        return hash((self.x, self.y))

    def __eq__(self, other):
        if isinstance(other, Position):
            return self.x == other.x and self.y == other.y
        return False


class MazeConfig(BaseModel):
    """迷宫配置"""
    rows: int = Field(gt=0, le=200, description="行数")
    cols: int = Field(gt=0, le=200, description="列数")
    grid: List[List[int]] = Field(description="迷宫网格，0-可通行，1-墙壁")
    start: Position = Field(description="起点坐标")
    end: Position = Field(description="终点坐标")

    @field_validator('grid')
    @classmethod
    def validate_grid(cls, v, info):
        """验证网格尺寸"""
        rows = info.data.get('rows')
        cols = info.data.get('cols')
        if len(v) != rows:
            raise ValueError(f"网格行数({len(v)})与配置不符({rows})")
        for row in v:
            if len(row) != cols:
                raise ValueError(f"网格列数不一致")
            for cell in row:
                if cell not in [0, 1]:
                    raise ValueError(f"网格值必须为0或1")
        return v


class AlgorithmType(str, Enum):
    """算法类型枚举"""
    ASTAR = "astar"
    BIDIRECTIONAL_ASTAR = "bidirectional-astar"
    WEIGHTED_ASTAR = "weighted-astar"
    THETA_STAR = "theta-star"
    JPS = "jps"


class HeuristicType(str, Enum):
    """启发式函数类型枚举"""
    MANHATTAN = "manhattan"
    EUCLIDEAN = "euclidean"
    CHEBYSHEV = "chebyshev"
    DIAGONAL = "diagonal"


class AlgorithmConfig(BaseModel):
    """算法配置"""
    algorithm: AlgorithmType = Field(default=AlgorithmType.ASTAR, description="算法类型")
    heuristic: HeuristicType = Field(default=HeuristicType.MANHATTAN, description="启发式函数")
    weight: float = Field(default=1.0, ge=0.0, le=2.0, description="启发式权重（用于加权A*）")
    allow_diagonal: bool = Field(default=False, description="是否允许对角移动")


class NodeModel(BaseModel):
    """节点模型"""
    position: Position
    g: float = Field(description="起点到当前节点的实际代价")
    h: float = Field(description="当前节点到终点的启发值")
    f: float = Field(description="f = g + h")
    parent: Optional[Position] = None


class SearchStep(BaseModel):
    """搜索步骤"""
    step_number: int = Field(description="步骤编号")
    current_node: Position = Field(description="当前扩展的节点")
    open_list: List[Position] = Field(description="开放列表")
    closed_list: List[Position] = Field(description="封闭列表")
    path: List[Position] = Field(description="当前路径")
    description: Optional[str] = Field(default=None, description="步骤描述，用于算法学习")
    is_key_step: Optional[bool] = Field(default=False, description="是否为关键步骤")


class SearchResult(BaseModel):
    """搜索结果"""
    success: bool = Field(description="是否找到路径")
    path: List[Position] = Field(default=[], description="路径节点列表")
    path_length: int = Field(default=0, description="路径长度（步数）")
    expanded_nodes: int = Field(description="扩展节点数")
    generated_nodes: int = Field(description="生成节点数")
    execution_time: float = Field(description="执行时间（秒）")
    steps: Optional[List[SearchStep]] = Field(default=None, description="详细步骤（可选）")
    message: str = Field(default="", description="提示信息")


class SolveRequest(BaseModel):
    """求解请求"""
    maze: MazeConfig
    algorithm: AlgorithmConfig = Field(default_factory=AlgorithmConfig)
    return_steps: bool = Field(default=False, description="是否返回详细步骤")


class CompareRequest(BaseModel):
    """对比请求"""
    maze: MazeConfig
    algorithms: List[AlgorithmConfig] = Field(min_length=1, description="算法配置列表")


class ComparisonResult(BaseModel):
    """对比结果"""
    algorithm: str
    heuristic: str
    result: SearchResult


class MazeGenerateRequest(BaseModel):
    """迷宫生成请求"""
    rows: int = Field(gt=0, le=200, description="行数")
    cols: int = Field(gt=0, le=200, description="列数")
    obstacle_density: float = Field(default=0.3, ge=0.0, le=0.8, description="障碍物密度")
    algorithm: Literal["random", "dfs", "prim"] = Field(default="random", description="生成算法")
    seed: Optional[int] = Field(default=None, description="随机种子（可选）")


class MazeValidateResponse(BaseModel):
    """迷宫验证响应"""
    valid: bool
    errors: List[str] = Field(default=[])
    has_solution: Optional[bool] = None
