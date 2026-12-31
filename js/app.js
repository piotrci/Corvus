import { initializeApp } from "https://www.gstatic.com/firebasejs/11.6.1/firebase-app.js";
import { getAuth, signInAnonymously, signInWithCustomToken, onAuthStateChanged } from "https://www.gstatic.com/firebasejs/11.6.1/firebase-auth.js";
import { getFirestore, doc, getDoc, setDoc, collection, onSnapshot } from "https://www.gstatic.com/firebasejs/11.6.1/firebase-firestore.js";

import { SoundFX } from "./audio.js";
import { renderCorvusSVG } from "./mascot.js";
import {
  CATEGORIES,
  starterBankByCat,
  loadManifest,
  loadAllCategories,
  getStarterCount,
  normalizePuzzle,
  puzzleFingerprint,
  resolveChallenge
} from "./trivia-store.js";
import { getTodayKey, getDailyPuzzleNumber, hashString, mulberry32 } from "./rng.js";
import { TOTAL_TIME, PERFECT_WINDOW, SPEED_TIER_LEGEND, isPerfectAnswer, calcPoints, getTier, getAltitudeZone, getOverallRank, pickQuote, pickDisappointedBubble, pickHubPokePhrase } from "./scoring.js";
import { setAnalyticsEnabled, trackEvent, recordFlightCompleted, initAnalytics } from "./analytics.js";
import { createAutoUpdater, stripUpdateQueryParam, shouldReloadImmediately } from "./auto-update.js";
import {
  STATS_REFRESH_COOLDOWN_MS,
  setCloudStatsEnabled,
  getOrCreateClientIdentity,
  submitFlightToCloud,
  formatStatementsForFeedback,
  submitQuestionFeedback,
  hasReportedQuestionInSession,
  fetchCloudStats,
  getCachedCloudStats,
  getStatsRefreshCooldownRemainingMs
} from "./cloud-stats.js";
import {
  resizeCanvases,
  spawnParticles,
  spawnCelebrationBurst,
  startConfettiShower,
  stopConfettiShower,
  animateVisuals,
  setVisualsPaused
} from "./visuals.js";

