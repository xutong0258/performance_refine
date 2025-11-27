# coding=utf-8
"""
LOG 节点
负责日志数据的读取和管理
"""

import os
import sys
from typing import Dict, Optional
import pandas as pd

# 添加项目根目录到路径
project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from base.fileOP import get_tat_file_with_dir, get_amd_file_with_dir, get_gpu_file_with_dir
from base.read_csv_with_pandas import read_csv_with_pandas
from base.read_csv_with_csv import get_gpu_data_with_csv
from .base_node import BaseNode


class LogNode(BaseNode):
    """
    LOG 节点：负责日志数据读取
    提供统一的数据访问接口
    """
    
    def __init__(self, node_id: str, source: str, file_type: str = 'TAT', **kwargs):
        """
        初始化 LOG 节点
        
        Args:
            node_id: 节点ID
            source: 数据源路径（目录）
            file_type: 文件类型（TAT/AMD/GPU）
            **kwargs: 其他参数
        """
        super().__init__(node_id, 'LOG', **kwargs)
        self.source = source
        self.file_type = file_type.upper()
        self._data_frame = None
        self._file_path = None
    
    def execute(self, context=None) -> pd.DataFrame:
        """
        执行数据读取
        
        Args:
            context: 执行上下文（可选）
            
        Returns:
            pandas DataFrame
        """
        if self._data_frame is None:
            self._load_data()
        return self._data_frame
    
    def _load_data(self):
        """加载数据到内存"""
        if self.file_type == 'TAT':
            self._file_path = get_tat_file_with_dir(self.source)
            if self._file_path:
                self._data_frame = read_csv_with_pandas(self._file_path)
        elif self.file_type == 'AMD':
            self._file_path = get_amd_file_with_dir(self.source)
            if self._file_path:
                self._data_frame = read_csv_with_pandas(self._file_path)
        elif self.file_type == 'GPU':
            self._file_path = get_gpu_file_with_dir(self.source)
            if self._file_path:
                # GPU 数据需要特殊处理
                headers, new_list = get_gpu_data_with_csv(self._file_path)
                # 这里可以将处理后的数据转为 DataFrame
                # 暂时先读取原始文件
                self._data_frame = read_csv_with_pandas(self._file_path)
        
        if self._data_frame is None:
            raise FileNotFoundError(f"无法在 {self.source} 找到 {self.file_type} 类型的日志文件")
    
    def get_column(self, col_name: str) -> Optional[pd.Series]:
        """
        获取指定列的数据
        
        Args:
            col_name: 列名
            
        Returns:
            列数据（pandas Series）
        """
        if self._data_frame is None:
            self.execute()
        
        if col_name in self._data_frame.columns:
            return self._data_frame[col_name]
        return None
    
    def get_columns(self) -> list:
        """
        获取所有列名
        
        Returns:
            列名列表
        """
        if self._data_frame is None:
            self.execute()
        return list(self._data_frame.columns) if self._data_frame is not None else []
    
    def get_dataframe(self) -> pd.DataFrame:
        """
        获取完整的 DataFrame
        
        Returns:
            pandas DataFrame
        """
        if self._data_frame is None:
            self.execute()
        return self._data_frame

