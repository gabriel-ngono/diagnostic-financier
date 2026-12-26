import { Check, Download, FilePlus2, FileUp, RotateCcw, TriangleAlert } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';
import { Entete, Fleche } from '../cadre';
import { aCorriger, useDossier } from '../dossier';
import { preparer, rapportWord, telecharger, TYPES } from '../moteur';
import { Lien } from '../routes';
import { Extrait } from '../scene';
import { insecable } from '../texte';

const ACCEPTE = TYPES.map((t) => `.${t}`).join(',');
const n = (nombre, un, plusieurs = `${un}s`) => `${nombre.toLocaleString('fr-FR')} ${nombre < 2 ? un : plusieurs}`;

function Depot({ surFichiers, surExemple }) {
  const [survol, setSurvol] = useState(false);
  const deposer = (e) => { e.preventDefault(); setSurvol(false); if (e.dataTransfer.files.length) surFichiers([...e.dataTransfer.files]); };
  return (
    <div className={`depot ${survol ? 'survol' : ''}`} onDragOver={(e) => { e.preventDefault(); setSurvol(true); }} onDragLeave={() => setSurvol(false)} onDrop={deposer}>
      <div className="depot-feuilles" aria-hidden="true"><i /><i /><i><FileUp size={34} /></i></div>
      <h2>Posez votre document ici</h2>
      <p id="formats">PDF, Word, Excel, CSV ou texte. 20 Mo au maximum par fichier.</p>
      <div className="boutons centre">
        <label className="bouton laiton">Choisir un document<input type="file" multiple accept={ACCEPTE} className="cache" aria-describedby="formats" onChange={(e) => { surFichiers([...e.target.files]); e.target.value = ''; }} /></label>
        <button type="button" className="bouton verre" onClick={surExemple}>Essayer avec un exemple</button>
      </div>
    </div>
  );
}

const Lecture = ({ phrase }) => (
  <div className="lecture"><div className="feuille lue" aria-hidden="true">{Array.from({ length: 9 }, (_, i) => <i key={i} />)}<b /></div><p role="status">{phrase}</p></div>
);

function Constat({ c, numero, plusieurs, corrige, basculer }) {
  return (
    <li className={`constat ${corrige ? 'corrige' : ''} ${c.excerpt.length ? '' : 'sans-extrait'}`}>
      <Extrait lignes={c.excerpt} resolu={corrige} />
      <div>
        <h3><span className="numero" aria-hidden="true">{corrige ? <Check size={18} /> : numero}</span>{insecable(c.message)}</h3>
        <p className="lieu">{plusieurs ? `${c.source}, ${c.where}` : c.where}</p>
        <button type="button" className="bouton second petit" aria-pressed={corrige} onClick={basculer}><Check size={18} aria-hidden="true" />{corrige ? 'Corrigé' : 'Marquer comme corrigé'}</button>
      </div>
    </li>
  );
}