/* =========================================================================
       0. CLOUD STORAGE (FIRESTORE), LOCAL VAULT & GEMINI AI ENGINE
       ========================================================================= */
    const apiKey = ""; // Runtime-injected Gemini API key (do not validate or remove)
    const FORGING_ENABLED = false; // Turn off UI forging triggers while preserving forge code
    const appId = typeof __app_id !== 'undefined' ? __app_id : 'corvus-daily-app';
    let db = null;
    let auth = null;
    let currentUser = null;
    let cloudReady = false;
    let lastForgeRetryFn = null;

    // Live expanding bank state (merged from Starter + Local + Cloud)
    const liveBankByCat = {}; // catId -> array of { t:[s1,s2], f:lie, e:exp, tag, source }
    const dailyFlightsArchive = {}; // `${date}__${catId}` -> { date, catId, catName, questions: [...] }
    const seenFingerprints = new Set();

    function getEffectiveApiKey() {
      try {
        const override = (localStorage.getItem('corvus_api_key_override') || '').trim();
        return override || apiKey;
      } catch {
        return apiKey;
      }
    }

    function getForgeEngineMode() {
      try {
        const mode = localStorage.getItem('corvus_forge_engine_v1');
        if (['auto', 'public', 'gemini'].includes(mode)) return mode;
      } catch {}
      return 'auto';
    }

    function setForgeEngineMode(mode) {
      try {
        if (['auto', 'public', 'gemini'].includes(mode)) {
          localStorage.setItem('corvus_forge_engine_v1', mode);
        }
      } catch {}
    }

    function loadLocalVault() {
      try {
        const savedCats = JSON.parse(localStorage.getItem('corvus_custom_categories_v1') || '[]');
        if (Array.isArray(savedCats)) {
          savedCats.forEach(c => {
            if (c && c.id && !CATEGORIES.some(x => x.id === c.id)) {
              CATEGORIES.push({ id: c.id, name: c.name, icon: c.icon || '✨', desc: c.desc || 'AI-forged custom flight path.', isCustom: true });
            }
          });
        }
        const savedBank = JSON.parse(localStorage.getItem('corvus_forged_bank_v1') || '{}');
        if (savedBank && typeof savedBank === 'object') {
          Object.entries(savedBank).forEach(([cid, puzzles]) => {
            if (Array.isArray(puzzles)) mergePuzzlesIntoLiveBank(cid, puzzles);
          });
        }
        const savedDaily = JSON.parse(localStorage.getItem('corvus_daily_archive_v1') || '{}');
        if (savedDaily && typeof savedDaily === 'object') {
          Object.entries(savedDaily).forEach(([k, entry]) => {
            if (entry && Array.isArray(entry.questions)) dailyFlightsArchive[k] = entry;
          });
        }
      } catch {}
    }

    function saveLocalCustomCategory(cat) {
      try {
        const savedCats = JSON.parse(localStorage.getItem('corvus_custom_categories_v1') || '[]');
        if (!savedCats.some(x => x.id === cat.id)) {
          savedCats.push(cat);
          localStorage.setItem('corvus_custom_categories_v1', JSON.stringify(savedCats));
        }
      } catch {}
    }

    function saveLocalForgedBatch(catId, puzzles) {
      try {
        const savedBank = JSON.parse(localStorage.getItem('corvus_forged_bank_v1') || '{}');
        const existing = Array.isArray(savedBank[catId]) ? savedBank[catId] : [];
        const seen = new Set(existing.map(p => (p.f || '').toLowerCase().trim()));
        puzzles.forEach(p => {
          const k = (p.f || '').toLowerCase().trim();
          if (k && !seen.has(k)) {
            seen.add(k);
            existing.push(p);
          }
        });
        savedBank[catId] = existing;
        localStorage.setItem('corvus_forged_bank_v1', JSON.stringify(savedBank));
      } catch {}
    }

    function saveLocalDailyFlight(dailyKey, entry) {
      try {
        const savedDaily = JSON.parse(localStorage.getItem('corvus_daily_archive_v1') || '{}');
        savedDaily[dailyKey] = entry;
        localStorage.setItem('corvus_daily_archive_v1', JSON.stringify(savedDaily));
      } catch {}
    }
    // Thinking-safe text extractor (skips parts where part.thought === true)
    function extractTextFromGeminiResponse(data) {
      const parts = data?.candidates?.[0]?.content?.parts;
      if (!Array.isArray(parts) || !parts.length) return '';
      const nonThought = parts.filter(p => p && p.thought !== true && typeof p.text === 'string');
      const sourceParts = nonThought.length ? nonThought : parts.filter(p => p && typeof p.text === 'string');
      return sourceParts.map(p => p.text).join('\n').trim();
    }

    // Robust JSON extractor & flexible validator
    function parseAndValidateForgedPuzzles(rawText, catName, catId) {
      let cleaned = String(rawText || '').trim();
      // Strip markdown code fences if present
      const fenceMatch = cleaned.match(/```(?:json)?\s*([\s\S]*?)```/i);
      if (fenceMatch) cleaned = fenceMatch[1].trim();

      let parsed = null;
      try {
        parsed = JSON.parse(cleaned);
      } catch {
        // Fallback: locate outermost JSON array or object
        const firstArr = cleaned.indexOf('[');
        const lastArr = cleaned.lastIndexOf(']');
        const firstObj = cleaned.indexOf('{');
        const lastObj = cleaned.lastIndexOf('}');
        let slice = '';
        if (firstArr !== -1 && lastArr > firstArr && (firstObj === -1 || firstArr < firstObj)) {
          slice = cleaned.slice(firstArr, lastArr + 1);
        } else if (firstObj !== -1 && lastObj > firstObj) {
          slice = cleaned.slice(firstObj, lastObj + 1);
        }
        if (!slice) throw new Error('Response did not contain valid JSON.');
        parsed = JSON.parse(slice);
      }

      const rawList = Array.isArray(parsed)
        ? parsed
        : (Array.isArray(parsed?.questions) ? parsed.questions
          : (Array.isArray(parsed?.puzzles) ? parsed.puzzles : []));

      if (!rawList.length) throw new Error('No puzzles found in JSON response.');

      const existingLies = new Set((liveBankByCat[catId] || []).map(p => (p.f || '').toLowerCase().trim()));
      const valid = [];

      for (const item of rawList) {
        if (!item || !Array.isArray(item.statements)) continue;
        const stmts = item.statements.map(s => String(s || '').trim()).filter(Boolean);
        if (stmts.length !== 3) continue;

        let rawIdx = item.lieIndex ?? item.falseIndex ?? item.false_index ?? item.answerIndex;
        let lieIdx = Number.isInteger(Number(rawIdx)) ? Number(rawIdx) : -1;
        if (lieIdx < 0 || lieIdx > 2) continue;

        const lie = stmts[lieIdx];
        const lieKey = lie.toLowerCase();
        if (existingLies.has(lieKey)) continue;
        existingLies.add(lieKey);

        const truths = stmts.filter((_, i) => i !== lieIdx);
        valid.push({
          t: truths,
          f: lie,
          e: String(item.explanation || 'That statement was the clever fib!').trim(),
          tag: String(item.topicTag || item.tag || catName).trim(),
          source: 'AI-Forged'
        });
      }

      if (valid.length < 3) {
        throw new Error(`Only ${valid.length} valid unique puzzles parsed (need at least 3).`);
      }
      return valid.slice(0, 7);
    }

    // Tier 1: Resilient multi-model Gemini Forge helper (Dec 2026 active models)
    async function callGeminiForge(catName, catId, count = 7, onProgress = null) {
      const existing = (liveBankByCat[catId] || []).slice(-20).map(p => p.tag || p.f.slice(0, 42));
      const avoidStr = existing.length ? `Avoid repeating these topics/lies: ${existing.join('; ')}.` : '';

      const systemPrompt = `You are Professor Corvus, a witty trivia scholar creating "Two Truths and One Lie" puzzles for the category "${catName}".
Every puzzle must have exactly 3 concise, interesting statements: 2 ironclad, verifiable facts and 1 subtle, plausible-sounding FALSE statement.
Return strictly valid JSON only.`;

      const userPrompt = `Generate ${count} brand-new, fact-checked Spot-the-Lie puzzles for "${catName}". ${avoidStr}
Return a JSON object with a "questions" array of ${count} objects. Each object must have:
- "statements": array of exactly 3 concise strings
- "lieIndex": integer (0, 1, or 2) indicating which statement is FALSE
- "explanation": 1-2 crisp sentences debunking the false statement
- "topicTag": short 2-3 word topic label`;

      const minimalSchema = {
        type: "OBJECT",
        properties: {
          questions: {
            type: "ARRAY",
            items: {
              type: "OBJECT",
              properties: {
                statements: { type: "ARRAY", items: { type: "STRING" } },
                lieIndex: { type: "INTEGER" },
                explanation: { type: "STRING" },
                topicTag: { type: "STRING" }
              },
              required: ["statements", "lieIndex", "explanation"]
            }
          }
        },
        required: ["questions"]
      };

      const models = [
        'gemini-4-hydrogen',
        'gemini-3.8-flash',
        'gemini-3.5-flash-lite',
        'gemini-3-flash-preview',
        'gemini-3.6-flash'
      ];

      const key = getEffectiveApiKey();
      let lastErrorMsg = 'Network error';

      for (const model of models) {
        for (const useSchema of [true, false]) {
          const payload = {
            contents: [{ parts: [{ text: userPrompt }] }],
            systemInstruction: { parts: [{ text: systemPrompt }] },
            generationConfig: useSchema
              ? { responseMimeType: "application/json", responseSchema: minimalSchema }
              : { responseMimeType: "application/json" }
          };

          const apiUrl = `https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent?key=${encodeURIComponent(key)}`;

          for (let retry = 0; retry < 2; retry++) {
            try {
              if (onProgress) {
                onProgress(`Corvus is consulting Gemini AI for "${catName}"...`);
              }
              const resp = await fetch(apiUrl, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
              });

              if (resp.status === 429 || resp.status === 503) {
                lastErrorMsg = `HTTP ${resp.status} (rate limited / busy)`;
                await new Promise(r => setTimeout(r, 1000 * Math.pow(2, retry)));
                continue;
              }

              if (!resp.ok) {
                let detail = '';
                try {
                  const errJson = await resp.json();
                  detail = errJson?.error?.message ? `: ${errJson.error.message.slice(0, 90)}` : '';
                } catch {}
                lastErrorMsg = `HTTP ${resp.status}${detail}`;
                if (resp.status === 403 || resp.status === 401) {
                  throw new Error(lastErrorMsg);
                }
                break;
              }

              const data = await resp.json();
              const text = extractTextFromGeminiResponse(data);
              if (!text) {
                lastErrorMsg = 'Empty model response';
                break;
              }

              const puzzles = parseAndValidateForgedPuzzles(text, catName, catId);
              return puzzles;
            } catch (err) {
              lastErrorMsg = err?.message || 'Network or JSON parse error';
              if (lastErrorMsg.startsWith('HTTP 403') || lastErrorMsg.startsWith('HTTP 401')) {
                throw new Error(lastErrorMsg);
              }
              break;
            }
          }
          if (lastErrorMsg.startsWith('HTTP 404')) break;
        }
      }

      throw new Error(lastErrorMsg);
    }

    /* =========================================================================
       TIER 2: ZERO-KEY LIVE PUBLIC ARCHIVE FORGE (OpenTDB, Trivia API, Wikipedia)
       ========================================================================= */
    let lastOpenTdbFetchTime = 0;

    function resolveOpenTdbCategories(catId, catName) {
      const coreMap = {
        physics: [17],
        animals: [27],
        tech: [18],
        popculture: [11, 12, 14, 15],
        history: [23],
        space: [17]
      };
      if (coreMap[catId]) return coreMap[catId];

      const n = (catName || '').toLowerCase();
      const keywordMap = [
        { k: ['myth', 'god', 'folklore', 'legend'], id: 20 },
        { k: ['sport', 'football', 'soccer', 'basketball', 'baseball', 'olympic', 'tennis'], id: 21 },
        { k: ['geo', 'country', 'capital', 'ocean', 'mountain', 'river', 'earth'], id: 22 },
        { k: ['art', 'paint', 'sculpt', 'museum'], id: 25 },
        { k: ['celeb', 'actor', 'star', 'hollywood'], id: 26 },
        { k: ['car', 'vehicle', 'plane', 'train', 'ship', 'auto'], id: 28 },
        { k: ['comic', 'marvel', 'dc', 'superhero'], id: 29 },
        { k: ['anime', 'manga'], id: 31 },
        { k: ['cartoon', 'animation', 'disney', 'pixar'], id: 32 },
        { k: ['book', 'novel', 'author', 'literature'], id: 10 },
        { k: ['math', 'number', 'algebra', 'geometry'], id: 19 },
        { k: ['politic', 'government', 'president', 'law'], id: 24 },
        { k: ['board game', 'chess', 'tabletop'], id: 16 },
        { k: ['video game', 'gaming', 'nintendo', 'playstation', 'xbox'], id: 15 },
        { k: ['film', 'movie', 'cinema', 'oscar'], id: 11 },
        { k: ['music', 'song', 'band', 'singer', 'album'], id: 12 },
        { k: ['tv', 'television', 'series', 'sitcom'], id: 14 },
        { k: ['animal', 'bird', 'dog', 'cat', 'marine', 'ocean', 'wildlife', 'dinosaur'], id: 27 },
        { k: ['tech', 'computer', 'coding', 'internet', 'ai', 'software'], id: 18 },
        { k: ['science', 'physics', 'chem', 'bio', 'space', 'planet', 'astro'], id: 17 },
        { k: ['history', 'ancient', 'war', 'empire', 'medieval'], id: 23 }
      ];
      for (const entry of keywordMap) {
        if (entry.k.some(word => n.includes(word))) return [entry.id];
      }
      return [9]; // General Knowledge fallback
    }

    async function forgeFromOpenTDB(catName, catId, count = 7, onProgress = null) {
      const catIds = resolveOpenTdbCategories(catId, catName);
      const chosenCat = catIds[Math.floor(Math.random() * catIds.length)];

      // Respect OpenTDB 5-second rate limit
      const elapsed = Date.now() - lastOpenTdbFetchTime;
      if (lastOpenTdbFetchTime > 0 && elapsed < 5100) {
        if (onProgress) onProgress(`Syncing with Open Trivia DB for "${catName}"...`);
        await new Promise(r => setTimeout(r, 5100 - elapsed));
      }

      if (onProgress) onProgress(`Fetching live True/False facts from Open Trivia DB for "${catName}"...`);
      lastOpenTdbFetchTime = Date.now();

      let results = [];
      const urlWithCat = `https://opentdb.com/api.php?amount=30&type=boolean&encode=url3986&category=${chosenCat}`;
      const resp = await fetch(urlWithCat);
      if (resp.ok) {
        const data = await resp.json();
        if (data.response_code === 0 && Array.isArray(data.results)) {
          results = data.results;
        }
      }

      // If category returned too few boolean items, supplement with general boolean pool
      if (results.length < 9) {
        await new Promise(r => setTimeout(r, 5100));
        lastOpenTdbFetchTime = Date.now();
        const resp2 = await fetch(`https://opentdb.com/api.php?amount=30&type=boolean&encode=url3986`);
        if (resp2.ok) {
          const data2 = await resp2.json();
          if (data2.response_code === 0 && Array.isArray(data2.results)) {
            results = results.concat(data2.results);
          }
        }
      }

      const existingLies = new Set((liveBankByCat[catId] || []).map(p => (p.f || '').toLowerCase().trim()));
      const trues = [];
      const falses = [];

      for (const item of results) {
        const qText = decodeURIComponent(item.question || '').trim();
        const ans = decodeURIComponent(item.correct_answer || '').trim().toLowerCase();
        if (!qText || qText.length < 18) continue;
        if (ans === 'true') trues.push(qText);
        else if (ans === 'false' && !existingLies.has(qText.toLowerCase())) {
          existingLies.add(qText.toLowerCase());
          falses.push(qText);
        }
      }

      // Shuffle both pools
      for (let i = trues.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [trues[i], trues[j]] = [trues[j], trues[i]];
      }
      for (let i = falses.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [falses[i], falses[j]] = [falses[j], falses[i]];
      }

      const puzzles = [];
      let tIdx = 0;
      for (let fIdx = 0; fIdx < falses.length && puzzles.length < count; fIdx++) {
        if (tIdx + 1 >= trues.length) break;
        const lie = falses[fIdx];
        puzzles.push({
          t: [trues[tIdx], trues[tIdx + 1]],
          f: lie,
          e: `This statement is false. (Open Trivia DB provides True/False verdicts without detailed explanations.)`,
          tag: catName,
          source: 'OpenTDB Live'
        });
        tIdx += 2;
      }

      if (puzzles.length < 3) throw new Error('Not enough unique OpenTDB boolean pairs.');
      return puzzles;
    }

    function convertTriviaToClaim(questionText, answer) {
      const q = String(questionText || '').trim();
      const a = String(answer || '').trim();
      if (!q || !a) return '';

      // Smart grammatical conversion for common trivia phrasings
      let m = q.match(/^Who (wrote|painted|directed|invented|discovered|composed|created|founded|sang|recorded|played)\s+(.+?)\?$/i);
      if (m) return `${a} ${m[1].toLowerCase()} ${m[2]}.`;

      m = q.match(/^What is the (capital|currency|largest|smallest|longest|tallest|highest|official language|chemical symbol)\s+of\s+(.+?)\?$/i);
      if (m) return `The ${m[1].toLowerCase()} of ${m[2]} is ${a}.`;

      m = q.match(/^In which (country|city|year|continent|ocean|state)\s+(?:is|was|were|did)\s+(.+?)\?$/i);
      if (m) return `${m[2].charAt(0).toUpperCase() + m[2].slice(1)} is associated with ${a}.`;

      m = q.match(/^What (?:year|date) did (.+?)\?$/i);
      if (m) return `${m[1].charAt(0).toUpperCase() + m[1].slice(1)} happened in ${a}.`;

      m = q.match(/^Which (?:planet|element|country|animal|band|author|artist|film|movie|book)\s+(.+?)\?$/i);
      if (m) return `${a} ${m[1]}.`;

      // Clean, unambiguous fallback claim format
      return `${q} — Claimed answer: ${a}.`;
    }

    function resolveTriviaApiQuery(catId, catName) {
      const coreMap = {
        physics: 'categories=science&tags=physics,science',
        animals: 'categories=science&tags=animals,biology',
        tech: 'categories=science&tags=technology,computing',
        popculture: 'categories=film_and_tv,music,society_and_culture',
        history: 'categories=history',
        space: 'categories=science&tags=space,astronomy'
      };
      if (coreMap[catId]) return coreMap[catId];

      const n = (catName || '').toLowerCase();
      if (n.includes('music') || n.includes('song') || n.includes('band')) return 'categories=music';
      if (n.includes('film') || n.includes('movie') || n.includes('tv')) return 'categories=film_and_tv';
      if (n.includes('history') || n.includes('ancient') || n.includes('war')) return 'categories=history';
      if (n.includes('geo') || n.includes('country') || n.includes('capital')) return 'categories=geography';
      if (n.includes('food') || n.includes('cook') || n.includes('drink')) return 'categories=food_and_drink';
      if (n.includes('sport') || n.includes('game')) return 'categories=sport_and_leisure';
      if (n.includes('art') || n.includes('book') || n.includes('lit')) return 'categories=arts_and_literature';
      if (n.includes('science') || n.includes('bio') || n.includes('chem')) return 'categories=science';
      return 'categories=general_knowledge,society_and_culture,science';
    }

    async function forgeFromTriviaAPI(catName, catId, count = 7, onProgress = null) {
      if (onProgress) onProgress(`Fetching live questions from The Trivia API for "${catName}"...`);
      const qParam = resolveTriviaApiQuery(catId, catName);
      let items = [];

      const resp = await fetch(`https://the-trivia-api.com/v2/questions?limit=30&${qParam}`);
      if (resp.ok) {
        const data = await resp.json();
        if (Array.isArray(data)) items = data;
      }

      if (items.length < 9) {
        const resp2 = await fetch(`https://the-trivia-api.com/v2/questions?limit=30`);
        if (resp2.ok) {
          const data2 = await resp2.json();
          if (Array.isArray(data2)) items = items.concat(data2);
        }
      }

      // Shuffle items
      for (let i = items.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [items[i], items[j]] = [items[j], items[i]];
      }

      const existingLies = new Set((liveBankByCat[catId] || []).map(p => (p.f || '').toLowerCase().trim()));
      const puzzles = [];

      for (let i = 0; i + 2 < items.length && puzzles.length < count; i += 3) {
        const q1 = items[i];
        const q2 = items[i + 1];
        const q3 = items[i + 2];
        if (!q1?.question?.text || !q2?.question?.text || !q3?.question?.text) continue;
        if (!Array.isArray(q3.incorrectAnswers) || !q3.incorrectAnswers.length) continue;

        const decoy = q3.incorrectAnswers[Math.floor(Math.random() * q3.incorrectAnswers.length)];
        const t1 = convertTriviaToClaim(q1.question.text, q1.correctAnswer);
        const t2 = convertTriviaToClaim(q2.question.text, q2.correctAnswer);
        const lie = convertTriviaToClaim(q3.question.text, decoy);

        if (!t1 || !t2 || !lie || existingLies.has(lie.toLowerCase())) continue;
        existingLies.add(lie.toLowerCase());

        puzzles.push({
          t: [t1, t2],
          f: lie,
          e: `The correct answer to "${q3.question.text}" is ${q3.correctAnswer}—not ${decoy}.`,
          tag: catName,
          source: 'Trivia API'
        });
      }

      if (puzzles.length < 3) throw new Error('Not enough unique Trivia API questions.');
      return puzzles;
    }

    function falsifyWikiSentence(sentence, siblingTitles) {
      // Strategy 1: Mutate a 4-digit year (1000–2024) by 12–47 years
      const yearMatch = sentence.match(/\b(1[0-9]{3}|20[0-1][0-9]|202[0-4])\b/);
      if (yearMatch) {
        const origYear = parseInt(yearMatch[1], 10);
        const shift = (12 + Math.floor(Math.random() * 36)) * (Math.random() < 0.5 ? 1 : -1);
        let fakeYear = origYear + shift;
        if (fakeYear > 2025) fakeYear = origYear - Math.abs(shift);
        if (fakeYear < 1000) fakeYear = origYear + Math.abs(shift);
        return {
          fake: sentence.replace(yearMatch[1], String(fakeYear)),
          reason: `The year was altered to ${fakeYear}. Original Wikipedia fact: "${sentence}"`
        };
      }

      // Strategy 2: Mutate a numeric quantity (e.g., 2–999)
      const numMatch = sentence.match(/\b([2-9]|[1-9][0-9]{1,2})\b/);
      if (numMatch) {
        const origNum = parseInt(numMatch[1], 10);
        const delta = Math.max(2, Math.round(origNum * (0.35 + Math.random() * 0.45)));
        const fakeNum = origNum + (Math.random() < 0.5 ? delta : -Math.min(origNum - 1, delta));
        if (fakeNum !== origNum && fakeNum > 0) {
          return {
            fake: sentence.replace(new RegExp(`\\b${origNum}\\b`), String(fakeNum)),
            reason: `The number was changed to ${fakeNum}. Original Wikipedia fact: "${sentence}"`
          };
        }
      }

      // Strategy 3: Mutate century ordinal (e.g., 19th -> 17th)
      const centMatch = sentence.match(/\b([1-2]?[0-9])(st|nd|rd|th)-century\b/i);
      if (centMatch) {
        const origC = parseInt(centMatch[1], 10);
        const fakeC = origC > 4 ? origC - 2 : origC + 2;
        const suffix = (fakeC % 10 === 1 && fakeC !== 11) ? 'st' : (fakeC % 10 === 2 && fakeC !== 12) ? 'nd' : (fakeC % 10 === 3 && fakeC !== 13) ? 'rd' : 'th';
        return {
          fake: sentence.replace(centMatch[0], `${fakeC}${suffix}-century`),
          reason: `The century was shifted to the ${fakeC}${suffix} century. Original Wikipedia fact: "${sentence}"`
        };
      }

      // Strategy 4: Swap a capitalized proper noun with a sibling article title
      const cleanSiblings = siblingTitles.filter(t => t && t.length > 3 && t.length < 28 && !sentence.includes(t));
      const properMatch = sentence.slice(1).match(/\b([A-Z][a-z]{3,}(?:\s+[A-Z][a-z]{3,})?)\b/);
      if (properMatch && cleanSiblings.length) {
        const swap = cleanSiblings[Math.floor(Math.random() * cleanSiblings.length)];
        return {
          fake: sentence.replace(properMatch[1], swap),
          reason: `"${properMatch[1]}" was swapped with "${swap}". Original Wikipedia fact: "${sentence}"`
        };
      }

      // Strategy 5: Negate a clear verb ("is" -> "is never", "was" -> "was never")
      if (/\b(is|was|are|were)\b/.test(sentence)) {
        return {
          fake: sentence.replace(/\b(is|was|are|were)\b/, '$1 never'),
          reason: `The statement was negated. Original Wikipedia fact: "${sentence}"`
        };
      }

      return null;
    }

    async function forgeFromWikipedia(catName, catId, count = 7, onProgress = null) {
      if (onProgress) onProgress(`Scouting live Wikipedia articles on "${catName}"...`);
      const url = `https://en.wikipedia.org/w/api.php?action=query&format=json&origin=*&generator=search&gsrlimit=12&gsrnamespace=0&prop=extracts&exintro=1&explaintext=1&exsentences=4&gsrsearch=${encodeURIComponent(catName)}`;

      // Plain GET fetch with no custom headers to avoid CORS preflight
      const resp = await fetch(url);
      if (!resp.ok) throw new Error(`Wikipedia HTTP ${resp.status}`);
      const data = await resp.json();
      const pages = Object.values(data?.query?.pages || {});
      if (!pages.length) throw new Error(`No Wikipedia articles found for "${catName}".`);

      const siblingTitles = pages.map(p => p.title).filter(Boolean);
      const sentences = [];
      const seenSent = new Set();

      for (const page of pages) {
        const extract = (page.extract || '').replace(/\s+/g, ' ').trim();
        if (!extract) continue;
        const split = extract.match(/[^.!?]+[.!?]/g) || [];
        for (const raw of split) {
          const s = raw.trim();
          if (s.length < 45 || s.length > 165) continue;
          if (/^(This |It |They |He |She |However,|In addition,|See also|May refer to)/i.test(s)) continue;
          if (seenSent.has(s.toLowerCase())) continue;
          seenSent.add(s.toLowerCase());
          sentences.push(s);
        }
      }

      // Shuffle sentences
      for (let i = sentences.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [sentences[i], sentences[j]] = [sentences[j], sentences[i]];
      }

      const existingLies = new Set((liveBankByCat[catId] || []).map(p => (p.f || '').toLowerCase().trim()));
      const puzzles = [];

      for (let i = 0; i + 2 < sentences.length && puzzles.length < count; i += 3) {
        const s1 = sentences[i];
        const s2 = sentences[i + 1];
        const target = sentences[i + 2];
        const mutated = falsifyWikiSentence(target, siblingTitles);
        if (!mutated || existingLies.has(mutated.fake.toLowerCase())) continue;
        existingLies.add(mutated.fake.toLowerCase());

        puzzles.push({
          t: [s1, s2],
          f: mutated.fake,
          e: mutated.reason,
          tag: catName,
          source: 'Wiki Forge'
        });
      }

      if (puzzles.length < 3) throw new Error(`Not enough Wikipedia facts extracted for "${catName}".`);
      return puzzles;
    }

    // Unified 3-Tier Live Question Bank Forge Orchestrator
    async function forgePuzzles(catName, catId, count = 7, isCustom = false) {
      const mode = getForgeEngineMode();
      const setStatus = (msg) => {
        const el = document.getElementById('forge-status');
        if (el) el.textContent = msg;
      };

      // Tier 1: Gemini API Forge
      if (mode === 'auto' || mode === 'gemini') {
        try {
          const aiPuzzles = await callGeminiForge(catName, catId, count, setStatus);
          return aiPuzzles;
        } catch (err) {
          if (mode === 'gemini') throw err;
          const shortReason = (err?.message || 'unavailable').split(':')[0];
          showToast(`Gemini API (${shortReason}) — Corvus switched to Live Public Archives!`);
        }
      }

      // Tier 2: Zero-Key Live Public Archive Forge
      // Prefer sources that produce real explanations (Trivia API & Wikipedia) over OpenTDB (no explanations in API).
      const tier2Order = isCustom
        ? [forgeFromWikipedia, forgeFromTriviaAPI, forgeFromOpenTDB]
        : [forgeFromTriviaAPI, forgeFromWikipedia, forgeFromOpenTDB];

      let collected = [];
      let lastErr = null;

      for (const fn of tier2Order) {
        if (collected.length >= count) break;
        try {
          const batch = await fn(catName, catId, count - collected.length, setStatus);
          collected = collected.concat(batch);
        } catch (err) {
          lastErr = err;
        }
      }

      if (collected.length >= 3) {
        return collected.slice(0, count);
      }

      throw lastErr || new Error('All live archive sources were unreachable.');
    }

    async function forgePuzzlesWithGemini(catName, catId, isCustom = false) {
      return forgePuzzles(catName, catId, 7, isCustom);
    }

    function showForgingModal(title, status) {
      document.getElementById('forge-mascot').innerHTML = renderCorvusSVG('thinking', 82);
      document.getElementById('forge-title').textContent = title;
      document.getElementById('forge-status').textContent = status;
      document.getElementById('forge-spinner').classList.remove('hidden');
      document.getElementById('forge-error-actions').classList.add('hidden');
      document.getElementById('modal-forging').classList.add('open');
    }

    function showForgingError(title, reason, retryFn) {
      lastForgeRetryFn = retryFn || null;
      document.getElementById('forge-mascot').innerHTML = renderCorvusSVG('ruffled', 82);
      document.getElementById('forge-title').textContent = title;
      document.getElementById('forge-status').textContent = `Forge failed (${reason}). Check your connection or API Settings in the Vault, then retry.`;
      document.getElementById('forge-spinner').classList.add('hidden');
      document.getElementById('forge-error-actions').classList.remove('hidden');
      document.getElementById('btn-forge-retry').classList.toggle('hidden', !retryFn);
      document.getElementById('modal-forging').classList.add('open');
    }

    function hideForgingModal() {
      document.getElementById('modal-forging').classList.remove('open');
    }

    function mergePuzzlesIntoLiveBank(catId, puzzles, defaultSource = 'AI-Forged') {
      if (!catId || !Array.isArray(puzzles)) return;
      if (!liveBankByCat[catId]) liveBankByCat[catId] = [];
      const existingIds = new Set(liveBankByCat[catId].map(p => p.id).filter(Boolean));
      const existingLies = new Set(liveBankByCat[catId].map(p => (p.f || '').toLowerCase().trim()));
      puzzles.forEach(raw => {
        const p = normalizePuzzle(raw, catId, defaultSource);
        if (!p) return;
        const lieKey = p.f.toLowerCase().trim();
        if (p.id && existingIds.has(p.id)) return;
        if (existingLies.has(lieKey)) return;
        if (p.id) existingIds.add(p.id);
        existingLies.add(lieKey);
        liveBankByCat[catId].push(p);
      });
    }

    function getTotalLiveBankCount() {
      return Object.values(liveBankByCat).reduce((sum, list) => sum + (Array.isArray(list) ? list.length : 0), 0);
    }

    function refreshLiveBankUI() {
      const bankEl = document.getElementById('hub-live-bank');
      if (bankEl) bankEl.textContent = `${getTotalLiveBankCount()} PUZZLES`;
      const hubEl = document.getElementById('view-hub');
      if (hubEl && !hubEl.classList.contains('hidden')) {
        renderHub();
      }
      const vaultModal = document.getElementById('modal-vault');
      if (vaultModal && vaultModal.classList.contains('open')) {
        renderVaultModal();
      }
    }

    function formatPuzzlesToGameQuestions(puzzles, seedKey = null) {
      const rng = seedKey ? mulberry32(hashString(`${seedKey}::stmts`)) : Math.random;
      return puzzles.map(p => {
        const statements = [
          { text: p.t[0], isLie: false },
          { text: p.t[1], isLie: false },
          { text: p.f, isLie: true }
        ];
        for (let i = statements.length - 1; i > 0; i--) {
          const j = Math.floor(rng() * (i + 1));
          [statements[i], statements[j]] = [statements[j], statements[i]];
        }
        return {
          id: p.id || null,
          statements,
          lieIndex: statements.findIndex(s => s.isLie),
          explanation: p.e || 'That statement was false.',
          difficulty: p.difficulty || 'medium',
          source: p.source || 'Starter'
        };
      });
    }

    async function initCloud() {
      try {
        if (typeof __firebase_config === 'undefined' || !__firebase_config) return;
        const firebaseConfig = typeof __firebase_config === 'string'
          ? JSON.parse(__firebase_config)
          : __firebase_config;
        if (!firebaseConfig || !firebaseConfig.apiKey) return;

        const app = initializeApp(firebaseConfig);
        auth = getAuth(app);
        db = getFirestore(app);

        onAuthStateChanged(auth, (user) => {
          currentUser = user || null;
          if (!user || cloudReady) return;
          cloudReady = true;

          // Sync custom categories
          onSnapshot(collection(db, 'artifacts', appId, 'public', 'data', 'corvus_custom_categories'), (snap) => {
            snap.forEach(docSnap => {
              const c = docSnap.data();
              if (c && c.id && !CATEGORIES.some(x => x.id === c.id)) {
                CATEGORIES.push({
                  id: c.id,
                  name: c.name,
                  icon: c.icon || '✨',
                  desc: c.desc || 'AI-forged custom flight path.',
                  isCustom: true
                });
              }
            });
            refreshLiveBankUI();
          }, () => {});

          // Sync forged question batches
          onSnapshot(collection(db, 'artifacts', appId, 'public', 'data', 'corvus_question_bank'), (snap) => {
            snap.forEach(docSnap => {
              const d = docSnap.data();
              if (d && d.catId && Array.isArray(d.puzzles)) {
                mergePuzzlesIntoLiveBank(d.catId, d.puzzles, 'ai');
              }
            });
            refreshLiveBankUI();
          }, () => {});

          // Sync daily flights archive
          onSnapshot(collection(db, 'artifacts', appId, 'public', 'data', 'corvus_daily_flights'), (snap) => {
            snap.forEach(docSnap => {
              const d = docSnap.data();
              if (d && d.date && d.catId && d.questionsJson) {
                try {
                  const qs = JSON.parse(d.questionsJson);
                  if (Array.isArray(qs) && qs.length) {
                    dailyFlightsArchive[docSnap.id] = {
                      id: docSnap.id,
                      date: d.date,
                      catId: d.catId,
                      catName: d.catName || d.catId,
                      questions: qs
                    };
                  }
                } catch {}
              }
            });
          }, () => {});
        });

        if (typeof __initial_auth_token !== 'undefined' && __initial_auth_token) {
          await signInWithCustomToken(auth, __initial_auth_token);
        } else {
          await signInAnonymously(auth);
        }
      } catch {
        // Cloud sync is optional; localStorage keeps everything functional offline
      }
    }

