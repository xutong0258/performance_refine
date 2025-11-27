# coding=utf-8
"""
图谱执行引擎
负责遍历规则并执行图谱推理
"""

import os
import sys
from typing import Dict, List, Any

# 添加项目根目录到路径
project_root = os.path.dirname(os.path.dirname(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from base.logger import logger
from .graph import KnowledgeGraph


class GraphEngine:
    """
    图谱执行引擎
    执行整个图谱的推理流程：LOG → CONDITION → RULE → ROOT_CAUSE → SOLUTION
    """
    
    def __init__(self, graph: KnowledgeGraph):
        """
        初始化执行引擎
        
        Args:
            graph: 知识图谱实例
        """
        self.graph = graph
    
    def execute(self, fail_dir: str, pass_dir: str = None) -> List[Dict[str, Any]]:
        """
        执行图谱推理
        
        Args:
            fail_dir: fail 日志目录
            pass_dir: pass 日志目录（可选）
            
        Returns:
            List[Dict]: 触发的规则结果列表
        """
        logger.info("=" * 50)
        logger.info("开始执行图谱推理")
        logger.info(f"Fail 目录: {fail_dir}")
        if pass_dir:
            logger.info(f"Pass 目录: {pass_dir}")
        logger.info("=" * 50)
        
        results = []
        
        # 准备执行上下文
        context = self._prepare_context(fail_dir, pass_dir)
        
        # 遍历所有规则
        rules = self.graph.get_all_rules()
        logger.info(f"总共 {len(rules)} 条规则需要检查")
        
        for idx, rule in enumerate(rules, 1):
            logger.info(f"\n[{idx}/{len(rules)}] 检查规则: {rule.name} (ID: {rule.node_id})")
            
            try:
                # 执行规则
                if rule.execute(context):
                    logger.info(f"✓ 规则触发: {rule.name}")
                    
                    # 获取根因
                    root_cause = self.graph.get_root_cause(rule.root_cause_id)
                    if root_cause is None:
                        logger.warning(f"未找到根因: {rule.root_cause_id}")
                        continue
                    
                    # 获取解决方案
                    solution = self.graph.get_solution(root_cause.solution_id)
                    if solution is None:
                        logger.warning(f"未找到解决方案: {root_cause.solution_id}")
                        continue
                    
                    # 构建结果
                    result = {
                        'rule_id': rule.node_id,
                        'rule_name': rule.name,
                        'judgment_standard': rule.judgment_standard,
                        'comparison_rule': rule.comparison_rule,
                        'root_cause_id': root_cause.node_id,
                        'root_cause': root_cause.name,
                        'component': root_cause.component,
                        'solution_id': solution.node_id,
                        'solution': solution.description,
                        'verification': solution.verification
                    }
                    
                    results.append(result)
                    logger.info(f"  根因: {root_cause.name}")
                    logger.info(f"  组件: {root_cause.component}")
                    logger.info(f"  解决方案: {solution.description}")
                else:
                    logger.info(f"✗ 规则未触发: {rule.name}")
            except Exception as e:
                logger.error(f"执行规则 {rule.name} 时出错: {str(e)}", exc_info=True)
        
        logger.info("=" * 50)
        logger.info(f"图谱推理完成，共触发 {len(results)} 条规则")
        logger.info("=" * 50)
        
        return results
    
    def _prepare_context(self, fail_dir: str, pass_dir: str = None) -> Dict[str, Any]:
        """
        准备执行上下文
        
        Args:
            fail_dir: fail 日志目录
            pass_dir: pass 日志目录
            
        Returns:
            Dict: 执行上下文
        """
        context = {
            'conditions_dict': self.graph.conditions,
        }
        
        # 加载 fail 日志
        # 假设第一个 log 节点是主要的日志
        if self.graph.logs:
            # 获取第一个 log 配置并更新路径
            first_log_id = list(self.graph.logs.keys())[0]
            fail_log = self.graph.logs[first_log_id]
            
            # 更新数据源路径
            fail_log.source = fail_dir
            
            try:
                fail_log.execute()
                context['log_node'] = fail_log
                context['fail_log'] = fail_log
                logger.info(f"成功加载 Fail 日志: {fail_log._file_path}")
            except Exception as e:
                logger.error(f"加载 Fail 日志失败: {str(e)}")
        
        # 加载 pass 日志
        if pass_dir and self.graph.logs:
            # 创建一个新的 log 节点用于 pass 数据
            first_log_id = list(self.graph.logs.keys())[0]
            pass_log_config = self.graph.config['graph']['nodes']['logs'][first_log_id]
            
            from .nodes.log_node import LogNode
            pass_log = LogNode(
                node_id=first_log_id + '_pass',
                source=pass_dir,
                file_type=pass_log_config.get('file_type', 'TAT')
            )
            
            try:
                pass_log.execute()
                context['pass_log'] = pass_log
                logger.info(f"成功加载 Pass 日志: {pass_log._file_path}")
            except Exception as e:
                logger.warning(f"加载 Pass 日志失败: {str(e)}")
        
        return context

