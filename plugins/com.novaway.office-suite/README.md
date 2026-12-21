# Office Copilot 4.4.0

直接采用 Office Copilot 的主控、34 个专业角色、参考规范、模板和工作流。沿用市场包 com.novaway.office-suite、清单名 office-suite 和工作台 zen。唯一入口 office-suite_coordinator，默认技能 office-suite_office-copilot。插件根目录是技能资源目录。

在办公工作台描述任务或选择示例，再附上实际材料。可用 /office-suite_office-workbench-check 询问本次会话可用能力。子任务由 task 按需委派，独立复核角色只读。脚本通过宿主隔离 Python 环境运行，见 references/native-create.md。

配方由主控解释执行。编辑器未保存选区、跨文件事务、公式实际重算、视觉兼容和安全脱敏均须单独确认。