function pickQuestions(catId, isPractice) {
  // Daily Flights strictly use the verified starter bank so every player gets curated explanations
  // and identical questions; Endless/Practice uses the expanded live vault (starter + forged).
  const sourcePool = isPractice
    ? ((liveBankByCat[catId] && liveBankByCat[catId].length >= 7)
      ? liveBankByCat[catId]
      : (starterBankByCat[catId] || []))
    : (starterBankByCat[catId] || []);
  let pool = sourcePool
    .filter(p => p.status !== 'retired' && (isPractice || p.status !== 'draft'))
    .map((q, idx) => ({ ...q, _idx: idx }));

  if (isPractice) {
    // Prioritize unseen puzzles in Endless/Practice mode
    const unseen = pool.filter(p => !seenFingerprints.has(puzzleFingerprint(p)));
    if (unseen.length >= 7) pool = unseen;
  }

  const rng = isPractice
    ? Math.random
    : mulberry32(hashString(`${getTodayKey()}::${catId}`));

  // Fisher-Yates shuffle
  for (let i = pool.length - 1; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1));
    [pool[i], pool[j]] = [pool[j], pool[i]];
  }

  const chosen = pool.slice(0, Math.min(7, pool.length));
  const seedStr = isPractice ? null : `${getTodayKey()}::${catId}`;
  return formatPuzzlesToGameQuestions(chosen, seedStr);
}

function loadStorage() {
  try {
    return JSON.parse(localStorage.getItem('corvus_state_v1') || '{}');
  } catch {
    return {};
  }
}

async function persistForgedBatch(catId, puzzles) {
  // 1. Always persist locally & update UI immediately (never blocked by Firestore)
  mergePuzzlesIntoLiveBank(catId, puzzles);
  saveLocalForgedBatch(catId, puzzles);
  refreshLiveBankUI();

  // 2. Sync to Firestore asynchronously in background with isolated try/catch
  if (currentUser && db) {
    const batchId = `${getTodayKey()}_${catId}_${Date.now()}`;
    setDoc(doc(db, 'artifacts', appId, 'public', 'data', 'corvus_question_bank', batchId), {
      catId,
      createdAt: Date.now(),
      puzzles
    }).catch(() => {});
  }
}

function saveStorage(data) {
  try {
    localStorage.setItem('corvus_state_v1', JSON.stringify(data));
  } catch {}
}

function getDailyRecord(catId) {
  const store = loadStorage();
  const today = getTodayKey();
  return store.days?.[today]?.[catId] || null;
}

function saveDailyRecord(catId, record) {
  const store = loadStorage();
  const today = getTodayKey();
  if (!store.days) store.days = {};
  if (!store.days[today]) store.days[today] = {};
  store.days[today][catId] = record;

  // Update streak
  const lastDay = store.lastPlayedDay;
  if (lastDay !== today) {
    const yesterday = new Date();
    yesterday.setUTCDate(yesterday.getUTCDate() - 1);
    const yKey = `${yesterday.getUTCFullYear()}-${String(yesterday.getUTCMonth() + 1).padStart(2, '0')}-${String(yesterday.getUTCDate()).padStart(2, '0')}`;
    store.streak = (lastDay === yKey) ? (store.streak || 0) + 1 : 1;
    store.lastPlayedDay = today;
  }
  saveStorage(store);
}

let game = {
  sessionId: null,
  catId: null,
  challengeId: null,
  challengeTitle: null,
  isPractice: false,
  questions: [],
  qIndex: 0,
  results: [], // { correct, pts, timeUsed, pickedIndex, tier, emoji }
  consecutiveCorrect: 0,
  score: 0,
  locked: false,
  startTime: 0,
  remaining: TOTAL_TIME,
  rafId: null,
  lastUrgentSec: 16,
  perfectWindowBeeped: false
};

/* =========================================================================
   CELEBRATION CONTROLLER (3-in-a-Row, Hard Question, 7/7 Perfect Flight)
   ========================================================================= */
let celebrationTimers = [];
let popupHideTimer = null;
let altRevertTimer = null;

function clearCelebrationTimers() {
  celebrationTimers.forEach(id => clearTimeout(id));
  celebrationTimers = [];
  if (popupHideTimer) {
    clearTimeout(popupHideTimer);
    popupHideTimer = null;
  }
  if (altRevertTimer) {
    clearTimeout(altRevertTimer);
    altRevertTimer = null;
  }
}

function showCelebrationPopup(title, subtitle, variant = 'streak') {
  const popup = document.getElementById('celebration-popup');
  const badge = document.getElementById('cel-badge');
  const sub = document.getElementById('cel-sub');
  if (!popup || !badge || !sub) return;

  if (popupHideTimer) clearTimeout(popupHideTimer);
  badge.textContent = title;
  sub.textContent = subtitle;
  popup.classList.remove('hidden', 'show', 'popup-streak', 'popup-hard', 'popup-perfect');
  popup.classList.add(
    variant === 'hard'
      ? 'popup-hard'
      : (variant === 'perfect' ? 'popup-perfect' : 'popup-streak')
  );
  void popup.offsetWidth; // Restart keyframe animation cleanly
  popup.classList.add('show');

  popupHideTimer = setTimeout(() => {
    popup.classList.remove('show');
    popup.classList.add('hidden');
  }, 2200);
}

const CORVUS_ANIM_CLASSES = [
  'corvus-anim-correct',
  'corvus-anim-perfect',
  'corvus-anim-wrong',
  'corvus-anim-streak',
  'corvus-anim-hard'
];

const ALT_PANEL_CLASSES = [
  'alt-react-correct',
  'alt-celebrate-perfect',
  'alt-react-wrong',
  'alt-celebrate-streak',
  'alt-celebrate-hard'
];

function hideDisappointedBubble() {
  const bubbleEl = document.getElementById('alt-raven-bubble');
  if (!bubbleEl) return;
  bubbleEl.classList.add('hidden');
  bubbleEl.classList.remove('show', 'bubble-below');
}

function showDisappointedBubble(text = '') {
  const bubbleEl = document.getElementById('alt-raven-bubble');
  const markerEl = document.getElementById('alt-raven-marker');
  if (!bubbleEl) return;
  const rawBottom = markerEl ? parseFloat(markerEl.style.bottom) : 10;
  const bottomPct = Number.isFinite(rawBottom) ? rawBottom : 10;
  bubbleEl.style.setProperty('--marker-bottom', `${bottomPct}%`);
  bubbleEl.textContent = text || pickDisappointedBubble();
  bubbleEl.classList.remove('hidden', 'show', 'bubble-below');
  if (bottomPct >= 62) {
    bubbleEl.classList.add('bubble-below');
  }
  void bubbleEl.offsetWidth;
  bubbleEl.classList.add('show');
}

function clearCorvusAnimState() {
  const markerEl = document.getElementById('alt-raven-marker');
  const playEl = document.getElementById('play-mascot');
  const panelEl = document.querySelector('.altitude-panel');
  if (altRevertTimer) {
    clearTimeout(altRevertTimer);
    altRevertTimer = null;
  }
  if (markerEl) markerEl.classList.remove(...CORVUS_ANIM_CLASSES);
  if (playEl) playEl.classList.remove(...CORVUS_ANIM_CLASSES);
  if (panelEl) panelEl.classList.remove(...ALT_PANEL_CLASSES);
  hideDisappointedBubble();
}

function triggerCorvusAnswerAnimation(variant, { count = 3, playSound = true, burst = true } = {}) {
  const markerEl = document.getElementById('alt-raven-marker');
  const playEl = document.getElementById('play-mascot');
  const panelEl = document.querySelector('.altitude-panel');

  const configMap = {
    correct: {
      svgState: 'soaring',
      animCls: 'corvus-anim-correct',
      panelCls: 'alt-react-correct',
      revertMs: 1200,
      burstCount: 24,
      burstPower: 5.0,
      colors: ['#34d399', '#38bdf8', '#fbbf24', '#a7f3d0']
    },
    perfect: {
      svgState: 'streak',
      animCls: 'corvus-anim-perfect',
      panelCls: 'alt-celebrate-perfect',
      revertMs: 1600,
      burstCount: 48,
      burstPower: 6.8,
      colors: ['#fde047', '#fbbf24', '#f59e0b', '#ffffff', '#38bdf8']
    },
    wrong: {
      svgState: 'ruffled',
      animCls: 'corvus-anim-wrong',
      panelCls: 'alt-react-wrong',
      revertMs: null, // Hold sad pose until next question or explicit reset
      burstCount: 0,
      burstPower: 0,
      colors: []
    },
    streak: {
      svgState: 'streak',
      animCls: 'corvus-anim-streak',
      panelCls: 'alt-celebrate-streak',
      revertMs: 1900,
      burstCount: 42,
      burstPower: 6.5,
      colors: ['#fbbf24', '#f59e0b', '#fde68a', '#34d399']
    },
    hard: {
      svgState: 'heroic',
      animCls: 'corvus-anim-hard',
      panelCls: 'alt-celebrate-hard',
      revertMs: 1900,
      burstCount: 42,
      burstPower: 6.5,
      colors: ['#a78bfa', '#38bdf8', '#fbbf24', '#e9d5ff']
    }
  };

  const cfg = configMap[variant] || configMap.correct;
  const targets = [
    markerEl ? { el: markerEl, size: 46 } : null,
    playEl ? { el: playEl, size: 68 } : null
  ].filter(Boolean);

  if (altRevertTimer) {
    clearTimeout(altRevertTimer);
    altRevertTimer = null;
  }

  // Update both SVGs and clear old classes first so both animations start on the exact same frame
  targets.forEach(({ el, size }) => {
    el.innerHTML = renderCorvusSVG(cfg.svgState, size);
    el.classList.remove(...CORVUS_ANIM_CLASSES);
  });
  if (panelEl) {
    panelEl.classList.remove(...ALT_PANEL_CLASSES);
  }

  // Force a single reflow across both icons and the panel before adding the synchronized classes
  if (markerEl) void markerEl.offsetWidth;
  if (playEl) void playEl.offsetWidth;
  if (panelEl) void panelEl.offsetWidth;

  targets.forEach(({ el }) => el.classList.add(cfg.animCls));
  if (panelEl) panelEl.classList.add(cfg.panelCls);

  if (burst && cfg.burstCount > 0) {
    targets.forEach(({ el }) => {
      const rect = el.getBoundingClientRect();
      if (rect.width > 0 && rect.height > 0) {
        spawnCelebrationBurst({
          x: rect.left + rect.width * 0.5,
          y: rect.top + rect.height * 0.5,
          count: cfg.burstCount,
          colors: cfg.colors,
          power: cfg.burstPower
        });
      }
    });
  }

  if (variant === 'wrong') {
    showDisappointedBubble(pickDisappointedBubble());
  } else {
    hideDisappointedBubble();
  }

  if (variant === 'perfect') {
    showCelebrationPopup('⭐ PERFECT!', 'FULL 100 PTS • UNDER 15S!', 'perfect');
    if (playSound) SoundFX.perfectAnswer();
  } else if (variant === 'hard') {
    showCelebrationPopup('💎 HARD QUESTION!', 'MASTERFUL DEDUCTION!', 'hard');
    if (playSound) SoundFX.hardWin();
  } else if (variant === 'streak') {
    showCelebrationPopup(`🔥 ${count} IN A ROW!`, 'UNSTOPPABLE STREAK!', 'streak');
    if (playSound) SoundFX.streak();
  }

  if (cfg.revertMs !== null) {
    altRevertTimer = setTimeout(() => {
      if (markerEl) {
        markerEl.classList.remove(...CORVUS_ANIM_CLASSES);
        markerEl.innerHTML = renderCorvusSVG(game.score > 0 ? 'soaring' : 'idle', 42);
      }
      if (playEl) {
        playEl.classList.remove(...CORVUS_ANIM_CLASSES);
      }
      if (panelEl) {
        panelEl.classList.remove(...ALT_PANEL_CLASSES);
      }
      altRevertTimer = null;
    }, cfg.revertMs);
  }
}

function triggerAltitudeCelebration(variant, options = {}) {
  return triggerCorvusAnswerAnimation(variant, options);
}

function showPerfectSplash({ score = 700, variant = 'ultimate', isPreview = false } = {}) {
  const splash = document.getElementById('perfect-splash');
  const eyebrow = document.getElementById('perfect-eyebrow');
  const pill = document.getElementById('perfect-pill');
  const title = document.getElementById('perfect-title');
  const mascot = document.getElementById('perfect-mascot');
  const stats = document.getElementById('perfect-stats');
  const quote = document.getElementById('perfect-quote');
  const btn = document.getElementById('btn-close-perfect');
  if (!splash) return;

  const isUltimate = variant === 'ultimate';
  splash.dataset.variant = isUltimate ? 'ultimate' : 'clean-sheet';

  if (eyebrow) {
    eyebrow.textContent = isUltimate ? '👑 ULTIMATE TELEMETRY 👑' : '🛡️ FLAWLESS ACCURACY 🛡️';
  }
  if (pill) {
    pill.textContent = isUltimate ? '7 / 7 PERFECT • 700 / 700' : '7 / 7 CLEAN SHEET';
  }
  if (title) {
    title.textContent = isUltimate ? 'ULTIMATE FLIGHT!' : 'CLEAN SHEET!';
  }
  if (mascot) mascot.innerHTML = renderCorvusSVG('champion', 172);
  if (stats) {
    const meters = (score * 10).toLocaleString();
    stats.textContent = `${score} / 700 PTS • ${meters}m • ${getOverallRank(score)}`;
  }
  if (quote) {
    quote.textContent = isUltimate
      ? '"Every single lie spotted inside the 15-second Perfect window! Truly legendary, scholar!"'
      : '"Every single lie spotted without a miss! Now chase all seven ⭐ stars for an Ultimate Flight!"';
  }
  if (btn) {
    btn.textContent = isPreview ? 'CLOSE PREVIEW' : 'CONTINUE TO REPORT →';
  }

  splash.classList.remove('hidden');
  startConfettiShower(isUltimate ? 5200 : 3800);
  if (isUltimate) SoundFX.perfectFlight();
  else SoundFX.cleanSheet();
}

function hidePerfectSplash() {
  const splash = document.getElementById('perfect-splash');
  if (splash) splash.classList.add('hidden');
  stopConfettiShower();
}

function ensureCelebrationTestStage() {
  if (elGame.classList.contains('hidden')) {
    showView('game');
    if (!game.questions.length) {
      document.getElementById('play-cat-pill').textContent = '🧪 Celebration Preview';
      const diffEl = document.getElementById('play-diff-pill');
      if (diffEl) {
        diffEl.textContent = 'HARD';
        diffEl.classList.remove('hidden');
      }
      document.getElementById('play-source-pill').textContent = 'TEST MODE';
      document.getElementById('play-q-num').textContent = 'PREVIEW';
      document.getElementById('play-mascot').innerHTML = renderCorvusSVG('soaring', 68);
      document.getElementById('play-corvus-msg').textContent =
        'Use the Celebration Tester panel (bottom-left) to replay each event with sound!';
      document.getElementById('statements-list').innerHTML =
        `<div class="stmt-btn" style="cursor:default; opacity:0.85;"><span class="stmt-key">★</span><span class="stmt-text">Preview stage active — trigger Correct, Wrong, 3-in-a-Row, Hard Question, Combo, or 7/7 Perfect Splash anytime without affecting saved scores.</span></div>`;
      document.getElementById('feedback-box').classList.add('hidden');
      updateAltitudeUI(Math.max(game.score, 320));
    }
  }
}

function toggleTestPanel(forceState = null) {
  const panel = document.getElementById('test-celebration-panel');
  if (!panel) return;
  const shouldShow = forceState === null ? panel.classList.contains('hidden') : Boolean(forceState);
  panel.classList.toggle('hidden', !shouldShow);
}

function buildSampleSummaryRecord(opts = {}) {
  const SAMPLE_QUESTIONS = [
    {
      lieText: 'Sound waves travel faster through a vacuum than through steel.',
      explanation: 'Sound is a mechanical wave that requires a medium; it cannot travel through a vacuum at all.'
    },
    {
      lieText: 'Lightning never strikes the same tall building twice in a year.',
      explanation: 'Tall structures like the Empire State Building are struck dozens of times every year.'
    },
    {
      lieText: 'Water always boils at 100°C regardless of atmospheric pressure.',
      explanation: 'Boiling point drops with lower pressure, so water boils well below 100°C at high altitude.'
    },
    {
      lieText: 'A compass needle points directly to Earth’s geographic North Pole.',
      explanation: 'Compasses align with Earth’s magnetic field, which is offset from the geographic pole.'
    },
    {
      lieText: 'Glass is a slow-flowing liquid that makes old windows thicker at the bottom.',
      explanation: 'Glass is an amorphous solid; uneven thickness comes from historical glassmaking methods.'
    },
    {
      lieText: 'Astronauts float in orbit because Earth has no gravity at that altitude.',
      explanation: 'Orbiting astronauts are in continuous free fall under strong gravity (about 90% of surface gravity).'
    },
    {
      lieText: 'Heat rises by conduction alone, without any movement of fluid.',
      explanation: 'Rising warm air and water are driven by convection, not conduction.'
    }
  ];

  const PRESETS = {
    mixed: [6.5, 17.8, 22.4, 29.0, 36.2, null, 42.1],       // 6/7, showcases ⭐ + all 6 other tiers
    history: [4.2, 12.1, 17.6, 21.5, 27.8, 34.4, null],    // 6/7, 2 ⭐ Perfect answers
    'clean-sheet': [9.4, 18.2, 23.0, 12.8, 28.5, 19.6, 33.4], // 7/7 Clean Sheet (mixed speeds)
    ultimate: [4.2, 8.5, 11.1, 6.7, 13.8, 9.2, 14.9],      // 7/7 Ultimate Flight (all ⭐, 700/700)
    perfect: [4.2, 8.5, 11.1, 6.7, 13.8, 9.2, 14.9],       // Alias for ultimate
    high: [6.0, 10.5, 14.2, 18.8, 13.4, 21.0, 7.1],        // 7/7, 5 ⭐ + 2 fast
    low: [28.0, null, null, 37.5, null, null, null]        // 2/7, ~97 pts
  };

  const presetName = typeof opts.preset === 'string' && PRESETS[opts.preset.toLowerCase()]
    ? opts.preset.toLowerCase()
    : 'mixed';

  let results;
  const hasExplicitScore = opts.score !== undefined && opts.score !== null && opts.score !== '';
  const parsedScore = hasExplicitScore ? Number(opts.score) : NaN;
  if (Number.isFinite(parsedScore)) {
    let remaining = Math.max(0, Math.min(700, Math.round(parsedScore)));
    results = SAMPLE_QUESTIONS.map((q, i) => {
      const pts = Math.min(100, remaining);
      remaining -= pts;
      const correct = pts > 0;
      const isPerfect = correct && pts === 100;
      const decayWindow = Math.max(1, TOTAL_TIME - PERFECT_WINDOW);
      const timeUsed = !correct
        ? 18.4
        : (isPerfect
          ? 8.5
          : Number((PERFECT_WINDOW + decayWindow * (1 - Math.max(0, pts - 20) / 80)).toFixed(1)));
      const tier = getTier(correct ? pts : 0);
      return {
        qIndex: i,
        correct,
        isPerfect,
        pts,
        timeUsed,
        tierName: tier.name,
        emoji: tier.emoji,
        color: tier.color,
        lieText: q.lieText,
        explanation: q.explanation
      };
    });
  } else {
    results = SAMPLE_QUESTIONS.map((q, i) => {
      const timeVal = PRESETS[presetName][i];
      const correct = timeVal !== null;
      const timeUsed = correct ? timeVal : 18.2;
      const isPerfect = correct && isPerfectAnswer(TOTAL_TIME - timeUsed);
      const pts = correct ? calcPoints(TOTAL_TIME - timeUsed) : 0;
      const tier = getTier(pts);
      return {
        qIndex: i,
        correct,
        isPerfect,
        pts,
        timeUsed,
        tierName: tier.name,
        emoji: tier.emoji,
        color: tier.color,
        lieText: q.lieText,
        explanation: q.explanation
      };
    });
  }

  const totalScore = results.reduce((sum, r) => sum + r.pts, 0);
  const requestedCat = typeof opts.catId === 'string' && opts.catId.trim() ? opts.catId.trim() : 'physics';
  const catId = CATEGORIES.some(c => c.id === requestedCat) ? requestedCat : (CATEGORIES[0]?.id || 'physics');
  const isPractice = String(opts.mode || 'daily').toLowerCase() === 'endless';

  return {
    catId,
    date: getTodayKey(),
    score: totalScore,
    isPractice,
    challengeId: null,
    challengeTitle: null,
    results
  };
}

