import * as vscode from "vscode";
import { randomUUID } from "node:crypto";
import { PlatformClient } from "../services/platformClient";
import { waitForExecution } from "../services/executionPolling";
import { getConfig } from "../config";

interface AgentManifest {
  agent_id: string;
  version_id: string;
  name: string;
  input_example?: Record<string, unknown>;
}

async function readManifest(): Promise<AgentManifest> {
  const files = await vscode.workspace.findFiles(
    "agent-platform.json",
    "**/node_modules/**",
    1
  );

  if (files.length === 0) {
    throw new Error("No agent-platform.json found in the workspace.");
  }

  const bytes = await vscode.workspace.fs.readFile(files[0]);
  const manifest = JSON.parse(Buffer.from(bytes).toString("utf8")) as AgentManifest;

  if (!manifest.agent_id || !manifest.version_id || !manifest.name) {
    throw new Error("Agent manifest is missing required fields.");
  }

  return manifest;
}

export async function runAgent(client: PlatformClient): Promise<void> {
  const manifest = await readManifest();

  const inputText = await vscode.window.showInputBox({
    title: `Run ${manifest.name}`,
    prompt: "Enter execution input as a JSON object",
    value: JSON.stringify(manifest.input_example ?? { task: "" }),
    ignoreFocusOut: true,
    validateInput: value => {
      try {
        const parsed: unknown = JSON.parse(value);
        if (
          parsed === null ||
          typeof parsed !== "object" ||
          Array.isArray(parsed)
        ) {
          return "Input must be a JSON object.";
        }
        return undefined;
      } catch {
        return "Enter valid JSON.";
      }
    }
  });

  if (!inputText) {
    return;
  }

  const input = JSON.parse(inputText) as Record<string, unknown>;
  const idempotencyKey = randomUUID();

  const accepted = await vscode.window.withProgress(
    {
      location: vscode.ProgressLocation.Notification,
      title: "Submitting agent execution",
      cancellable: false
    },
    () =>
      client.submitExecution(
        manifest.agent_id,
        manifest.version_id,
        input,
        idempotencyKey
      )
  );

  const executionUrl =
    `${getConfig().portalUrl}/executions/${encodeURIComponent(accepted.execution_id)}`;

  const choice = await vscode.window.showInformationMessage(
    `Execution submitted: ${accepted.execution_id}`,
    "Monitor",
    "Open Trace"
  );

  if (choice === "Open Trace") {
    await vscode.env.openExternal(vscode.Uri.parse(executionUrl));
    return;
  }

  if (choice !== "Monitor") {
    return;
  }

  const result = await vscode.window.withProgress(
    {
      location: vscode.ProgressLocation.Notification,
      title: `Monitoring ${manifest.name}`,
      cancellable: true
    },
    async (_progress, cancellation) =>
      waitForExecution(client, accepted.execution_id, cancellation)
  );

  const summary = `Execution ${result.status}: ${result.execution_id}`;

  if (result.status === "succeeded") {
    vscode.window.showInformationMessage(summary);
  } else {
    vscode.window.showWarningMessage(
      `${summary}${result.error_code ? ` (${result.error_code})` : ""}`
    );
  }

  const open = await vscode.window.showInformationMessage(
    "View execution details in Agent Platform?",
    "Open Trace"
  );

  if (open === "Open Trace") {
    await vscode.env.openExternal(vscode.Uri.parse(executionUrl));
  }
}