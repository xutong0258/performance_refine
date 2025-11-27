# 知识图谱诊断系统 v2.0

## 📖 项目概述

这是一个基于知识图谱的性能问题诊断系统，通过清晰的节点和关系结构，实现了规则化的问题检测和根因分析。

## 🏗️ 架构设计

### 核心概念

系统基于五种节点类型构建知识图谱：

```
LOG → CONDITION → RULE → ROOT_CAUSE → SOLUTION
```

1. **LOG 节点**: 日志数据源，负责读取和管理日志文件
2. **CONDITION 节点**: 独立的条件判断器，可动态修改参数
3. **RULE 节点**: 规则定义，组合多个 CONDITION 形成判断逻辑
4. **ROOT_CAUSE 节点**: 问题的根本原因
5. **SOLUTION 节点**: 解决方案和验证方法

### 目录结构

```
02_Performance/
├── graph_config/              # 图谱配置文件（JSON格式）
│   ├── intel_graph.json       # Intel规则配置
│   ├── amd_graph.json         # AMD规则配置（待实现）
│   └── gpu_graph.json         # GPU规则配置（待实现）
│
├── graph_core/                # 图谱核心代码
│   ├── nodes/                 # 节点类实现
│   │   ├── base_node.py       # 节点基类
│   │   ├── log_node.py        # LOG节点
│   │   ├── condition_node.py  # CONDITION节点及各种实现
│   │   ├── rule_node.py       # RULE节点
│   │   ├── root_cause_node.py # ROOT_CAUSE节点
│   │   └── solution_node.py   # SOLUTION节点
│   ├── utils/                 # 工具类
│   │   └── config_loader.py   # 配置加载器
│   ├── condition_factory.py   # CONDITION工厂
│   ├── graph.py               # 图谱类
│   └── graph_engine.py        # 执行引擎
│
├── base/                      # 原有基础库（复用）
├── config/                    # 旧配置文件（YAML，保留作为参考）
├── common_sop/                # 旧入口（保留作为备份）
│
├── main_graph.py              # 新的主入口
└── README_GRAPH.md            # 本文档
```

## 🚀 快速开始

### 1. 运行诊断

```bash
# 使用默认配置（自动检测日志类型）
python main_graph.py "D:\path\to\log\directory"

# 指定配置文件
python main_graph.py "D:\path\to\log\directory" --config graph_config/intel_graph.json
```

### 2. 日志目录结构要求

```
log_directory/
├── fail/          # 失败日志（必需）
│   └── *.csv
└── pass/          # 通过日志（可选，用于对比）
    └── *.csv
```

### 3. 查看结果

诊断完成后，结果会保存在日志目录下的 `result.json` 文件中：

```json
{
  "diagnosis_time": "2024-01-01 12:00:00",
  "case_type": ["Intel_Case"],
  "total_rules_checked": 10,
  "triggered_rules": 2,
  "results": [
    {
      "rule_name": "Power prochot检测",
      "root_cause": "Power prochot",
      "component": "Power",
      "solution": "Please power check prochot reason further"
    }
  ]
}
```

## 📝 配置文件说明

### JSON 配置结构

配置文件采用 JSON 格式，清晰表达图谱的节点和关系：

```json
{
  "graph": {
    "nodes": {
      "logs": { ... },
      "conditions": { ... },
      "rules": { ... },
      "root_causes": { ... },
      "solutions": { ... }
    },
    "relationships": [ ... ]
  }
}
```

### CONDITION 类型

系统提供多种内置 CONDITION 类型：

#### 1. CorrelationCondition - 相关系数条件

```json
{
  "cond_id": {
    "type": "CONDITION",
    "class": "CorrelationCondition",
    "params": {
      "col_1": "CPU(0-X)-Frequency(MHz)",
      "col_2": "Power-Package Power(Watts)",
      "method": "pearson",
      "threshold": 0.56,
      "operator": "<"
    }
  }
}
```

#### 2. ThresholdCondition - 阈值条件

```json
{
  "cond_id": {
    "type": "CONDITION",
    "class": "ThresholdCondition",
    "params": {
      "col": "CPU(0-X)-Frequency(MHz)",
      "threshold": 400,
      "operator": "<"
    }
  }
}
```

#### 3. ContainsCondition - 包含条件

```json
{
  "cond_id": {
    "type": "CONDITION",
    "class": "ContainsCondition",
    "params": {
      "col": "Turbo Parameters-IA Clip Reason",
      "value": "prochot",
      "case_sensitive": false
    }
  }
}
```

