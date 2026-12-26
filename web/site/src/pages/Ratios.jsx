import { CircleAlert, CircleCheck, Download, TriangleAlert } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';
import catalogue from '../catalogue.json';
import { Entete, Fleche } from '../cadre';
import { aCorriger, useDossier } from '../dossier';
import { diagnostiquer, preparer, rapportWord, telecharger } from '../moteur';
import { Lien } from '../routes';

export const FAMILLES = { performance_commerciale: 'Activité', rentabilite: 'Rentabilité', liquidite: 'Payer ses dettes proches', tresorerie: 'Trésorerie', solvabilite: 'Solidité', endettement: 'Endettement', structure_financiere: 'Équilibre du bilan', cycle_exploitation: 'Besoin de trésorerie de l\'activité' };
const nombre = (x) => x.toLocaleString('fr-FR', { maximumFractionDigits: 2 });

/** Où se situe la valeur par rapport au repère qui déclenche une alerte. */
function Repere({ i }) {
  const { side, value: seuil } = i.limit;
  const mauvais = side === '<' ? i.value < seuil : i.value > seuil;
  const max = Math.max(seuil * 2.5, i.value * 1.1);
  const place = (v) => `${Math.min(100, Math.max(0, (v / max) * 100))}%`;
  const unite = i.id === 'EQUITY_RATIO' ? ' %' : '';
  return (
    <div className={`repere ${mauvais ? 'mauvais' : ''}`}>
      <div className="repere-piste" aria-hidden="true"><i style={{ width: place(i.value) }} /><b style={{ left: place(seuil) }} /></div>
      <p>{mauvais ? <CircleAlert size={18} aria-hidden="true" /> : <CircleCheck size={18} aria-hidden="true" />}{i.value < seuil ? 'En dessous' : 'Au-dessus'} du repère de {nombre(seuil)}{unite}</p>
    </div>
  );
}

function Resultat({ r, garde }) {
  const d = useDossier();
  const titre = useRef(null);
  const [etat, setEtat] = useState('');
  useEffect(() => { titre.current?.focus({ preventScroll: true }); titre.current?.scrollIntoView({ block: 'start' }); }, [r]);
  const familles = Object.entries(FAMILLES).map(([id, nom]) => [nom, r.indicators.filter((i) => i.category === id)]).filter(([, l]) => l.length);
  const word = async () => {
    setEtat('Préparation du rapport Word…');
    try { telecharger(await rapportWord(d.noms, d.saisie, aCorriger(d)), 'diagnostic_financier.docx'); setEtat('Rapport Word téléchargé.'); } catch (e) { setEtat(e.message); }
  };
  return (
    <div className="resultats">
      <section className={`bilan ${r.alerts.length ? '' : 'net'}`}><div>
        <h2 ref={titre} tabIndex={-1}>{!r.indicators.length ? 'Il manque des montants' : r.alerts.length ? `${r.alerts.length} alerte${r.alerts.length > 1 ? 's' : ''} à traiter` : 'Aucune alerte'}</h2>
        <p>{!r.indicators.length ? 'Aucun indicateur ne peut encore être calculé. Complétez les cases que vous connaissez.' : `${r.indicators.length} indicateur${r.indicators.length > 1 ? 's' : ''} calculé${r.indicators.length > 1 ? 's' : ''} sur ${r.total}.${r.alerts.length ? '' : ' Cela ne prouve pas l\'absence de risque.'}`}</p>
      </div>{r.indicators.length > 0 && <div className="jauge" style={{ '--part': r.indicators.length / r.total }}><p><strong>{r.indicators.length}</strong> sur {r.total}<br />calculés</p></div>}</section>

      {r.warnings.map((w) => <p key={w} className="avis"><TriangleAlert size={22} aria-hidden="true" /><span>{w}</span></p>)}

      {r.alerts.length > 0 && <section aria-labelledby="t-alertes"><h2 id="t-alertes">Alertes</h2><ul className="alertes">{r.alerts.map((a) => (
        <li key={a.title} className="carte"><p className={`gravite g-${a.severity === 'CRITIQUE' || a.severity === 'ÉLEVÉE' ? 'forte' : 'moyenne'}`}><CircleAlert size={18} aria-hidden="true" />Gravité {a.severity.toLowerCase()}</p><h3>{a.title}</h3><p>{a.detail}</p>{a.evidence.length > 0 && <ul className="preuves">{a.evidence.map((e) => <li key={e}>{e}</li>)}</ul>}</li>
      ))}</ul></section>}

      {familles.length > 0 && <section aria-labelledby="t-indicateurs"><h2 id="t-indicateurs">Indicateurs</h2><p className="chapeau">Les repères sont indicatifs : ils changent selon le métier et la taille de l'entreprise.</p>
        <div className="familles">{familles.map(([nom, liste]) => <div key={nom} className="carte"><h3>{nom}</h3><dl>{liste.map((i) => <div key={i.id}><dt>{i.name}</dt><dd className="valeur">{i.display}</dd><dd>{i.limit && <Repere i={i} />}<p>{i.meaning}</p></dd></div>)}</dl></div>)}</div></section>}

      {r.actions.length > 0 && <section className="carte" aria-labelledby="t-actions"><h2 id="t-actions">Actions conseillées</h2><ul className="actions-liste">{r.actions.map((a) => <li key={a}>{a}</li>)}</ul></section>}
      {r.missing.length > 0 && <section className="carte" aria-labelledby="t-manque"><h2 id="t-manque">Pour aller plus loin</h2><p>Données non renseignées : {r.missing.join(', ').toLowerCase()}.</p></section>}
      {r.not_computed.length > 0 && <details className="carte"><summary>Indicateurs non calculés ({r.not_computed.length})</summary><ul>{r.not_computed.map((l) => <li key={l}>{l}</li>)}</ul></details>}
      <div className="boutons actions"><button type="button" className="bouton" onClick={word}><Download size={20} aria-hidden="true" />Télécharger le rapport en Word</button><p role="status">{etat || (garde ? 'Analyse gardée dans « Mes analyses », sur cet appareil.' : 'Votre navigateur n\'a pas pu garder cette analyse : téléchargez le rapport.')}</p></div>
    </div>
  );
}

