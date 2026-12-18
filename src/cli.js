import { open, writeFile } from "node:fs/promises";
import { MockProvider } from "./providers/mock-provider.js";
import { LocalChatProvider } from "./providers/local-chat.js";
import { runWorkflow } from "./workflow.js";

const MAX_INPUT_BYTES = 128 * 1024;

async function readInput(path) {
  const handle = await open(path, "r");
  try {
    const info = await handle.stat();
    if (!info.isFile()) throw new Error("Input must be a regular file");
    if (info.size > MAX_INPUT_BYTES) throw new Error("Input exceeds 128 KiB");
    const buffer = Buffer.alloc(MAX_INPUT_BYTES + 1);
    let offset = 0;
    while (offset < buffer.length) {
      const { bytesRead } = await handle.read(buffer, offset, buffer.length - offset, offset);
      if (!bytesRead) break;
      offset += bytesRead;
    }
    if (offset > MAX_INPUT_BYTES) throw new Error("Input exceeds 128 KiB");
    return JSON.parse(new TextDecoder("utf-8", { fatal: true }).decode(buffer.subarray(0, offset)));
  } finally {
    await handle.close();
  }
}

async function main() {
  const args = process.argv.slice(2);
  let demo = false, outputPath = null, file = null, providerName = "mock";
  try {
    for (let i = 0; i < args.length; i++) {
      const arg = args[i];
      if (arg === "--demo") demo = true;
      else if (arg === "--output" || arg === "--provider") {
        const value = args[++i];
        if (!value || value.startsWith("--")) throw new Error(arg + " requires a value");
        if (arg === "--output") outputPath = value;
        else providerName = value;
      } else if (arg.startsWith("--") || file) throw new Error("Unexpected argument: " + arg);
      else file = arg;
    }
    if (!["mock", "local"].includes(providerName)) throw new Error("Provider must be mock or local");
    if (demo && file) throw new Error("Choose --demo or an input file, not both");
    if (!demo && !file) throw new Error("Usage: npm run demo OR npm run run -- path/to/input.json [--provider local] [--output file.json]");
    const input = demo ? {
      prompt: "Create a concise action plan from the supplied context.",
      context: "Synthetic demo context: review a small project, run tests, document limitations."
    } : await readInput(file);
    const provider = providerName === "local" ? new LocalChatProvider({ enabled: true }) : new MockProvider();
    const report = await runWorkflow(input, provider);
    const serialized = JSON.stringify(report, null, 2) + "\n";
    if (outputPath) {
      await writeFile(outputPath, serialized, { encoding: "utf8", flag: "wx" });
      process.stdout.write("Workflow report written to: " + outputPath + "\n");
    } else process.stdout.write(serialized);
  } catch (error) {
    console.error("Workflow error: " + error.message);
    process.exitCode = 2;
  }
}
main();
