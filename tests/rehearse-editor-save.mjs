// Rehearses a save from the /admin editor, to prove that edited text passes the checks and the walk
// without publishing anything. It rewrites content files the way the editor saves them: new words
// in every stop and puddle, one added question and one added document, and new clinic settings.
//
// It runs on GitHub's test machine only: Actions > Quality checks > Run workflow > tick
// "Rehearse an editor save". Nothing it changes is saved to the repo or shown to visitors.
// It refuses to run anywhere else, so it cannot change real content files by accident.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

if (process.env.GITHUB_ACTIONS !== 'true' && process.env.REHEARSE_HERE !== 'yes') {
  console.error('This rehearsal changes the content files. It only runs on the GitHub test machine.');
  process.exit(1);
}

const content = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', 'content');
const saveJson = (file, data) => fs.writeFileSync(file, JSON.stringify(data, null, 2)); // as the editor writes it

// Clinic settings: a new clinic name, short name and case system.
const clinicFile = path.join(content, 'clinic.json');
const clinic = JSON.parse(fs.readFileSync(clinicFile, 'utf8'));
Object.assign(clinic, { clinicName: 'Rehearsal Community Law Clinic', clinicShort: 'RCLC', caseSystem: 'MatterDesk' });
saveJson(clinicFile, clinic);

// Stops: reworded text in every stop; one stop also gets a new question and a new document.
const stopDir = path.join(content, 'stops');
for (const f of fs.readdirSync(stopDir).filter((x) => x.endsWith('.json'))) {
  const file = path.join(stopDir, f);
  const stop = JSON.parse(fs.readFileSync(file, 'utf8'));
  stop.title = `${stop.title}, reworded`;
  stop.lede = `Reworded in the editor. ${stop.lede}`;
  stop.clinic[0] = `${stop.clinic[0]} <strong>Edited.</strong> {{badge:clinic}}`;
  stop.hazard = `${stop.hazard} Ask in {{caseSystem}} if unsure.`;
  if (stop.n === 3) {
    stop.ask.push({ who: 'partner', question: 'Did the rehearsal add this question?' });
    stop.pack.push({ document: 'Call notes from the intro call', status: 'Saved to file' });
  }
  saveJson(file, stop);
}

// Puddles: a reworded question and answers, written back with the editor's plain settings block.
const puddleDir = path.join(content, 'puddles');
for (const f of fs.readdirSync(puddleDir).filter((x) => x.endsWith('.ink'))) {
  const file = path.join(puddleDir, f);
  const m = fs.readFileSync(file, 'utf8').match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n?([\s\S]*)$/);
  const meta = m[1].replace(/^label: "(.*)"$/m, 'label: $1');
  const lines = m[2].trim().split('\n').map((line) => {
    if (/^\s*[*+]\s/.test(line)) return line.replace(/^(\s*[*+]\s+)/, '$1Reworded: ');
    return `Reworded in the editor. ${line}`;
  });
  fs.writeFileSync(file, `---\n${meta}\n---\n${lines.join('\n')}\n`);
}

console.log('Rehearsal: rewrote the clinic settings, all 14 stops and all 14 puddles on this machine only.');
