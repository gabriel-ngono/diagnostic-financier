// Le moteur Python du projet tourne ici, dans le navigateur, à l'écart de la page : le document n'est envoyé nulle part.
import fichiers from 'virtual:moteur';

const SOURCE = 'https://cdn.jsdelivr.net/pyodide/v314.0.8/full/';
const PAQUETS = {
  docx: ['lxml', 'typing-extensions', `${self.location.origin}/paquets/python_docx-1.2.0-py3-none-any.whl`],
  xlsx: [`${self.location.origin}/paquets/et_xmlfile-2.0.0-py3-none-any.whl`, `${self.location.origin}/paquets/openpyxl-3.1.5-py2.py3-none-any.whl`],
};
const AMORCE = `
import json, sys
sys.path.insert(0, '/moteur')
from engine import service

def appeler(nom, arguments, octets):
    entree = json.loads(arguments)
    if octets is not None:
        entree['data'] = octets.to_bytes()
    sortie = getattr(service, nom)(**entree)
    return sortie if isinstance(sortie, bytes) else json.dumps(sortie, ensure_ascii=False)
`;

let pret = null;
const charges = new Set();

async function demarrer() {
  const { loadPyodide } = await import(/* @vite-ignore */ `${SOURCE}pyodide.mjs`);
  const python = await loadPyodide({ indexURL: SOURCE });
  for (const [chemin, texte] of Object.entries(fichiers)) {
    python.FS.mkdirTree(`/moteur/${chemin.slice(0, chemin.lastIndexOf('/'))}`);
    python.FS.writeFile(`/moteur/${chemin}`, texte);
  }
  python.runPython(AMORCE);
  return { python, appeler: python.globals.get('appeler') };
}

self.onmessage = async ({ data: { id, nom, entree, octets, paquet } }) => {
  let etape = 'chargement';
  try {
    pret ??= demarrer();
    const { python, appeler } = await pret;
    if (paquet && !charges.has(paquet)) {
      await python.loadPackage(PAQUETS[paquet], { messageCallback: () => {} });
      charges.add(paquet);
    }
    etape = 'calcul';
    self.postMessage({ id, etape });
    // « undefined » devient None en Python ; « null » deviendrait un autre objet.
    const sortie = appeler(nom, JSON.stringify(entree), octets);
    if (typeof sortie === 'string') return void self.postMessage({ id, resultat: JSON.parse(sortie) });
    const copie = sortie.toJs();
    sortie.destroy();
    self.postMessage({ id, resultat: copie }, [copie.buffer]);
  } catch (e) {
    if (etape === 'chargement') pret = null; // la connexion a pu couper : on réessaiera
    self.postMessage({ id, erreur: etape, detail: String(e?.message ?? e).split('\n').filter(Boolean).at(-1) });
  }
};
