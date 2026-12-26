import { lireMots } from './lecteurPdf';

export const TYPES = ['pdf', 'docx', 'xlsx', 'xlsm', 'csv', 'txt', 'md'];
export const TAILLE_MAX = 20 * 1024 * 1024;
const extension = (nom) => nom.slice(nom.lastIndexOf('.') + 1).toLowerCase();

let ouvrier = null;
let compteur = 0;
const attente = new Map();

function poste() {
  if (ouvrier) return ouvrier;
  ouvrier = new Worker(new URL('./moteur.worker.js', import.meta.url), { type: 'module' });
  ouvrier.onmessage = ({ data }) => {
    const a = attente.get(data.id);
    if (data.etape) return a?.surEtape?.(data.etape);
    attente.delete(data.id);
    if (data.erreur) return a?.rejeter(Object.assign(new Error(data.detail), { moment: data.erreur }));
    return a?.resoudre(data.resultat);
  };
  ouvrier.onerror = () => {
    for (const a of attente.values()) a.rejeter(Object.assign(new Error('arrêt du moteur'), { moment: 'chargement' }));
    attente.clear();
    ouvrier.terminate();
    ouvrier = null;
  };
  return ouvrier;
}

function appeler(nom, entree, { octets, paquet, surEtape } = {}) {
  return new Promise((resoudre, rejeter) => {
    const id = (compteur += 1);
    attente.set(id, { resoudre, rejeter, surEtape });
    poste().postMessage({ id, nom, entree, octets, paquet });
  });
}

/** Fait venir le moteur en avance (dès que la personne ouvre la page de vérification). Un échec sera signalé à la première lecture. */
export const preparer = () => void appeler('catalogue', {}).catch(() => {});

async function motsDuPdf(octets, surPage) {
  const [pdfjs, { default: adresse }] = await Promise.all([import('pdfjs-dist/legacy/build/pdf.mjs'), import('pdfjs-dist/legacy/build/pdf.worker.min.mjs?url')]);
  pdfjs.GlobalWorkerOptions.workerSrc = adresse;
  return lireMots(pdfjs, octets, surPage);
}

/** @param dire reçoit une phrase à montrer pendant l'attente */
export async function lireDocument(fichier, dire) {
  const type = extension(fichier.name);
  if (!TYPES.includes(type)) throw new Error(`Le format « .${type} » n'est pas pris en charge. Choisissez un PDF, un Word (.docx), un Excel (.xlsx), un CSV ou un fichier texte.`);
  if (fichier.size > TAILLE_MAX) throw new Error('Ce fichier dépasse 20 Mo. Enregistrez-le sans les images, ou séparez-le en deux.');
  if (!fichier.size) throw new Error('Ce fichier est vide.');
  const octets = new Uint8Array(await fichier.arrayBuffer());
  let mots = null;
  if (type === 'pdf') {
    dire('Ouverture du document…');
    try { mots = await motsDuPdf(octets, (n, total) => dire(`Lecture de la page ${n} sur ${total}…`)); } catch (e) {
      throw new Error(e?.name === 'PasswordException' ? 'Ce PDF est protégé par un mot de passe. Enregistrez-en une copie sans mot de passe.' : 'Ce PDF ne s\'ouvre pas. Vérifiez qu\'il s\'affiche bien sur votre appareil, puis réessayez.');
    }
  }
  dire('Préparation du moteur de calcul… La première fois, cela peut prendre une minute.');
  try {
    return await appeler('read_document', { filename: fichier.name, pdf_words: mots }, {
      octets: mots ? new Uint8Array(0) : octets,
      paquet: type === 'docx' ? 'docx' : type.startsWith('xls') ? 'xlsx' : undefined,
      surEtape: () => dire('Vérification des calculs…'),
    });
  } catch (e) {
    throw new Error(e.moment === 'chargement' ? 'Le moteur de calcul ne s\'est pas chargé : vérifiez votre connexion internet, puis réessayez.' : 'Ce document ne se lit pas. Vérifiez qu\'il s\'ouvre sur votre appareil et qu\'il n\'est pas protégé, puis réessayez.');
  }
}

const enPhrase = (promesse) => promesse.catch((e) => {
  throw new Error(e.moment === 'chargement' ? 'Le moteur de calcul ne s\'est pas chargé : vérifiez votre connexion internet, puis réessayez.' : 'Le calcul n\'a pas abouti. Vérifiez les montants, puis réessayez.');
});
export const comparer = (documents) => enPhrase(appeler('compare_documents', { documents: documents.map(({ candidates, findings }) => ({ candidates, findings })) }));
export const diagnostiquer = (names, entered, findings) => enPhrase(appeler('diagnose', { names, entered, findings }));
export const rapportWord = (names, entered, findings) => enPhrase(appeler('word_report', { names, entered, findings }, { paquet: 'docx' }));

export function telecharger(octets, nom) {
  const url = URL.createObjectURL(new Blob([octets], { type: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document' }));
  Object.assign(document.createElement('a'), { href: url, download: nom }).click();
  setTimeout(() => URL.revokeObjectURL(url), 10_000);
}
