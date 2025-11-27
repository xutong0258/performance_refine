# coding=utf-8
"""
图谱类
表示知识图谱的节点和关系结构
"""

from typing import Dict, List, Any, Optional
from .nodes.log_node import LogNode
from .nodes.rule_node import RuleNode
from .nodes.root_cause_node import RootCauseNode
from .nodes.solution_node import SolutionNode
from .condition_factory import ConditionFactory


class KnowledgeGraph:
    """
    知识图谱类
    管理所有节点和关系
    """
    
    def __init__(self, graph_config: Dict[str, Any]):
        """
        从配置初始化图谱
        
        Args:
            graph_config: 图谱配置字典
        """
        self.config = graph_config
        
        # 节点存储
        self.logs = {}  # {log_id: LogNode}
        self.conditions = {}  # {condition_id: ConditionNode}
        self.rules = {}  # {rule_id: RuleNode}
        self.root_causes = {}  # {root_cause_id: RootCauseNode}
        self.solutions = {}  # {solution_id: SolutionNode}
        
        # 关系存储
        self.relationships = []
        
        # 构建图谱
        self._build_graph()
    
    def _build_graph(self):
        """从配置构建图谱"""
        nodes_config = self.config.get('graph', {}).get('nodes', {})
        relationships_config = self.config.get('graph', {}).get('relationships', [])
        
        # 创建 LOG 节点
        logs_config = nodes_config.get('logs', {})
        for log_id, log_conf in logs_config.items():
            self.logs[log_id] = LogNode(
                node_id=log_id,
                **log_conf
            )
        
        # 创建 CONDITION 节点
        conditions_config = nodes_config.get('conditions', {})
        for cond_id, cond_conf in conditions_config.items():
            self.conditions[cond_id] = ConditionFactory.create_condition(cond_id, cond_conf)
        
        # 创建 RULE 节点
        rules_config = nodes_config.get('rules', {})
        for rule_id, rule_conf in rules_config.items():
            self.rules[rule_id] = RuleNode(
                rule_id=rule_id,
                name=rule_conf.get('name', ''),
                condition_logic=rule_conf.get('condition_logic', ''),
                root_cause_id=rule_conf.get('root_cause_id', ''),
                description=rule_conf.get('description', ''),
                judgment_standard=rule_conf.get('judgment_standard', ''),
                comparison_rule=rule_conf.get('comparison_rule', '')
            )
        
        # 创建 ROOT_CAUSE 节点
        root_causes_config = nodes_config.get('root_causes', {})
        for rc_id, rc_conf in root_causes_config.items():
            self.root_causes[rc_id] = RootCauseNode(
                root_cause_id=rc_id,
                name=rc_conf.get('name', ''),
                component=rc_conf.get('component', ''),
                solution_id=rc_conf.get('solution_id', ''),
                description=rc_conf.get('description', '')
            )
        
        # 创建 SOLUTION 节点
        solutions_config = nodes_config.get('solutions', {})
        for sol_id, sol_conf in solutions_config.items():
            self.solutions[sol_id] = SolutionNode(
                solution_id=sol_id,
                description=sol_conf.get('description', ''),
                verification=sol_conf.get('verification', ''),
                steps=sol_conf.get('steps', [])
            )
        
        # 存储关系
        self.relationships = relationships_config
    
    def get_log(self, log_id: str) -> Optional[LogNode]:
        """获取 LOG 节点"""
        return self.logs.get(log_id)
    
    def get_condition(self, condition_id: str) -> Optional[Any]:
        """获取 CONDITION 节点"""
        return self.conditions.get(condition_id)
    
    def get_rule(self, rule_id: str) -> Optional[RuleNode]:
        """获取 RULE 节点"""
        return self.rules.get(rule_id)
    
    def get_root_cause(self, root_cause_id: str) -> Optional[RootCauseNode]:
        """获取 ROOT_CAUSE 节点"""
        return self.root_causes.get(root_cause_id)
    
    def get_solution(self, solution_id: str) -> Optional[SolutionNode]:
        """获取 SOLUTION 节点"""
        return self.solutions.get(solution_id)
    
    def get_all_rules(self) -> List[RuleNode]:
        """获取所有规则"""
        return list(self.rules.values())
    
    def to_dict(self) -> Dict[str, Any]:
        """将图谱转换为字典"""
        return {
            'logs': {k: v.to_dict() for k, v in self.logs.items()},
            'conditions': {k: v.to_dict() for k, v in self.conditions.items()},
            'rules': {k: v.to_dict() for k, v in self.rules.items()},
            'root_causes': {k: v.to_dict() for k, v in self.root_causes.items()},
            'solutions': {k: v.to_dict() for k, v in self.solutions.items()},
            'relationships': self.relationships
        }

