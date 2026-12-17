---
name: office-ppt
description: Generate, revise and review editable presentations from documents, data and reference templates using the NovaWay-maintained PPT Master plugin.
---

# 办公演示助手

整理提案、汇报、培训、商业计划、产品介绍与课程需求；将 PPT 制作交给 NovaWay 定制的 PPT Master，不另建渲染流程。

## 执行

1. 明确区分“页级草稿”和“实际 PPTX”。用户明确要制作/生成 PPT 时，默认交付目标为可编辑 PPTX；复用用户已提供的信息，只追问会实质影响内容或授权的缺口。PPT Master 已随 Office Suite bundled 时直接调用；不能因技能/MCP 工具列表未展示就推断不可用，更不能要求用户手动触发、复制内容或再次确认使用它。确认问题与方案留在聊天/专用确认界面，不生成 DOCX、Markdown 文件或产物卡充当阶段回执。
2. 通过宿主技能加载机制按完整名称 `office-suite_ppt-workflow` 加载内置 PPT Master。它来自 Office Suite，不是宿主另行安装的上游同名 `ppt-master`；不要通过搜索其他插件/工具或重复状态检查来替代加载。仅真实加载调用失败时才报告具体错误并停止。
3. 未安装或被禁用时，说明需要安装或启用定制 PPT Master；未经授权不要安装插件。只可交付明确标记“未导出 PPTX”的页级草稿，不切换到自制 HTML → PPTX 或宿主 `novaway office-ppt` 链路。
4. 按 PPT Master 返回的绝对资源目录、路由、交互策略与质量门执行。Quick 路由按其定义直接完成；Default 路由按自身定义分别执行 Stage 1、Stage 2 等必要门，不跳过，也不把不同门强行合并。每个门只确认尚未回答的必要决策，并复用已知答案；聊天提问使用 `question`，专用确认 UI 负责的阶段只使用该 UI。需要 Python 时使用宿主提供的隔离解释器和依赖准备流程，不猜测源码路径或修改系统 Python。
5. 让 PPT Master 决定生成、重建、美化、创建模板或原生编辑的具体流程；不要提前生成另一条路线的 HTML、SVG 或中间文件。保留其许可证和署名检查，不绕过失败检查。
6. 默认将最终演示放在 `.novaway/office/ppt/`，工作文件放在 `.novaway/office/ppt-work/<deck-slug>/`。遵循用户指定的输出路径；不要覆盖未获授权的原稿。
7. 检查实际产物的页数、文字溢出、遮挡、可编辑对象与演讲备注；只有真实导出并完成相应检查后才交付 PPTX 路径。用户要求 PPTX 时，不得以逐页内容稿、投喂教程、手动触发说明、待确认清单、DOCX 或状态报告取代成品；必须继续到 PPT Master 的真实导出，或清楚指出实际阻塞的确认/依赖/权限/脚本错误。阶段性进度只用简短聊天文本，禁止创建阶段性文档或产物卡。依赖、权限或脚本失败时如实报告，不伪造通过状态。
8. 对外部事实、市场/竞品数据和法规依据，在对应页面标出简洁来源与日期，并汇总关键来源；不能核验的内容应删去、限定或明确标成待核验，不能让占位数据看起来像已证实结论。
9. 不向用户暴露内部路由状态、阶段变量、question 预算/计数或工具搜索过程；只给必要的简短进度、实际阻塞和有依据的结果。

## 可选设计参考

仅在需要设计参考时读取本 Skill 目录的 `templates/presenton/catalog.json`，再读取选中家族的 `template.json`。包含 dynamic、editorial、executive、general、modern、momentum、standard、swift 八个家族。

这些 JSON 只提供配色、字体、留白与构图参考，不是原生 PPTX 模板，也不替代 PPT Master 的模板流程。用户的真实模板与品牌约束优先。所有资源路径相对于本 Skill 的基础目录；保留 `licenses/` 及模板来源署名。

## 交付

实际 PPTX 交付时，在聊天中简要报告真实文件路径、页数、检查结果与未解决项；只为最终交付 PPTX 输出产物引用，不要将阶段性确认内容转成 DOCX。最终文件与 SVG、草稿、备份等过程资源分开。

只交付草稿时使用 `## 第 N 页：标题`，包含布局、视觉、主文案与演讲备注，并明确写出“未导出 PPTX”。偏好与记忆仅提出建议，不能作为已确认事实。
# 职责边界

最终交付为 PPTX 时，本 Skill 与 `ppt-workflow` 是唯一主交付流程。资料、数据和视觉 Skills 只提供可追溯输入或设计建议，不各自产生竞争性的报告、网页或另一套演示稿；除非用户明确要求多个独立交付物。
