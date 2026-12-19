# 快速上手｜Skill 商用优化师

1. 解压，保留 `skill-commercial-review`、`SKILL.md`、脚本、参考、模板和 LICENSE。不要只拷主文件。
2. 在支持 Agent Skills 的客户端按其说明导入完整目录。安装后确认客户端可以读取随包资源。
3. 在新对话给目标目录：「给这个 Skill 做五维评审。给我三档提分路线，再告诉我修完怎么验，能不能交买家。」

只跑离线结构检查时，在已解压的商品目录执行：

    python3 scripts/check_package_references.py /path/to/your-skill
    python3 scripts/validate_skill.py /path/to/your-skill

退出码是该脚本的静态检查结果。发布时仍要核实际安装、真实样例、许可和目标平台要求。扫描不执行目标文件和安装器。如果只有 ZIP，先在单独目录安全解压，不运行里面内容。修完先重跑同一失败样例，再核一条正常样例。
