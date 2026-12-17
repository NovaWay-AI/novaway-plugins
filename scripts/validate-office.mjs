import { readFile, realpath } from "node:fs/promises"
import { resolve, dirname, relative, isAbsolute, sep } from "node:path"
import { fileURLToPath } from "node:url"

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..")
const pluginRoot = resolve(root, "plugins/com.novaway.office-suite")
const realPluginRoot = await realpath(pluginRoot)
const readResource = async (resource, owner) => {
  if (typeof resource !== "string" || !resource) throw new Error(`${owner}: resource path is required`)
  const candidate = resolve(pluginRoot, resource)
  const lexical = relative(pluginRoot, candidate)
  if (lexical === ".." || lexical.startsWith(`..${sep}`) || isAbsolute(lexical)) {
    throw new Error(`${owner}: resource escapes Office Suite: ${resource}`)
  }
  const actual = await realpath(candidate)
  const contained = relative(realPluginRoot, actual)
  if (contained === ".." || contained.startsWith(`..${sep}`) || isAbsolute(contained)) {
    throw new Error(`${owner}: resource resolves outside Office Suite: ${resource}`)
  }
  return readFile(actual, "utf8")
}
const manifest = JSON.parse(await readFile(resolve(pluginRoot, "plugin.json"), "utf8"))
const agents = manifest.contributes?.agents ?? []
const skills = manifest.contributes?.skills ?? []
if (agents.length !== 9) throw new Error(`Office Suite must define 9 agents; found ${agents.length}`)
if (skills.length !== 15) throw new Error(`Office Suite must define 15 skills; found ${skills.length}`)
const expectedOfficeSkills = [
  "office-document",
  "office-ppt",
  "office-data",
  "office-design",
  "office-web",
  "office-meeting",
  "office-knowledge",
  "office-task",
  "office-communication",
]
const skillIds = new Set(skills.map((item) => item.id))
for (const id of expectedOfficeSkills) {
  if (!skillIds.has(id)) throw new Error(`Office Suite is missing expected Office skill: ${id}`)
}
for (const agent of agents) {
  const workbench = agent.options?.workbench
  if (agent.options?.modeGroup !== "office") {
    throw new Error(`${agent.id}: primary Office agent must belong to the Office mode group`)
  }
  if (workbench && workbench.id !== "zen") {
    throw new Error(`${agent.id}: workbench metadata must use the Office Workbench id`)
  }
  if (!agent.options?.scene || !agent.options?.displayName) {
    throw new Error(`${agent.id}: scene and displayName are required for a usable workbench entry`)
  }
}
for (const [kind, contributions] of [["agent", agents], ["skill", skills]]) {
  const ids = contributions.map((item) => item.id)
  if (new Set(ids).size !== ids.length) throw new Error(`Office Suite ${kind} IDs must be unique`)
}

for (const agent of agents) {
  const prompt = await readResource(agent.prompt?.file, `${agent.id} prompt`)
  const defaultSkill = agent.options?.defaultSkill
  if (!defaultSkill || agent.permission?.skill?.[defaultSkill] !== "allow") {
    throw new Error(`${agent.id}: defaultSkill must be explicitly allowed`)
  }
  const defaultSkillId = defaultSkill.replace(/^office-suite_/, "")
  if (!skills.some((skill) => skill.id === defaultSkillId)) {
    throw new Error(`${agent.id}: defaultSkill ${defaultSkill} is not contributed by Office Suite`)
  }
  if (!prompt.includes(defaultSkill)) throw new Error(`${agent.id}: prompt must direct-load its default skill`)
  if (prompt.includes("question` 工具") && agent.permission?.question !== "allow") {
    throw new Error(`${agent.id}: prompt requires question interaction but permission does not allow it`)
  }
  for (const [skillId, policy] of Object.entries(agent.permission?.skill ?? {})) {
    if (policy !== "allow") continue
    const contributedId = skillId.replace(/^office-suite_/, "")
    if (!skills.some((skill) => skill.id === contributedId)) {
      throw new Error(`${agent.id}: allowed skill ${skillId} is not contributed by Office Suite`)
    }
  }
  for (const skillId of new Set(prompt.match(/office-suite_[a-z0-9-]+/g) ?? [])) {
    const contributedId = skillId.replace(/^office-suite_/, "")
    if (!skills.some((skill) => skill.id === contributedId)) {
      throw new Error(`${agent.id}: prompt references unknown skill ${skillId}`)
    }
    if (agent.permission?.skill?.[skillId] !== "allow") {
      throw new Error(`${agent.id}: prompt references ${skillId} without permission`)
    }
  }
}

for (const skill of skills) {
  await readResource(skill.source?.file, `${skill.id} skill`)
}

const pptAgent = agents.find((agent) => agent.id === "office-ppt")
const pptPrompt = await readResource(pptAgent.prompt.file, "office-ppt prompt")
for (const contract of [
  "不要要求用户手动触发",
  "不同阶段强行合并",
  "手动投喂说明",
  "历史草稿里写着“已核实”不等于证据",
  "在相关页面放简洁来源与日期",
  "不得向用户暴露内部路由/工作流状态",
]) {
  if (!pptPrompt.includes(contract)) throw new Error(`office-ppt regression contract is missing: ${contract}`)
}
const pptSkill = await readResource("./skills/office-ppt/SKILL.md", "office-ppt skill")
const pptMasterSkill = await readResource("./skills/ppt-workflow/SKILL.md", "PPT Master skill")
for (const contract of ["手动触发", "复制内容", "不同门强行合并"]) {
  if (!pptSkill.includes(contract)) throw new Error(`office-ppt skill regression contract is missing: ${contract}`)
}
for (const contract of ["manually trigger", "paste a plan", "collapsing them"]) {
  if (!pptMasterSkill.includes(contract)) throw new Error(`PPT Master host contract is missing: ${contract}`)
}

const statusTool = await readResource("./tools/workbench-status.mjs", "workbench-status tool")
if (!statusTool.includes(`skills: ${skills.length},`)) {
  throw new Error(`workbench-status skill count does not match manifest (${skills.length})`)
}

console.log(`Validated Office Suite: ${agents.length} agents, ${skills.length} skills`)
