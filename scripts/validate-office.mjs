import { readFile, realpath } from "node:fs/promises";
import { resolve, dirname, relative, isAbsolute, sep } from "node:path";
import { fileURLToPath } from "node:url";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const pluginRoot = resolve(root, "plugins/com.novaway.office-suite");
const realPluginRoot = await realpath(pluginRoot);
const readResource = async (resource, owner) => {
  if (typeof resource !== "string" || !resource)
    throw new Error(`${owner}: resource path is required`);
  const candidate = resolve(pluginRoot, resource);
  const lexical = relative(pluginRoot, candidate);
  if (
    lexical === ".." ||
    lexical.startsWith(`..${sep}`) ||
    isAbsolute(lexical)
  ) {
    throw new Error(`${owner}: resource escapes Office Suite: ${resource}`);
  }
  const actual = await realpath(candidate);
  const contained = relative(realPluginRoot, actual);
  if (
    contained === ".." ||
    contained.startsWith(`..${sep}`) ||
    isAbsolute(contained)
  ) {
    throw new Error(
      `${owner}: resource resolves outside Office Suite: ${resource}`,
    );
  }
  return readFile(actual, "utf8");
};
const manifest = JSON.parse(
  await readFile(resolve(pluginRoot, "plugin.json"), "utf8"),
);
const agents = manifest.contributes?.agents ?? [];
const skills = manifest.contributes?.skills ?? [];
const primary = agents.filter((agent) => agent.mode === "primary");
const lead = primary[0];
if (
  primary.length !== 1 ||
  lead.id !== "coordinator" ||
  lead.options?.modeGroup !== "office" ||
  lead.options.workbench?.id !== "zen" ||
  !lead.options.officeCoordinator
) {
  throw new Error(
    "Office Copilot requires one coordinator in the office workbench",
  );
}
if (
  agents.length !== 35 ||
  new Set(agents.map((agent) => agent.id)).size !== agents.length
) {
  throw new Error("Expected the coordinator and 34 distinct specialists");
}
if (
  skills.length !== 1 ||
  skills[0].id !== "office-copilot" ||
  skills[0].source?.file !== "./SKILL.md" ||
  lead.options.defaultSkill !== manifest.name + "_" + skills[0].id
)
  throw new Error("Invalid Office skill");
for (const agent of agents) {
  const prompt = await readResource(agent.prompt?.file, agent.id);
  if (
    !prompt.includes(lead.options.defaultSkill) ||
    agent.permission?.skill?.[lead.options.defaultSkill] !== "allow" ||
    !agent.tools?.includes("skill") ||
    !agent.tools.includes("read")
  )
    throw new Error("Missing skill access: " + agent.id);
  if (agent !== lead && agent.mode !== "subagent")
    throw new Error("Expected specialist: " + agent.id);
}
for (const tool of [
  "task",
  "office_document_read",
  "office_document_create",
  "office_document_edit",
  "office_document_export",
  "office_pptx_read",
  "office_pptx_edit",
  "skill_python",
]) {
  if (!lead.tools.includes(tool))
    throw new Error("Missing coordinator tool: " + tool);
}
const skill = await readResource(skills[0].source.file, skills[0].id);
for (const [resource] of skill.matchAll(
  /(?:agents|references|scripts|workflows)\/[a-z0-9_\/-]+\.(?:md|py|yaml)/g,
)) {
  await readResource(resource, "Office Copilot");
}
console.log(
  "Office Copilot: " +
    agents.length +
    " roles, " +
    lead.options.officeStarters.length +
    " starters",
);
