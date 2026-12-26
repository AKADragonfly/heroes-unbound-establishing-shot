/**
 * Compile src/scenes/*.json into a Foundry v13 LevelDB compendium pack.
 * Mirrors what the official foundryvtt-cli does, without the dependency.
 */
import { ClassicLevel } from "classic-level";
import fs from "fs";
import path from "path";

const ROOT = path.dirname(new URL(import.meta.url).pathname);
const SRC  = path.join(ROOT, "src", "scenes");
const DEST = path.join(ROOT, "out", "packs", "scenes");

fs.rmSync(DEST, { recursive: true, force: true });
fs.mkdirSync(DEST, { recursive: true });

const db = new ClassicLevel(DEST, { keyEncoding: "utf8", valueEncoding: "json" });
let n = 0;
for (const f of fs.readdirSync(SRC).sort()) {
  if (!f.endsWith(".json")) continue;
  const doc = JSON.parse(fs.readFileSync(path.join(SRC, f), "utf8"));
  const key = doc._key;
  delete doc._key;                       // _key is the LevelDB key, not part of the document
  await db.put(key, doc);
  n++;
}
await db.close();
console.log(`packed ${n} documents into ${path.relative(ROOT, DEST)}`);
