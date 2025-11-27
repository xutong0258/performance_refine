# coding=utf-8
"""
节点基类
定义所有节点的通用接口
"""

from abc import ABC, abstractmethod
from typing import Dict, Any


class BaseNode(ABC):
    """
    图谱节点基类
    所有节点（LOG, CONDITION, RULE, ROOT_CAUSE, SOLUTION）都继承此类
    """
    
    def __init__(self, node_id: str, node_type: str, **kwargs):
        """
        初始化节点
        
        Args:
            node_id: 节点唯一标识
            node_type: 节点类型（LOG/CONDITION/RULE/ROOT_CAUSE/SOLUTION）
            **kwargs: 其他参数
        """
        self.node_id = node_id
        self.node_type = node_type
        self.properties = kwargs
    
    def __repr__(self):
        return f"{self.__class__.__name__}(id={self.node_id}, type={self.node_type})"
    
    def to_dict(self) -> Dict[str, Any]:
        """
        将节点转换为字典格式
        
        Returns:
            节点的字典表示
        """
        return {
            'node_id': self.node_id,
            'node_type': self.node_type,
            'properties': self.properties
        }
    
    @abstractmethod
    def execute(self, context: Any = None) -> Any:
        """
        执行节点的核心功能
        
        Args:
            context: 执行上下文
            
        Returns:
            执行结果
        """
        pass

