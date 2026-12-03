const $ = id => document.getElementById(id);

let matches = [];
let selectedMatch = null;
let comparisonVersion = 0;

const esc = value => String(value ?? '—')
  .replace(/[&<>"']/g, c => ({
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
    "'": '&#39;'
  }[c]));

const normalize = value => String(value ?? '')
  .normalize('NFD')
  .replace(/[\u0300-\u036f]/g, '')
  .toLowerCase();

async function api(path) {
  const response = await fetch(API_BASE + path);

  if (!response.ok) {
    throw new Error('Service indisponible');
  }

  return response.json();
}

/* CIRCUITS */

function getCircuit(match) {
  const tournament = normalize(match.tournament);

  if (
    tournament.includes('itf') ||
    /\b[wm](15|25|35|50|60|75|100)\b/.test(tournament) ||
    /\bfutures\b/.test(tournament)
  ) {
    return 'itf';
  }

  if (tournament.includes('challenger')) {
    return 'challenger';
  }

  return normalize(match.tour);
}

/* SURFACES */

function surfaceLabel(surface) {
  const value = normalize(surface);

  if (['i.hard', 'indoor hard', 'hard indoor'].includes(value)) {
    return 'Dur indoor';
  }

  if (value === 'hard') return 'Dur';
  if (value === 'clay') return 'Terre battue';
  if (value === 'grass') return 'Gazon';
  if (value === 'carpet') return 'Moquette';

  return surface || 'Non renseignée';
}

function formatDate(value) {
  if (!value) return 'Date inconnue';

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return 'Date inconnue';
  }

  return date.toLocaleString('fr-FR', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
    timeZone: 'Europe/Paris'
  });
}

/* NAVIGATION */

function showPanel(panel) {
  $('home-panel').hidden = panel !== 'home';
  $('results-panel').hidden = panel !== 'results';
  $('help-panel').hidden = panel !== 'help';

  $('home-btn').classList.toggle(
    'active', panel === 'home'
  );

  $('results-btn').classList.toggle(
    'active', panel === 'results'
  );

  $('help-btn').classList.toggle(
    'active', panel === 'help'
  );
}

$('home-btn').addEventListener('click', () => {
  showPanel('home');
});

$('results-btn').addEventListener('click', () => {
  showPanel('results');
});

$('help-btn').addEventListener('click', () => {
  showPanel('help');
});

$('close-help').addEventListener('click', () => {
  showPanel('home');
});

/* AFFICHAGE DES MATCHS */

function render() {
  const query = normalize($('search').value);
  const tour = $('tour').value;
  const surface = $('surface').value;

  const filtered = matches.filter(match => {
    const circuit = getCircuit(match);

    const searchText = normalize([
      match.player1_name,
      match.player2_name,
      match.tournament
    ].join(' '));

    return (
      (!tour || circuit === tour) &&
      (!surface || match.surface === surface) &&
      searchText.includes(query)
    );
  });

  $('matches').replaceChildren();

  $('match-count').textContent =
    filtered.length + ' match' +
    (filtered.length > 1 ? 's' : '');

  if (!filtered.length) {
    const message = document.createElement('p');

    message.className = 'empty-message';
    message.textContent =
      'Aucun match disponible pour ces critères.';

    $('matches').append(message);
    return;
  }

  for (const match of filtered) {
    const card = document.createElement('article');
    card.className = 'match-card';

    card.innerHTML = `
      <small>
        ${esc(getCircuit(match).toUpperCase())}
        · ${esc(surfaceLabel(match.surface))}
      </small>

      <p>
        ${esc(match.tournament)}
        · ${esc(formatDate(match.match_date))}
      </p>

      <h3>
        ${esc(match.player1_name)}
        –
        ${esc(match.player2_name)}
      </h3>

      <p>
        Cotes :
        ${esc(match.player1_odds)}
        /
        ${esc(match.player2_odds)}
      </p>
    `;

    const button = document.createElement('button');

    button.textContent = '📊 Comparer les joueurs';

    button.addEventListener('click', () => {
      compare(match);
    });

    card.append(button);
    $('matches').append(card);
  }
}

/* COMPARAISON DES JOUEURS */

