import '@fontsource-variable/hepta-slab';
import '@fontsource-variable/public-sans';
import '@fontsource-variable/caveat';
import './styles.css';
import { createRoot } from 'react-dom/client';
import App from './App';
import { animerBoutons } from './mouvement';

// Un visiteur resté sur l'ancienne version demande un fichier qui n'existe plus : on recharge, une seule fois par minute.
window.addEventListener('vite:preloadError', (e) => {
  if (Date.now() - Number(sessionStorage.getItem('recharge') ?? 0) < 60_000) return;
  sessionStorage.setItem('recharge', String(Date.now()));
  e.preventDefault();
  location.reload();
});
animerBoutons();
createRoot(document.getElementById('racine')).render(<App />);