#### 4. CompareAverageCondition - 平均值对比条件

```json
{
  "cond_id": {
    "type": "CONDITION",
    "class": "CompareAverageCondition",
    "params": {
      "col": "Power-Package Power(Watts)",
      "threshold_percent": 3,
      "operator": ">"
    }
  }
}
```

#### 5. IdleAverageCondition - 空闲阶段平均值条件

```json
{
  "cond_id": {
    "type": "CONDITION",
    "class": "IdleAverageCondition",
    "params": {
      "col": "Power-Package Power(Watts)",
      "threshold_percent": 3,
      "operator": ">"
    }
  }
}
```

#### 6. TemperatureCondition - 温度条件

```json
{
  "cond_id": {
    "type": "CONDITION",
    "class": "TemperatureCondition",
    "params": {
      "temp_col": "Miscellaneous-MSR Package Temperature(Degree C)",
      "tjmax_col": "Miscellaneous-TJMAX Temperature(Degree C)",
      "tcc_offset_col": "Miscellaneous-TCC Offset Temperature(Degree C)",
      "operator": ">"
    }
  }
}
```

### RULE 逻辑表达式

RULE 支持简单的逻辑组合：

```json
{
  "rule_1": {
    "condition_logic": "cond1",                    // 单个条件
  },
  "rule_2": {
    "condition_logic": "cond1 AND cond2",         // AND 逻辑
  },
  "rule_3": {
    "condition_logic": "cond1 OR cond2",          // OR 逻辑
  },
  "rule_4": {
    "condition_logic": "cond1 AND (cond2 OR cond3)",  // 复杂逻辑
  }
}
```

## 🔧 扩展开发

### 添加新的 CONDITION 类型

1. 在 `graph_core/nodes/condition_node.py` 中创建新类：

```python
class YourCondition(BaseCondition):
    """你的条件描述"""
    
    def evaluate(self, context) -> bool:
        """实现条件判断逻辑"""
        # 你的逻辑
        return True/False
```

2. 在 `graph_core/condition_factory.py` 中注册：

```python
CONDITION_TYPES = {
    ...
    'YourCondition': YourCondition,
}
```

3. 在 JSON 配置中使用：

```json
{
  "your_cond": {
    "class": "YourCondition",
    "params": { ... }
  }
}
```

### 添加新的规则

只需修改 JSON 配置文件，无需修改代码：

1. 添加需要的 CONDITION
2. 添加 RULE 并引用 CONDITION
3. 添加 ROOT_CAUSE
4. 添加 SOLUTION
5. 添加关系（可选）

## 🎯 优势对比

### 旧架构 vs 新架构

| 特性 | 旧架构 | 新架构 |
|------|--------|--------|
| 规则定义 | 硬编码在函数中 | JSON 配置文件 |
| 条件复用 | 无法复用 | 高度复用 |
| 图谱关系 | 不清晰 | 明确的节点和关系 |
| 扩展性 | 需要写新函数 | 修改配置文件 |
| 维护性 | 代码分散 | 集中管理 |
| 可读性 | 需要读代码 | 配置即文档 |
| 动态修改 | 不支持 | 支持（修改JSON） |

## 💡 最佳实践

### 1. SOP 修改流程

当需要修改诊断规则时：

1. 打开对应的 JSON 配置文件（如 `intel_graph.json`）
2. 修改或添加 CONDITION、RULE、ROOT_CAUSE、SOLUTION
3. 保存文件
4. 重新运行诊断即可生效

**无需修改任何 Python 代码！**

### 2. 条件复用

如果多个规则使用相同的条件判断：

```json
{
  "conditions": {
    "cond_freq_less_400": { ... }  // 定义一次
  },
  "rules": {
    "rule_1": {
      "condition_logic": "cond_freq_less_400"  // 复用
    },
    "rule_2": {
      "condition_logic": "cond_freq_less_400 AND cond_other"  // 复用并组合
    }
  }
}
```

### 3. 调试技巧

查看日志输出，了解每条规则的执行情况：

```
[1/10] 检查规则: Power prochot检测 (ID: rule_2)
✓ 规则触发: Power prochot检测
  根因: Power prochot
  组件: Power
  解决方案: Please power check prochot reason further
```

## 📚 参考资料

- 旧配置文件：`config/intel_check_rule.yaml`（可作为规则定义参考）
- 旧实现代码：`base/cell_command.py`（可作为逻辑参考）

## 🤝 贡献

欢迎贡献新的 CONDITION 类型或完善现有规则！

## 📄 许可

内部项目