async function compare(match, scroll = true) {
  selectedMatch = match;

  const version = ++comparisonVersion;
  const element = $('comparison');

  element.hidden = false;
  element.textContent = '⏳ Chargement des historiques...';

  if (scroll) {
    element.scrollIntoView({
      behavior: 'smooth',
      block: 'start'
    });
  }

  try {
    const results = await Promise.all(
      [match.player1_id, match.player2_id].map(id =>
        api('/api/player?' + new URLSearchParams({
          tour: match.tour,
          id: id,
          n: $('n').value,
          surface: $('surface').value
        }))
      )
    );

    if (version !== comparisonVersion) return;

    const labels = {
      n: 'Matchs analysés',
      wins: 'Victoires (%)',
      total_games: 'Jeux moyens',
      first_set_games: 'Jeux au 1er set',
      second_set_games: 'Jeux au 2e set',
      total_sets: 'Sets moyens',
      tiebreak: 'Tie-break (%)',
      over_22_5: 'Plus de 22,5 jeux (%)',
      three_sets: '3 sets (%)',
      aces: 'Aces moyens',
      double_faults: 'Doubles fautes moyennes'
    };

    const rows = Object.entries(labels)
      .map(([key, label]) => `
        <tr>
          <td>${esc(label)}</td>
          ${results.map(result => `
            <td>${esc(result.stats[key])}</td>
          `).join('')}
        </tr>
      `).join('');

    element.innerHTML = `
      <h2>📊 Comparaison des joueurs</h2>

      <p class="muted">
        Analyse sur les ${esc($('n').value)}
        derniers matchs disponibles.
      </p>

      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Indicateur</th>
              <th>${esc(match.player1_name)}</th>
              <th>${esc(match.player2_name)}</th>
            </tr>
          </thead>
          <tbody>${rows}</tbody>
        </table>
      </div>
    `;

    for (let i = 0; i < 2; i++) {
      const name = i === 0
        ? match.player1_name
        : match.player2_name;

      const history = results[i].history || [];

      element.insertAdjacentHTML('beforeend', `
        <h3>🎾 ${esc(name)} — Historique</h3>
      `);

      if (!history.length) {
        element.insertAdjacentHTML('beforeend', `
          <p class="muted">
            Aucun historique disponible actuellement
            pour ce joueur et cette sélection.
          </p>
        `);

        continue;
      }

      const historyRows = history.map(row => {
        const outcome = row.won === true
          ? 'Victoire'
          : row.won === false
            ? 'Défaite'
            : '—';

        const resultClass = row.won === true
          ? 'win'
          : row.won === false
            ? 'loss'
            : '';

        return `
          <tr>
            <td>${esc(formatDate(row.match_date))}</td>
            <td>${esc(row.opponent_name)}</td>
            <td>${esc(surfaceLabel(row.surface))}</td>
            <td>${esc(row.score)}</td>
            <td class="${resultClass}">${outcome}</td>
          </tr>
        `;
      }).join('');

      element.insertAdjacentHTML('beforeend', `
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Date</th>
                <th>Adversaire</th>
                <th>Surface</th>
                <th>Score</th>
                <th>Résultat</th>
              </tr>
            </thead>
            <tbody>${historyRows}</tbody>
          </table>
        </div>
      `);
    }

  } catch (error) {
    if (version !== comparisonVersion) return;

    element.textContent =
      'Historique temporairement indisponible.';
  }
}

/* FILTRES */

for (const id of ['tour', 'surface', 'search']) {
  $(id).addEventListener('input', () => {
    render();
  });
}

$('n').addEventListener('change', () => {
  if (selectedMatch) {
    compare(selectedMatch, false);
  }
});

$('surface').addEventListener('change', () => {
  if (selectedMatch) {
    compare(selectedMatch, false);
  }
});

/* CHARGEMENT INITIAL */

async function loadMatches() {
  $('status').textContent =
    '⏳ Récupération des données...';

  try {
    const data = await api('/api/matches');

    if (!Array.isArray(data)) {
      throw new Error('Format de données invalide');
    }

    matches = data;

    const surfaces = [
      ...new Set(
        matches.map(match => match.surface)
          .filter(Boolean)
      )
    ];

    $('surface').replaceChildren(
      new Option('Toutes les surfaces', '')
    );

    for (const surface of surfaces) {
      $('surface').add(
        new Option(surfaceLabel(surface), surface)
      );
    }

    render();

    $('status').textContent =
      '🟢 ' + matches.length + ' matchs disponibles';

  } catch (error) {
    $('status').textContent =
      '🔴 Données temporairement indisponibles';

    $('matches').textContent =
      'Impossible de récupérer les matchs. ' +
      'Réessayez dans quelques instants.';
  }
}

loadMatches();