function buildMockStatsData() {
  const identity = getOrCreateClientIdentity();
  const today = getTodayKey();
  return {
    ok: true,
    generatedAt: new Date().toISOString(),
    user: {
      userId: identity.userId,
      username: identity.username || 'Starlight Raven #42',
      location: { country: 'US', region: 'California', city: 'San Francisco' },
      totalFlights: 18,
      dailyFlights: 11,
      endlessFlights: 7,
      totalScore: 10840,
      totalPossibleScore: 12600,
      totalCorrect: 114,
      totalQuestions: 126,
      accuracyPct: 90.5,
      avgScore: 602,
      bestFlightScore: 700,
      perfectFlights: 6,
      perfectAnswers: 68,
      cleanSheetFlights: 6,
      ultimateFlights: 2,
      percentiles: {
        totalScore: 88,
        totalFlights: 76,
        accuracyPct: 94,
        bestFlightScore: 100,
        perfectAnswers: 91,
        cleanSheetFlights: 84,
        ultimateFlights: 100,
        populationSize: 42
      }
    },
    userCategories: [
      { categoryId: 'physics', flightsCount: 6, dailyFlights: 4, endlessFlights: 2, totalScore: 3790, avgScore: 632, bestScore: 700, accuracyPct: 95.2, perfectAnswers: 27, cleanSheetFlights: 3, ultimateFlights: 1, standingPercentile: 95, standingPopulation: 28 },
      { categoryId: 'history', flightsCount: 5, dailyFlights: 3, endlessFlights: 2, totalScore: 3010, avgScore: 602, bestScore: 700, accuracyPct: 88.6, perfectAnswers: 19, cleanSheetFlights: 2, ultimateFlights: 1, standingPercentile: 72, standingPopulation: 24 },
      { categoryId: 'aviation', flightsCount: 4, dailyFlights: 2, endlessFlights: 2, totalScore: 2290, avgScore: 573, bestScore: 660, accuracyPct: 85.7, perfectAnswers: 13, cleanSheetFlights: 1, ultimateFlights: 0, standingPercentile: 58, standingPopulation: 19 },
      { categoryId: 'space', flightsCount: 3, dailyFlights: 2, endlessFlights: 1, totalScore: 1750, avgScore: 583, bestScore: 645, accuracyPct: 90.5, perfectAnswers: 9, cleanSheetFlights: 0, ultimateFlights: 0, standingPercentile: 100, standingPopulation: 22 }
    ],
    userHeatmap: [
      { date: today, categoryId: 'physics', flightsCount: 1, dailyFlights: 1, endlessFlights: 0, bestScore: 700, accuracyPct: 100.0 },
      { date: today, categoryId: 'history', flightsCount: 2, dailyFlights: 1, endlessFlights: 1, bestScore: 654, accuracyPct: 92.9 }
    ],
    global: {
      totalFlights: 412,
      dailyFlights: 268,
      endlessFlights: 144,
      uniqueUsers: 42,
      totalScore: 214650,
      avgScore: 521,
      accuracyPct: 79.4,
      perfectFlights: 74,
      perfectAnswers: 1128,
      cleanSheetFlights: 71,
      ultimateFlights: 9,
      categories: [
        { categoryId: 'physics', flightsCount: 98, dailyFlights: 64, endlessFlights: 34, avgScore: 548, bestScore: 700, accuracyPct: 81.2, perfectAnswers: 312, cleanSheetFlights: 21, ultimateFlights: 4 },
        { categoryId: 'history', flightsCount: 84, dailyFlights: 55, endlessFlights: 29, avgScore: 516, bestScore: 700, accuracyPct: 78.9, perfectAnswers: 228, cleanSheetFlights: 16, ultimateFlights: 2 },
        { categoryId: 'aviation', flightsCount: 72, dailyFlights: 46, endlessFlights: 26, avgScore: 503, bestScore: 695, accuracyPct: 77.4, perfectAnswers: 194, cleanSheetFlights: 12, ultimateFlights: 1 },
        { categoryId: 'space', flightsCount: 65, dailyFlights: 43, endlessFlights: 22, avgScore: 534, bestScore: 700, accuracyPct: 80.6, perfectAnswers: 189, cleanSheetFlights: 11, ultimateFlights: 2 }
      ],
      dailySets: [
        { challengeId: `utc-${today}-physics`, playedDateUtc: today, categoryId: 'physics', flightsCount: 18, avgScore: 562, bestScore: 700, accuracyPct: 84.1, perfectAnswers: 64, cleanSheetFlights: 5, ultimateFlights: 1 },
        { challengeId: `utc-${today}-history`, playedDateUtc: today, categoryId: 'history', flightsCount: 14, avgScore: 524, bestScore: 688, accuracyPct: 79.6, perfectAnswers: 41, cleanSheetFlights: 3, ultimateFlights: 0 }
      ]
    }
  };
}

const corvusTest = {
  correct: () => {
    SoundFX.unlock();
    hidePerfectSplash();
    clearCelebrationTimers();
    ensureCelebrationTestStage();
    const msgEl = document.getElementById('play-corvus-msg');
    if (msgEl) msgEl.textContent = pickQuote('soaring');
    SoundFX.correct(true);
    triggerCorvusAnswerAnimation('correct', { playSound: false });
  },
  perfectAnswer: () => {
    SoundFX.unlock();
    hidePerfectSplash();
    clearCelebrationTimers();
    ensureCelebrationTestStage();
    const msgEl = document.getElementById('play-corvus-msg');
    if (msgEl) msgEl.textContent = '⭐ Lightning fast! Full 100 points inside 15 seconds!';
    triggerCorvusAnswerAnimation('perfect');
  },
  beep: () => {
    SoundFX.unlock();
    ensureCelebrationTestStage();
    SoundFX.perfectWindowEnd();
    const chip = document.getElementById('timer-perfect-chip');
    const readout = document.getElementById('timer-readout');
    const fill = document.getElementById('timer-fill');
    if (chip) chip.classList.add('ended');
    if (readout) {
      readout.textContent = '29.9s';
      readout.classList.remove('perfect', 'danger', 'warn');
    }
    if (fill) {
      fill.style.width = '66.4%';
      fill.classList.remove('perfect', 'danger', 'warn');
    }
    showToast('15s Perfect window ended — decay started!');
  },
  wrong: () => {
    SoundFX.unlock();
    hidePerfectSplash();
    clearCelebrationTimers();
    ensureCelebrationTestStage();
    const msgEl = document.getElementById('play-corvus-msg');
    if (msgEl) msgEl.textContent = pickQuote('ruffled');
    SoundFX.wrong();
    triggerCorvusAnswerAnimation('wrong', { playSound: false });
  },
  streak: (count = 3) => {
    SoundFX.unlock();
    hidePerfectSplash();
    clearCelebrationTimers();
    ensureCelebrationTestStage();
    triggerAltitudeCelebration('streak', { count });
  },
  hard: () => {
    SoundFX.unlock();
    hidePerfectSplash();
    clearCelebrationTimers();
    ensureCelebrationTestStage();
    triggerAltitudeCelebration('hard');
  },
  combo: (count = 3) => {
    SoundFX.unlock();
    hidePerfectSplash();
    clearCelebrationTimers();
    ensureCelebrationTestStage();
    triggerAltitudeCelebration('perfect');
    const q1 = setTimeout(() => triggerAltitudeCelebration('streak', { count }), 1250);
    const q2 = setTimeout(() => triggerAltitudeCelebration('hard'), 2600);
    celebrationTimers.push(q1, q2);
  },
  cleanSheet: (score = 628) => {
    SoundFX.unlock();
    clearCelebrationTimers();
    showPerfectSplash({ score, variant: 'clean-sheet', isPreview: true });
  },
  ultimate: (score = 700) => {
    SoundFX.unlock();
    clearCelebrationTimers();
    showPerfectSplash({ score, variant: 'ultimate', isPreview: true });
  },
  perfect: (score = 700) => {
    SoundFX.unlock();
    clearCelebrationTimers();
    showPerfectSplash({ score, variant: 'ultimate', isPreview: true });
  },
  stats: () => {
    hidePerfectSplash();
    clearCelebrationTimers();
    const identity = getOrCreateClientIdentity();
    showView('stats');
    renderStatsView(buildMockStatsData(), identity);
    const syncEl = document.getElementById('stats-sync-status');
    if (syncEl) syncEl.textContent = 'Preview mode — sample data (no cloud writes)';
  },
  updateBanner: (shortSha = 'abc1234') => {
    showUpdateBanner({ shortSha });
  },
  poke: (phrase = null) => {
    SoundFX.unlock();
    hidePerfectSplash();
    clearCelebrationTimers();
    if (elHub.classList.contains('hidden')) renderHub();
    triggerHubPoke(phrase);
  },
  summary: (presetOrOpts = 'mixed') => {
    hidePerfectSplash();
    clearCelebrationTimers();
    const opts = typeof presetOrOpts === 'object' && presetOrOpts !== null
      ? presetOrOpts
      : { preset: presetOrOpts };
    const rec = buildSampleSummaryRecord(opts);
    renderSummary(rec);
    if (opts.openLog) {
      const log = document.getElementById('summary-log');
      const btn = document.getElementById('btn-toggle-log');
      if (log && btn) {
        log.classList.remove('hidden');
        btn.textContent = '▲ HIDE FLIGHT LOG';
      }
    }
    return rec;
  },
  panel: (show = null) => {
    toggleTestPanel(show);
  },
  close: () => {
    clearCelebrationTimers();
    clearCorvusAnimState();
    hidePerfectSplash();
    const popup = document.getElementById('celebration-popup');
    if (popup) popup.classList.add('hidden');
    const markerEl = document.getElementById('alt-raven-marker');
    if (markerEl) {
      markerEl.innerHTML = renderCorvusSVG(game.score > 0 ? 'soaring' : 'idle', 42);
    }
    const playEl = document.getElementById('play-mascot');
    if (playEl) {
      playEl.innerHTML = renderCorvusSVG('thinking', 68);
    }
  }
};
window.corvusTest = corvusTest;

/* =========================================================================
   6. VIEW RENDERING
   ========================================================================= */
const elHub = document.getElementById('view-hub');
const elGame = document.getElementById('view-game');
const elSummary = document.getElementById('view-summary');
const elStats = document.getElementById('view-stats');

function mountStatsPanels(view) {
  const panels = document.getElementById('shared-stats-panels');
  if (!panels) return;
  const target = view === 'summary'
    ? document.getElementById('summary-stats-slot')
    : document.getElementById('stats-panels-slot');
  if (target && panels.parentElement !== target) {
    target.appendChild(panels);
  }
}

