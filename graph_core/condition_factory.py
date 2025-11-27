# coding=utf-8
"""
CONDITION 工厂
根据配置创建不同类型的 CONDITION 实例
"""

from typing import Dict, Any
from .nodes.condition_node import (
    BaseCondition,
    CorrelationCondition,
    ThresholdCondition,
    ContainsCondition,
    CompareAverageCondition,
    IdleAverageCondition,
    TemperatureCondition
)


class ConditionFactory:
    """
    条件工厂类
    根据类名字符串创建对应的条件实例
    """
    
    # 条件类型映射表
    CONDITION_TYPES = {
        'CorrelationCondition': CorrelationCondition,
        'ThresholdCondition': ThresholdCondition,
        'ContainsCondition': ContainsCondition,
        'CompareAverageCondition': CompareAverageCondition,
        'IdleAverageCondition': IdleAverageCondition,
        'TemperatureCondition': TemperatureCondition,
    }
    
    @classmethod
    def create_condition(cls, condition_id: str, condition_config: Dict[str, Any]) -> BaseCondition:
        """
        根据配置创建条件实例
        
        Args:
            condition_id: 条件ID
            condition_config: 条件配置字典，格式：
                {
                    "type": "CONDITION",
                    "class": "CorrelationCondition",
                    "params": {...},
                    "description": "..."
                }
        
        Returns:
            BaseCondition: 条件实例
        
        Raises:
            ValueError: 如果条件类型不支持
        """
        class_name = condition_config.get('class')
        params = condition_config.get('params', {})
        description = condition_config.get('description', '')
        
        if class_name not in cls.CONDITION_TYPES:
            raise ValueError(f"不支持的条件类型: {class_name}。支持的类型: {list(cls.CONDITION_TYPES.keys())}")
        
        condition_class = cls.CONDITION_TYPES[class_name]
        return condition_class(
            condition_id=condition_id,
            params=params,
            description=description
        )
    
    @classmethod
    def register_condition_type(cls, type_name: str, condition_class):
        """
        注册新的条件类型
        
        Args:
            type_name: 类型名称
            condition_class: 条件类
        """
        cls.CONDITION_TYPES[type_name] = condition_class
    
    @classmethod
    def get_supported_types(cls) -> list:
        """
        获取支持的条件类型列表
        
        Returns:
            list: 支持的类型名称列表
        """
        return list(cls.CONDITION_TYPES.keys())