export default function Ratios() {
  const d = useDossier();
  const [saisie, setSaisie] = useState(d.saisie);
  const [envoi, setEnvoi] = useState({});
  const [transmettre, setTransmettre] = useState(true);
  const [garde, setGarde] = useState(true);
  const formulaire = useRef(null);
  useEffect(preparer, []);
  const remplies = catalogue.groups.flatMap((g) => g.fields).filter((f) => saisie[f.key]?.trim()).length;

  const calculer = async (e) => {
    e.preventDefault();
    if (!remplies) { setEnvoi({ erreur: 'Remplissez au moins une case pour lancer le calcul.' }); formulaire.current.querySelector('input').focus(); return; }
    setEnvoi({ attente: true });
    try {
      const r = await diagnostiquer(d.noms, saisie, aCorriger(d));
      if (r.unreadable.length) {
        setEnvoi({ illisibles: r.unreadable, erreur: 'Un montant ne se lit pas. Écrivez seulement des chiffres, par exemple 1 250 000.' });
        formulaire.current.elements[r.unreadable[0]].focus();
        return;
      }
      const { shared, ...resultat } = r;
      setGarde(d.changer({ id: d.id ?? crypto.randomUUID(), saisie, resultat }, true));
      setEnvoi({});
      // Un échec d'envoi ne doit pas gêner la personne : son résultat est déjà là.
      if (transmettre && r.indicators.length) fetch('/api/analyses', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(shared) }).catch(() => {});
    } catch (err) { setEnvoi({ erreur: err.message }); }
  };

  return (
    <>
      <Entete titre="Calculer les ratios"><p>Surtout utile avec un bilan. Vérifiez les montants proposés, complétez ceux que vous connaissez, dans une même monnaie.</p></Entete>
      <div className="page">
        {!d.noms.length && <p className="avis neutre"><span>Déposez d'abord votre document et ces cases se rempliront toutes seules.</span><Lien vers="/verifier" className="bouton second petit">Déposer un document</Lien></p>}
        <form ref={formulaire} onSubmit={calculer} noValidate className="saisie">
          {catalogue.groups.map((g) => (
            <fieldset key={g.title} className="carte"><legend>{g.title}</legend>
              {g.fields.map((f) => {
                const faux = envoi.illisibles?.includes(f.key);
                const lu = d.chiffres.find((c) => c.field === f.key);
                return (
                  <div key={f.key} className="champ"><label htmlFor={f.key}>{f.label}</label>
                    <input id={f.key} name={f.key} inputMode="decimal" autoComplete="off" value={saisie[f.key] ?? ''} aria-invalid={faux || undefined} aria-describedby={faux ? 'erreur-saisie' : lu ? `${f.key}-lu` : undefined} onChange={(e) => setSaisie({ ...saisie, [f.key]: e.target.value })} />
                    {lu && lu.amount === saisie[f.key] && <small id={`${f.key}-lu`}>Lu dans votre document, {lu.where}</small>}
                  </div>
                );
              })}
            </fieldset>
          ))}
          <div className="envoi">
            <p>Laissez vide ce que vous ne connaissez pas. Écrivez 0 seulement si le montant est vraiment nul.</p>
            <label className="case"><input type="checkbox" checked={transmettre} onChange={(e) => setTransmettre(e.target.checked)} /><span>Transmettre au responsable du site les indicateurs calculés et les alertes, sans votre nom ni votre fichier, pour améliorer l'outil.</span></label>
            {envoi.erreur && <p id="erreur-saisie" className="avis erreur" role="alert"><TriangleAlert size={22} aria-hidden="true" /><span>{envoi.erreur}</span></p>}
            <button className="bouton" disabled={envoi.attente}>{envoi.attente ? 'Calcul en cours…' : <>Calculer les ratios<Fleche /></>}</button>
          </div>
        </form>
        {d.resultat && !envoi.attente && <Resultat r={d.resultat} garde={garde} />}
      </div>
    </>
  );
}
