# coding=utf-8
"""
SOLUTION 节点
表示问题的解决方案
"""

from .base_node import BaseNode


class SolutionNode(BaseNode):
    """
    SOLUTION 节点：表示问题的解决方案
    """
    
    def __init__(self, solution_id: str, description: str, **kwargs):
        """
        初始化解决方案节点
        
        Args:
            solution_id: 解决方案ID
            description: 解决方案描述
            **kwargs: 其他参数
        """
        super().__init__(solution_id, 'SOLUTION', **kwargs)
        self.description = description
        self.verification = kwargs.get('verification', '')
        self.steps = kwargs.get('steps', [])
    
    def execute(self, context=None):
        """
        执行节点（返回解决方案信息）
        
        Returns:
            dict: 解决方案信息
        """
        return {
            'solution_id': self.node_id,
            'description': self.description,
            'verification': self.verification,
            'steps': self.steps
        }
    
    def __str__(self):
        return f"Solution: {self.description}"

