import { FolderOpen, Trash2 } from 'lucide-react';
import { useState } from 'react';
import { lireAnalyses, oublier, toutOublier } from '../analyses';
import { Entete, Fleche } from '../cadre';
import { useDossier } from '../dossier';
import { aller, Lien } from '../routes';

const jour = new Intl.DateTimeFormat('fr-FR', { dateStyle: 'long', timeStyle: 'short' });

export default function Analyses() {
  const d = useDossier();
  const [liste, setListe] = useState(lireAnalyses);
  const [sur, setSur] = useState(false);
  const [dit, setDit] = useState('');
  const effacer = (a) => { oublier(a.id); setListe(lireAnalyses()); setDit('Analyse effacée.'); if (d.id === a.id) d.recommencer(); };
  return (
    <>
      <Entete titre="Mes analyses"><p>Elles sont gardées dans ce navigateur, sur cet appareil. Elles ne sont envoyées à personne.</p></Entete>
      <div className="page">
        <p role="status" className={dit ? 'avis neutre' : 'cache'}>{dit}</p>
        {!liste.length ? (
          <div className="depot calme"><div className="depot-feuilles" aria-hidden="true"><i /><i /><i /></div><h2>Rien pour le moment</h2><p>Vos prochaines vérifications apparaîtront ici, prêtes à être reprises.</p><Lien vers="/verifier" className="bouton laiton">Vérifier un document<Fleche /></Lien></div>
        ) : (
          <>
            <ul className="analyses">{liste.map((a) => {
              const reste = a.constats.length - a.corriges.length;
              const nom = a.noms.join(', ') || 'Montants saisis à la main';
              return (
                <li key={a.id} className="carte"><div><h2>{nom}</h2><p>{jour.format(new Date(a.date))}</p>
                  <p>{a.noms.length ? (a.constats.length ? `${a.constats.length} point${a.constats.length > 1 ? 's' : ''} trouvé${a.constats.length > 1 ? 's' : ''}, ${reste ? `${reste} à corriger` : 'tout est corrigé'}` : 'Aucune erreur de calcul repérée') : ''}{a.noms.length && a.resultat ? '. ' : ''}{a.resultat ? `${a.resultat.indicators.length} indicateurs calculés, ${a.resultat.alerts.length} alerte${a.resultat.alerts.length > 1 ? 's' : ''}` : ''}.</p></div>
                  <div className="boutons"><button type="button" className="bouton petit" onClick={() => { d.rouvrir(a); aller(a.noms.length ? '/verifier' : '/ratios'); }}><FolderOpen size={18} aria-hidden="true" />Reprendre<span className="cache"> {nom}</span></button>
                    <button type="button" className="bouton second petit" onClick={() => effacer(a)}><Trash2 size={18} aria-hidden="true" />Effacer<span className="cache"> {nom}</span></button></div></li>
              );
            })}</ul>
            <div className="boutons actions">{sur
              ? <><p>Effacer toutes les analyses de cet appareil ?</p><button type="button" className="bouton danger" onClick={() => { toutOublier(); setListe([]); setSur(false); setDit('Toutes vos analyses sont effacées.'); d.recommencer(); }}>Oui, tout effacer</button><button type="button" className="bouton second" onClick={() => setSur(false)}>Garder</button></>
              : <button type="button" className="bouton second" onClick={() => setSur(true)}><Trash2 size={20} aria-hidden="true" />Tout effacer</button>}</div>
          </>
        )}
      </div>
    </>
  );
}
