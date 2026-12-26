import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import react from '@vitejs/plugin-react';
import { defineConfig } from 'vite';
import { creer as admin } from './functions/admin.mjs';
import { creer as analyses } from './functions/analyses.mjs';
import { creerMemoire } from './functions/lib/memoire.mjs';

const ici = fileURLToPath(new URL('.', import.meta.url));
const racine = join(ici, '..');

/** Le moteur Python, tel quel, dans un seul fichier du site. Liste explicite : rien d'autre ne peut partir en ligne. */
const moteur = () => ({
  name: 'moteur',
  resolveId: (id) => (id === 'virtual:moteur' ? '\0moteur' : null),
  load(id) {
    if (id !== '\0moteur') return null;
    const fichiers = {};
    for (const [dossier, fin] of [['engine', '.py'], ['knowledge_base', '.json']]) {
      for (const nom of readdirSync(join(racine, dossier)).filter((n) => n.endsWith(fin) && n !== 'test_scenarios.json' && n !== 'example_case.json')) {
        this.addWatchFile(join(racine, dossier, nom));
        fichiers[`${dossier}/${nom}`] = readFileSync(join(racine, dossier, nom), 'utf8');
      }
    }
    return `export default ${JSON.stringify(fichiers)}`;
  },
});

/** Sur l'ordinateur : les deux fonctions en ligne avec un stockage en mémoire, et les en-têtes de sécurité du vrai site. */
const enLocal = () => {
  const store = creerMemoire();
  const env = { ADMIN_PASSWORD: process.env.ADMIN_LOCAL ?? '' };
  const fonctions = { '/api/analyses': analyses({ ouvrir: () => store, env }), '/api/admin': admin({ ouvrir: () => store, env }) };
  const brancher = (serveur) => {
    serveur.middlewares.use(async (req, res, suite) => {
      if (req.url === '/admin') req.url = '/admin.html';
      const f = fonctions[req.url];
      if (!f) return suite();
      const morceaux = [];
      for await (const m of req) morceaux.push(m);
      const r = await f(new Request(`http://${req.headers.host}${req.url}`, { method: req.method, headers: req.headers, body: morceaux.length ? Buffer.concat(morceaux) : undefined }));
      res.writeHead(r.status, Object.fromEntries(r.headers));
      return void res.end(Buffer.from(await r.arrayBuffer()));
    });
  };
  return { name: 'en-local', configureServer: brancher, configurePreviewServer: brancher };
};

const politique = existsSync(join(ici, 'netlify.toml')) ? readFileSync(join(ici, 'netlify.toml'), 'utf8').match(/Content-Security-Policy = "([^"]+)"/)[1] : '';

export default defineConfig({
  root: join(ici, 'site'),
  plugins: [react(), moteur(), enLocal()],
  worker: { format: 'es', plugins: () => [moteur()] },
  build: { outDir: join(ici, 'dist'), emptyOutDir: true, target: 'es2022', rolldownOptions: { input: [join(ici, 'site/index.html'), join(ici, 'site/admin.html')] } },
  server: { port: 8521, strictPort: true, host: '127.0.0.1' },
  preview: { port: 8520, strictPort: true, host: '127.0.0.1', headers: { 'Content-Security-Policy': politique } },
});
