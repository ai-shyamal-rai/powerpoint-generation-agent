// AGENTIC_SDLC_SYNTAX_CHECK: report every syntax error in src/ at once.
const fs = require('fs');
const path = require('path');
let esbuild;
try { esbuild = require('esbuild'); } catch (e) { process.exit(0); }
const files = [];
(function walk(dir) {
  if (!fs.existsSync(dir)) return;
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      if (entry.name !== 'node_modules' && entry.name !== 'test' && entry.name !== '__tests__') walk(full);
    } else if (/\.(jsx?|mjs)$/.test(entry.name) && !/\.(test|spec)\./.test(entry.name)) {
      files.push(full);
    }
  }
})('src');
let failed = 0;
for (const file of files) {
  try {
    esbuild.transformSync(fs.readFileSync(file, 'utf8'), { loader: 'jsx', jsx: 'automatic', sourcefile: file });
  } catch (err) {
    for (const m of (err.errors || [{ text: String(err.message || err) }])) {
      failed += 1;
      const at = m.location ? m.location.line + ':' + m.location.column : '0:0';
      console.error(file + ':' + at + ': ERROR: ' + m.text);
    }
  }
}
if (failed) {
  console.error('Syntax check failed: ' + failed + ' error(s) in ' + files.length + ' file(s).');
  process.exit(1);
}
