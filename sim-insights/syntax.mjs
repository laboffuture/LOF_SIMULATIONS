// Syntax check for inline scripts, without running them.
// usage: node --experimental-vm-modules syntax.mjs <in.json> <out.json>
// in:  [{id, code, module}]   out: [{id, error, line}]  (error null when the script parses)
import fs from "node:fs";
import vm from "node:vm";

const [, , inPath, outPath] = process.argv;
const items = JSON.parse(fs.readFileSync(inPath, "utf8"));
const out = items.map(({ id, code, module }) => {
  try {
    if (module) new vm.SourceTextModule(code, { identifier: "inline" });
    else new vm.Script(code, { filename: "inline" });
    return { id, error: null, line: 0 };
  } catch (e) {
    const m = String(e.stack || "").match(/inline:(\d+)/);
    return { id, error: String(e.message || e).slice(0, 200), line: m ? +m[1] : 0 };
  }
});
fs.writeFileSync(outPath, JSON.stringify(out));
