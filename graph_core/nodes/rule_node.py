# coding=utf-8
"""
RULE 节点
负责组合多个 CONDITION 并执行规则逻辑
"""

import re
from typing import Dict, List, Any
from .base_node import BaseNode


class RuleNode(BaseNode):
    """
    RULE 节点：组合多个条件形成规则
    支持 AND/OR/NOT 逻辑组合
    """
    
    def __init__(self, rule_id: str, name: str, condition_logic: str, 
                 root_cause_id: str, **kwargs):
        """
        初始化规则节点
        
        Args:
            rule_id: 规则ID
            name: 规则名称
            condition_logic: 条件逻辑表达式，如 "cond1 AND cond2" 或 "cond1 OR cond2"
            root_cause_id: 关联的根因ID
            **kwargs: 其他参数
        """
        super().__init__(rule_id, 'RULE', **kwargs)
        self.name = name
        self.condition_logic = condition_logic
        self.root_cause_id = root_cause_id
        self.description = kwargs.get('description', '')
        self.judgment_standard = kwargs.get('judgment_standard', '')
        self.comparison_rule = kwargs.get('comparison_rule', '')
    
    def execute(self, context) -> bool:
        """
        执行规则：评估条件逻辑
        
        Args:
            context: 执行上下文（包含 conditions_dict 等）
            
        Returns:
            bool: 规则是否触发
        """
        conditions_dict = context.get('conditions_dict', {})
        
        # 解析并执行条件逻辑
        return self._evaluate_logic(self.condition_logic, conditions_dict, context)
    
    def _evaluate_logic(self, logic_str: str, conditions_dict: Dict, context: Any) -> bool:
        """
        评估逻辑表达式
        
        Args:
            logic_str: 逻辑表达式字符串
            conditions_dict: 条件字典 {condition_id: condition_obj}
            context: 执行上下文
            
        Returns:
            bool: 逻辑表达式的结果
        """
        # 如果是单个条件ID，直接执行
        if logic_str in conditions_dict:
            return conditions_dict[logic_str].execute(context)
        
        # 处理逻辑表达式
        # 支持 AND, OR, NOT 操作
        logic_str = logic_str.strip()
        
        # 处理 NOT
        if logic_str.startswith('NOT '):
            inner_logic = logic_str[4:].strip()
            return not self._evaluate_logic(inner_logic, conditions_dict, context)
        
        # 处理括号
        if '(' in logic_str:
            # 递归处理括号内的表达式
            return self._evaluate_with_parentheses(logic_str, conditions_dict, context)
        
        # 处理 OR（优先级低于 AND）
        if ' OR ' in logic_str:
            parts = logic_str.split(' OR ')
            return any(self._evaluate_logic(part.strip(), conditions_dict, context) for part in parts)
        
        # 处理 AND
        if ' AND ' in logic_str:
            parts = logic_str.split(' AND ')
            return all(self._evaluate_logic(part.strip(), conditions_dict, context) for part in parts)
        
        # 如果都不是，尝试作为条件ID执行
        if logic_str in conditions_dict:
            return conditions_dict[logic_str].execute(context)
        
        # 无法识别的逻辑表达式
        raise ValueError(f"无法解析的逻辑表达式: {logic_str}")
    
    def _evaluate_with_parentheses(self, logic_str: str, conditions_dict: Dict, context: Any) -> bool:
        """
        处理包含括号的逻辑表达式
        
        Args:
            logic_str: 逻辑表达式字符串
            conditions_dict: 条件字典
            context: 执行上下文
            
        Returns:
            bool: 表达式结果
        """
        # 简单的括号处理：找到最内层括号并递归求值
        # 这是一个简化实现，真实场景可以使用更复杂的表达式解析器
        
        # 找到最内层括号
        pattern = r'\(([^()]+)\)'
        match = re.search(pattern, logic_str)
        
        if match:
            inner_expr = match.group(1)
            inner_result = self._evaluate_logic(inner_expr, conditions_dict, context)
            
            # 用结果替换括号表达式
            # 用占位符替换
            placeholder = f"__RESULT_{id(inner_result)}__"
            temp_dict = {placeholder: type('obj', (), {'execute': lambda self: inner_result})()}
            
            new_logic = logic_str.replace(match.group(0), placeholder)
            return self._evaluate_logic(new_logic, {**conditions_dict, **temp_dict}, context)
        else:
            return self._evaluate_logic(logic_str, conditions_dict, context)

