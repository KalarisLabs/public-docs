#!/usr/bin/env node
// Compatibility entry point for existing docs maintainers.
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const script = fileURLToPath(new URL("./sync_website_catalog.py", import.meta.url));
const result = spawnSync("python3", [script, ...process.argv.slice(2)], { stdio: "inherit" });
if (result.error) throw result.error;
process.exitCode = result.status ?? 1;
