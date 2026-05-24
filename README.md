# VUMAT-AI-Workflow

> Claude Agent 驱动的 Abaqus 显式动力学 VUMAT 用户子程序 AI 辅助开发与调试工作流
> A Claude-Agent-driven workflow for developing and debugging Abaqus VUMAT subroutines (RHT model · AAC · SHPB).

[![Abaqus](https://img.shields.io/badge/Abaqus-Explicit%202022-orange)]()
[![Fortran](https://img.shields.io/badge/Fortran-90%2F95-734f96)]()
[![AI](https://img.shields.io/badge/Powered%20by-Claude%20Agent-blue)]()
[![License](https://img.shields.io/badge/License-MIT-green)]()

---

## 项目简介

本项目面向**加气混凝土（AAC）在 SHPB 冲击实验下的 RHT 本构二次开发**这一典型 CAE 难题，构建了一套以 Claude Agent 为核心的 AI 辅助开发流程，覆盖 Fortran 静态检查、SDV 状态变量一致性校验、参数敏感性扫描、整形器准则反演等关键环节。

传统手工调试 VUMAT 子程序通常需要 1-2 周的 Abaqus 试错周期，本工作流将其压缩到 2-3 天。

## 核心成果

| 模块 | 解决的问题 | 量化效益 |
|------|-----------|---------|
| `src/vumat_rht_aac.f90` | RHT-AAC 本构 VUMAT 实现（stepTime=0 纯弹性、dT 增量温度膨胀） | 消除显式时间步坍塌到 1e-15 的非物理现象 |
| `scripts/sdv_index_check.py` | SDV 状态变量读入/写回索引一致性自动校验 | 杜绝 exp(-ER/T) 出 NaN 类下游崩溃 |
| `scripts/sensitivity_scan.py` | RHT 参数批量敏感性扫描 | 有效搜索空间缩减 ~60% |
| `docs/shpb_pulse_shaper.md` | SHPB 入射波整形器 rise time 准则 | 仿真-实验 R² 从 0.71 提升至 0.93 |
| `docs/fortran_implicit_typing.md` | Fortran 隐式类型陷阱清单 | 定位多处被自动定义为 0 的拼写错误 |

## 工作流总览

```
                   ┌──────────────────────┐
   experiment ──▶  │  Claude Agent (CLI)  │  ◀── VUMAT source (.f90)
                   └──────────┬───────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        ▼                     ▼                     ▼
 静态检查 (implicit       SDV 一致性          参数敏感性扫描
  typing / typos)         (in/out index)       (NP/PEL/AF/NF)
        │                     │                     │
        └─────────────────────┼─────────────────────┘
                              ▼
                      Abaqus/Explicit 求解
                              ▼
                   实验-仿真 R² 评估，闭环迭代
```

## 快速开始

```bash
# 1. 克隆仓库
git clone https://github.com/<your-username>/vumat-ai-workflow.git
cd vumat-ai-workflow

# 2. 静态检查 VUMAT 源码
python scripts/sdv_index_check.py src/vumat_rht_aac.f90

# 3. 执行参数敏感性扫描（示例）
python scripts/sensitivity_scan.py --param NP --range 0.5,2.0,10

# 4. 用 Abaqus 提交作业
abaqus job=shpb_aac user=src/vumat_rht_aac.f90 double=both
```

## 目录结构

```
vumat-ai-workflow/
├── src/
│   └── vumat_rht_aac.f90        # RHT-AAC VUMAT 子程序 (核心实现)
├── scripts/
│   ├── sdv_index_check.py       # SDV 索引一致性校验
│   └── sensitivity_scan.py      # 参数敏感性批量扫描
├── docs/
│   ├── shpb_pulse_shaper.md     # SHPB 整形器 rise time 准则
│   └── fortran_implicit_typing.md  # Fortran 隐式类型陷阱
├── examples/
│   └── shpb_aac_input.inp       # SHPB-AAC Abaqus 输入卡示例
└── README.md
```

## 适用场景

- Abaqus/Explicit 用户子程序（VUMAT / VUHARD / VUEL）开发与调试
- SHPB 实验数值复现（混凝土类、岩石类、泡沫类材料）
- RHT / HJC / K&C 等率相关损伤本构二次开发
- 任何需要在 Fortran 与 Python 之间多轮交互的 CAE 工作流

## License

MIT