function Resultat({ surFichiers }) {
  const d = useDossier();
  const titre = useRef(null);
  const [etat, setEtat] = useState('');
  useEffect(() => { titre.current?.focus({ preventScroll: true }); titre.current?.scrollIntoView({ block: 'start' }); }, [d.lus]);
  const restants = d.constats.filter((c) => !d.corriges.includes(c.cle)).length;
  const scannees = d.lus.filter((l) => l.empty_pages.length);
  const montants = d.lus.flatMap((l) => l.amounts);
  const word = async () => {
    setEtat('Préparation du document Word…');
    try { telecharger(await rapportWord(d.noms, d.saisie, aCorriger(d)), 'corrections_business_plan.docx'); setEtat('Document Word téléchargé.'); } catch (e) { setEtat(e.message); }
  };
  return (
    <>
      <section className={`bilan ${restants ? '' : 'net'}`} aria-labelledby="t-bilan">
        <div>
          <h2 id="t-bilan" ref={titre} tabIndex={-1}>{d.constats.length === 0 ? 'Aucune erreur de calcul repérée' : restants ? `${n(restants, 'point')} à corriger` : 'Tout est corrigé'}</h2>
          <p>{d.constats.length === 0 ? 'Les totaux, pourcentages et formules qui ont pu être vérifiés sont justes. Cela ne prouve pas que tout le document l\'est.' : restants ? 'Corrigez-les dans votre document avant de le présenter.' : 'Déposez la nouvelle version de votre document pour vérifier qu\'il ne reste rien.'}</p>
          <ul className="fichiers">{d.lus.length ? d.lus.map((l) => <li key={l.filename}><strong>{l.filename}</strong> lu en entier : {l.pages ? `${n(l.pages, 'page')}, ` : ''}{n(l.line_count, 'ligne')}</li>) : d.noms.map((nom) => <li key={nom}><strong>{nom}</strong></li>)}</ul>
        </div>
        {d.constats.length > 0 && <div className="jauge" style={{ '--part': (d.constats.length - restants) / d.constats.length }}><p><strong>{d.constats.length - restants}</strong> sur {d.constats.length}<br />corrigés</p></div>}
      </section>
      {scannees.map((l) => <p key={l.filename} className="avis"><TriangleAlert size={22} aria-hidden="true" /><span>{l.filename} : {l.empty_pages.length > 1 ? `les pages ${l.empty_pages.join(', ')} n'ont pas été lues, ce sont des images` : `la page ${l.empty_pages[0]} n'a pas été lue, c'est une image`}. Déposez une version dont le texte peut se sélectionner, ou saisissez les montants à la main dans « Ratios ».</span></p>)}

      {d.constats.length > 0 && <ol className="constats">{d.constats.map((c, i) => <Constat key={c.cle} c={c} numero={i + 1} plusieurs={d.noms.length > 1} corrige={d.corriges.includes(c.cle)} basculer={() => d.basculer(c.cle)} />)}</ol>}

      <div className="boutons actions">
        <button type="button" className="bouton" onClick={word}><Download size={20} aria-hidden="true" />Télécharger la liste en Word</button>
        <label className="bouton second"><FilePlus2 size={20} aria-hidden="true" />{d.lus.length ? 'Ajouter un document' : 'Déposer la nouvelle version'}<input type="file" multiple accept={ACCEPTE} className="cache" onChange={(e) => { surFichiers([...e.target.files]); e.target.value = ''; }} /></label>
        <button type="button" className="bouton second" onClick={d.recommencer}><RotateCcw size={20} aria-hidden="true" />Recommencer</button>
        <p role="status">{etat}</p>
      </div>

      {d.chiffres.length > 0 && (
        <section className="carte" aria-labelledby="t-chiffres">
          <h2 id="t-chiffres">Chiffres reconnus</h2>
          <p>Ces montants serviront pour les ratios. Vous pourrez les changer à l'étape suivante.</p>
          <div className="defile" tabIndex={0} role="group" aria-label="Tableau des chiffres reconnus"><table className="tableau"><thead><tr><th scope="col">Donnée</th><th scope="col" className="nombre">Montant</th><th scope="col">Trouvé dans</th></tr></thead>
            <tbody>{d.chiffres.map((x) => <tr key={x.field}><th scope="row">{x.label}</th><td className="nombre">{x.amount}</td><td>{insecable(`${d.noms.length > 1 ? `${x.source}, ` : ''}${x.where}`)}</td></tr>)}</tbody></table></div>
          <Lien vers="/ratios" className="bouton">Calculer mes ratios<Fleche /></Lien>
        </section>
      )}

      {montants.length > 0 && <details className="carte"><summary>Tous les montants repérés ({n(montants.length, 'ligne')})</summary><div className="defile" tabIndex={0} role="group" aria-label="Tableau de tous les montants"><table className="tableau"><thead><tr><th scope="col">Rubrique</th><th scope="col">Montants</th><th scope="col">Emplacement</th></tr></thead><tbody>{montants.map((m, i) => <tr key={i}><th scope="row">{m.label}</th><td>{m.values}</td><td>{insecable(m.where)}</td></tr>)}</tbody></table></div></details>}
      {d.lus.length > 0 && <details className="carte"><summary>Voir tout le texte lu</summary><pre tabIndex={0} aria-label="Texte lu dans le document">{d.lus.map((l) => l.text).join('\n\n')}</pre></details>}
    </>
  );
}

export default function Verifier() {
  const d = useDossier();
  const { ajouter } = d;
  const exemple = useRef(async () => {
    const r = await fetch('/exemple.pdf');
    return ajouter([new File([await r.blob()], 'Boulangerie du Carrefour (exemple).pdf')]);
  });
  useEffect(() => {
    preparer();
    if (sessionStorage.getItem('essai')) { sessionStorage.removeItem('essai'); exemple.current(); }
  }, []);
  return (
    <>
      <Entete titre="Vérifier un document"><p>Business plan, budget ou bilan : l'outil refait chaque calcul et vous montre les lignes qui ne tombent pas juste.</p></Entete>
      <div className="page">
        {d.refus.map((r) => <p key={r.nom + r.message} className="avis erreur" role="alert"><TriangleAlert size={22} aria-hidden="true" /><span>{r.nom && <strong>{r.nom} : </strong>}{r.message}</span></p>)}
        {d.attente ? <Lecture phrase={d.attente} /> : d.noms.length ? <Resultat surFichiers={ajouter} /> : <Depot surFichiers={ajouter} surExemple={exemple.current} />}
      </div>
    </>
  );
}
