# coding=utf-8
"""
CONDITION 节点
独立的条件判断器，支持动态修改参数
"""

import operator
import pandas as pd
from typing import Dict, Any, Optional, Callable
from .base_node import BaseNode


class BaseCondition(BaseNode):
    """
    CONDITION 基类
    所有条件判断器都继承此类
    """
    
    # 操作符映射
    OPERATORS = {
        '<': operator.lt,
        '<=': operator.le,
        '>': operator.gt,
        '>=': operator.ge,
        '==': operator.eq,
        '!=': operator.ne,
    }
    
    def __init__(self, condition_id: str, params: Dict[str, Any], **kwargs):
        """
        初始化条件节点
        
        Args:
            condition_id: 条件ID
            params: 条件参数（可动态修改）
            **kwargs: 其他参数
        """
        super().__init__(condition_id, 'CONDITION', **kwargs)
        self.params = params
        self.description = kwargs.get('description', '')
    
    def update_params(self, **kwargs):
        """
        动态修改判断条件
        
        Args:
            **kwargs: 要更新的参数
        """
        self.params.update(kwargs)
    
    def execute(self, context) -> bool:
        """
        执行条件判断
        
        Args:
            context: 执行上下文（包含 log_data 等）
            
        Returns:
            bool: 条件是否满足
        """
        return self.evaluate(context)
    
    def evaluate(self, context) -> bool:
        """
        评估条件（子类实现）
        
        Args:
            context: 执行上下文
            
        Returns:
            bool: 条件是否满足
        """
        raise NotImplementedError("子类必须实现 evaluate 方法")
    
    def _compare(self, value1, value2, op_str: str) -> bool:
        """
        比较两个值
        
        Args:
            value1: 值1
            value2: 值2
            op_str: 操作符字符串
            
        Returns:
            bool: 比较结果
        """
        op_func = self.OPERATORS.get(op_str)
        if op_func is None:
            raise ValueError(f"不支持的操作符: {op_str}")
        return op_func(value1, value2)


class CorrelationCondition(BaseCondition):
    """
    相关系数条件
    计算两列数据的相关系数并判断
    
    参数示例:
    {
        "col_1": "CPU(0-X)-Frequency(MHz)",
        "col_2": "Power-Package Power(Watts)",
        "method": "pearson",
        "threshold": 0.56,
        "operator": "<"
    }
    """
    
    def evaluate(self, context) -> bool:
        """评估相关系数条件"""
        log_node = context.get('log_node')
        if log_node is None:
            return False
        
        col_1_name = self.params.get('col_1')
        col_2_name = self.params.get('col_2')
        method = self.params.get('method', 'pearson')
        threshold = self.params.get('threshold')
        op_str = self.params.get('operator', '<')
        
        # 获取列数据
        df = log_node.get_dataframe()
        if df is None:
            return False
        
        # 处理多列情况（如 CPU(0-X)-Frequency(MHz)）
        if 'X' in col_1_name or '*' in col_1_name:
            # 找到所有匹配的列
            pattern = col_1_name.replace('X', '').replace('*', '')
            matching_cols = [col for col in df.columns if pattern in col]
            
            # 对每一列都计算相关系数
            for col in matching_cols:
                if col in df.columns and col_2_name in df.columns:
                    corr = df[col].corr(df[col_2_name], method=method)
                    if pd.notna(corr) and self._compare(corr, threshold, op_str):
                        return True
            return False
        else:
            # 单列情况
            if col_1_name in df.columns and col_2_name in df.columns:
                corr = df[col_1_name].corr(df[col_2_name], method=method)
                return pd.notna(corr) and self._compare(corr, threshold, op_str)
        
        return False


class ThresholdCondition(BaseCondition):
    """
    阈值条件
    判断列中是否存在满足阈值条件的值
    
    参数示例:
    {
        "col": "CPU(0-X)-Frequency(MHz)",
        "threshold": 400,
        "operator": "<"
    }
    """
    
    def evaluate(self, context) -> bool:
        """评估阈值条件"""
        log_node = context.get('log_node')
        if log_node is None:
            return False
        
        col_name = self.params.get('col')
        threshold = self.params.get('threshold')
        op_str = self.params.get('operator', '<')
        
        col_data = log_node.get_column(col_name)
        if col_data is None:
            return False
        
        # 检查是否有任意值满足条件
        result = col_data.apply(lambda x: self._compare(x, threshold, op_str) if pd.notna(x) else False)
        return result.any()


