/* =========================================================================
   TRIVIA STORE — JSON Manifest, Category Banks & Curated Challenge Sets
   Zero-build ES module loader supporting:
   - data/categories.json (manifest + precomputed counts)
   - data/categories/<id>.json (per-category puzzle banks with stable IDs)
   - data/challenges/index.json + data/challenges/<id>.json (fixed sets)
   - Legacy { t, f, e } entries from localStorage / AI forge / Firestore
   ========================================================================= */

export const CATEGORIES = [];
export const starterBankByCat = {}; // catId -> normalized starter puzzles
export const puzzlesById = new Map(); // puzzle.id -> normalized puzzle
export const challengeIndex = []; // entries from data/challenges/index.json

const loadedCategoryFiles = new Set();
const loadedChallenges = new Map();

export function normalizePuzzle(raw, catId = null, defaultSource = 'Starter') {
  if (!raw || typeof raw !== 'object') return null;

  // Support both new JSON schema ({ truths, lie, explanation })
  // and legacy runtime/localStorage format ({ t, f, e }).
  const truthsRaw = Array.isArray(raw.truths) ? raw.truths : raw.t;
  const lieRaw = typeof raw.lie === 'string' ? raw.lie : raw.f;
  const expRaw = typeof raw.explanation === 'string' ? raw.explanation : raw.e;

  if (!Array.isArray(truthsRaw) || truthsRaw.length < 2 || !lieRaw) {
    return null;
  }

  const truths = [String(truthsRaw[0]).trim(), String(truthsRaw[1]).trim()];
  const lie = String(lieRaw).trim();
  const explanation = String(expRaw || 'That statement was false.').trim();
  const tags = Array.isArray(raw.tags)
    ? raw.tags.map(t => String(t).trim()).filter(Boolean)
    : (raw.tag ? [String(raw.tag).trim()] : []);

  const id = typeof raw.id === 'string' && raw.id.trim() ? raw.id.trim() : null;
  const status = ['draft', 'verified', 'retired'].includes(raw.status) ? raw.status : 'verified';
  const difficulty = ['easy', 'medium', 'hard'].includes(raw.difficulty) ? raw.difficulty : 'medium';

  return {
    id,
    catId: catId || raw.categoryId || null,
    t: truths,
    f: lie,
    e: explanation,
    tag: tags[0] || '',
    tags,
    difficulty,
    status,
    sources: Array.isArray(raw.sources) ? raw.sources : [],
    author: raw.author || null,
    createdAt: raw.createdAt || null,
    source: raw.source || defaultSource
  };
}

export function puzzleFingerprint(puzzle) {
  if (puzzle?.id) return puzzle.id;
  return (puzzle?.f || '').toLowerCase().trim();
}

export async function loadManifest() {
  const [catResp, chalResp] = await Promise.all([
    fetch('data/categories.json'),
    fetch('data/challenges/index.json').catch(() => null)
  ]);

  if (!catResp.ok) {
    throw new Error(`Failed to load data/categories.json (HTTP ${catResp.status})`);
  }

  const manifest = await catResp.json();
  const entries = Array.isArray(manifest?.categories) ? manifest.categories : [];

  CATEGORIES.length = 0;
  entries.forEach(entry => {
    if (!entry || !entry.id || entry.enabled === false) return;
    CATEGORIES.push({
      id: entry.id,
      prefix: entry.prefix || null,
      name: entry.name,
      icon: entry.icon || '🐦‍⬛',
      desc: entry.description || entry.desc || '',
      file: entry.file || `data/categories/${entry.id}.json`,
      counts: entry.counts || null,
      isCustom: false
    });
  });

  challengeIndex.length = 0;
  if (chalResp && chalResp.ok) {
    const cData = await chalResp.json();
    if (Array.isArray(cData?.challenges)) {
      cData.challenges.forEach(c => {
        if (c && c.id && c.file) challengeIndex.push(c);
      });
    }
  }

  return { categories: CATEGORIES, challenges: challengeIndex };
}

export async function loadCategory(catId) {
  if (loadedCategoryFiles.has(catId)) {
    return starterBankByCat[catId] || [];
  }

  const meta = CATEGORIES.find(c => c.id === catId && !c.isCustom);
  if (!meta || !meta.file) {
    return starterBankByCat[catId] || [];
  }

  const resp = await fetch(meta.file);
  if (!resp.ok) {
    throw new Error(`Failed to load ${meta.file} (HTTP ${resp.status})`);
  }

  const data = await resp.json();
  const rawList = Array.isArray(data?.puzzles) ? data.puzzles : [];
  const normalized = [];

  for (const raw of rawList) {
    const p = normalizePuzzle(raw, catId, 'Starter');
    if (!p) continue;
    normalized.push(p);
    if (p.id) puzzlesById.set(p.id, p);
  }

  starterBankByCat[catId] = normalized;
  loadedCategoryFiles.add(catId);
  return normalized;
}

export async function loadAllCategories() {
  const builtIns = CATEGORIES.filter(c => !c.isCustom);
  await Promise.all(builtIns.map(c => loadCategory(c.id).catch(err => {
    console.warn(`[Corvus] Could not load category "${c.id}":`, err);
    return [];
  })));
  return starterBankByCat;
}

export function getStarterCount(catId) {
  if (starterBankByCat[catId]) return starterBankByCat[catId].length;
  const meta = CATEGORIES.find(c => c.id === catId);
  return meta?.counts?.total || 0;
}

export async function resolveChallenge({ id = null, date = null, categoryId = null } = {}) {
  let indexEntry = null;
  if (id) {
    indexEntry = challengeIndex.find(c => c.id === id) || null;
  } else if (date && categoryId) {
    indexEntry = challengeIndex.find(c => c.type === 'daily' && c.date === date && c.categoryId === categoryId) || null;
  }

  if (!indexEntry) return null;

  let doc = loadedChallenges.get(indexEntry.id);
  if (!doc) {
    const resp = await fetch(indexEntry.file);
    if (!resp.ok) return null;
    doc = await resp.json();
    loadedChallenges.set(indexEntry.id, doc);
  }

  const pids = Array.isArray(doc?.puzzleIds) ? doc.puzzleIds : [];
  if (!pids.length) return null;

  // Ensure needed categories are loaded (single category or mixed across all)
  if (doc.categoryId === 'mixed') {
    await loadAllCategories();
  } else {
    await loadCategory(doc.categoryId);
  }

  const puzzles = [];
  for (const pid of pids) {
    let p = puzzlesById.get(pid);
    if (!p && doc.categoryId !== 'mixed') {
      await loadAllCategories();
      p = puzzlesById.get(pid);
    }
    if (p) puzzles.push(p);
  }

  if (!puzzles.length) return null;

  return {
    id: doc.id,
    type: doc.type || 'daily',
    date: doc.date || null,
    categoryId: doc.categoryId,
    title: doc.title || doc.id,
    description: doc.description || '',
    shuffleSeed: doc.shuffleSeed || doc.id,
    puzzleIds: puzzles.map(p => p.id),
    puzzles
  };
}
