---
name: office-router
description: Internal routing guide for choosing one lead Office Workbench agent/skill, resolving cross-skill overlap, and composing common office tasks without duplicate or contradictory outputs.
---

# Office Workbench Routing Contract

Load this guide only when a request is genuinely compound or its primary deliverable is ambiguous. In that case, load it before any auxiliary domain skill; the lead domain skill may already be active. It is the shared authority for scope boundaries and compound requests, while each domain skill remains authoritative for its own method and quality checks.

## Choose one lead by the requested final deliverable

| User's primary requested result | Lead agent / skill | Adjacent skills only when needed |
|---|---|---|
| Write, rewrite, edit, or review a long-form document | 文档整理 / `office-document` | `office-knowledge` for source comparison; `office-data` for quantitative analysis; format-specific Anthropic skill for DOCX/PDF |
| Create, reconstruct, beautify, or edit a presentation | PPT生成 / `office-ppt` | `ppt-workflow` always for real PPTX lifecycle; `office-data` for supplied data; `office-design` for visual direction; `office-knowledge` for sourced content |
| Calculate, clean, compare, or explain tabular data | 表格分析 / `office-data` | `office-knowledge` for qualitative source synthesis; `office-document` only if a separate narrative report is requested; `anthropic-xlsx` for XLSX operations |
| Define visual identity, layout, poster, cover, or image direction | 视觉设计 / `office-design` | `office-ppt` only when the final deliverable is a deck; `office-web` only when the final deliverable is a web page |
| Build a standalone HTML dashboard or browser prototype | 网页看板 / `office-web` | `office-data` for calculations; `office-design` for visual spec; `office-knowledge` for sourced content |
| Turn meeting records into minutes, decisions, and follow-up | AI会议 / `office-meeting` | `office-task` for a separate execution plan; `office-communication` for a distinct external message |
| Summarize, compare, index, or answer questions across sources | AI资料库 / `office-knowledge` | File-format skill to extract content; `office-data` only for quantitative analysis |
| Break a goal into prioritized executable work | AI任务 / `office-task` | `office-meeting` when extracting actions from meeting records; `office-data` when prioritization depends on numerical analysis |
| Draft or revise an email, reply, notice, or business message | AI沟通 / `office-communication` | `office-knowledge` only to verify supplied source context; `office-document` only for a separate long-form document |

## Conflict and compound-task rules

1. **One lead, one final deliverable.** Select the lead from the requested output, not from incidental input file types. An XLSX attachment does not make a PPT request a spreadsheet task; it supplies data to the PPT lead.
2. **Skills are methods, not additional agents.** Do not claim to delegate, spawn, or receive work from another Office agent unless the host explicitly provides that capability. Load a secondary skill only for a clearly needed subtask; the lead agent integrates it and owns the final response.
3. **Keep work products separate when requested outputs differ.** A meeting summary plus an execution plan may share facts, but preserve distinct sections/artifacts and do not turn suggestions into meeting decisions. A deck plus an email likewise remain separate deliverables.
4. **Do not load every related skill.** Prefer the lead skill and at most the specific format/discipline skills required by the task. Respect the agent's manifest allow-list; a denied or unavailable skill is not available.
5. **Resolve overlap by these boundaries:** `office-document` owns prose composition; `office-knowledge` owns source-grounded synthesis; `office-data` owns calculations; `office-meeting` owns faithful meeting records; `office-task` owns future execution planning; `office-communication` owns sendable messages; `office-design` owns visual specifications; `office-web` owns HTML prototypes; `office-ppt` + `ppt-workflow` own presentation files.
6. **Ask only when a missing fact changes correctness, user intent, a required confirmation gate, or an external side effect.** Otherwise make a reversible, clearly stated assumption and proceed. Never bypass a skill's explicit approval, permission, safety, licensing, or integrity gate.
   When a clarification is necessary and the host `question` interaction is available, use it and batch independent questions into one request. If a dedicated workflow UI owns the active confirmation stage, use that UI instead and do not ask the same question twice.
7. **No duplicate boilerplate.** Use the sections required by the user's task; omit irrelevant checklists, alternative versions, generic next steps, and memory suggestions. Propose persistent memory only when relevant, non-sensitive, reusable, and explicitly awaiting user approval.
8. **Honest completion.** State what was actually read, generated, saved, executed, and checked. Do not report a file, citation, calculation, deployment, message send, or test as completed unless there is observable evidence. If blocked, name the exact blocker and the smallest next action.

## Standard handoff

When a compound request needs another discipline, keep a short internal work note with: requested deliverable, lead, supporting skill(s), source facts and their provenance, open assumptions, and required user approvals. Do not expose internal routing narration unless it helps explain a limitation or ask for a decision.
