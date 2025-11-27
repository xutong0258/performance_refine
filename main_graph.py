# coding=utf-8
"""
图谱主入口
基于知识图谱的性能问题诊断系统
"""

import os
import sys
import json
from datetime import datetime

# 添加项目根目录到路径
project_root = os.path.dirname(__file__)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from base.logger import logger
from base.common import get_log_case, Intel_Case, AMD_Case, GPU_Case
from base.fileOP import dump_file
from graph_core.utils.config_loader import ConfigLoader
from graph_core.graph import KnowledgeGraph
from graph_core.graph_engine import GraphEngine


def run_graph_diagnosis(parent_dir: str, graph_config_path: str = None):
    """
    运行基于图谱的诊断
    
    Args:
        parent_dir: 日志根目录（包含 fail 和 pass 子目录）
        graph_config_path: 图谱配置文件路径（可选，默认根据case类型自动选择）
    """
    logger.info("=" * 60)
    logger.info("知识图谱诊断系统 v2.0")
    logger.info("=" * 60)
    logger.info(f"日志目录: {parent_dir}")
    
    # 构建fail和pass目录路径
    fail_dir = os.path.join(parent_dir, 'fail')
    pass_dir = os.path.join(parent_dir, 'pass')
    
    if not os.path.exists(fail_dir):
        logger.error(f"Fail 目录不存在: {fail_dir}")
        return
    
    # 检测日志类型
    case_type = get_log_case(fail_dir)
    logger.info(f"检测到的日志类型: {case_type}")
    
    # 根据日志类型选择配置文件
    if graph_config_path is None:
        config_dir = os.path.join(project_root, 'graph_config')
        
        if Intel_Case in case_type:
            graph_config_path = os.path.join(config_dir, 'intel_graph.json')
        elif AMD_Case in case_type:
            graph_config_path = os.path.join(config_dir, 'amd_graph.json')
        elif GPU_Case in case_type:
            graph_config_path = os.path.join(config_dir, 'gpu_graph.json')
        else:
            logger.error(f"未知的日志类型: {case_type}")
            return
    
    logger.info(f"使用配置文件: {graph_config_path}")
    
    # 检查配置文件是否存在
    if not os.path.exists(graph_config_path):
        logger.error(f"配置文件不存在: {graph_config_path}")
        logger.info("提示: 请确保在 graph_config 目录下有对应的配置文件")
        return
    
    try:
        # 加载配置
        logger.info("加载图谱配置...")
        config = ConfigLoader.load_and_validate(graph_config_path)
        
        # 构建图谱
        logger.info("构建知识图谱...")
        graph = KnowledgeGraph(config)
        logger.info(f"图谱构建完成:")
        logger.info(f"  - LOG 节点: {len(graph.logs)}")
        logger.info(f"  - CONDITION 节点: {len(graph.conditions)}")
        logger.info(f"  - RULE 节点: {len(graph.rules)}")
        logger.info(f"  - ROOT_CAUSE 节点: {len(graph.root_causes)}")
        logger.info(f"  - SOLUTION 节点: {len(graph.solutions)}")
        
        # 创建执行引擎
        engine = GraphEngine(graph)
        
        # 执行诊断
        results = engine.execute(fail_dir, pass_dir if os.path.exists(pass_dir) else None)
        
        # 保存结果
        result_file = os.path.join(parent_dir, 'result.json')
        output_data = {
            'diagnosis_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'case_type': case_type,
            'config_file': graph_config_path,
            'total_rules_checked': len(graph.rules),
            'triggered_rules': len(results),
            'results': results
        }
        
        # 保存为JSON格式
        with open(result_file, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, ensure_ascii=False, indent=2)
        
        logger.info(f"\n诊断结果已保存到: {result_file}")
        
        # 打印结果摘要
        if results:
            logger.info("\n" + "=" * 60)
            logger.info("诊断结果摘要:")
            logger.info("=" * 60)
            for idx, result in enumerate(results, 1):
                logger.info(f"\n[{idx}] 规则: {result['rule_name']}")
                logger.info(f"    根因: {result['root_cause']}")
                logger.info(f"    组件: {result['component']}")
                logger.info(f"    解决方案: {result['solution']}")
        else:
            logger.info("\n未检测到问题或所有规则均未触发")
        
        logger.info("\n" + "=" * 60)
        logger.info("诊断完成")
        logger.info("=" * 60)
        
        return results
        
    except Exception as e:
        logger.error(f"执行诊断时发生错误: {str(e)}", exc_info=True)
        raise


if __name__ == '__main__':
    # 示例用法
    # 方式1：直接指定目录
    parent_dir = r'.\case\case\0_intelcpu_case_1112\CPU_prochot_rule2'
    
    # 方式2：从命令行参数获取
    if len(sys.argv) > 1:
        parent_dir = sys.argv[1]
    
    if not os.path.exists(parent_dir):
        logger.error(f"目录不存在: {parent_dir}")
        logger.info("用法: python main_graph.py <日志目录>")
        sys.exit(1)
    
    run_graph_diagnosis(parent_dir)