class ContainsCondition(BaseCondition):
    """
    包含条件
    判断列中是否包含特定值
    
    参数示例:
    {
        "col": "Turbo Parameters-IA Clip Reason",
        "value": "prochot",
        "case_sensitive": False
    }
    """
    
    def evaluate(self, context) -> bool:
        """评估包含条件"""
        log_node = context.get('log_node')
        if log_node is None:
            return False
        
        col_name = self.params.get('col')
        value = self.params.get('value')
        case_sensitive = self.params.get('case_sensitive', False)
        
        col_data = log_node.get_column(col_name)
        if col_data is None:
            return False
        
        # 转换为字符串并检查是否包含
        if case_sensitive:
            result = col_data.astype(str).str.contains(value, na=False)
        else:
            result = col_data.astype(str).str.contains(value, case=False, na=False)
        
        return result.any()


class CompareAverageCondition(BaseCondition):
    """
    平均值对比条件
    对比 fail 和 pass 日志的列平均值
    
    参数示例:
    {
        "col": "Power-Package Power(Watts)",
        "threshold_percent": 3,
        "operator": ">"
    }
    """
    
    def evaluate(self, context) -> bool:
        """评估平均值对比条件"""
        fail_log = context.get('fail_log')
        pass_log = context.get('pass_log')
        
        if fail_log is None or pass_log is None:
            return False
        
        col_name = self.params.get('col')
        threshold_percent = self.params.get('threshold_percent', 3)
        op_str = self.params.get('operator', '>')
        
        # 获取 fail 和 pass 的列数据
        fail_col = fail_log.get_column(col_name)
        pass_col = pass_log.get_column(col_name)
        
        if fail_col is None or pass_col is None:
            return False
        
        # 计算平均值
        fail_avg = fail_col.mean()
        pass_avg = pass_col.mean()
        
        if pd.isna(fail_avg) or pd.isna(pass_avg) or pass_avg == 0:
            return False
        
        # 计算差异百分比
        diff_percent = abs((fail_avg - pass_avg) / pass_avg) * 100
        
        return self._compare(diff_percent, threshold_percent, op_str)


class IdleAverageCondition(BaseCondition):
    """
    空闲阶段平均值条件
    对比 fail 和 pass 日志在空闲阶段的平均值
    
    参数示例:
    {
        "col": "Power-Package Power(Watts)",
        "threshold_percent": 3,
        "operator": ">"
    }
    """
    
    def evaluate(self, context) -> bool:
        """评估空闲阶段平均值条件"""
        fail_log = context.get('fail_log')
        pass_log = context.get('pass_log')
        
        if fail_log is None or pass_log is None:
            return False
        
        col_name = self.params.get('col')
        threshold_percent = self.params.get('threshold_percent', 3)
        op_str = self.params.get('operator', '>')
        
        # 获取列数据
        fail_col = fail_log.get_column(col_name)
        pass_col = pass_log.get_column(col_name)
        
        if fail_col is None or pass_col is None:
            return False
        
        # 计算空闲阶段平均值（取低于整体平均值30%的数据）
        fail_idle_avg = self._get_idle_average(fail_col)
        pass_idle_avg = self._get_idle_average(pass_col)
        
        if pd.isna(fail_idle_avg) or pd.isna(pass_idle_avg) or pass_idle_avg == 0:
            return False
        
        # 计算差异百分比
        diff_percent = abs((fail_idle_avg - pass_idle_avg) / pass_idle_avg) * 100
        
        return self._compare(diff_percent, threshold_percent, op_str)
    
    def _get_idle_average(self, col_data: pd.Series) -> float:
        """
        获取空闲阶段的平均值
        
        Args:
            col_data: 列数据
            
        Returns:
            空闲阶段平均值
        """
        overall_avg = col_data.mean()
        idle_threshold = overall_avg * 0.7  # 低于平均值30%
        idle_data = col_data[col_data < idle_threshold]
        
        if len(idle_data) > 0:
            return idle_data.mean()
        return overall_avg


class TemperatureCondition(BaseCondition):
    """
    温度条件
    判断温度是否超过限制
    
    参数示例:
    {
        "temp_col": "Miscellaneous-MSR Package Temperature(Degree C)",
        "tjmax_col": "Miscellaneous-TJMAX Temperature(Degree C)",
        "tcc_offset_col": "Miscellaneous-TCC Offset Temperature(Degree C)",
        "operator": ">"
    }
    """
    
    def evaluate(self, context) -> bool:
        """评估温度条件"""
        log_node = context.get('log_node')
        if log_node is None:
            return False
        
        temp_col_name = self.params.get('temp_col')
        tjmax_col_name = self.params.get('tjmax_col')
        tcc_offset_col_name = self.params.get('tcc_offset_col')
        
        df = log_node.get_dataframe()
        if df is None:
            return False
        
        # 检查所有列是否存在
        if (temp_col_name not in df.columns or 
            tjmax_col_name not in df.columns or 
            tcc_offset_col_name not in df.columns):
            return False
        
        # 计算温度限制： TJMAX - TCC_Offset
        temp_limit = df[tjmax_col_name] - df[tcc_offset_col_name]
        
        # 检查是否有温度超过限制
        result = df[temp_col_name] > temp_limit
        return result.any()

