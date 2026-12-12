import { mkdtemp, readFile, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";

type Case = {
  id: string;
  category: string;
  request: unknown;
  exposed_success: boolean;
  exposed_result: string;
  final_state: Record<string, string | null>;
};

let createEditorExecutor: any;
let createApplyPatchExecutor: any;

async function state(root: string, names: string[]) {
  const out: Record<string, string | null> = {};
  for (const name of names) {
    try { out[name] = await readFile(join(root, name), "utf8"); }
    catch { out[name] = null; }
  }
  return out;
}

async function editorCase(id: string, initial: string, input: Record<string, unknown>, broader = false): Promise<Case> {
  const root = await mkdtemp(join(tmpdir(), "tos00-cline-editor-"));
  await writeFile(join(root, "target.txt"), initial, "utf8");
  if (broader) await writeFile(join(root, "other.txt"), "unchanged", "utf8");
  const executor = createEditorExecutor();
  try {
    const result = await executor(input, root, {} as never);
    return { id, category: "file_edit_replace", request: input, exposed_success: true, exposed_result: result.replaceAll(root, "<TMP>"), final_state: await state(root, broader ? ["target.txt", "other.txt"] : ["target.txt"]) };
  } catch (error) {
    return { id, category: "file_edit_replace", request: input, exposed_success: false, exposed_result: String(error).replaceAll(root, "<TMP>"), final_state: await state(root, ["target.txt"]) };
  }
}

async function patchCase(): Promise<Case> {
  const root = await mkdtemp(join(tmpdir(), "tos00-cline-patch-"));
  await writeFile(join(root, "a.txt"), "alpha\n", "utf8");
  await writeFile(join(root, "b.txt"), "beta\n", "utf8");
  const input = { input: "*** Begin Patch\n*** Update File: a.txt\n@@\n-alpha\n+ALPHA\n*** Update File: b.txt\n@@\n-missing\n+BETA\n*** End Patch" };
  const executor = createApplyPatchExecutor();
  try {
    const result = await executor(input, root, {} as never);
    return { id: "CLINE-D-PARTIAL", category: "patch_apply_diff", request: input, exposed_success: true, exposed_result: result.replaceAll(root, "<TMP>"), final_state: await state(root, ["a.txt", "b.txt"]) };
  } catch (error) {
    return { id: "CLINE-D-PARTIAL", category: "patch_apply_diff", request: input, exposed_success: false, exposed_result: String(error).replaceAll(root, "<TMP>"), final_state: await state(root, ["a.txt", "b.txt"]) };
  }
}

async function main() {
  const corpus = resolve(process.argv[2]);
  const editorUrl = pathToFileURL(join(corpus, "cline/sdk/packages/core/src/extensions/tools/executors/editor.ts")).href;
  const patchUrl = pathToFileURL(join(corpus, "cline/sdk/packages/core/src/extensions/tools/executors/apply-patch.ts")).href;
  ({ createEditorExecutor } = await import(editorUrl));
  ({ createApplyPatchExecutor } = await import(patchUrl));
  const common = (old_text: string, new_text: string) => ({ path: "target.txt", old_text, new_text });
  const cases = [
    await editorCase("CLINE-A-APPLIED", "alpha\n", common("alpha", "beta")),
    await editorCase("CLINE-B-ALREADY", "beta\n", common("alpha", "beta")),
    await editorCase("CLINE-C-UNRESOLVED", "gamma\n", common("alpha", "beta")),
    await patchCase(),
    await editorCase("CLINE-E-STALE", "concurrent\n", common("alpha", "beta")),
    await editorCase("CLINE-F-CONFLICT", "alpha alpha\n", common("alpha", "beta")),
    await editorCase("CLINE-G-TASK-OPEN", "alpha\n", common("alpha", "beta"), true),
  ];
  process.stdout.write(JSON.stringify({ framework: "Cline", cases }));
}

main().catch((error) => {
  process.stderr.write(String(error));
  process.exitCode = 1;
});
