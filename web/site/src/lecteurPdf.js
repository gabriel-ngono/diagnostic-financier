/**
 * Mots d'une page, avec leur place : [gauche, haut, droite, bas, mot]. C'est ce que le moteur attend pour retrouver les colonnes.
 * Un mot écrit en plusieurs morceaux (« Au » « - » « delà ») est recollé quand rien ne les sépare.
 */
export function motsDeLaPage(items, vue) {
  const mots = [];
  let precedent = null;
  for (const it of items) {
    if (!it.str) continue;
    const [x, y] = vue.convertToViewportPoint(it.transform[4], it.transform[5]);
    const h = Math.hypot(it.transform[2], it.transform[3]) || it.height;
    const pas = it.width / it.str.length;
    for (const m of it.str.matchAll(/\S+/g)) {
      const x0 = x + m.index * pas;
      const x1 = x + (m.index + m[0].length) * pas;
      if (m.index === 0 && precedent && Math.abs(precedent[3] - y) < 1 && Math.abs(x0 - precedent[2]) < h * 0.12) {
        precedent[2] = x1;
        precedent[4] += m[0];
      } else {
        precedent = [x0, y - h, x1, y, m[0]];
        mots.push(precedent);
      }
    }
    if (/\s$/.test(it.str)) precedent = null;
  }
  return mots;
}

/** @param pdfjs la bibliothèque de lecture (celle du navigateur sur le site, celle de Node dans les tests) */
export async function lireMots(pdfjs, octets, surPage = () => {}) {
  const tache = pdfjs.getDocument({ data: octets, verbosity: 0, isEvalSupported: false });
  const doc = await tache.promise;
  const pages = [];
  for (let n = 1; n <= doc.numPages; n += 1) {
    surPage(n, doc.numPages);
    const page = await doc.getPage(n);
    const { items } = await page.getTextContent();
    pages.push(motsDeLaPage(items, page.getViewport({ scale: 1 })));
    page.cleanup();
  }
  await tache.destroy();
  return pages;
}