function showView(view) {
  elHub.classList.toggle('hidden', view !== 'hub');
  elGame.classList.toggle('hidden', view !== 'game');
  elSummary.classList.toggle('hidden', view !== 'summary');
  if (elStats) elStats.classList.toggle('hidden', view !== 'stats');
  if (view === 'summary' || view === 'stats') {
    mountStatsPanels(view);
  }
  if (view === 'hub') {
    updateCountdown();
  }
  if (view !== 'stats') {
    stopStatsCooldownTimer();
  }
  if (view !== 'game' && game.rafId) {
    cancelAnimationFrame(game.rafId);
    game.rafId = null;
  }
  if (view !== 'game') {
    clearCelebrationTimers();
  }
  if (view !== 'hub') {
    hideHubPokeBubble();
  }
  if ((view === 'hub' || view === 'stats') && autoUpdater) {
    autoUpdater.maybeApplyPendingOnSafeBoundary();
  }
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

function formatCloudCategoryLabel(categoryId) {
  if (categoryId === 'mixed') return 'Mixed Challenge';
  if (categoryId === 'custom') return 'Custom Forged';
  const cat = CATEGORIES.find(c => c.id === categoryId);
  return cat ? `${cat.icon} ${cat.name}` : String(categoryId || 'Unknown');
}

function formatCloudLocation(loc) {
  if (!loc || typeof loc !== 'object') return 'Location pending first flight';
  const parts = [loc.city, loc.region, loc.country]
    .map(v => (typeof v === 'string' ? v.trim() : ''))
    .filter(Boolean);
  return parts.length ? parts.join(', ') : 'Location pending first flight';
}

function formatSyncTimestamp(isoStr) {
  if (!isoStr) return '';
  try {
    const d = new Date(isoStr);
    if (Number.isNaN(d.getTime())) return '';
    return d.toLocaleString(undefined, {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: 'numeric',
      minute: '2-digit',
      second: '2-digit',
      timeZoneName: 'short'
    });
  } catch {
    return '';
  }
}

function createTableCell(text, className = '') {
  const td = document.createElement('td');
  if (className) td.className = className;
  td.textContent = String(text);
  return td;
}

function getPercentileToneClass(pct) {
  const rounded = Math.round(Number(pct));
  if (rounded >= 100) return 'pct-best';
  if (rounded >= 75) return 'pct-high';
  if (rounded >= 50) return 'pct-mid';
  if (rounded > 0) return 'pct-low';
  return 'pct-last';
}

function formatPercentileText(pct, populationSize) {
  if (pct !== null && pct !== undefined && Number.isFinite(Number(pct))) {
    const rounded = Math.round(Number(pct));
    if (rounded >= 100) return 'BEST IN THE WORLD!';
    if (rounded <= 0) return 'Last place';
    if (rounded >= 50) return `Top ${Math.max(1, 100 - rounded)}%`;
    return `Bottom ${rounded}%`;
  }
  if (Number(populationSize) === 1) return 'Only pilot';
  return '';
}

function applyKpiPercentile(elId, pct, populationSize) {
  const el = document.getElementById(elId);
  if (!el) return;
  const text = formatPercentileText(pct, populationSize);
  el.classList.remove('pct-best', 'pct-high', 'pct-mid', 'pct-low', 'pct-last', 'pct-solo');
  if (!text) {
    el.textContent = '';
    el.classList.add('hidden');
    return;
  }
  el.textContent = text;
  el.classList.add(pct !== null && pct !== undefined && Number.isFinite(Number(pct))
    ? getPercentileToneClass(Number(pct))
    : 'pct-solo');
  el.classList.remove('hidden');
}

function renderStatsView(statsData, identity) {
  const user = (statsData && typeof statsData.user === 'object' && statsData.user) ? statsData.user : {};
  const userCategories = Array.isArray(statsData?.userCategories) ? statsData.userCategories : [];
  const userHeatmap = Array.isArray(statsData?.userHeatmap) ? statsData.userHeatmap : [];
  const global = (statsData && typeof statsData.global === 'object' && statsData.global) ? statsData.global : {};
  const globalCats = Array.isArray(global.categories) ? global.categories : [];
  const pct = (user.percentiles && typeof user.percentiles === 'object') ? user.percentiles : {};
  const pctPop = Number(user.totalFlights) > 0 ? Number(pct.populationSize || 0) : 0;

  const usernameEl = document.getElementById('stats-username');
  if (usernameEl) usernameEl.textContent = user.username || identity.username || 'Pilot';

  const locEl = document.getElementById('stats-location');
  if (locEl) locEl.textContent = formatCloudLocation(user.location);

  const pScore = document.getElementById('stats-p-score');
  const pFlights = document.getElementById('stats-p-flights');
  const pAcc = document.getElementById('stats-p-accuracy');
  const pBest = document.getElementById('stats-p-best');
  const pPerfect = document.getElementById('stats-p-perfect');
  const pCleanSheet = document.getElementById('stats-p-cleansheet');
  const pUltimate = document.getElementById('stats-p-ultimate');
  const pCleanSheetVal = user.cleanSheetFlights !== undefined ? Number(user.cleanSheetFlights) : Number(user.perfectFlights);
  if (pScore) pScore.textContent = (Number(user.totalScore) || 0).toLocaleString();
  if (pFlights) pFlights.textContent = (Number(user.totalFlights) || 0).toLocaleString();
  if (pAcc) pAcc.textContent = `${(Number(user.accuracyPct) || 0).toFixed(1)}%`;
  if (pBest) pBest.textContent = `${(Number(user.bestFlightScore) || 0).toLocaleString()}`;
  if (pPerfect) pPerfect.textContent = (Number(user.perfectAnswers) || 0).toLocaleString();
  if (pCleanSheet) pCleanSheet.textContent = (pCleanSheetVal || 0).toLocaleString();
  if (pUltimate) pUltimate.textContent = (Number(user.ultimateFlights) || 0).toLocaleString();

  applyKpiPercentile('stats-p-score-pct', pctPop > 0 ? pct.totalScore : null, pctPop);
  applyKpiPercentile('stats-p-flights-pct', pctPop > 0 ? pct.totalFlights : null, pctPop);
  applyKpiPercentile('stats-p-accuracy-pct', pctPop > 0 ? pct.accuracyPct : null, pctPop);
  applyKpiPercentile('stats-p-best-pct', pctPop > 0 ? pct.bestFlightScore : null, pctPop);
  applyKpiPercentile('stats-p-perfect-pct', pctPop > 0 ? pct.perfectAnswers : null, pctPop);
  applyKpiPercentile('stats-p-cleansheet-pct', pctPop > 0 ? pct.cleanSheetFlights : null, pctPop);
  applyKpiPercentile('stats-p-ultimate-pct', pctPop > 0 ? pct.ultimateFlights : null, pctPop);

  const pBody = document.getElementById('stats-personal-cats-body');
  if (pBody) {
    pBody.replaceChildren();
    if (!userCategories.length) {
      const tr = document.createElement('tr');
      const td = document.createElement('td');
      td.colSpan = 10;
      td.className = 'stats-empty-cell';
      td.textContent = 'Complete a flight to record your category statistics.';
      tr.appendChild(td);
      pBody.appendChild(tr);
    } else {
      userCategories.forEach(row => {
        const tr = document.createElement('tr');
        const totalF = Number(row.flightsCount) || 0;
        const dailyF = Number(row.dailyFlights) || 0;
        const endlessF = Number(row.endlessFlights) || 0;
        const cleanVal = row.cleanSheetFlights !== undefined ? Number(row.cleanSheetFlights) : Number(row.perfectFlights);
        tr.appendChild(createTableCell(formatCloudCategoryLabel(row.categoryId)));
        tr.appendChild(createTableCell(`${totalF.toLocaleString()} (${dailyF}/${endlessF})`, 'num'));
        tr.appendChild(createTableCell((Number(row.totalScore) || 0).toLocaleString(), 'num'));
        tr.appendChild(createTableCell(Math.round(Number(row.avgScore) || 0).toLocaleString(), 'num'));
        tr.appendChild(createTableCell((Number(row.bestScore) || 0).toLocaleString(), 'num'));
        tr.appendChild(createTableCell(`${(Number(row.accuracyPct) || 0).toFixed(1)}%`, 'num'));
        tr.appendChild(createTableCell((Number(row.perfectAnswers) || 0).toLocaleString(), 'num col-star'));
        tr.appendChild(createTableCell((cleanVal || 0).toLocaleString(), 'num col-cs'));
        tr.appendChild(createTableCell((Number(row.ultimateFlights) || 0).toLocaleString(), 'num col-uf'));

        const standingTd = document.createElement('td');
        standingTd.className = 'num';
        const standingText = formatPercentileText(row.standingPercentile, row.standingPopulation);
        if (standingText) {
          const badge = document.createElement('span');
          const hasNum = row.standingPercentile !== null && row.standingPercentile !== undefined && Number.isFinite(Number(row.standingPercentile));
          badge.className = `stats-pct-inline ${hasNum ? getPercentileToneClass(Number(row.standingPercentile)) : 'pct-solo'}`;
          badge.textContent = standingText;
          standingTd.appendChild(badge);
        } else {
          standingTd.textContent = '—';
        }
        tr.appendChild(standingTd);

        pBody.appendChild(tr);
      });
    }
  }

  const activityEl = document.getElementById('stats-recent-activity');
  if (activityEl) {
    activityEl.replaceChildren();
    if (!userHeatmap.length) {
      const note = document.createElement('div');
      note.className = 'stats-empty-note';
      note.textContent = 'No recent cloud flight activity recorded yet.';
      activityEl.appendChild(note);
    } else {
      const sorted = [...userHeatmap]
        .sort((a, b) => String(b.date || '').localeCompare(String(a.date || '')))
        .slice(0, 14);
      sorted.forEach(entry => {
        const card = document.createElement('div');
        card.className = 'stats-activity-item';

        const dateLine = document.createElement('div');
        dateLine.className = 'stats-activity-date';
        dateLine.textContent = `${entry.date || ''} • ${formatCloudCategoryLabel(entry.categoryId)}`;

        const metaLine = document.createElement('div');
        metaLine.className = 'stats-activity-meta';
        const flights = Number(entry.flightsCount) || 0;
        const dailyF = Number(entry.dailyFlights) || 0;
        const endlessF = Number(entry.endlessFlights) || 0;
        const splitTag = (dailyF || endlessF) ? ` (${dailyF}D/${endlessF}E)` : '';
        const best = Number(entry.bestScore) || 0;
        const acc = (Number(entry.accuracyPct) || 0).toFixed(1);
        metaLine.textContent = `${flights} flight${flights === 1 ? '' : 's'}${splitTag} • Best ${best} • ${acc}%`;

        card.appendChild(dateLine);
        card.appendChild(metaLine);
        activityEl.appendChild(card);
      });
    }
  }

  const gFlights = document.getElementById('stats-g-flights');
  const gUsers = document.getElementById('stats-g-users');
  const gAvg = document.getElementById('stats-g-avg');
  const gAcc = document.getElementById('stats-g-accuracy');
  const gPerfect = document.getElementById('stats-g-perfect');
  const gCleanSheet = document.getElementById('stats-g-cleansheet');
  const gUltimate = document.getElementById('stats-g-ultimate');
  const gCleanVal = global.cleanSheetFlights !== undefined ? Number(global.cleanSheetFlights) : Number(global.perfectFlights);
  if (gFlights) gFlights.textContent = (Number(global.totalFlights) || 0).toLocaleString();
  if (gUsers) gUsers.textContent = (Number(global.uniqueUsers) || 0).toLocaleString();
  if (gAvg) gAvg.textContent = Math.round(Number(global.avgScore) || 0).toLocaleString();
  if (gAcc) gAcc.textContent = `${(Number(global.accuracyPct) || 0).toFixed(1)}%`;
  if (gPerfect) gPerfect.textContent = (Number(global.perfectAnswers) || 0).toLocaleString();
  if (gCleanSheet) gCleanSheet.textContent = (gCleanVal || 0).toLocaleString();
  if (gUltimate) gUltimate.textContent = (Number(global.ultimateFlights) || 0).toLocaleString();

  const gBody = document.getElementById('stats-global-cats-body');
  if (gBody) {
    gBody.replaceChildren();
    if (!globalCats.length) {
      const tr = document.createElement('tr');
      const td = document.createElement('td');
      td.colSpan = 8;
      td.className = 'stats-empty-cell';
      td.textContent = 'No global category statistics recorded yet.';
      tr.appendChild(td);
      gBody.appendChild(tr);
    } else {
      globalCats.forEach(row => {
        const tr = document.createElement('tr');
        const totalF = Number(row.flightsCount) || 0;
        const dailyF = Number(row.dailyFlights) || 0;
        const endlessF = Number(row.endlessFlights) || 0;
        const cleanVal = row.cleanSheetFlights !== undefined ? Number(row.cleanSheetFlights) : Number(row.perfectFlights);
        tr.appendChild(createTableCell(formatCloudCategoryLabel(row.categoryId)));
        tr.appendChild(createTableCell(`${totalF.toLocaleString()} (${dailyF}/${endlessF})`, 'num'));
        tr.appendChild(createTableCell(Math.round(Number(row.avgScore) || 0).toLocaleString(), 'num'));
        tr.appendChild(createTableCell((Number(row.bestScore) || 0).toLocaleString(), 'num'));
        tr.appendChild(createTableCell(`${(Number(row.accuracyPct) || 0).toFixed(1)}%`, 'num'));
        tr.appendChild(createTableCell((Number(row.perfectAnswers) || 0).toLocaleString(), 'num col-star'));
        tr.appendChild(createTableCell((cleanVal || 0).toLocaleString(), 'num col-cs'));
        tr.appendChild(createTableCell((Number(row.ultimateFlights) || 0).toLocaleString(), 'num col-uf'));
        gBody.appendChild(tr);
      });
    }
  }

  const globalDailySets = Array.isArray(global.dailySets) ? global.dailySets : [];
  const dsBody = document.getElementById('stats-global-daily-sets-body');
  if (dsBody) {
    dsBody.replaceChildren();
    if (!globalDailySets.length) {
      const tr = document.createElement('tr');
      const td = document.createElement('td');
      td.colSpan = 9;
      td.className = 'stats-empty-cell';
      td.textContent = 'No fixed daily question sets recorded yet.';
      tr.appendChild(td);
      dsBody.appendChild(tr);
    } else {
      globalDailySets.forEach(row => {
        const tr = document.createElement('tr');
        const cleanVal = row.cleanSheetFlights !== undefined ? Number(row.cleanSheetFlights) : Number(row.perfectFlights);
        tr.appendChild(createTableCell(row.challengeId || `${row.playedDateUtc || ''}-${row.categoryId || ''}`));
        tr.appendChild(createTableCell(formatCloudCategoryLabel(row.categoryId)));
        tr.appendChild(createTableCell((Number(row.flightsCount) || 0).toLocaleString(), 'num'));
        tr.appendChild(createTableCell(Math.round(Number(row.avgScore) || 0).toLocaleString(), 'num'));
        tr.appendChild(createTableCell((Number(row.bestScore) || 0).toLocaleString(), 'num'));
        tr.appendChild(createTableCell(`${(Number(row.accuracyPct) || 0).toFixed(1)}%`, 'num'));
        tr.appendChild(createTableCell((Number(row.perfectAnswers) || 0).toLocaleString(), 'num col-star'));
        tr.appendChild(createTableCell((cleanVal || 0).toLocaleString(), 'num col-cs'));
        tr.appendChild(createTableCell((Number(row.ultimateFlights) || 0).toLocaleString(), 'num col-uf'));
        dsBody.appendChild(tr);
      });
    }
  }
}

let statsCooldownTimer = null;

function stopStatsCooldownTimer() {
  if (statsCooldownTimer) {
    clearInterval(statsCooldownTimer);
    statsCooldownTimer = null;
  }
}

function updateStatsRefreshCooldownUI(identity) {
  stopStatsCooldownTimer();
  const refreshBtn = document.getElementById('btn-stats-refresh');
  if (!refreshBtn || !identity || !identity.userId) return;

  const paint = () => {
    const remMs = getStatsRefreshCooldownRemainingMs(identity.userId, Date.now(), STATS_REFRESH_COOLDOWN_MS);
    if (remMs > 0) {
      const secs = Math.ceil(remMs / 1000);
      refreshBtn.disabled = true;
      refreshBtn.textContent = `↻ REFRESH (${secs}s)`;
      return true;
    }
    refreshBtn.disabled = false;
    refreshBtn.textContent = '↻ REFRESH';
    stopStatsCooldownTimer();
    return false;
  };

  if (paint() && elStats && !elStats.classList.contains('hidden')) {
    statsCooldownTimer = setInterval(paint, 1000);
  }
}

async function syncCloudStatsPanels({
  forceRefresh = true,
  afterSubmitPromise = null,
  minIntervalMs = STATS_REFRESH_COOLDOWN_MS
} = {}) {
  const identity = getOrCreateClientIdentity();
  const syncEl = document.getElementById('stats-sync-status');
  const refreshBtn = document.getElementById('btn-stats-refresh');
  const cached = getCachedCloudStats(identity.userId);

  if (cached && cached.data) {
    renderStatsView(cached.data, identity);
  } else {
    renderStatsView(null, identity);
  }

  const effectiveMinInterval = afterSubmitPromise ? 0 : minIntervalMs;
  const preRemainingMs = (forceRefresh && effectiveMinInterval > 0)
    ? getStatsRefreshCooldownRemainingMs(identity.userId, Date.now(), effectiveMinInterval)
    : 0;

  if (syncEl) {
    syncEl.textContent = preRemainingMs > 0
      ? 'Showing recent cloud stats...'
      : (forceRefresh ? 'Refreshing from cloud...' : 'Loading statistics...');
  }
  if (refreshBtn) refreshBtn.disabled = true;

  try {
    if (afterSubmitPromise) {
      await afterSubmitPromise.catch(() => {});
    }
    const res = await fetchCloudStats({ forceRefresh, minIntervalMs: effectiveMinInterval });
    if (res && res.ok) {
      renderStatsView(res, identity);
      const ts = formatSyncTimestamp(res.fetchedAt);
      if (syncEl) {
        if (res.cooldownActive) {
          const secs = Math.max(1, Math.ceil((res.retryAfterMs || 0) / 1000));
          syncEl.textContent = `Synced recently (${ts || 'just now'}) — next refresh in ${secs}s`;
        } else {
          syncEl.textContent = res.fromCache
            ? `Cached (${ts || 'local'}) — click Refresh for latest`
            : `Synced from cloud (${ts || 'just now'})`;
        }
      }
    } else if (res && res.fallback && res.fallback.data) {
      renderStatsView(res.fallback.data, identity);
      if (syncEl) {
        syncEl.textContent = `Could not reach cloud (${res.error || 'offline'}) — showing cached data`;
      }
    } else {
      if (syncEl) {
        syncEl.textContent = res?.skipped
          ? 'Cloud statistics are disabled in test mode.'
          : `Cloud statistics unavailable (${res?.error || 'offline'}).`;
      }
    }
  } finally {
    updateStatsRefreshCooldownUI(identity);
  }
}

async function openStatsView({ forceRefresh = true } = {}) {
  showView('stats');
  return syncCloudStatsPanels({ forceRefresh, minIntervalMs: STATS_REFRESH_COOLDOWN_MS });
}

function renderHub() {
  showView('hub');
  const store = loadStorage();
  const today = getTodayKey();
  const todayData = store.days?.[today] || {};

  const hubMascotEl = document.getElementById('hub-mascot');
  if (hubMascotEl) hubMascotEl.innerHTML = renderCorvusSVG('idle', 102);
  hideHubPokeBubble();
  document.getElementById('hub-puzzle-num').textContent = `#${String(getDailyPuzzleNumber()).padStart(3, '0')}`;
  document.getElementById('hub-streak').textContent = `${store.streak || 0} DAY${(store.streak || 0) === 1 ? '' : 'S'}`;

  let totalToday = 0;
  let completedCount = 0;
  Object.values(todayData).forEach(r => {
    totalToday += r.score || 0;
    completedCount++;
  });
  document.getElementById('hub-total-score').textContent = `${totalToday} PTS`;
  document.getElementById('hub-live-bank').textContent = `${getTotalLiveBankCount()} PUZZLES`;
  document.getElementById('hub-date-label').textContent = `${today} UTC • ${completedCount}/${CATEGORIES.length} COMPLETED`;

  const grid = document.getElementById('category-grid');
  grid.innerHTML = '';

  const SPECIAL_CHALLENGE_ORDER = ['flat-earth-science', 'globe-model-challenge'];
  const SPECIAL_CHALLENGE_IDS = new Set(SPECIAL_CHALLENGE_ORDER);
  const orderedCategories = [
    ...SPECIAL_CHALLENGE_ORDER
      .map(id => CATEGORIES.find(c => c.id === id))
      .filter(Boolean),
    ...CATEGORIES.filter(c => !SPECIAL_CHALLENGE_IDS.has(c.id))
  ];

  orderedCategories.forEach(cat => {
    const rec = todayData[cat.id];
    const isSpecial = SPECIAL_CHALLENGE_IDS.has(cat.id);
    const catCount = (liveBankByCat[cat.id] && liveBankByCat[cat.id].length)
      ? liveBankByCat[cat.id].length
      : getStarterCount(cat.id);
    const card = document.createElement('div');
    card.className = `cat-card ${isSpecial ? 'cat-card--special' : ''} ${rec ? 'completed' : ''}`.trim();

    const formattedDesc = isSpecial
      ? cat.desc.replace(/(Warning:.*)$/i, '<span class="cat-warn-inline">$1</span>')
      : cat.desc;

    const actionsHtml = rec ? `
      <div class="cat-score-bar">
        <span>${rec.score}/700 PTS</span>
        <span>${(rec.score * 10).toLocaleString()}m</span>
      </div>
      <div class="cat-actions">
        <button class="btn btn-secondary" data-action="report" data-cat="${cat.id}">FLIGHT LOG</button>
        <button class="btn btn-violet" data-action="practice" data-cat="${cat.id}">∞ ENDLESS</button>
      </div>
    ` : `
      <div class="cat-actions">
        <button class="btn ${isSpecial ? 'btn-gold' : 'btn-primary'}" data-action="daily" data-cat="${cat.id}">START ${isSpecial ? 'CHALLENGE' : 'DAILY FLIGHT'} →</button>
      </div>
    `;

    if (isSpecial) {
      card.innerHTML = `
        <div class="cat-special-main">
          <div class="cat-special-header">
            <span class="cat-special-label" aria-label="Special challenge">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" aria-hidden="true">
                <path d="M12 2L14.9 8.6L22 9.3L16.6 14L18.2 21L12 17.3L5.8 21L7.4 14L2 9.3L9.1 8.6L12 2Z" fill="currentColor" stroke="rgba(11,14,26,0.45)" stroke-width="1"/>
              </svg>
              <span>SPECIAL CHALLENGE</span>
            </span>
            <span class="cat-badge ${rec ? 'done' : 'pending'}">${rec ? '✓ COMPLETED' : 'DAILY FLIGHT AWAITS'}</span>
          </div>
          <div class="cat-special-body">
            <div class="cat-icon cat-icon--special">${cat.icon}</div>
            <div>
              <div class="cat-name cat-name--special">${cat.name}</div>
              <div class="cat-desc cat-desc--special">${formattedDesc}</div>
              <div class="cat-special-meta">
                <span class="cat-count-chip">📚 ${catCount} IN VAULT</span>
                <span class="cat-hard-chip">▲ ALL HARD</span>
              </div>
            </div>
          </div>
        </div>
        <div class="cat-special-side">
          ${actionsHtml}
        </div>
      `;
    } else {
      card.innerHTML = `
        <div>
          <div class="cat-top">
            <div class="cat-icon">${cat.icon}</div>
            <span class="cat-badge ${rec ? 'done' : 'pending'}">${rec ? '✓ COMPLETED' : 'DAILY FLIGHT AWAITS'}</span>
          </div>
          <div class="cat-name" style="margin-top:12px;">${cat.name}</div>
          <div class="cat-desc">${formattedDesc}</div>
          <span class="cat-count-chip">📚 ${catCount} IN VAULT</span>
        </div>
        ${actionsHtml}
      `;
    }
    grid.appendChild(card);
  });

  grid.querySelectorAll('button[data-action]').forEach(btn => {
    btn.addEventListener('click', () => {
      SoundFX.click();
      const action = btn.dataset.action;
      const cid = btn.dataset.cat;
      if (action === 'daily') startFlight(cid, false);
      else if (action === 'practice') startFlight(cid, true);
      else if (action === 'report') openSavedReport(cid);
    });
  });
}

function updateAltitudeUI(score) {
  const meters = score * 10;
  const pct = Math.min(100, Math.max(0, (score / 700) * 100));
  const trackEl = document.getElementById('alt-track');
  const markerEl = document.getElementById('alt-raven-marker');
  const trailEl = document.getElementById('alt-trail');
  const readoutEl = document.getElementById('alt-readout');
  const zoneEl = document.getElementById('alt-zone-label');

  if (readoutEl) readoutEl.textContent = `${meters.toLocaleString()}m`;
  if (zoneEl) zoneEl.textContent = getAltitudeZone(meters);

  const bottomPct = 10 + pct * 0.78;
  if (markerEl) {
    markerEl.style.bottom = `${bottomPct}%`;
    const animating = CORVUS_ANIM_CLASSES.some(cls => markerEl.classList.contains(cls));
    if (!animating) {
      markerEl.innerHTML = renderCorvusSVG(score > 0 ? 'soaring' : 'idle', 42);
    }
  }
  if (trailEl && trackEl) {
    trailEl.style.height = `calc(${bottomPct}% - 14px)`;
  }
}

function renderRoundDots() {
  const wrap = document.getElementById('round-dots');
  if (!wrap) return;
  wrap.innerHTML = '';
  for (let i = 0; i < 7; i++) {
    const dot = document.createElement('span');
    dot.className = 'r-dot';
    if (i < game.results.length) {
      dot.classList.add(game.results[i].correct ? 'hit' : 'miss');
    } else if (i === game.qIndex) {
      dot.classList.add('current');
    }
    wrap.appendChild(dot);
  }
}

function ensureGameSessionId() {
  if (!game.sessionId) {
    if (typeof crypto !== 'undefined' && typeof crypto.randomUUID === 'function') {
      game.sessionId = crypto.randomUUID().toLowerCase();
    } else {
      const bytes = new Uint8Array(16);
      if (typeof crypto !== 'undefined' && typeof crypto.getRandomValues === 'function') {
        crypto.getRandomValues(bytes);
      } else {
        for (let i = 0; i < 16; i++) bytes[i] = Math.floor(Math.random() * 256);
      }
      bytes[6] = (bytes[6] & 0x0f) | 0x40;
      bytes[8] = (bytes[8] & 0x3f) | 0x80;
      const hex = Array.from(bytes, b => b.toString(16).padStart(2, '0')).join('');
      game.sessionId = `${hex.slice(0, 8)}-${hex.slice(8, 12)}-${hex.slice(12, 16)}-${hex.slice(16, 20)}-${hex.slice(20, 32)}`;
    }
  }
  return game.sessionId;
}

function getCurrentFeedbackKey(q = null) {
  const activeQ = q || (game.questions && game.questions[game.qIndex]) || null;
  if (!activeQ) return '';
  const puzzleId = typeof activeQ.id === 'string' ? activeQ.id.trim() : '';
  if (puzzleId) return puzzleId;
  const statementsText = formatStatementsForFeedback(activeQ.statements);
  return `${game.catId || 'custom'}:${statementsText}`;
}

function syncReportQuestionButton(q = null) {
  const btn = document.getElementById('btn-report-question');
  if (!btn) return;
  const key = getCurrentFeedbackKey(q);
  const alreadyReported = Boolean(key) && hasReportedQuestionInSession(key);
  btn.disabled = alreadyReported;
  btn.classList.toggle('reported', alreadyReported);
  btn.textContent = alreadyReported ? 'Reported' : 'Report Low Quality Question';
  btn.title = alreadyReported
    ? 'Already reported in this session'
    : 'Flag this question set for quality review';
}

async function handleReportQuestionClick() {
  const btn = document.getElementById('btn-report-question');
  const q = game.questions && game.questions[game.qIndex];
  if (!btn || !q) return;

  const feedbackKey = getCurrentFeedbackKey(q);
  if (hasReportedQuestionInSession(feedbackKey)) {
    syncReportQuestionButton(q);
    return;
  }

  SoundFX.click();
  btn.disabled = true;
  btn.textContent = 'Reporting...';

  const letters = ['A', 'B', 'C'];
  const statementsText = formatStatementsForFeedback(q.statements);
  const lieLetter = Number.isInteger(q.lieIndex) && letters[q.lieIndex] ? letters[q.lieIndex] : null;
  const currentResult = game.results && game.results[game.qIndex] ? game.results[game.qIndex] : null;
  const answered = Boolean(currentResult);
  const wasCorrect = currentResult ? Boolean(currentResult.correct) : null;
  const selectedLetter = currentResult && Number.isInteger(currentResult.pickedIndex) && letters[currentResult.pickedIndex]
    ? letters[currentResult.pickedIndex]
    : null;

  const res = await submitQuestionFeedback({
    sessionId: ensureGameSessionId(),
    challengeId: game.challengeId || null,
    puzzleId: typeof q.id === 'string' && q.id.trim() ? q.id.trim() : null,
    categoryId: game.catId,
    mode: game.flightMode || (game.isPractice ? 'endless' : 'daily'),
    playedDateUtc: getTodayKey(),
    questionIndex: game.qIndex + 1,
    questionSource: q.source || 'Starter',
    difficulty: q.difficulty || null,
    statementsText,
    lieLetter,
    answered,
    wasCorrect,
    selectedLetter
  });

  if (res && (res.ok || res.duplicate)) {
    syncReportQuestionButton(q);
    showToast(res.duplicate ? 'Already reported this question.' : 'Thanks! Question reported for review.');
    trackEvent('question_reported', {
      category: game.catId,
      puzzle_id: q.id || 'unlisted',
      mode: game.flightMode
    });
  } else {
    btn.disabled = false;
    btn.classList.remove('reported');
    btn.textContent = 'Report Low Quality Question';
    showToast(res?.error ? `Report failed: ${res.error}` : 'Could not send report. Please try again.');
  }
}

async function startFlight(catId, isPractice, archiveQuestions = null, challengeMeta = null) {
  const cat = CATEGORIES.find(c => c.id === catId) || {
    id: catId,
    name: challengeMeta?.title || 'Mixed Challenge',
    icon: '🐦‍⬛'
  };
  let questionsToPlay = archiveQuestions;
  let activeChallengeId = challengeMeta?.id || null;
  let activeChallengeTitle = challengeMeta?.title || null;

  if (!questionsToPlay && !isPractice) {
    const today = getTodayKey();
    const dailyKey = `${today}__${catId}`;

    // 1. Highest priority: Curated fixed challenge set from data/challenges/
    const curated = await resolveChallenge({ date: today, categoryId: catId }).catch(() => null);
    if (curated) {
      questionsToPlay = formatPuzzlesToGameQuestions(curated.puzzles, curated.shuffleSeed);
      activeChallengeId = curated.id;
      activeChallengeTitle = curated.title;
      const flightEntry = {
        id: curated.id,
        date: today,
        catId,
        catName: cat.name,
        challengeId: curated.id,
        puzzleIds: curated.puzzleIds,
        questions: questionsToPlay
      };
      dailyFlightsArchive[dailyKey] = flightEntry;
    } else if (currentUser && db) {
      // 2. Optional Firestore shared daily archive
      try {
        const snap = await getDoc(doc(db, 'artifacts', appId, 'public', 'data', 'corvus_daily_flights', dailyKey));
        if (snap.exists() && snap.data().questionsJson) {
          questionsToPlay = JSON.parse(snap.data().questionsJson);
          activeChallengeId = snap.data().challengeId || dailyKey;
        }
      } catch {}
    }

    // 3. Deterministic UTC pick from the verified local repo bank (same 7 + real explanations for everyone)
    if (!questionsToPlay || !questionsToPlay.length) {
      questionsToPlay = pickQuestions(catId, false);
      activeChallengeId = `utc-${today}-${catId}`;
    }
  } else if (!questionsToPlay && isPractice) {
    // Endless Mode: Auto-expand with live forge if fewer than 7 unseen puzzles remain
    const pool = (liveBankByCat[catId] || []).filter(p => p.status !== 'retired');
    const unseen = pool.filter(p => !seenFingerprints.has(puzzleFingerprint(p)));
    if (unseen.length < 7) {
      if (FORGING_ENABLED) {
        showForgingModal(`EXPANDING ${cat.name.toUpperCase()} VAULT`, 'Running low on unseen puzzles—Corvus is forging +7 fresh ones...');
        try {
          const forged = await forgePuzzlesWithGemini(cat.name, catId);
          await persistForgedBatch(catId, forged);
          showToast(`+7 fresh ${cat.name} puzzles added to the vault!`);
        } catch {
          seenFingerprints.clear();
        } finally {
          hideForgingModal();
        }
      } else {
        seenFingerprints.clear();
      }
    }
    questionsToPlay = pickQuestions(catId, true);
  }

  const flightMode = challengeMeta
    ? (challengeMeta.type === 'daily' ? 'daily' : 'challenge')
    : (archiveQuestions ? 'archive' : (isPractice ? 'endless' : 'daily'));

  game = {
    sessionId: null,
    catId,
    challengeId: activeChallengeId,
    challengeTitle: activeChallengeTitle,
    flightMode,
    flightStartMs: Date.now(),
    isPractice: isPractice || Boolean(archiveQuestions),
    questions: questionsToPlay,
    qIndex: 0,
    results: [],
    consecutiveCorrect: 0,
    score: 0,
    locked: false,
    startTime: 0,
    remaining: TOTAL_TIME,
    rafId: null,
    lastUrgentSec: 16,
    perfectWindowBeeped: false
  };
  ensureGameSessionId();
  clearCelebrationTimers();
  hidePerfectSplash();

  trackEvent('flight_start', {
    category: catId,
    mode: flightMode,
    challenge_id: activeChallengeId
  });

  document.getElementById('play-cat-pill').textContent = `${cat.icon} ${cat.name}`;
  document.getElementById('play-mode-pill').textContent = archiveQuestions ? 'ARCHIVE' : 'ENDLESS';
  document.getElementById('play-mode-pill').classList.toggle('hidden', !game.isPractice);

  updateAltitudeUI(0);
  showView('game');
  renderQuestion();
}

function renderVaultModal() {
  const bankPanel = document.getElementById('vault-panel-bank');
  const archPanel = document.getElementById('vault-panel-archive');

  // 1. Live Bank & On-Demand Forge
  bankPanel.innerHTML = FORGING_ENABLED
    ? `<p style="font-size:0.84rem; color:var(--text-muted); margin-bottom:12px;">Total Live Vault: <strong style="color:var(--gold);">${getTotalLiveBankCount()} puzzles</strong> across ${CATEGORIES.length} categories. Forge +7 fresh puzzles anytime to permanently expand the database.</p>`
    : `<p style="font-size:0.84rem; color:var(--text-muted); margin-bottom:12px;">Total Live Vault: <strong style="color:var(--gold);">${getTotalLiveBankCount()} puzzles</strong> across ${CATEGORIES.length} categories. Live forging is currently disabled.</p>`;
  CATEGORIES.forEach(cat => {
    const list = liveBankByCat[cat.id] || [];
    const starterCount = getStarterCount(cat.id);
    const aiCount = Math.max(0, list.length - starterCount);
    const countsText = (FORGING_ENABLED || aiCount > 0)
      ? `Total: <strong style="color:var(--cyan);">${list.length}</strong> (Starter: ${starterCount} • AI-Forged: <strong style="color:var(--violet);">${aiCount}</strong>)`
      : `Total: <strong style="color:var(--cyan);">${list.length}</strong> (Curated bank: ${starterCount})`;
    const forgeBtnHtml = FORGING_ENABLED
      ? `<button class="btn btn-violet" data-forge-cat="${cat.id}" style="padding:8px 12px; font-size:0.72rem;">+ FORGE 7 FRESH</button>`
      : '';
    const row = document.createElement('div');
    row.className = 'vault-row';
    row.innerHTML = `
      <div>
        <div style="font-family:var(--font-pixel); font-size:0.88rem; color:var(--text-main);">${cat.icon} ${cat.name}</div>
        <div style="font-family:var(--font-mono); font-size:0.74rem; color:var(--text-muted); margin-top:3px;">
          ${countsText}
        </div>
      </div>
      ${forgeBtnHtml}
    `;
    bankPanel.appendChild(row);
  });

  if (FORGING_ENABLED) {
    bankPanel.querySelectorAll('button[data-forge-cat]').forEach(btn => {
      btn.addEventListener('click', () => {
        if (!FORGING_ENABLED) return;
        const cid = btn.dataset.forgeCat;
        const cat = CATEGORIES.find(c => c.id === cid);
        const runForge = async () => {
          showForgingModal(`FORGING ${cat.name.toUpperCase()}`, `Corvus is forging 7 puzzles for ${cat.name}...`);
          try {
            const forged = await forgePuzzlesWithGemini(cat.name, cid);
            await persistForgedBatch(cid, forged);
            trackEvent('vault_forge', { category: cid });
            hideForgingModal();
            showToast(`Added +${forged.length} new ${cat.name} puzzles to the vault!`);
            renderVaultModal();
          } catch (err) {
            showForgingError(`FORGE FAILED: ${cat.name.toUpperCase()}`, err?.message || 'Unknown error', runForge);
          }
        };
        runForge();
      });
    });
  }

  // 2. Past Daily Flights Archive
  const entries = Object.values(dailyFlightsArchive).sort((a, b) => b.date.localeCompare(a.date));
  if (!entries.length) {
    archPanel.innerHTML = `<p style="color:var(--text-muted); font-size:0.88rem; padding:12px 0;">No archived daily flights yet. Start a Daily Flight today to forge and archive the first entry!</p>`;
  } else {
    archPanel.innerHTML = '';
    entries.forEach(entry => {
      const cat = CATEGORIES.find(c => c.id === entry.catId) || { icon: '🐦‍⬛', name: entry.catName };
      const row = document.createElement('div');
      row.className = 'vault-row';
      row.innerHTML = `
        <div>
          <div style="font-family:var(--font-mono); font-size:0.76rem; color:var(--cyan);">${entry.date}</div>
          <div style="font-family:var(--font-pixel); font-size:0.88rem; color:var(--text-main); margin-top:2px;">${cat.icon} ${cat.name} (7 Questions)</div>
        </div>
        <button class="btn btn-secondary" data-replay-id="${entry.id}" style="padding:8px 12px; font-size:0.72rem;">REPLAY →</button>
      `;
      archPanel.appendChild(row);
    });
    archPanel.querySelectorAll('button[data-replay-id]').forEach(btn => {
      btn.addEventListener('click', () => {
        const entry = dailyFlightsArchive[btn.dataset.replayId];
        if (entry) {
          document.getElementById('modal-vault').classList.remove('open');
          startFlight(entry.catId, true, entry.questions);
        }
      });
    });
  }
}

async function handleCustomCategoryForge() {
  if (!FORGING_ENABLED) {
    showToast('Live forging is currently disabled.');
    return;
  }
  const input = document.getElementById('custom-topic-input');
  const rawName = (input.value || '').trim();
  if (!rawName) {
    showToast('Enter a topic name first!');
    return;
  }
  const catId = 'custom_' + rawName.toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_|_$/g, '');

  const runCustomForge = async () => {
    showForgingModal(`FORGING "${rawName.toUpperCase()}"`, `Corvus is forging 7 puzzles for ${rawName}...`);
    try {
      const forged = await forgePuzzlesWithGemini(rawName, catId, true);
      if (!CATEGORIES.some(c => c.id === catId)) {
        const newCat = { id: catId, name: rawName, icon: '✨', desc: `Live-forged custom flight on ${rawName}.`, isCustom: true };
        CATEGORIES.push(newCat);
        saveLocalCustomCategory(newCat);
        if (currentUser && db) {
          setDoc(doc(db, 'artifacts', appId, 'public', 'data', 'corvus_custom_categories', catId), newCat).catch(() => {});
        }
      }
      await persistForgedBatch(catId, forged);
      trackEvent('custom_category_forge', { category: catId });
      input.value = '';
      hideForgingModal();
      const srcLabel = forged[0]?.source || 'Live Archive';
      showToast(`Forged "${rawName}" (${forged.length} puzzles via ${srcLabel})!`);
      startFlight(catId, true, formatPuzzlesToGameQuestions(forged));
    } catch (err) {
      showForgingError(`COULD NOT FORGE "${rawName.toUpperCase()}"`, err?.message || 'Unknown error', runCustomForge);
    }
  };

  runCustomForge();
}

