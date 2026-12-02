// 連載のノートブックを JupyterLab で起動する。
//
// 使い方: node ops/scripts/notebook.js <連載のディレクトリ名>
//
// JupyterLab は、連載の uv.lock で版を固定した .venv のものを使う。
// トークン認証つきで起動するので、ターミナルに表示される URL を開く。
import { spawn } from 'node:child_process';

const series = process.argv[2];
if (!series) {
  console.error('使い方: node ops/scripts/notebook.js <連載のディレクトリ名>');
  process.exit(2);
}

const args = [
  'run', '--directory', `apps/${series}/python`,
  'jupyter', 'lab', '--notebook-dir', 'notebooks', '--no-browser',
];

const child = spawn('uv', args, { stdio: 'inherit', shell: process.platform === 'win32' });
child.on('exit', (code) => process.exit(code ?? 0));
