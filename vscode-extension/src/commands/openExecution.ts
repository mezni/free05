import * as vscode from "vscode";
import { getConfig } from "../config";

export async function openExecution(): Promise<void> {
  const executionId = await vscode.window.showInputBox({
    title: "Open Execution",
    prompt: "Enter an execution UUID",
    ignoreFocusOut: true
  });

  if (!executionId) return;

  const url =
    `${getConfig().portalUrl}/executions/${encodeURIComponent(executionId)}`;

  await vscode.env.openExternal(vscode.Uri.parse(url));
}