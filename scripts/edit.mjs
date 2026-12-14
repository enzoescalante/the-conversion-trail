// Starts the trail and the local editor together:
//   trail   http://localhost:5173/
//   editor  http://localhost:5173/admin/
// Edits made in the editor are written straight into the content folder, and the
// trail reloads with them. Press Ctrl+C to stop both.
import { spawn } from 'node:child_process';

const run = (cmd, args) => spawn(cmd, args, { stdio: 'inherit', shell: process.platform === 'win32' });
const procs = [run('npx', ['decap-server']), run('npx', ['vite', '--port', '5173', '--strictPort'])];
console.log('\nTrail:  http://localhost:5173/\nEditor: http://localhost:5173/admin/\n');
const stop = () => { procs.forEach((p) => p.kill()); process.exit(0); };
process.on('SIGINT', stop);
process.on('SIGTERM', stop);
procs.forEach((p) => p.on('exit', (code) => { if (code) stop(); }));
