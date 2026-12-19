# SOLO Skill 提分官

看懂一个 Agent Skill 哪里用不起来、先改什么、修完怎么验证。

## 这是什么

适用于已有技能的团队评审、客户交付和 ClawHunt 商用准备。输入一个技能目录，拿到五维评审、可定位的证据、三档改进路线和复测清单。

## 核心能力

- **5维评分** — 5维×5分=25分制，每维都有提分空间
- **扣分证据化** — 每条证据9字段，可追溯、可修复
- **三档提分路线** — 5分钟快修/30分钟提分/发布版增强
- **安全扫描** — 检测硬编码密钥、注入风险、Agent卡死问题
- **自进化吸收** — 每次评审从被评Skill中吸收优点
- **发布门控** — PASS≥19/ CONDITIONAL 15-18/ FAIL<15

## 快速开始

1. 解压后保留 `solo-skill-booster` 这一整个目录，确认能看到 `SKILL.md` 和 `LICENSE`。
2. 按所用客户端的技能导入方式添加该目录，请它「评审我现有的 Skill 并列出优先修改项」。
3. 需要 ClawHunt 商用时说清发布目标，按[商用发布检查](references/clawhunt-commercial.md)准备材料和复测。

## 三种评审模式

| 模式 | 触发词 | 输出 | 用时 |
|------|--------|------|------|
| quick | 快速自检 | 评分+门控+最快提分 | ~1分钟 |
| full | 完整评审（默认） | 完整报告（含安全扫描） | ~3分钟 |
| boost | 提分模式 | 评分+提分路线+验收标准 | ~5分钟 |

## 5维评分体系

| 维度 | 分值 | 说明 |
|------|------|------|
| 实用性 | 0-5 | 解决真实痛点了吗？有用户画像吗？ |
| 创新性 | 0-5 | 和已有Skill有什么区别？ |
| 完成度 | 0-5 | 功能完整吗？有错误处理吗？ |
| 易用/体验 | 0-5 | 新手能上手吗？触发词清晰吗？ |
| **自进化力** | 0-5 | Skill能从使用中变强吗？有复盘吸收吗？ |

**总分：25分**

## 发布门控

| 等级 | 条件 | 建议 |
|------|------|------|
| **PASS** | 总分≥19 + 无P0 + 安全通过 | 可进入目标渠道的发布检查 |
| **CONDITIONAL** | 总分15-18，或1个P0 | 修完阻断项并复测 |
| **FAIL** | 总分<15，或P0≥2 | 修订后再评审 |

**安全红线**：硬编码敏感信息（API Key/密码/Token）= 直接FAIL

## 文件结构

```
├── SKILL.md                    # 主控文件
├── README.md                   # 本文件
├── LICENSE                     # 独立 MIT 许可
├── QUICKSTART.md               # 快速上手
├── references/
│   ├── scoring-rubric.md       # 5维度评分标准
│   ├── clawhunt-commercial.md  # 商用发布检查
│   ├── input-checker.md        # 8类内容检查
│   ├── evidence-format.md      # 扣分证据格式
│   ├── boost-routes.md         # 三档提分方案
│   ├── report-template.md      # 报告模板
│   ├── retro-log.md            # 复盘吸收记录
│   ├── security-patterns.md    # 安全模式参考
│   └── visual-style-guide.md   # 可视化样式
├── scripts/
│   ├── validate_skill.py       # 合规校验
│   ├── scan_security.py        # 安全扫描
│   └── verify_delivery_zip.py  # 交付 ZIP 复核
├── templates/
│   └── visual-report.html      # 可视化报告模板
└── samples/
    ├── sample-skill/           # 新手样例
    ├── good-skill/             # 高分样例
    ├── bad-skill/              # 扣分样例
    └── tool-skill/             # 工具型样例
```

## 交付 ZIP

解压后只有 `solo-skill-booster/` 一层。对照独立的审定目录，用 `python3 scripts/verify_delivery_zip.py 已审目录 交付.zip --top solo-skill-booster` 核对包内文件。仓库里的具名历史评审样例不随包发送；通用可视报告的下载功能依赖联网加载第三方库，核心文本和命令行检查不依赖它。

## 许可证

[MIT License](LICENSE) · 剑锋传奇（AWKN-Lab）

许可适用于本技能的自有代码和文档，不自动转授文档指向的外部项目、页面、品牌或素材权利。
