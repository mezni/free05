import * as vscode from "vscode";
import { PlatformClient } from "../services/platformClient";

export async function registerAgent(client: PlatformClient): Promise<void> {
  const file = await vscode.window.showOpenDialog({
    canSelectMany: false,
    filters: { JSON: ["json"] },
    openLabel: "Register Agent Definition"
  });

  if (!file?.[0]) return;

  const bytes = await vscode.workspace.fs.readFile(file[0]);
  const definition = JSON.parse(Buffer.from(bytes).toString("utf8"));

  const result = await client.registerAgent(definition);

  vscode.window.showInformationMessage(
    `Agent registered: ${result.name} (${result.id})`
  );
}