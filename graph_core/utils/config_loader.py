# coding=utf-8
"""
配置加载器
负责加载和验证 JSON 配置文件
"""

import json
import os
from typing import Dict, Any


class ConfigLoader:
    """
    配置文件加载器
    """
    
    @staticmethod
    def load_json(file_path: str) -> Dict[str, Any]:
        """
        加载 JSON 配置文件
        
        Args:
            file_path: 配置文件路径
            
        Returns:
            Dict: 配置字典
            
        Raises:
            FileNotFoundError: 文件不存在
            json.JSONDecodeError: JSON 格式错误
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"配置文件不存在: {file_path}")
        
        with open(file_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        return config
    
    @staticmethod
    def validate_graph_config(config: Dict[str, Any]) -> bool:
        """
        验证图谱配置的完整性
        
        Args:
            config: 配置字典
            
        Returns:
            bool: 配置是否有效
        """
        required_keys = ['graph']
        for key in required_keys:
            if key not in config:
                raise ValueError(f"配置缺少必需的键: {key}")
        
        graph = config['graph']
        if 'nodes' not in graph:
            raise ValueError("配置缺少 'nodes' 部分")
        
        nodes = graph['nodes']
        required_node_types = ['logs', 'conditions', 'rules', 'root_causes', 'solutions']
        for node_type in required_node_types:
            if node_type not in nodes:
                raise ValueError(f"配置缺少节点类型: {node_type}")
        
        return True
    
    @classmethod
    def load_and_validate(cls, file_path: str) -> Dict[str, Any]:
        """
        加载并验证配置文件
        
        Args:
            file_path: 配置文件路径
            
        Returns:
            Dict: 验证通过的配置字典
        """
        config = cls.load_json(file_path)
        cls.validate_graph_config(config)
        return config