function renderQuestion() {
  const q = game.questions[game.qIndex];
  const totalQ = game.questions.length;
  game.locked = false;
  game.remaining = TOTAL_TIME;
  game.lastUrgentSec = 16;
  game.perfectWindowBeeped = false;
  const chipEl = document.getElementById('timer-perfect-chip');
  if (chipEl) chipEl.classList.remove('ended');

  if (q) {
    if (q.id) {
      seenFingerprints.add(q.id);
    } else if (q.statements && q.statements[q.lieIndex]) {
      seenFingerprints.add(q.statements[q.lieIndex].text.toLowerCase().trim());
    }
  }

  document.getElementById('play-q-num').textContent = `Q ${game.qIndex + 1} / ${totalQ}`;
  const diffEl = document.getElementById('play-diff-pill');
  if (diffEl) {
    const isHardQ = q.difficulty === 'hard';
    diffEl.textContent = 'HARD';
    diffEl.classList.toggle('hidden', !isHardQ);
  }
  const srcEl = document.getElementById('play-source-pill');
  if (srcEl) srcEl.textContent = (q.source || 'Starter').toUpperCase();
  const idWrapEl = document.getElementById('play-puzzle-id-wrap');
  const idValEl = document.getElementById('play-puzzle-id');
  if (idWrapEl && idValEl) {
    const puzzleId = typeof q?.id === 'string' ? q.id.trim() : '';
    idValEl.textContent = puzzleId;
    idWrapEl.classList.toggle('hidden', !puzzleId);
  }
  syncReportQuestionButton(q);
  renderRoundDots();

  clearCorvusAnimState();
  const markerEl = document.getElementById('alt-raven-marker');
  if (markerEl) markerEl.innerHTML = renderCorvusSVG(game.score > 0 ? 'soaring' : 'idle', 42);
  document.getElementById('play-mascot').innerHTML = renderCorvusSVG('thinking', 68);
  document.getElementById('play-corvus-msg').textContent = pickQuote('thinking');
  document.getElementById('feedback-box').classList.add('hidden');

  const list = document.getElementById('statements-list');
  list.innerHTML = '';
  const keys = ['A', 'B', 'C'];

  q.statements.forEach((st, idx) => {
    const btn = document.createElement('button');
    btn.className = 'stmt-btn';
    btn.dataset.idx = idx;
    btn.innerHTML = `
      <span class="stmt-key">${keys[idx]}</span>
      <span class="stmt-text">${st.text}</span>
    `;
    btn.addEventListener('click', () => handleAnswer(idx));
    list.appendChild(btn);
  });

  game.startTime = performance.now();
  runTimer();
}

