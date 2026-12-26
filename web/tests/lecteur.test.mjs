import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { it } from 'node:test';
import { fileURLToPath } from 'node:url';
import * as pdfjs from 'pdfjs-dist/legacy/build/pdf.mjs';
import { lireMots } from '../site/src/lecteurPdf.js';

const racine = fileURLToPath(new URL('../../', import.meta.url));
const COMPARER = `
import json, sys
sys.path.insert(0, sys.argv[1])
from engine.extractor import _pdf_lines, _pdf_words
from engine import service
for chemin, mots in json.load(open(sys.argv[2], encoding='utf8')).items():
    octets = open(chemin, 'rb').read()
    assert _pdf_lines(mots) == _pdf_lines(_pdf_words(octets)), 'lignes : ' + chemin
    assert service.read_document('d.pdf', b'', mots) == service.read_document('d.pdf', octets), 'résultat : ' + chemin
print('ok')
`;

it('le lecteur PDF du navigateur donne exactement les mêmes lignes et les mêmes erreurs que celui de Python', async () => {
  const corpus = join(racine, 'tests/corpus');
  const pdfs = [...readdirSync(corpus).filter((n) => n.endsWith('.pdf')).map((n) => join(corpus, n)), join(racine, 'web/site/public/exemple.pdf')];
  assert.ok(pdfs.length >= 5);
  const mots = {};
  for (const p of pdfs) mots[p] = await lireMots(pdfjs, new Uint8Array(readFileSync(p)));
  const dossier = mkdtempSync(join(tmpdir(), 'fde-'));
  try {
    writeFileSync(join(dossier, 'mots.json'), JSON.stringify(mots));
    const sortie = execFileSync(join(racine, '.venv/Scripts/python.exe'), ['-W', 'ignore', '-c', COMPARER, racine, join(dossier, 'mots.json')], { encoding: 'utf8', env: { ...process.env, PYTHONUTF8: '1' } });
    assert.equal(sortie.trim(), 'ok');
  } finally { rmSync(dossier, { recursive: true, force: true }); }
});
