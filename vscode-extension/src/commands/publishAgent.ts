import * as vscode from "vscode";
import { PlatformClient } from "../services/platformClient";

export async function publishAgent(client: PlatformClient): Promise<void> {
  const agentId = await vscode.window.showInputBox({
    title: "Publish Agent",
    prompt: "Enter the registered agent UUID",
    ignoreFocusOut: true
  });

  if (!agentId) return;

  const confirmation = await vscode.window.showWarningMessage(
    "Publishing creates an immutable agent version. Continue?",
    { modal: true },
    "Publish"
  );

  if (confirmation !== "Publish") return;

  await client.publishAgent(agentId);

  vscode.window.showInformationMessage(
    `Publish request completed for agent ${agentId}.`
  );
}