function runTimer() {
  if (game.locked) return;
  const elapsed = (performance.now() - game.startTime) / 1000;
  game.remaining = Math.max(0, TOTAL_TIME - elapsed);

  const readout = document.getElementById('timer-readout');
  const fill = document.getElementById('timer-fill');
  const livePts = document.getElementById('live-pts-pill');
  const chip = document.getElementById('timer-perfect-chip');

  readout.textContent = `${game.remaining.toFixed(1)}s`;
  fill.style.width = `${(game.remaining / TOTAL_TIME) * 100}%`;

  const inPerfectWindow = isPerfectAnswer(game.remaining);
  const pot = calcPoints(game.remaining);
  livePts.textContent = inPerfectWindow ? `⭐ PERFECT: +${pot} PTS` : `POTENTIAL: +${pot} PTS`;
  livePts.classList.toggle('perfect', inPerfectWindow);

  readout.classList.remove('perfect', 'warn', 'danger');
  fill.classList.remove('perfect', 'warn', 'danger');

  if (!inPerfectWindow && !game.perfectWindowBeeped) {
    game.perfectWindowBeeped = true;
    SoundFX.perfectWindowEnd();
  }
  if (chip) chip.classList.toggle('ended', !inPerfectWindow);

  if (game.remaining <= 15) {
    const sec = Math.ceil(game.remaining);
    if (sec < game.lastUrgentSec && sec > 0) {
      game.lastUrgentSec = sec;
      SoundFX.tick(sec);
      if (sec === 5) {
        document.getElementById('play-mascot').innerHTML = renderCorvusSVG('urgent', 68);
        document.getElementById('play-corvus-msg').textContent = pickQuote('urgent');
      }
    }
  }

  if (inPerfectWindow) {
    readout.classList.add('perfect');
    fill.classList.add('perfect');
  } else if (game.remaining <= 6) {
    readout.classList.add('danger');
    fill.classList.add('danger');
  } else if (game.remaining <= 15) {
    readout.classList.add('warn');
    fill.classList.add('warn');
  }

  if (game.remaining <= 0) {
    handleAnswer(-1); // Timeout
    return;
  }

  game.rafId = requestAnimationFrame(runTimer);
}

function handleAnswer(pickedIdx) {
  if (game.locked) return;
  game.locked = true;
  if (game.rafId) cancelAnimationFrame(game.rafId);

  const q = game.questions[game.qIndex];
  const isTimeout = pickedIdx === -1;
  const isCorrect = pickedIdx === q.lieIndex;
  const timeUsed = Math.min(TOTAL_TIME, TOTAL_TIME - game.remaining);
  const isPerfect = isCorrect && isPerfectAnswer(game.remaining);
  const pts = isCorrect ? calcPoints(game.remaining) : 0;
  const tier = isTimeout
    ? { name: "TIME'S UP!", cls: 'tier-miss', emoji: '❌', color: '#f43f5e' }
    : getTier(pts);

  game.score += pts;
  game.results.push({
    correct: isCorrect,
    isPerfect,
    pts,
    timeUsed: Number(timeUsed.toFixed(1)),
    pickedIndex: pickedIdx,
    lieIndex: q.lieIndex,
    lieText: q.statements[q.lieIndex].text,
    explanation: q.explanation,
    tierName: tier.name,
    emoji: tier.emoji,
    color: tier.color
  });

  // Highlight statement cards
  const buttons = document.querySelectorAll('#statements-list .stmt-btn');
  buttons.forEach((btn, idx) => {
    btn.disabled = true;
    const isLie = idx === q.lieIndex;
    const tag = document.createElement('span');
    tag.className = 'stmt-tag';

    if (isLie && isCorrect) {
      btn.classList.add('is-lie-correct');
      tag.classList.add('lie-caught');
      tag.textContent = 'THE LIE ✓';
    } else if (isLie && !isCorrect) {
      btn.classList.add('is-lie-missed');
      tag.classList.add('lie');
      tag.textContent = 'THE LIE';
    } else if (idx === pickedIdx && !isCorrect) {
      btn.classList.add('is-wrong-pick');
      tag.classList.add('truth');
      tag.textContent = 'TRUE';
    } else {
      btn.classList.add('is-truth-revealed');
      tag.classList.add('truth');
      tag.textContent = 'TRUE';
    }
    btn.appendChild(tag);
  });

  // Update altitude first so celebration SVG/classes apply cleanly on top
  updateAltitudeUI(game.score);
  renderRoundDots();

  // Update mascot, sound, particles & special celebrations (both left & center Corvus synced)
  if (isCorrect) {
    game.consecutiveCorrect = (game.consecutiveCorrect || 0) + 1;
    const hitStreak = game.consecutiveCorrect > 0 && game.consecutiveCorrect % 3 === 0;
    const hitHard = q.difficulty === 'hard';

    document.getElementById('play-corvus-msg').textContent = hitStreak
      ? `Incredible! That’s ${game.consecutiveCorrect} correct in a row!`
      : isPerfect
        ? '⭐ PERFECT! Spotted inside 15 seconds for the full 100 points!'
        : hitHard
          ? 'Whoa! You cracked a HARD question with ease!'
          : pickQuote('soaring');
    if (pts >= 75) spawnParticles(tier.color);

    // Trigger synchronized left + center Corvus animations + celebratory jingles
    if (isPerfect && (hitStreak || hitHard)) {
      triggerCorvusAnswerAnimation('perfect');
      let delayMs = 1250;
      if (hitStreak) {
        const qStreak = setTimeout(() => triggerCorvusAnswerAnimation('streak', { count: game.consecutiveCorrect }), delayMs);
        celebrationTimers.push(qStreak);
        delayMs += 1350;
      }
      if (hitHard) {
        const qHard = setTimeout(() => triggerCorvusAnswerAnimation('hard'), delayMs);
        celebrationTimers.push(qHard);
      }
    } else if (hitStreak && hitHard) {
      triggerCorvusAnswerAnimation('streak', { count: game.consecutiveCorrect });
      const queuedHard = setTimeout(() => triggerCorvusAnswerAnimation('hard'), 1400);
      celebrationTimers.push(queuedHard);
    } else if (isPerfect) {
      triggerCorvusAnswerAnimation('perfect');
    } else if (hitStreak) {
      triggerCorvusAnswerAnimation('streak', { count: game.consecutiveCorrect });
    } else if (hitHard) {
      triggerCorvusAnswerAnimation('hard');
    } else {
      SoundFX.correct(pts >= 85);
      triggerCorvusAnswerAnimation('correct', { playSound: false });
    }
  } else {
    game.consecutiveCorrect = 0;
    SoundFX.wrong();
    document.getElementById('play-corvus-msg').textContent = isTimeout
      ? "Time's up! Even the swiftest owl gets caught by the clock."
      : pickQuote('ruffled');
    triggerCorvusAnswerAnimation('wrong', { playSound: false });
  }

  // Feedback box
  const tierEl = document.getElementById('feedback-tier');
  tierEl.className = `tier-badge ${tier.cls}`;
  tierEl.textContent = tier.name;

  document.getElementById('feedback-pts').textContent = isCorrect
    ? `+${pts} PTS • +${pts * 10}m`
    : `+0 PTS • +0m`;
  document.getElementById('feedback-explain').textContent = q.explanation;

  const nextBtn = document.getElementById('btn-next-q');
  nextBtn.textContent = game.qIndex === game.questions.length - 1 ? 'VIEW FLIGHT REPORT →' : 'NEXT QUESTION →';
  document.getElementById('feedback-box').classList.remove('hidden');
}

function nextQuestion() {
  SoundFX.click();
  if (game.qIndex < game.questions.length - 1) {
    game.qIndex++;
    renderQuestion();
  } else {
    finishFlight();
  }
}

function finishFlight() {
  const perfectAnswers = game.results.filter(r => r.correct && r.pts === 100).length;
  const isCleanSheet = game.questions.length >= 7
    && game.results.length === game.questions.length
    && game.results.every(r => r.correct);
  const isUltimateFlight = isCleanSheet
    && perfectAnswers === game.questions.length
    && game.score === game.questions.length * 100;
  const record = {
    catId: game.catId,
    challengeId: game.challengeId || null,
    challengeTitle: game.challengeTitle || null,
    puzzleIds: game.questions.map(q => q.id).filter(Boolean),
    isPractice: game.isPractice,
    score: game.score,
    results: game.results,
    date: getTodayKey()
  };
  if (!game.isPractice) {
    saveDailyRecord(game.catId, record);
  }
  const correctCount = game.results.filter(r => r.correct).length;
  const durationSec = game.flightStartMs
    ? Math.max(0, Math.round((Date.now() - game.flightStartMs) / 1000))
    : Math.round(game.results.reduce((s, r) => s + (Number(r.timeUsed) || 0), 0));

  if (!game.sessionId) {
    if (typeof crypto !== 'undefined' && typeof crypto.randomUUID === 'function') {
      game.sessionId = crypto.randomUUID().toLowerCase();
    } else {
      const bytes = new Uint8Array(16);
      if (typeof crypto !== 'undefined' && typeof crypto.getRandomValues === 'function') {
        crypto.getRandomValues(bytes);
      } else {
        for (let i = 0; i < 16; i++) bytes[i] = Math.floor(Math.random() * 256);
      }
      bytes[6] = (bytes[6] & 0x0f) | 0x40;
      bytes[8] = (bytes[8] & 0x3f) | 0x80;
      const hex = Array.from(bytes, b => b.toString(16).padStart(2, '0')).join('');
      game.sessionId = `${hex.slice(0, 8)}-${hex.slice(8, 12)}-${hex.slice(12, 16)}-${hex.slice(16, 20)}-${hex.slice(20, 32)}`;
    }
  }

  const durationMs = Math.round(
    game.results.reduce((s, r) => s + Math.max(0, Number(r.timeUsed) || 0), 0) * 1000
  );
  const avgTimeSec = game.results.length
    ? Number((durationMs / 1000 / game.results.length).toFixed(1))
    : 0;
  let maxStreak = 0;
  let curStreak = 0;
  for (const r of game.results) {
    if (r && r.correct) {
      curStreak += 1;
      if (curStreak > maxStreak) maxStreak = curStreak;
    } else {
      curStreak = 0;
    }
  }
  const cloudMode = ['daily', 'endless', 'challenge', 'archive'].includes(game.flightMode)
    ? game.flightMode
    : (game.isPractice ? 'endless' : 'daily');

  const submitPromise = submitFlightToCloud({
    sessionId: game.sessionId,
    categoryId: game.catId,
    mode: cloudMode,
    challengeId: cloudMode === 'endless' ? null : (game.challengeId || null),
    puzzleIds: record.puzzleIds,
    score: game.score,
    maxScore: game.questions.length * 100,
    correctCount,
    perfectAnswers,
    totalQuestions: game.questions.length,
    durationMs,
    avgTimeSec,
    maxStreak,
    playedDateUtc: record.date,
    clientTimeMs: Date.now()
  }).catch(() => {});

  recordFlightCompleted();
  trackEvent('flight_complete', {
    category: game.catId,
    mode: game.flightMode || (game.isPractice ? 'endless' : 'daily'),
    challenge_id: game.challengeId,
    score: game.score,
    correct: correctCount,
    perfect_answers: perfectAnswers,
    total: game.questions.length,
    perfect: isCleanSheet,
    clean_sheet: isCleanSheet,
    ultimate_flight: isUltimateFlight,
    duration_sec: durationSec
  });
  renderSummary(record, { pendingSubmit: submitPromise });
  if (isUltimateFlight) {
    showPerfectSplash({ score: record.score, variant: 'ultimate', isPreview: false });
  } else if (isCleanSheet) {
    showPerfectSplash({ score: record.score, variant: 'clean-sheet', isPreview: false });
  } else {
    SoundFX.fanfare();
  }
}

function openSavedReport(catId) {
  const rec = getDailyRecord(catId);
  if (rec) renderSummary(rec);
}

let currentSummaryRecord = null;

function renderSummary(rec, { pendingSubmit = null } = {}) {
  currentSummaryRecord = rec;
  showView('summary');
  syncCloudStatsPanels({
    forceRefresh: true,
    afterSubmitPromise: pendingSubmit,
    minIntervalMs: pendingSubmit ? 0 : STATS_REFRESH_COOLDOWN_MS
  });

  const cat = CATEGORIES.find(c => c.id === rec.catId) || {
    name: rec.challengeTitle || 'Mixed Challenge',
    icon: '🐦‍⬛'
  };
  const correctCount = rec.results.filter(r => r.correct).length;
  const avgSpeed = (rec.results.reduce((s, r) => s + r.timeUsed, 0) / rec.results.length).toFixed(1);

  document.getElementById('summary-mascot').innerHTML = renderCorvusSVG(rec.score >= 350 ? 'soaring' : 'idle', 82);
  document.getElementById('summary-meta').textContent =
    `${rec.challengeId ? rec.challengeId.toUpperCase() : (rec.isPractice ? 'PRACTICE FLIGHT' : `DAILY #${String(getDailyPuzzleNumber()).padStart(3, '0')}`)} • ${cat.name.toUpperCase()} ${cat.icon}`;
  document.getElementById('summary-rank').textContent = getOverallRank(rec.score);

  document.getElementById('sum-score').textContent = `${rec.score} / 700`;
  document.getElementById('sum-alt').textContent = `${(rec.score * 10).toLocaleString()}m`;
  document.getElementById('sum-acc').textContent = `${correctCount} / 7`;
  document.getElementById('sum-speed').textContent = `${avgSpeed}s`;

  // Elevation Bar Chart
  const chart = document.getElementById('summary-chart');
  chart.innerHTML = '';
  rec.results.forEach((r, i) => {
    const tier = getTier(r.correct ? r.pts : 0);
    const isPerfect = r.correct && r.pts === 100;
    const col = document.createElement('div');
    col.className = 'chart-col';
    const h = Math.max(6, Math.round((r.pts / 100) * 92));
    const valLabel = !r.correct ? '✕' : (isPerfect ? '⭐' : r.pts);
    const valCls = !r.correct ? ' is-miss' : (isPerfect ? ' is-perfect' : '');
    const barCls = isPerfect ? 'chart-bar is-perfect' : 'chart-bar';
    col.innerHTML = `
      <span class="chart-bar-val${valCls}" title="${r.correct ? `${r.pts} pts (${r.timeUsed}s)` : 'Missed'}">${valLabel}</span>
      <div class="${barCls}" style="height:${h}px; background:${tier.color};"></div>
      <span class="chart-lbl">Q${i + 1}</span>
    `;
    chart.appendChild(col);
  });

  // Speed Tier Legend (single source of truth from scoring.js)
  const legend = document.getElementById('summary-tier-legend');
  if (legend) {
    legend.innerHTML = SPEED_TIER_LEGEND.map(t =>
      `<span class="tier-legend-item" title="${t.name}"><span class="tier-legend-emoji">${t.emoji}</span><span>${t.label}</span></span>`
    ).join('');
  }

  // Share Result Preview (exact text copied by SHARE RESULT)
  const sharePreview = document.getElementById('summary-share-preview');
  if (sharePreview) {
    sharePreview.textContent = formatShareText(rec);
  }

  // Flight Log
  const log = document.getElementById('summary-log');
  log.innerHTML = '';
  log.classList.add('hidden');
  document.getElementById('btn-toggle-log').textContent = '▼ VIEW FLIGHT LOG (7 QUESTIONS)';

  rec.results.forEach((r, i) => {
    const tier = getTier(r.correct ? r.pts : 0);
    const item = document.createElement('div');
    item.className = 'log-item';
    item.innerHTML = `
      <div class="log-item-head">
        <span style="color:${tier.color}; font-weight:700;">Q${i + 1} • ${tier.emoji} ${r.tierName} (+${r.pts} PTS)</span>
        <span style="color:var(--text-muted);">${r.timeUsed}s</span>
      </div>
      <div style="color:#fda4af; margin-bottom:4px;"><strong>The Lie:</strong> ${r.lieText}</div>
      <div style="color:var(--text-muted);">${r.explanation}</div>
    `;
    log.appendChild(item);
  });
}

function formatShareText(rec) {
  const cat = CATEGORIES.find(c => c.id === rec.catId) || {
    name: rec.challengeTitle || 'Mixed Challenge',
    icon: '🐦‍⬛'
  };
  const acc = rec.results.filter(r => r.correct).length;
  const emojis = rec.results.map(r => (r.correct ? getTier(r.pts).emoji : '❌')).join('');
  const modeTag = rec.challengeId || (rec.isPractice ? 'Practice' : `Daily #${getDailyPuzzleNumber()}`);
  return `🐦‍⬛ CORVUS ${modeTag} • ${cat.name} ${cat.icon}\nAltitude: ${(rec.score * 10).toLocaleString()}m (${rec.score}/700) | ${acc}/7\n${emojis}`;
}

function copyShareResult() {
  if (!currentSummaryRecord) return;
  const rec = currentSummaryRecord;
  const text = formatShareText(rec);

  const ta = document.createElement('textarea');
  ta.value = text;
  ta.style.position = 'fixed';
  ta.style.opacity = '0';
  document.body.appendChild(ta);
  ta.select();
  try {
    document.execCommand('copy');
    trackEvent('share_result', {
      category: rec.catId,
      mode: rec.challengeId ? (rec.isPractice ? 'challenge' : 'daily') : (rec.isPractice ? 'endless' : 'daily'),
      score: rec.score
    });
    showToast('Flight result copied to clipboard!');
  } catch {
    showToast('Could not copy automatically.');
  }
  document.body.removeChild(ta);
}

function showToast(msg) {
  const t = document.getElementById('toast');
  t.textContent = msg;
  t.classList.add('show');
  setTimeout(() => t.classList.remove('show'), 2200);
}

/* =========================================================================
   8. COUNTDOWN CLOCK & EVENT LISTENERS
   ========================================================================= */
let corvusWindowPaused = false;

function syncIdlePauseState() {
  const paused = Boolean(document.hidden || corvusWindowPaused);
  if (document.body) {
    document.body.classList.toggle('corvus-paused', paused);
  }
  setVisualsPaused(paused);
  if (!paused) {
    updateCountdown();
  }
}

function updateCountdown() {
  if (document.hidden || corvusWindowPaused) return;
  const hubView = document.getElementById('view-hub');
  if (hubView && hubView.classList.contains('hidden')) return;
  const now = new Date();
  const nextUtcMidnight = Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate() + 1);
  const diff = Math.max(0, Math.floor((nextUtcMidnight - now.getTime()) / 1000));
  const h = String(Math.floor(diff / 3600)).padStart(2, '0');
  const m = String(Math.floor((diff % 3600) / 60)).padStart(2, '0');
  const s = String(diff % 60).padStart(2, '0');
  const el = document.getElementById('hub-countdown');
  if (el) el.textContent = `${h}:${m}:${s}`;
}

