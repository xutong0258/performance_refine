# coding=utf-8
"""
ROOT_CAUSE 节点
表示问题的根因
"""

from .base_node import BaseNode


class RootCauseNode(BaseNode):
    """
    ROOT_CAUSE 节点：表示问题的根本原因
    """
    
    def __init__(self, root_cause_id: str, name: str, component: str, 
                 solution_id: str, **kwargs):
        """
        初始化根因节点
        
        Args:
            root_cause_id: 根因ID
            name: 根因名称
            component: 相关组件
            solution_id: 关联的解决方案ID
            **kwargs: 其他参数
        """
        super().__init__(root_cause_id, 'ROOT_CAUSE', **kwargs)
        self.name = name
        self.component = component
        self.solution_id = solution_id
        self.description = kwargs.get('description', '')
    
    def execute(self, context=None):
        """
        执行节点（返回根因信息）
        
        Returns:
            dict: 根因信息
        """
        return {
            'root_cause_id': self.node_id,
            'name': self.name,
            'component': self.component,
            'solution_id': self.solution_id,
            'description': self.description
        }
    
    def __str__(self):
        return f"RootCause: {self.name} (Component: {self.component})"

