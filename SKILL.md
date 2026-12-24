---
name: solo-skill-booster
description: "评审和优化已有 Agent Skill。需要五维评分、逐条找证据、确定修改优先级、用同一任务复测，或准备 ClawHunt 商用发布时使用。"
license: MIT
metadata:
  description_zh: "评审和优化已有 Skill，给出改进路线和复测结果。"
  description_en: "Review and improve an existing Agent Skill with evidence, prioritized changes, and repeatable retests."
  version: "3.3.1"
---

# Skill 评审与优化

给已有 Skill 做五维评审。指出哪一步妨碍使用，先改哪一项，改完用什么任务复测。

## 使用场景

- **日常评审与交付**：针对一个现有 Skill 做评审、改进和版本复测。
- **ClawHunt 商用**：用户明确要在 ClawHunt 发布或更新时，完成同一份质量评审后，按需加载 [ClawHunt 商用发布检查](references/clawhunt-commercial.md)。区分下载型内容、单买家定制和可调用服务；把许可、材料、定价状态和平台审核单独记录。写材料和验包不授权线上操作。
- **边界**：提供诊断、修改建议、复测和报告。评审不会自行改写输入 Skill，不替代客户验收或平台审核。

## 输入与模式

必需：待评审 Skill 的完整目录或本次审定版本。没有原件时先列缺件；不要凭简介评分。可选：真实使用任务、已知问题、前版、目标渠道和关注维度。

| 模式 | 怎么说 | 输出 |
|---|---|---|
| quick | 快速评审 / quick review | 五维总览、首项改进、门控与待核事项 |
| full（默认） | 评审这个 Skill / review | 五维评分、证据、三档路线、复测条件和结论 |
| boost | 这个 Skill 怎么提分 / boost | 三档改进动作、依据、验证步骤，以及已有候选的复测结果 |

## 评审闭环

1. **确认目标**：识别用户、Skill 类型、版本和主要任务；用 [输入检查](references/input-checker.md) 识别说明、样例、脚本、依赖、运行、输出和边界。
2. **五维评分**：按 [评分规则](references/scoring-rubric.md) 分别评实用性、创新性、完成度、体验感、自进化力。每项 0–5，整数相加，满分 25。未验证写「待核」，不按 0 分计，不报完整总分。只评部分维度时不折算成总分。
3. **列出证据**：按 [扣分证据](references/evidence-format.md) 写清位置、影响、修复和验收。区分静态观察、实测和待验证。按需使用 [对比基准](references/benchmark-skills.md)；没有可比版本或同样本时不下对比结论。
4. **核查发布风险**：按 [安全检查](references/security-patterns.md) 区分实际风险、疑似信号和未验证项。已知的自有结构检查可用 `scripts/validate_skill.py`；静态结果不会证明功能已运行。不要运行来源不明的输入脚本，不复制敏感值。
5. **给三档路线**：按 [改进路线](references/boost-routes.md) 输出 5 分钟先修、30 分钟改善使用、正式交付增强。每档给优先动作、证据、预期收益和验收。没有评分证据不估算加分。
6. **修后复测**：锁定修前、修后版本；用同一任务、样本、环境和判定口径重跑。保留原失败用例与一条正常对照。无法重跑则写范围与缺证。记录变化与剩余阻断。
7. **交付报告**：用 [评审报告](references/report-template.md) 输出目标、五维分、证据、路线、复测和质量门。需要可视化时，用 [HTML 模板](templates/visual-report.html) 和 [样式指南](references/visual-style-guide.md)。需要持续改进时，按 [复盘方法](references/retro-log.md) 提交可复用的改进候选与验证依据。

## 发布门控

以下是内部质量门，按 FAIL → CONDITIONAL → PASS 顺序判定。有缺证时给具体阻断；未核实的宿主、许可或平台状态分别标记。

| 等级 | 条件 |
|---|---|
| FAIL | 总分低于 15、P0 不少于两项、安全检查失败，或缺核心材料 |
| CONDITIONAL | 未命中 FAIL，且总分 15–18、只有一项 P0、有警告，或适用关键证据尚待核实 |
| PASS | 五维总分不少于 19，无 P0 或未关闭警告，安全检查及适用复测均通过 |

确认存在硬编码敏感信息时直接 FAIL。通过内部质量门，只说明可进入当前用途的下一步。商用许可和平台状态须独立确认。

## 使用示例

随包四个样例使用 `SKILL.fixture.md` 保存，避免客户端把练习题当成可调用技能。运行 `python3 scripts/materialize_samples.py` 在独立临时目录还原，按输出路径评审：sample-skill（定位问题）、good-skill（正常对照）、bad-skill（阻断对照）、tool-skill（工具型参考）。不要导入练习目录或运行其脚本；样例检查退出码不等于五维评分。人工触发用例见 [测试表](samples/trigger-tests.md)。
