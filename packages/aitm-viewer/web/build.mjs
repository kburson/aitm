import { execFileSync } from "node:child_process";
import { copyFileSync, mkdtempSync, renameSync, rmSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

process.chdir(fileURLToPath(new URL(".", import.meta.url)));
const output = "../src/aitm_viewer/static";
const stage = mkdtempSync(output + "-build-");
try {
  execFileSync(process.execPath, ["node_modules/typescript/bin/tsc", "--outDir", stage], {stdio: "inherit"});
  for (const file of ["index.html", "style.css"]) copyFileSync(file, stage + "/" + file);
  writeFileSync(stage + "/package.json", '{"type":"module","private":true}\n');
  rmSync(output, {recursive: true, force: true});
  renameSync(stage, output);
} finally {
  rmSync(stage, {recursive: true, force: true});
}
