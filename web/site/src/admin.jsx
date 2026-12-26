import '@fontsource-variable/hepta-slab';
import '@fontsource-variable/public-sans';
import './styles.css';
import { LogOut, RefreshCw, Trash2, TriangleAlert } from 'lucide-react';
import { useState } from 'react';
import { createRoot } from 'react-dom/client';
import { Marque } from './cadre';
import { animerBoutons } from './mouvement';
import { Lampe } from './scene';

const quand = new Intl.DateTimeFormat('fr-FR', { dateStyle: 'medium', timeStyle: 'short' });
const alertesDe = (x) => x.failures.filter((f) => f.category !== 'QUALITÉ DES DONNÉES');

async function appeler(password, plus = {}) {
  const r = await fetch('/api/admin', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ password, ...plus }) });
  if (r.status === 429) throw new Error('Trop d\'essais. Attendez une minute.');
  const donnees = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(donnees.error || 'Le service ne répond pas. Réessayez.');
  return donnees;
}

function Admin() {
  const [mdp, setMdp] = useState(''); // gardé en mémoire seulement : recharger la page déconnecte
  const [donnees, setDonnees] = useState(null);
  const [etat, setEtat] = useState({});
  const [aEffacer, setAEffacer] = useState(null);
  const faire = async (f) => { setEtat({ attente: true }); try { await f(); setEtat({}); } catch (e) { setEtat({ erreur: e.message }); } };
  const charger = () => faire(async () => setDonnees(await appeler(mdp)));
  const erreur = etat.erreur && <p className="avis erreur" role="alert"><TriangleAlert size={22} aria-hidden="true" /><span>{etat.erreur}</span></p>;

  if (!donnees) return (
    <main className="hero allumee porte"><div>
      <form className="feuille" onSubmit={(e) => { e.preventDefault(); charger(); }}>
        <p className="marque"><Marque /></p><h1>Administration</h1>
        <div className="champ"><label htmlFor="mdp">Mot de passe</label><input id="mdp" type="password" autoComplete="current-password" required value={mdp} onChange={(e) => setMdp(e.target.value)} /></div>
        {erreur}
        <button className="bouton" disabled={etat.attente}>{etat.attente ? 'Ouverture…' : 'Voir les diagnostics'}</button>
      </form><Lampe />
    </div></main>
  );

  const titres = new Map();
  for (const x of donnees.items) for (const f of alertesDe(x)) titres.set(f.title, (titres.get(f.title) ?? 0) + 1);
  const frequentes = [...titres].sort((a, b) => b[1] - a[1]).slice(0, 5);
  return (
    <>
      <header className="barre"><div><p className="marque"><Marque /></p><div className="boutons"><button type="button" className="bouton verre petit" onClick={charger} disabled={etat.attente}><RefreshCw size={18} aria-hidden="true" />Actualiser</button><button type="button" className="bouton verre petit" onClick={() => { setDonnees(null); setMdp(''); }}><LogOut size={18} aria-hidden="true" />Quitter</button></div></div></header>
      <main className="page">
        <h1>{donnees.total ? `${donnees.total} diagnostic${donnees.total > 1 ? 's' : ''} reçu${donnees.total > 1 ? 's' : ''}` : 'Aucun diagnostic reçu'}</h1>
        <p className="chapeau">Transmis par les visiteurs qui ont calculé leurs ratios, sans nom ni fichier.{donnees.total > donnees.items.length ? ` Les ${donnees.items.length} plus récents sont affichés.` : ''}</p>
        {erreur}
        {frequentes.length > 0 && <section className="carte"><h2>Alertes les plus fréquentes</h2><ol className="frequentes">{frequentes.map(([titre, nb]) => <li key={titre}><span>{titre}</span><strong>{nb}</strong><i aria-hidden="true" style={{ width: `${(nb / frequentes[0][1]) * 100}%` }} /></li>)}</ol></section>}
        {donnees.items.map((x) => {
          const alertes = alertesDe(x);
          return (
            <details key={x.id} className="carte"><summary>{quand.format(new Date(x.date))}, {alertes.length} alerte{alertes.length > 1 ? 's' : ''}</summary>
              {alertes.length > 0 && <><h2>Alertes</h2><ul>{alertes.map((f, i) => <li key={i}>{f.title} (gravité {f.severity.toLowerCase()})</li>)}</ul></>}
              <h2>Indicateurs</h2><table className="tableau"><tbody>{x.indicators.filter((i) => i.value !== null).map((i, k) => <tr key={k}><th scope="row">{i.name}</th><td className="nombre">{i.value.toLocaleString('fr-FR', { maximumFractionDigits: 2 })}{i.unit === '%' ? ' %' : i.unit === 'x' ? ' fois' : ''}</td></tr>)}</tbody></table>
              <div className="boutons">{aEffacer === x.id
                ? <><button type="button" className="bouton danger petit" onClick={() => faire(async () => { await appeler(mdp, { action: 'delete', id: x.id }); setAEffacer(null); setDonnees(await appeler(mdp)); })}>Oui, supprimer définitivement</button><button type="button" className="bouton second petit" onClick={() => setAEffacer(null)}>Garder</button></>
                : <button type="button" className="bouton second petit" onClick={() => setAEffacer(x.id)}><Trash2 size={18} aria-hidden="true" />Supprimer</button>}</div>
            </details>
          );
        })}
      </main>
    </>
  );
}

animerBoutons();
createRoot(document.getElementById('racine')).render(<Admin />);
