// Checks what `npm publish` would upload: package.json, README.md, CHANGELOG.md, LICENSE and the compiled dist/
// (.js + .d.ts only; dist/index.js and dist/index.d.ts present) and nothing else (no src, test, maps, .env,
// lockfile). Run after `npm run build`. Used by .github/workflows/ci.yml and .github/workflows/npm-publish.yml.
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';

const FIXED = ['CHANGELOG.md', 'LICENSE', 'README.md', 'package.json'];
const REQUIRED = [...FIXED, 'dist/index.js', 'dist/index.d.ts'];

const pkg = JSON.parse(readFileSync(new URL('../package.json', import.meta.url), 'utf8'));
// --ignore-scripts: dist/ is already built; prepack would only rebuild it.
const raw = execFileSync('npm', ['pack', '--dry-run', '--json', '--ignore-scripts'], { encoding: 'utf8' });
const [report] = JSON.parse(raw);
const files = report.files.map((file) => file.path).sort();

const problems = [];
if (report.name !== pkg.name || report.version !== pkg.version) {
  problems.push(`package ${report.name}@${report.version} != package.json ${pkg.name}@${pkg.version}`);
}
const missing = REQUIRED.filter((file) => !files.includes(file));
const extra = files.filter((file) => !FIXED.includes(file) && !/^dist\/[\w/.-]+\.(?:js|d\.ts)$/.test(file));
if (missing.length > 0) problems.push(`missing from the package: ${missing.join(', ')}`);
if (extra.length > 0) problems.push(`unexpected files in the package: ${extra.join(', ')}`);
for (const field of ['dependencies', 'optionalDependencies', 'peerDependencies', 'bundleDependencies']) {
  if (pkg[field] && Object.keys(pkg[field]).length > 0) problems.push(`${field} must be empty`);
}

if (problems.length > 0) {
  process.stderr.write(`npm pack check failed:\n- ${problems.join('\n- ')}\n`);
  process.exit(1);
}
process.stdout.write(`npm pack check ok: ${report.name}@${report.version}, ${files.length} files, ${report.size} bytes\n`);