function initEvents() {
  const btnSound = document.getElementById('btn-sound');
  const syncSoundLabel = () => {
    btnSound.textContent = SoundFX.isEnabled() ? '🔊 SFX: ON' : '🔇 SFX: OFF';
  };
  syncSoundLabel();
  btnSound.addEventListener('click', () => {
    SoundFX.toggle();
    syncSoundLabel();
  });

  document.getElementById('btn-stats').addEventListener('click', () => {
    SoundFX.click();
    openStatsView({ forceRefresh: true });
  });
  document.getElementById('btn-stats-hub').addEventListener('click', () => {
    SoundFX.click();
    renderHub();
  });
  document.getElementById('btn-stats-refresh').addEventListener('click', () => {
    SoundFX.click();
    openStatsView({ forceRefresh: true });
  });
  document.getElementById('brand-home-btn').addEventListener('click', () => {
    SoundFX.click();
    renderHub();
  });

  // Playful click/tap interaction for Professor Corvus on the Hub
  const hubMascotWrap = document.getElementById('hub-mascot-wrap');
  if (hubMascotWrap) {
    hubMascotWrap.addEventListener('click', () => {
      SoundFX.unlock();
      triggerHubPoke();
    });
    hubMascotWrap.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        SoundFX.unlock();
        triggerHubPoke();
      }
    });
  }
  document.getElementById('btn-back-hub').addEventListener('click', () => {
    SoundFX.click();
    renderHub();
  });
  document.getElementById('btn-summary-hub').addEventListener('click', () => {
    SoundFX.click();
    renderHub();
  });
  document.getElementById('btn-summary-practice').addEventListener('click', () => {
    SoundFX.click();
    if (currentSummaryRecord) startFlight(currentSummaryRecord.catId, true);
  });
  document.getElementById('btn-next-q').addEventListener('click', nextQuestion);
  const reportBtn = document.getElementById('btn-report-question');
  if (reportBtn) {
    reportBtn.addEventListener('click', handleReportQuestionClick);
  }
  document.getElementById('btn-share').addEventListener('click', () => {
    SoundFX.click();
    copyShareResult();
  });
  document.getElementById('btn-toggle-log').addEventListener('click', () => {
    const log = document.getElementById('summary-log');
    const hidden = log.classList.toggle('hidden');
    document.getElementById('btn-toggle-log').textContent = hidden
      ? '▼ VIEW FLIGHT LOG (7 QUESTIONS)'
      : '▲ HIDE FLIGHT LOG';
  });

  // Help Modal
  const modal = document.getElementById('modal-help');
  document.getElementById('btn-help').addEventListener('click', () => {
    SoundFX.click();
    modal.classList.add('open');
  });
  document.getElementById('btn-close-help').addEventListener('click', () => {
    SoundFX.click();
    modal.classList.remove('open');
  });
  modal.addEventListener('click', (e) => {
    if (e.target === modal) modal.classList.remove('open');
  });

  // Sync forging UI visibility from feature flag
  const customForgeCard = document.getElementById('custom-forge-card');
  if (customForgeCard) customForgeCard.classList.toggle('hidden', !FORGING_ENABLED);
  const bankTabBtn = document.getElementById('tab-vault-bank');
  if (bankTabBtn) bankTabBtn.textContent = FORGING_ENABLED ? 'LIVE BANK & FORGE' : 'LIVE BANK';
  const apiTabBtn = document.getElementById('tab-vault-api');
  if (apiTabBtn) apiTabBtn.classList.toggle('hidden', !FORGING_ENABLED);

  // Vault & Archive Modal
  const vaultModal = document.getElementById('modal-vault');
  const engineSelect = document.getElementById('forge-engine-select');
  const syncApiKeyStatus = () => {
    const hasCustom = Boolean((localStorage.getItem('corvus_api_key_override') || '').trim());
    const mode = getForgeEngineMode();
    if (engineSelect) engineSelect.value = mode;
    const statusEl = document.getElementById('api-key-status');
    if (statusEl) {
      const modeText = mode === 'auto'
        ? 'Auto (Gemini AI → Live Public Archives)'
        : mode === 'public'
          ? 'Live Public Archives Only (Zero Key)'
          : 'Gemini AI Only (Custom Key)';
      statusEl.textContent = `Engine: ${modeText} | Key: ${hasCustom ? 'Custom browser override' : 'Default runtime'}`;
    }
  };

  if (engineSelect) {
    engineSelect.addEventListener('change', () => {
      setForgeEngineMode(engineSelect.value);
      syncApiKeyStatus();
      showToast('Forge engine updated!');
    });
  }

  document.getElementById('btn-vault').addEventListener('click', () => {
    SoundFX.click();
    renderVaultModal();
    syncApiKeyStatus();
    vaultModal.classList.add('open');
  });
  document.getElementById('btn-close-vault').addEventListener('click', () => {
    SoundFX.click();
    vaultModal.classList.remove('open');
  });
  vaultModal.addEventListener('click', (e) => {
    if (e.target === vaultModal) vaultModal.classList.remove('open');
  });

  const switchVaultTab = (tabName) => {
    ['bank', 'archive', 'api'].forEach(name => {
      document.getElementById(`tab-vault-${name}`).classList.toggle('active', name === tabName);
      document.getElementById(`vault-panel-${name}`).classList.toggle('hidden', name !== tabName);
    });
  };
  document.getElementById('tab-vault-bank').addEventListener('click', () => switchVaultTab('bank'));
  document.getElementById('tab-vault-archive').addEventListener('click', () => switchVaultTab('archive'));
  document.getElementById('tab-vault-api').addEventListener('click', () => {
    syncApiKeyStatus();
    switchVaultTab('api');
  });

  document.getElementById('btn-save-apikey').addEventListener('click', () => {
    const val = (document.getElementById('api-key-input').value || '').trim();
    if (val) {
      localStorage.setItem('corvus_api_key_override', val);
      document.getElementById('api-key-input').value = '';
      showToast('Custom API key saved!');
    }
    syncApiKeyStatus();
  });
  document.getElementById('btn-clear-apikey').addEventListener('click', () => {
    localStorage.removeItem('corvus_api_key_override');
    document.getElementById('api-key-input').value = '';
    showToast('Reset to default runtime API key.');
    syncApiKeyStatus();
  });

  // Forging Modal Retry / Cancel
  document.getElementById('btn-forge-retry').addEventListener('click', () => {
    SoundFX.click();
    if (FORGING_ENABLED && typeof lastForgeRetryFn === 'function') lastForgeRetryFn();
  });
  document.getElementById('btn-forge-cancel').addEventListener('click', () => {
    SoundFX.click();
    hideForgingModal();
  });

  // Custom Category Forge
  document.getElementById('btn-forge-custom').addEventListener('click', () => {
    SoundFX.click();
    handleCustomCategoryForge();
  });
  document.getElementById('custom-topic-input').addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
      SoundFX.click();
      handleCustomCategoryForge();
    }
  });

  // Perfect Flight Splash dismiss controls
  const perfectSplash = document.getElementById('perfect-splash');
  const closePerfectBtn = document.getElementById('btn-close-perfect');
  if (closePerfectBtn) {
    closePerfectBtn.addEventListener('click', () => {
      SoundFX.click();
      hidePerfectSplash();
    });
  }
  if (perfectSplash) {
    perfectSplash.addEventListener('click', (e) => {
      if (e.target === perfectSplash) hidePerfectSplash();
    });
  }

  // Celebration Test Panel controls
  const testPanel = document.getElementById('test-celebration-panel');
  const testClose = document.getElementById('btn-test-close');
  if (testClose) {
    testClose.addEventListener('click', () => {
      SoundFX.click();
      toggleTestPanel(false);
    });
  }
  if (testPanel) {
    testPanel.querySelectorAll('button[data-test-event]').forEach(btn => {
      btn.addEventListener('click', () => {
        const evt = btn.dataset.testEvent;
        if (evt === 'correct') corvusTest.correct();
        else if (evt === 'perfect-answer') corvusTest.perfectAnswer();
        else if (evt === 'beep') corvusTest.beep();
        else if (evt === 'wrong') corvusTest.wrong();
        else if (evt === 'streak') corvusTest.streak(3);
        else if (evt === 'hard') corvusTest.hard();
        else if (evt === 'combo') corvusTest.combo(3);
        else if (evt === 'clean-sheet') corvusTest.cleanSheet(628);
        else if (evt === 'ultimate' || evt === 'perfect') corvusTest.ultimate(700);
        else if (evt === 'summary') corvusTest.summary({ preset: 'mixed' });
        else if (evt === 'stats') corvusTest.stats();
      });
    });
  }

  // Keyboard Shortcuts
  window.addEventListener('keydown', (e) => {
    const splashEl = document.getElementById('perfect-splash');
    if (splashEl && !splashEl.classList.contains('hidden')) {
      if (e.key === 'Escape' || e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        hidePerfectSplash();
      }
      return;
    }
    if (elGame.classList.contains('hidden')) return;
    if (!game.locked && ['1', '2', '3'].includes(e.key)) {
      handleAnswer(Number(e.key) - 1);
    } else if (game.locked && (e.key === 'Enter' || e.key === ' ')) {
      e.preventDefault();
      nextQuestion();
    }
  });

  // Update Banner controls
  const updateReloadBtn = document.getElementById('btn-update-reload');
  if (updateReloadBtn) {
    updateReloadBtn.addEventListener('click', () => {
      SoundFX.click();
      if (autoUpdater && !autoUpdater.applyUpdate({ manual: true })) {
        window.location.reload();
      }
    });
  }
  const updateDismissBtn = document.getElementById('btn-update-dismiss');
  if (updateDismissBtn) {
    updateDismissBtn.addEventListener('click', () => {
      SoundFX.click();
      hideUpdateBanner();
    });
  }

  window.addEventListener('resize', resizeCanvases);
  document.addEventListener('visibilitychange', syncIdlePauseState);
  window.addEventListener('blur', () => {
    corvusWindowPaused = true;
    syncIdlePauseState();
  });
  window.addEventListener('focus', () => {
    corvusWindowPaused = false;
    syncIdlePauseState();
  });
}

let hubPokeRevertTimer = null;
let hubPokeBubbleTimer = null;

function hideHubPokeBubble() {
  if (hubPokeRevertTimer) {
    clearTimeout(hubPokeRevertTimer);
    hubPokeRevertTimer = null;
  }
  if (hubPokeBubbleTimer) {
    clearTimeout(hubPokeBubbleTimer);
    hubPokeBubbleTimer = null;
  }
  const bubble = document.getElementById('hub-poke-bubble');
  if (bubble) {
    bubble.classList.remove('show');
    bubble.classList.add('hidden');
  }
}

function triggerHubPoke(forcedPhrase = null) {
  const mascotEl = document.getElementById('hub-mascot');
  const bubble = document.getElementById('hub-poke-bubble');
  if (!mascotEl || !bubble) return;

  if (hubPokeRevertTimer) clearTimeout(hubPokeRevertTimer);
  if (hubPokeBubbleTimer) clearTimeout(hubPokeBubbleTimer);

  const phrase = typeof forcedPhrase === 'string' && forcedPhrase.trim()
    ? forcedPhrase.trim()
    : pickHubPokePhrase();

  // Re-render fresh 'poked' SVG so shake, glasses wobble, wing flutter & eye animations restart cleanly
  mascotEl.innerHTML = '';
  void mascotEl.offsetWidth;
  mascotEl.innerHTML = renderCorvusSVG('poked', 102);

  bubble.textContent = phrase;
  bubble.classList.remove('hidden', 'show');
  void bubble.offsetWidth;
  bubble.classList.add('show');

  SoundFX.poke();

  hubPokeRevertTimer = setTimeout(() => {
    mascotEl.innerHTML = renderCorvusSVG('idle', 102);
    hubPokeRevertTimer = null;
  }, 1500);

  hubPokeBubbleTimer = setTimeout(() => {
    bubble.classList.remove('show');
    bubble.classList.add('hidden');
    hubPokeBubbleTimer = null;
  }, 5400);
}

let autoUpdater = null;

function applyBuildVersionFooter(info) {
  const shaEl = document.getElementById('build-sha');
  const timeEl = document.getElementById('build-timestamp');
  if (!shaEl || !timeEl || !info) return;

  shaEl.textContent = info.shortSha || 'local';
  if (/^[0-9a-f]{7,40}$/i.test(info.rawSha || '')) {
    shaEl.title = `Commit ${info.rawSha}`;
  } else {
    shaEl.removeAttribute('title');
  }

  const parsedMs = info.builtAt ? Date.parse(info.builtAt) : NaN;
  if (Number.isFinite(parsedMs)) {
    const iso = new Date(parsedMs).toISOString().replace('.000Z', 'Z');
    timeEl.dateTime = iso;
    timeEl.textContent = `${iso.slice(0, 19).replace('T', ' ')} UTC`;
    timeEl.title = `Deployed ${iso}`;
  } else {
    timeEl.removeAttribute('datetime');
    timeEl.textContent = info.builtAt || 'dev';
    timeEl.removeAttribute('title');
  }
}

function showUpdateBanner(info) {
  const banner = document.getElementById('update-banner');
  const textEl = document.getElementById('update-banner-text');
  if (!banner) return;
  if (textEl) {
    const shortTag = info?.shortSha && info.shortSha !== 'local' ? ` (${info.shortSha})` : '';
    textEl.textContent = `✨ New Corvus update available`;
  }
  banner.classList.remove('hidden');
}

function hideUpdateBanner() {
  const banner = document.getElementById('update-banner');
  if (banner) banner.classList.add('hidden');
}

function isSafeToAutoReload() {
  const isInGameplay = Boolean(elGame && !elGame.classList.contains('hidden'));
  const splashEl = document.getElementById('perfect-splash');
  const isSplashOpen = Boolean(splashEl && !splashEl.classList.contains('hidden'));
  const isModalOpen = Boolean(document.querySelector('.modal-backdrop.open'));
  return shouldReloadImmediately({ isInGameplay, isSplashOpen, isModalOpen });
}

async function bootCorvus() {
  const params = new URLSearchParams(window.location.search);
  const testParam = (params.get('test') || '').toLowerCase();
  const isTestMode = Boolean(testParam);
  setAnalyticsEnabled(!isTestMode);
  setCloudStatsEnabled(!isTestMode);
  getOrCreateClientIdentity();
  if (!isTestMode) {
    stripUpdateQueryParam(window);
    initAnalytics();
  }

  resizeCanvases();
  animateVisuals();
  initEvents();
  updateCountdown();
  setInterval(updateCountdown, 1000);

  autoUpdater = createAutoUpdater({
    onVersionInfo: applyBuildVersionFooter,
    onUpdateAvailable: showUpdateBanner,
    isSafeToReload: isSafeToAutoReload
  });
  autoUpdater.checkVersion({ force: true, trigger: 'boot' });
  if (!isTestMode) autoUpdater.start();

  try {
    await loadManifest();
    renderHub(); // Fast initial render with precomputed manifest counts
    await loadAllCategories();
    Object.keys(starterBankByCat).forEach(cid => mergePuzzlesIntoLiveBank(cid, starterBankByCat[cid], 'Starter'));
  } catch (err) {
    console.warn('[Corvus] Failed to load JSON trivia bank:', err);
    showToast('Could not load trivia bank files.');
  }

  loadLocalVault();
  refreshLiveBankUI();
  initCloud();

  // Direct link support for curated fixed challenges (?challenge=<id>),
  // category landing pages (?category=<id>[&mode=endless]),
  // and celebration preview/test modes (?test=celebrations|streak|hard|combo|perfect)
  try {
    const challengeParam = params.get('challenge');
    const categoryParam = (params.get('category') || '').trim().toLowerCase();
    const modeParam = (params.get('mode') || '').trim().toLowerCase();
    if (challengeParam) {
      const challenge = await resolveChallenge({ id: challengeParam });
      if (challenge) {
        const qs = formatPuzzlesToGameQuestions(challenge.puzzles, challenge.shuffleSeed);
        startFlight(challenge.categoryId, challenge.type !== 'daily', qs, challenge);
      } else {
        showToast(`Challenge "${challengeParam}" not found.`);
      }
    } else if (categoryParam && !testParam) {
      const matchedCat = CATEGORIES.find(c => c.id === categoryParam);
      if (matchedCat) {
        const isPractice = modeParam === 'endless' || modeParam === 'practice';
        if (!isPractice && getDailyRecord(matchedCat.id)) {
          openSavedReport(matchedCat.id);
        } else {
          startFlight(matchedCat.id, isPractice);
        }
      } else {
        showToast(`Category "${categoryParam}" not found.`);
      }
    } else if (testParam) {
      const panelParam = (params.get('panel') || '').toLowerCase();
      const showPanel = (testParam === 'summary' || testParam === 'stats')
        ? (panelParam === '1' || panelParam === 'true')
        : (panelParam !== '0' && panelParam !== 'false');
      toggleTestPanel(showPanel);
      if (testParam === 'correct') {
        corvusTest.correct();
      } else if (testParam === 'perfect-answer') {
        corvusTest.perfectAnswer();
      } else if (testParam === 'beep') {
        corvusTest.beep();
      } else if (testParam === 'wrong' || testParam === 'incorrect') {
        corvusTest.wrong();
      } else if (testParam === 'streak') {
        corvusTest.streak(3);
      } else if (testParam === 'hard') {
        corvusTest.hard();
      } else if (testParam === 'combo') {
        corvusTest.combo(3);
      } else if (testParam === 'clean-sheet' || testParam === 'cleansheet') {
        corvusTest.cleanSheet(Number(params.get('score')) || 628);
      } else if (testParam === 'ultimate' || testParam === 'perfect') {
        corvusTest.ultimate(Number(params.get('score')) || 700);
      } else if (testParam === 'stats') {
        corvusTest.stats();
      } else if (testParam === 'update-banner') {
        corvusTest.updateBanner(params.get('sha') || 'bf47be9');
      } else if (testParam === 'poke') {
        const phraseParam = params.get('phrase');
        corvusTest.poke(phraseParam || null);
      } else if (testParam === 'summary') {
        const logParam = (params.get('log') || '').toLowerCase();
        corvusTest.summary({
          preset: params.get('preset') || 'mixed',
          score: params.get('score'),
          catId: params.get('cat') || 'physics',
          mode: params.get('mode') || 'daily',
          openLog: logParam === '1' || logParam === 'true' || logParam === 'open'
        });
      } else {
        ensureCelebrationTestStage();
      }
    }
  } catch {}
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', bootCorvus);
} else {
  bootCorvus();
}
