import { insecable } from './texte';

/* Dessins du site : la lampe de banquier, le bureau, la feuille et le stylo rouge. Tout est décoratif sauf la feuille. */

const Couleurs = ({ id }) => (
  <defs>
    <linearGradient id={`${id}-verre`} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#1c7a58" /><stop offset=".55" stopColor="#27a878" /><stop offset="1" stopColor="#5fe0b0" /></linearGradient>
    <linearGradient id={`${id}-laiton`} x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#a87722" /><stop offset=".45" stopColor="#f6d27c" /><stop offset="1" stopColor="#b98527" /></linearGradient>
    <linearGradient id={`${id}-cone`} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#ffe9ae" stopOpacity=".62" /><stop offset="1" stopColor="#ffe9ae" stopOpacity="0" /></linearGradient>
  </defs>
);

/** Lampe de banquier : abat-jour de verre vert, pied et bras de laiton. */
export const Lampe = () => (
  <svg className="lampe" viewBox="0 0 640 520" aria-hidden="true" focusable="false">
    <Couleurs id="l" />
    <polygon className="cone" points="150,136 490,136 640,520 -20,520" fill="url(#l-cone)" />
    <g fill="none" stroke="url(#l-laiton)" strokeLinecap="round"><path d="M584 466V92q0-54-54-54H352q-32 0-32 26" strokeWidth="11" /><path d="M584 300v14" strokeWidth="22" /></g>
    <path d="M522 474c0-16 26-24 62-24s62 8 62 24z" fill="url(#l-laiton)" /><rect x="516" y="470" width="124" height="9" rx="4.5" fill="#8a611a" />
    <path className="abat-jour" d="M138 132c0-50 62-78 182-78s182 28 182 78z" fill="url(#l-verre)" />
    <path d="M172 104c22-20 70-32 134-33" fill="none" stroke="#dffbee" strokeOpacity=".75" strokeWidth="7" strokeLinecap="round" />
    <rect x="130" y="128" width="380" height="10" rx="5" fill="url(#l-laiton)" />
    <ellipse className="ampoule" cx="320" cy="141" rx="128" ry="5" fill="#fff6d8" />
  </svg>
);

/** La banque d'en face, la nuit. */
export const Banque = () => (
  <svg className="banque" viewBox="0 0 900 420" preserveAspectRatio="xMinYMax meet" aria-hidden="true" focusable="false">
    <g fill="#123629"><path d="M110 150 450 34l340 116z" /><rect x="120" y="150" width="660" height="26" /><rect x="100" y="396" width="700" height="24" /><rect x="118" y="376" width="664" height="22" />
      {[150, 246, 342, 502, 598, 694].map((x) => <g key={x}><rect x={x} y="190" width="52" height="176" /><rect x={x - 8} y="176" width="68" height="14" /><rect x={x - 8} y="364" width="68" height="12" /></g>)}
      <path d="M0 250h70v170H0zM830 220h70v200h-70z" />
    </g>
  </svg>
);

/** Bandeau des pages intérieures : le même bureau, en plus petit. */
export const PetitBureau = () => (
  <svg className="petit-bureau" viewBox="0 0 460 210" aria-hidden="true" focusable="false">
    <Couleurs id="p" />
    <polygon points="196,86 344,86 420,210 120,210" fill="url(#p-cone)" />
    <g fill="none" stroke="url(#p-laiton)" strokeLinecap="round"><path d="M396 196V66q0-26-26-26H284q-14 0-14 14" strokeWidth="6" /></g>
    <path d="M366 200c0-8 13-13 30-13s30 5 30 13z" fill="url(#p-laiton)" />
    <path d="M190 84c0-23 28-36 80-36s80 13 80 36z" fill="url(#p-verre)" /><path d="M206 71c10-9 31-14 60-15" fill="none" stroke="#dffbee" strokeOpacity=".75" strokeWidth="4" strokeLinecap="round" />
    <rect x="186" y="82" width="168" height="6" rx="3" fill="url(#p-laiton)" />
    <g transform="rotate(-4 250 170)"><rect x="196" y="128" width="104" height="74" rx="4" fill="#dfe9e3" /></g>
    <g transform="rotate(3 260 170)"><rect x="204" y="120" width="108" height="82" rx="4" fill="#fff" /><path d="M216 136h52M216 150h40M216 164h48M216 182h30" stroke="#9db4a9" strokeWidth="5" strokeLinecap="round" /><path d="M286 136h14M286 150h14M286 164h14" stroke="#9db4a9" strokeWidth="5" strokeLinecap="round" /><path d="M282 182h18" stroke="#10231d" strokeWidth="6" strokeLinecap="round" /><ellipse cx="290" cy="182" rx="20" ry="11" fill="none" stroke="#d23a30" strokeWidth="3" /></g>
    <g><rect x="78" y="150" width="78" height="52" rx="7" fill="#1d4a3a" /><rect x="86" y="157" width="62" height="13" rx="3" fill="#bfe8d5" />{[0, 1, 2, 3].flatMap((c) => [0, 1].map((l) => <rect key={`${c}${l}`} x={87 + c * 16} y={176 + l * 11} width="11" height="7" rx="2" fill={c === 3 ? '#e9b949' : '#4d8a72'} />))}</g>
    <rect x="0" y="200" width="460" height="10" rx="5" fill="#1b4b3a" />
  </svg>
);

/** Le trait rouge qui entoure un chiffre faux, dessiné à la main. */
export const Cercle = () => (
  <svg className="cercle" viewBox="0 0 180 52" preserveAspectRatio="none" aria-hidden="true" focusable="false">
    <path pathLength="1" d="M24 12C48 3 128 1 156 12c22 9 18 25-6 32-34 9-98 8-126-2C2 34 4 18 34 9" />
  </svg>
);

const montant = (c) => /\d/.test(c) && !/[a-zà-ÿ]{4,}/i.test(c);

/** Un extrait du document, tel qu'il est écrit, avec la ligne en cause entourée. */
export function Extrait({ lignes, lieu, resolu }) {
  if (!lignes?.length) return null;
  const colonnes = Math.max(...lignes.map((l) => l.cells.length));
  const deNombres = Array.from({ length: colonnes }, (_, c) => c > 0 && lignes.some((l) => montant(l.cells[c] ?? '')));
  if (colonnes === 1) return <blockquote className={`extrait phrase ${resolu ? 'resolu' : ''}`}>{lieu && <cite>{lieu}</cite>}<p><mark>{insecable(lignes.at(-1).cells[0])}</mark></p></blockquote>;
  return (
    <div className={`extrait ${resolu ? 'resolu' : ''}`}>
      {lieu && <cite>{lieu}</cite>}
      <div className="defile"><table><tbody>
        {lignes.map((l, i) => (
          <tr key={i} className={l.wrong ? 'faux' : undefined}>
            {Array.from({ length: colonnes }, (_, c) => {
              const texte = l.cells[c] ?? '';
              return <td key={c} colSpan={c === 0 && l.cells.length === 1 ? colonnes : undefined} className={deNombres[c] ? 'nombre' : undefined}>{l.wrong && c === l.cells.length - 1 ? <span className="entoure">{texte}<Cercle /></span> : texte}</td>;
            }).slice(0, l.cells.length === 1 ? 1 : colonnes)}
          </tr>
        ))}
      </tbody></table></div>
    </div>
  );
}
