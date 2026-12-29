import {
  observeAuth,
  getCurrentUser,
  logout
} from "./auth.js";
import { API_BASE_URL, LOGO_URL, LOGIN_PAGE } from "./config.js";

const API_BASE = API_BASE_URL;

const SECTION_TITLES = {
  dashboard: "Dashboard",
  pokemon: "Quáº£n lÃ½ PokÃ©mon",
  moves: "ChiÃªu thá»©c (Moves)",
  abilities: "Äáº·c tÃ­nh (Abilities)",
  items: "Váº­t pháº©m (Items)",
  meta: "Types & Natures",
  "featured-teams": "Featured Teams",
  system: "Users & System"
};

const STAT_LABELS = {
  hp: "HP",
  attack: "Attack",
  defense: "Defense",
  "special-attack": "Sp. Atk",
  "special-defense": "Sp. Def",
  speed: "Speed",
  sp_atk: "Sp. Atk",
  sp_def: "Sp. Def"
};

const TYPE_COLORS = {
  normal: "#9099A1",
  fire: "#E86A2C",
  water: "#3B82D6",
  electric: "#D9A900",
  grass: "#4FA845",
  ice: "#5AB6C9",
  fighting: "#C84056",
  poison: "#9B4DC1",
  ground: "#C97542",
  flying: "#6F92D6",
  psychic: "#E65A76",
  bug: "#84AD28",
  rock: "#B5A36E",
  ghost: "#5C68AC",
  dragon: "#0A6DC4",
  dark: "#5A5366",
  steel: "#5A8EA1",
  fairy: "#D96EBE"
};

const TYPE_ICON_URLS = {
  normal: "https://assets.pokechamp.gg/assets/sprites/uisprites_typeicons/ui_TypeIcon_01_01_normal.webp",
  fighting: "https://assets.pokechamp.gg/assets/sprites/uisprites_typeicons/ui_TypeIcon_01_02_fighting.webp",
  flying: "https://assets.pokechamp.gg/assets/sprites/uisprites_typeicons/ui_TypeIcon_01_03_flying.webp",
  poison: "https://assets.pokechamp.gg/assets/sprites/uisprites_typeicons/ui_TypeIcon_01_04_poison.webp",
  ground: "https://assets.pokechamp.gg/assets/sprites/uisprites_typeicons/ui_TypeIcon_01_05_ground.webp",
  rock: "https://assets.pokechamp.gg/assets/sprites/uisprites_typeicons/ui_TypeIcon_01_06_rock.webp",
  bug: "https://assets.pokechamp.gg/assets/sprites/uisprites_typeicons/ui_TypeIcon_01_07_bug.webp",
  ghost: "https://assets.pokechamp.gg/assets/sprites/uisprites_typeicons/ui_TypeIcon_01_08_ghost.webp",
  steel: "https://assets.pokechamp.gg/assets/sprites/uisprites_typeicons/ui_TypeIcon_01_09_steel.webp",
  fire: "https://assets.pokechamp.gg/assets/sprites/uisprites_typeicons/ui_TypeIcon_01_10_fire.webp",
  water: "https://assets.pokechamp.gg/assets/sprites/uisprites_typeicons/ui_TypeIcon_01_11_water.webp",
  grass: "https://assets.pokechamp.gg/assets/sprites/uisprites_typeicons/ui_TypeIcon_01_12_grass.webp",
  electric: "https://assets.pokechamp.gg/assets/sprites/uisprites_typeicons/ui_TypeIcon_01_13_electric.webp",
  psychic: "https://assets.pokechamp.gg/assets/sprites/uisprites_typeicons/ui_TypeIcon_01_14_psychic.webp",
  ice: "https://assets.pokechamp.gg/assets/sprites/uisprites_typeicons/ui_TypeIcon_01_15_ice.webp",
  dragon: "https://assets.pokechamp.gg/assets/sprites/uisprites_typeicons/ui_TypeIcon_01_16_dragon.webp",
  dark: "https://assets.pokechamp.gg/assets/sprites/uisprites_typeicons/ui_TypeIcon_01_17_dark.webp",
  fairy: "https://assets.pokechamp.gg/assets/sprites/uisprites_typeicons/ui_TypeIcon_01_18_fairy.webp"
};

const CORE_TYPES = new Set(Object.keys(TYPE_COLORS));

const CATEGORY_META = {
  physical: {
    cls: "pf-cat-physical",
    icon: "https://assets.pokechamp.gg/assets/sprites/site_images/ui_WazaCategoryIcon_01_01.webp"
  },
  special: {
    cls: "pf-cat-special",
    icon: "https://assets.pokechamp.gg/assets/sprites/site_images/ui_WazaCategoryIcon_01_02.webp"
  },
  status: {
    cls: "pf-cat-status",
    icon: "https://assets.pokechamp.gg/assets/sprites/site_images/ui_WazaCategoryIcon_01_03.webp"
  }
};

const state = {
  firebaseUser: null,
  currentUser: null,
  loaded: new Set(),
  types: [],
  pokemonByName: new Map(),
  cache: {
    pokemon: new Map(),
    moves: new Map(),
    abilities: new Map(),
    items: new Map(),
    teams: new Map(),
    users: new Map()
  },
  pokemon: { page: 1, per_page: 20, search: "", type: "", rarity: "", sort: "national_id", order: "asc" },
  moves: { page: 1, per_page: 20, search: "", type: "", category: "" },
  abilities: { page: 1, per_page: 20, search: "" },
  items: { page: 1, per_page: 20, search: "" },
  teams: { page: 1, per_page: 12, search: "" },
  users: { page: 1, per_page: 20, search: "", role: "", is_active: "" },
  crudSubmitHandler: null
};

// =========================================================================
// Helpers
// =========================================================================

function esc(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function fmtNum(n) {
  return typeof n === "number" ? n.toLocaleString("vi-VN") : "â€”";
}

function padId(n) {
  return `#${String(n ?? 0).padStart(4, "0")}`;
}

function formatHeight(val) {
  return val !== null && val !== undefined && val !== "" ? `${Number(val)} m` : "â€”";
}

function formatWeight(val) {
  return val !== null && val !== undefined && val !== "" ? `${Number(val)} kg` : "â€”";
}

function formatDateTime(iso) {
  if (!iso) return "â€”";
  try {
    return new Date(iso).toLocaleString("vi-VN");
  } catch {
    return iso;
  }
}

function debounce(fn, delay = 260) {
  let timer;
  return (...args) => {
    clearTimeout(timer);
    timer = setTimeout(() => fn(...args), delay);
  };
}

let toastTimer;
function showToast(message, isError = false) {
  const el = document.getElementById("pfToast");
  if (!el) return;
  el.textContent = message;
  el.className = `pf-toast show${isError ? " error" : ""}`;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    el.classList.remove("show");
  }, 3000);
}

function isTypeIconUrl(url) {
  return typeof url === "string" && /typeicon/i.test(url);
}

function getTypeKey(name) {
  return String(name ?? "").trim().toLowerCase();
}

function getTypeColor(name, fallbackColor = null) {
  if (fallbackColor) return fallbackColor;
  return TYPE_COLORS[getTypeKey(name)] || "#52525B";
}

function getTypeIconUrl(name, typeIconsFromRecord = []) {
  const key = getTypeKey(name);
  const matched = typeIconsFromRecord.find((u) => u.toLowerCase().includes(`_${key}.`));
  return matched || TYPE_ICON_URLS[key] || null;
}

function renderSingleTypePill(name, color = null, iconUrl = null) {
  const bg = getTypeColor(name, color);
  const icon = iconUrl || getTypeIconUrl(name);
  return `<span class="pf-type-pill ${icon ? "has-icon" : ""}" style="background:${esc(bg)}">${
    icon ? `<img class="pf-type-icon" src="${esc(icon)}" alt="" loading="lazy" onerror="this.style.display='none'">` : ""
  }${esc(name)}</span>`;
}

function typePill(t, typeIconsFromRecord = []) {
  if (!t) return '<span class="pf-badge pf-badge-gray">â€”</span>';
  const rawName = String(t.name ?? "").trim();
  if (!rawName) return '<span class="pf-badge pf-badge-gray">â€”</span>';

  const parts = rawName.split(/\s+/).filter(Boolean);
  if (parts.length > 1 && parts.every((p) => CORE_TYPES.has(p.toLowerCase()))) {
    return parts
      .map((part) => renderSingleTypePill(part, null, getTypeIconUrl(part, typeIconsFromRecord)))
      .join("");
  }

  return renderSingleTypePill(rawName, t.color, getTypeIconUrl(rawName, typeIconsFromRecord));
}

function renderPokemonTypes(p) {
  const urls = Array.isArray(p.image_urls) ? p.image_urls : [];
  const typeIcons = urls.filter(isTypeIconUrl);
  const types = Array.isArray(p.types) ? p.types : [];
  if (!types.length) return '<span class="pf-badge pf-badge-gray">â€”</span>';
  return types.map((t) => typePill(t, typeIcons)).join("");
}

function categoryPill(category) {
  if (!category) return '<span class="pf-badge pf-badge-gray">â€”</span>';
  const key = String(category).trim().toLowerCase();
  const meta = CATEGORY_META[key];
  if (!meta) return `<span class="pf-badge pf-badge-gray">${esc(category)}</span>`;
  return `<span class="pf-cat-pill ${meta.cls}"><img src="${esc(meta.icon)}" alt="" style="width:14px;height:14px;object-fit:contain;" onerror="this.style.display='none'">${esc(category)}</span>`;
}

function getPokemonThumb(p) {
  const urls = Array.isArray(p.image_urls) ? p.image_urls : [];
  const firstPokeImg = urls.find((u) => !isTypeIconUrl(u));
  return (
    p.sprite_url ||
    (p.image_url && !isTypeIconUrl(p.image_url) ? p.image_url : null) ||
    firstPokeImg ||
    "./assets/images/pokeball-logo.svg"
  );
}

function getPokemonGallery(p) {
  const list = [];
  if (Array.isArray(p.image_urls)) {
    for (const url of p.image_urls) {
      if (url && !isTypeIconUrl(url) && !list.includes(url)) list.push(url);
    }
  }
  if (p.image_url && !isTypeIconUrl(p.image_url) && !list.includes(p.image_url)) list.unshift(p.image_url);
  if (p.sprite_url && !isTypeIconUrl(p.sprite_url) && !list.includes(p.sprite_url)) list.push(p.sprite_url);
  return list.length ? list : ["./assets/images/pokeball-logo.svg"];
}

async function apiRequest(path, { method = "GET", body = null, withAuth = false } = {}) {
  const headers = {};
  if (withAuth && state.firebaseUser) {
    const token = await state.firebaseUser.getIdToken();
    headers.Authorization = `Bearer ${token}`;
  }
  if (body !== null) {
    headers["Content-Type"] = "application/json";
  }

  const res = await fetch(`${API_BASE}${path}`, {
    method,
    headers,
    body: body !== null ? JSON.stringify(body) : undefined
  });

  const json = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(json.message || `HTTP ${res.status}`);
  }
  return json.data;
}

const apiGet = (path, withAuth = false) => apiRequest(path, { withAuth });

function renderPagination(containerId, pagination, onPage) {
  const el = document.getElementById(containerId);
  if (!el) return;
  if (!pagination || pagination.total === 0) {
    el.innerHTML = "<span>KhÃ´ng cÃ³ dá»¯ liá»‡u</span>";
    return;
  }

  const start = (pagination.page - 1) * pagination.per_page + 1;
  const end = Math.min(pagination.page * pagination.per_page, pagination.total);

  el.innerHTML = `
    <span>Hiá»ƒn thá»‹ <strong class="pf-mono">${start}â€“${end}</strong> / <strong class="pf-mono">${fmtNum(pagination.total)}</strong> báº£n ghi</span>
    <div class="pf-pagination-controls">
      <button type="button" class="pf-btn pf-btn-outline pf-btn-sm" data-dir="prev" ${pagination.has_prev ? "" : "disabled"}>TrÆ°á»›c</button>
      <span class="pf-mono" style="padding:0 6px;">${pagination.page} / ${pagination.pages || 1}</span>
      <button type="button" class="pf-btn pf-btn-outline pf-btn-sm" data-dir="next" ${pagination.has_next ? "" : "disabled"}>Sau</button>
    </div>
  `;

  el.querySelector('[data-dir="prev"]')?.addEventListener("click", () => onPage(pagination.page - 1));
  el.querySelector('[data-dir="next"]')?.addEventListener("click", () => onPage(pagination.page + 1));
}

// =========================================================================
// Generic CRUD Modal
// =========================================================================

function openCrudModal(title, fieldsHtml, onSubmit, saveLabel = "LÆ°u thay Ä‘á»•i") {
  const modal = document.getElementById("crudModal");
  document.getElementById("crudModalTitle").textContent = title;
  document.getElementById("crudModalBody").innerHTML = fieldsHtml;
  document.getElementById("crudSaveBtn").textContent = saveLabel;
  state.crudSubmitHandler = onSubmit;
  modal.classList.add("open");
}

function closeCrudModal() {
  document.getElementById("crudModal").classList.remove("open");
  state.crudSubmitHandler = null;
}

// =========================================================================
// Navigation
// =========================================================================

function switchSection(sectionId) {
  document.querySelectorAll(".pf-section").forEach((s) => s.classList.remove("active"));
  document.querySelectorAll(".pf-nav-item").forEach((b) => b.classList.remove("active"));

  document.getElementById(`section-${sectionId}`)?.classList.add("active");
  document.querySelector(`.pf-nav-item[data-section="${sectionId}"]`)?.classList.add("active");
  document.getElementById("topbarTitle").textContent = SECTION_TITLES[sectionId] || "Dashboard";

  document.getElementById("pfSidebar").classList.remove("open");
  document.getElementById("pfBackdrop").classList.remove("show");

  if (!state.loaded.has(sectionId)) {
    state.loaded.add(sectionId);
    if (sectionId === "pokemon") loadPokemon();
    if (sectionId === "moves") loadMoves();
    if (sectionId === "abilities") loadAbilities();
    if (sectionId === "items") loadItems();
    if (sectionId === "meta") loadMeta();
    if (sectionId === "featured-teams") loadFeaturedTeams();
    if (sectionId === "system") {
      loadHealth();
      loadUsers();
      loadAuditLogs();
    }
  }
}

function bindNavigation() {
  document.querySelectorAll(".pf-nav-item").forEach((btn) => {
    btn.addEventListener("click", () => switchSection(btn.dataset.section));
  });
  document.querySelectorAll("[data-jump]").forEach((btn) => {
    btn.addEventListener("click", () => switchSection(btn.dataset.jump));
  });

  const sidebar = document.getElementById("pfSidebar");
  const backdrop = document.getElementById("pfBackdrop");
  document.getElementById("mobileMenuBtn")?.addEventListener("click", () => {
    sidebar.classList.toggle("open");
    backdrop.classList.toggle("show");
  });
  backdrop?.addEventListener("click", () => {
    sidebar.classList.remove("open");
    backdrop.classList.remove("show");
  });
}

// =========================================================================
// Dashboard & Health
// =========================================================================

function startLiveClock() {
  const timeEl = document.getElementById("liveClockTime");
  const dateEl = document.getElementById("liveClockDate");
  if (!timeEl && !dateEl) return;

  const tick = () => {
    const now = new Date();
    if (timeEl) {
      timeEl.textContent = now.toLocaleTimeString("vi-VN", {
        hour: "2-digit",
        minute: "2-digit",
        second: "2-digit",
        hour12: false
      });
    }
    if (dateEl) {
      dateEl.textContent = now.toLocaleDateString("vi-VN", {
        weekday: "short",
        day: "2-digit",
        month: "2-digit",
        year: "numeric"
      });
    }
  };

  tick();
  setInterval(tick, 1000);
}

async function loadHealth() {
  const badge = document.getElementById("statDbBadge");
  const sysStatus = document.getElementById("sysDbStatus");

  try {
    const res = await fetch(`${API_BASE}/health/database`);
    const json = await res.json();
    if (!res.ok) throw new Error(json.message || "DB Error");

    if (badge) {
      badge.className = "pf-badge pf-badge-green";
      badge.textContent = "Online";
    }
    if (sysStatus) sysStatus.textContent = `${json.database || "SQLite"} â€” Connected`;
  } catch (err) {
    if (badge) {
      badge.className = "pf-badge pf-badge-red";
      badge.textContent = "Offline";
    }
    if (sysStatus) sysStatus.textContent = err.message || "Disconnected";
  }
}

async function loadDashboardStats() {
  try {
    const stats = await apiGet("/admin/dashboard/stats", true);
    const ds = stats.dataset || {};
    const us = stats.users || {};
    const tm = stats.teams || {};
    const sy = stats.system || {};

    document.getElementById("statPokemon").textContent = fmtNum(ds.pokemon);
    document.getElementById("statMoves").textContent = fmtNum(ds.moves);
    document.getElementById("statAbilities").textContent = fmtNum(ds.abilities);
    document.getElementById("statItems").textContent = fmtNum(ds.items);
    document.getElementById("statTypesMeta").textContent = `Há»‡ nguyÃªn tá»‘: ${fmtNum(ds.types)}`;
    document.getElementById("statNaturesMeta").textContent = `TÃ­nh cÃ¡ch (Natures): ${fmtNum(ds.natures)}`;

    document.getElementById("navCountPokemon").textContent = fmtNum(ds.pokemon);
    document.getElementById("navCountMoves").textContent = fmtNum(ds.moves);
    document.getElementById("navCountAbilities").textContent = fmtNum(ds.abilities);
    document.getElementById("navCountItems").textContent = fmtNum(ds.items);
    document.getElementById("navCountFeatured").textContent = fmtNum(tm.featured);

    document.getElementById("statUsersTotal").textContent = fmtNum(us.total);
    document.getElementById("statUsersAdmins").textContent = fmtNum(us.admins);
    document.getElementById("statUsersRegular").textContent = fmtNum(us.regular_users);
    document.getElementById("statUsersActiveInactive").textContent = `${fmtNum(us.active)} / ${fmtNum(us.inactive)}`;
    document.getElementById("statTeamsTotal").textContent = fmtNum(tm.total);
    document.getElementById("statTeamsFeatured").textContent = fmtNum(tm.featured);
    document.getElementById("statImportJobs").textContent = fmtNum(sy.import_jobs);
    document.getElementById("statAuditLogs").textContent = fmtNum(sy.audit_logs);
    document.getElementById("statTypesCount").textContent = fmtNum(ds.types);
    document.getElementById("statNaturesCount").textContent = fmtNum(ds.natures);

    document.getElementById("sysUsersTotal").textContent = fmtNum(us.total);
    document.getElementById("sysUsersSplit").textContent = `Admin: ${fmtNum(us.admins)} Â· User: ${fmtNum(us.regular_users)}`;
    document.getElementById("sysImportJobs").textContent = fmtNum(sy.import_jobs);
    document.getElementById("sysAuditLogs").textContent = fmtNum(sy.audit_logs);
    document.getElementById("sysUsersActive").textContent = fmtNum(us.active);
    document.getElementById("sysUsersInactive").textContent = fmtNum(us.inactive);
    document.getElementById("sysTeamsTotal").textContent = fmtNum(tm.total);
  } catch (err) {
    console.error("[ADMIN] Failed to load stats:", err);
  }
}

async function loadTypesCache() {
  try {
    const data = await apiGet("/types?per_page=100");
    const all = data.items || [];
    const singles = all.filter((t) => CORE_TYPES.has(getTypeKey(t.name)));
    state.types = singles.length ? singles : all;

    const options = state.types
      .sort((a, b) => a.name.localeCompare(b.name))
      .map((t) => `<option value="${esc(t.name)}">${esc(t.name)}</option>`)
      .join("");

    const pokeSel = document.getElementById("pokeTypeFilter");
    const moveSel = document.getElementById("moveTypeFilter");
    if (pokeSel) pokeSel.innerHTML = `<option value="">Táº¥t cáº£ há»‡ (Type)</option>${options}`;
    if (moveSel) moveSel.innerHTML = `<option value="">Táº¥t cáº£ há»‡ (Type)</option>${options}`;
  } catch (err) {
    console.error("[ADMIN] Failed to load types:", err);
  }
}

async function loadPokemonSpriteLookup() {
  try {
    // Load up to 4 pages (400 pokemon) to match names in Featured Teams
    for (let page = 1; page <= 5; page++) {
      const data = await apiGet(`/pokemon?page=${page}&per_page=100`);
      const items = data.items || [];
      for (const p of items) {
        const key = String(p.name || "").trim().toLowerCase();
        if (key && !state.pokemonByName.has(key)) {
          state.pokemonByName.set(key, getPokemonThumb(p));
        }
      }
      if (!data.pagination?.has_next) break;
    }
  } catch (err) {
    console.warn("[ADMIN] Sprite lookup skipped:", err);
  }
}

async function loadDashboardPreview() {
  const container = document.getElementById("dashboardPokePreview");
  try {
    const data = await apiGet("/pokemon?page=1&per_page=8&sort=national_id&order=asc");
    const items = data.items || [];
    if (!items.length) {
      container.innerHTML = '<div class="pf-state">ChÆ°a cÃ³ dá»¯ liá»‡u PokÃ©mon.</div>';
      return;
    }

    // No type pills on Dashboard quick preview (as requested)
    container.innerHTML = items.map((p) => `
      <button type="button" class="pf-poke-tile" data-poke-id="${p.id}">
        <span class="pf-poke-tile-id">${padId(p.national_id)}</span>
        <img src="${esc(getPokemonThumb(p))}" alt="${esc(p.name)}" loading="lazy" onerror="this.src='./assets/images/pokeball-logo.svg'">
        <span class="pf-poke-tile-name">${esc(p.name)}</span>
      </button>
    `).join("");

    container.querySelectorAll("[data-poke-id]").forEach((tile) => {
      tile.addEventListener("click", () => openPokemonModal(tile.dataset.pokeId));
    });
  } catch (err) {
    container.innerHTML = `<div class="pf-state">KhÃ´ng táº£i Ä‘Æ°á»£c PokÃ©mon: ${esc(err.message)}</div>`;
  }
}

// =========================================================================
// Pokemon List, Detail Modal & CRUD
// =========================================================================

async function loadPokemon() {
  const tbody = document.getElementById("pokemonTableBody");
  tbody.innerHTML = '<tr><td colspan="7" class="pf-state">Äang táº£i dá»¯ liá»‡u PokÃ©mon...</td></tr>';

  const q = new URLSearchParams({
    page: state.pokemon.page,
    per_page: state.pokemon.per_page,
    sort: state.pokemon.sort,
    order: state.pokemon.order
  });
  if (state.pokemon.search) q.set("search", state.pokemon.search);
  if (state.pokemon.type) q.set("type", state.pokemon.type);
  if (state.pokemon.rarity === "legendary") q.set("legendary", "true");
  if (state.pokemon.rarity === "mythical") q.set("mythical", "true");

  try {
    const data = await apiGet(`/pokemon?${q.toString()}`);
    const items = data.items || [];
    state.cache.pokemon.clear();
    items.forEach((p) => state.cache.pokemon.set(String(p.id), p));

    if (!items.length) {
      tbody.innerHTML = '<tr><td colspan="7" class="pf-state">KhÃ´ng tÃ¬m tháº¥y PokÃ©mon phÃ¹ há»£p.</td></tr>';
      renderPagination("pokemonPagination", data.pagination, () => {});
      return;
    }

    tbody.innerHTML = items.map((p) => {
      const rarityBadge = p.is_mythical
        ? '<span class="pf-badge pf-badge-amber">Mythical</span>'
        : p.is_legendary
          ? '<span class="pf-badge pf-badge-red">Legendary</span>'
          : '<span class="pf-badge pf-badge-gray">Standard</span>';
      const galleryCount = getPokemonGallery(p).filter((u) => !u.endsWith("pokeball-logo.svg")).length;

      return `
        <tr class="clickable" data-poke-id="${p.id}">
          <td class="pf-mono" style="color:var(--pf-muted);">${padId(p.national_id)}</td>
          <td>
            <div class="pf-poke-cell">
              <img class="pf-sprite" src="${esc(getPokemonThumb(p))}" alt="${esc(p.name)}" loading="lazy" onerror="this.src='./assets/images/pokeball-logo.svg'">
              <div>
                <div class="pf-name-strong">${esc(p.name)}</div>
                <div style="font-size:11.5px;color:var(--pf-muted);">
                  ${esc(p.slug)}${galleryCount > 1 ? ` Â· <span class="pf-mono">${galleryCount} áº£nh</span>` : ""}
                </div>
              </div>
            </div>
          </td>
          <td><div class="pf-types-row">${renderPokemonTypes(p)}</div></td>
          <td class="pf-mono"><strong>${fmtNum(p.total)}</strong></td>
          <td class="pf-mono" style="font-size:12px;">${formatWeight(p.weight)} / ${formatHeight(p.height)}</td>
          <td>${rarityBadge}</td>
          <td class="no-row-click">
            <div class="pf-row-actions">
              <button type="button" class="pf-btn pf-btn-outline pf-btn-sm" data-edit-poke="${p.id}">Sá»­a</button>
              <button type="button" class="pf-btn pf-btn-danger-outline pf-btn-sm" data-del-poke="${p.id}">XoÃ¡</button>
            </div>
          </td>
        </tr>
      `;
    }).join("");

    tbody.querySelectorAll("tr[data-poke-id]").forEach((row) => {
      row.addEventListener("click", (e) => {
        if (e.target.closest(".no-row-click")) return;
        openPokemonModal(row.dataset.pokeId);
      });
    });
    tbody.querySelectorAll("[data-edit-poke]").forEach((btn) => {
      btn.addEventListener("click", () => openPokemonForm(state.cache.pokemon.get(btn.dataset.editPoke)));
    });
    tbody.querySelectorAll("[data-del-poke]").forEach((btn) => {
      btn.addEventListener("click", () => deleteEntity("pokemon", btn.dataset.delPoke, "PokÃ©mon", () => {
        loadPokemon();
        loadDashboardStats();
        loadDashboardPreview();
      }));
    });

    renderPagination("pokemonPagination", data.pagination, (page) => {
      state.pokemon.page = page;
      loadPokemon();
    });
  } catch (err) {
    tbody.innerHTML = `<tr><td colspan="7" class="pf-state">Lá»—i táº£i dá»¯ liá»‡u: ${esc(err.message)}</td></tr>`;
  }
}

function openPokemonForm(p = null) {
  const isEdit = Boolean(p);
  const stats = p?.stats || {};
  const typesStr = (p?.types || []).map((t) => t.name).join(", ");
  const imageUrlsStr = Array.isArray(p?.image_urls) ? p.image_urls.join("\n") : "";

  openCrudModal(
    isEdit ? `Sá»­a PokÃ©mon: ${p.name}` : "ThÃªm PokÃ©mon má»›i",
    `
      <div class="pf-form-grid">
        <div class="pf-field">
          <label>National ID *</label>
          <input class="pf-input" name="national_id" type="number" required value="${esc(p?.national_id ?? "")}">
        </div>
        <div class="pf-field">
          <label>TÃªn PokÃ©mon *</label>
          <input class="pf-input" name="name" required value="${esc(p?.name ?? "")}">
        </div>
        <div class="pf-field full">
          <label>Há»‡ (ngÄƒn cÃ¡ch báº±ng dáº¥u pháº©y, vd: Grass, Ice)</label>
          <input class="pf-input" name="types" placeholder="Grass, Ice" value="${esc(typesStr)}">
        </div>
        <div class="pf-field">
          <label>Chiá»u cao (m)</label>
          <input class="pf-input" name="height" type="number" step="0.01" value="${esc(p?.height ?? "")}">
        </div>
        <div class="pf-field">
          <label>CÃ¢n náº·ng (kg)</label>
          <input class="pf-input" name="weight" type="number" step="0.01" value="${esc(p?.weight ?? "")}">
        </div>
        <div class="pf-field full">
          <label>Image URL chÃ­nh</label>
          <input class="pf-input" name="image_url" placeholder="https://..." value="${esc(p?.image_url ?? "")}">
        </div>
        <div class="pf-field full">
          <label>Danh sÃ¡ch Image URLs (má»—i dÃ²ng 1 URL)</label>
          <textarea class="pf-textarea" name="image_urls">${esc(imageUrlsStr)}</textarea>
        </div>
        <div class="pf-field"><label>HP</label><input class="pf-input" name="stat_hp" type="number" value="${esc(stats.hp ?? "")}"></div>
        <div class="pf-field"><label>Attack</label><input class="pf-input" name="stat_attack" type="number" value="${esc(stats.attack ?? "")}"></div>
        <div class="pf-field"><label>Defense</label><input class="pf-input" name="stat_defense" type="number" value="${esc(stats.defense ?? "")}"></div>
        <div class="pf-field"><label>Sp. Atk</label><input class="pf-input" name="stat_special_attack" type="number" value="${esc(stats.special_attack ?? stats["special-attack"] ?? "")}"></div>
        <div class="pf-field"><label>Sp. Def</label><input class="pf-input" name="stat_special_defense" type="number" value="${esc(stats.special_defense ?? stats["special-defense"] ?? "")}"></div>
        <div class="pf-field"><label>Speed</label><input class="pf-input" name="stat_speed" type="number" value="${esc(stats.speed ?? "")}"></div>
        <div class="pf-field full pf-check-row">
          <label class="pf-check-label"><input type="checkbox" name="is_legendary" ${p?.is_legendary ? "checked" : ""}> Legendary</label>
          <label class="pf-check-label"><input type="checkbox" name="is_mythical" ${p?.is_mythical ? "checked" : ""}> Mythical</label>
        </div>
      </div>
    `,
    async (form) => {
      const fd = new FormData(form);
      const body = {
        national_id: fd.get("national_id"),
        name: fd.get("name"),
        types: fd.get("types"),
        height: fd.get("height"),
        weight: fd.get("weight"),
        image_url: fd.get("image_url"),
        image_urls: fd.get("image_urls"),
        is_legendary: form.querySelector('[name="is_legendary"]').checked,
        is_mythical: form.querySelector('[name="is_mythical"]').checked,
        stats: {
          hp: fd.get("stat_hp"),
          attack: fd.get("stat_attack"),
          defense: fd.get("stat_defense"),
          "special-attack": fd.get("stat_special_attack"),
          "special-defense": fd.get("stat_special_defense"),
          speed: fd.get("stat_speed")
        }
      };
      await apiRequest(isEdit ? `/admin/pokemon/${p.id}` : "/admin/pokemon", {
        method: isEdit ? "PUT" : "POST",
        body,
        withAuth: true
      });
      showToast(isEdit ? "ÄÃ£ cáº­p nháº­t PokÃ©mon" : "ÄÃ£ thÃªm PokÃ©mon má»›i");
      closeCrudModal();
      loadPokemon();
      loadDashboardStats();
      loadDashboardPreview();
    }
  );
}

async function openPokemonModal(id) {
  const modal = document.getElementById("pokemonModal");
  const body = document.getElementById("modalPokeBody");
  const title = document.getElementById("modalPokeName");
  const pid = document.getElementById("modalPokeId");

  modal.classList.add("open");
  body.innerHTML = '<div class="pf-state">Äang táº£i thÃ´ng tin PokÃ©mon...</div>';

  try {
    const p = await apiGet(`/pokemon/${id}`);
    pid.textContent = padId(p.national_id);
    title.textContent = p.name;

    const statsEntries = Object.entries(p.stats || {});
    const barsHtml = statsEntries.map(([key, val]) => {
      const pct = Math.min(100, Math.round((Number(val) / 255) * 100));
      const label = STAT_LABELS[key] || key;
      return `
        <div class="pf-stat-bar-row">
          <span style="color:var(--pf-muted);font-weight:600;">${esc(label)}</span>
          <strong class="pf-mono">${val}</strong>
          <div class="pf-stat-track"><div class="pf-stat-fill" style="width:${pct}%"></div></div>
        </div>
      `;
    }).join("");

    const gallery = getPokemonGallery(p);
    const primaryImg = gallery[0];
    const galleryHtml = gallery.length > 1
      ? `<div class="pf-gallery-strip">${gallery.map((url, idx) => `
          <button type="button" class="pf-gallery-thumb ${idx === 0 ? "active" : ""}" data-img-url="${esc(url)}">
            <img src="${esc(url)}" alt="${esc(p.name)} ${idx + 1}" onerror="this.src='./assets/images/pokeball-logo.svg'">
          </button>`).join("")}</div>`
      : "";

    body.innerHTML = `
      <div style="display:flex;gap:18px;align-items:center;margin-bottom:14px;flex-wrap:wrap;">
        <div style="width:128px;height:128px;background:var(--pf-bg);border:1px solid var(--pf-border);border-radius:12px;display:flex;align-items:center;justify-content:center;padding:8px;">
          <img id="modalPokeMainImg" src="${esc(primaryImg)}" alt="${esc(p.name)}" style="max-width:100%;max-height:100%;object-fit:contain;" onerror="this.src='./assets/images/pokeball-logo.svg'">
        </div>
        <div style="flex:1;min-width:180px;">
          <div class="pf-types-row" style="margin-bottom:10px;">${renderPokemonTypes(p)}</div>
          <div style="font-size:13px;color:var(--pf-ink-2);display:grid;grid-template-columns:repeat(2,auto);gap:6px 18px;">
            <div><span style="color:var(--pf-muted);">Chiá»u cao:</span> <strong class="pf-mono">${formatHeight(p.height)}</strong></div>
            <div><span style="color:var(--pf-muted);">CÃ¢n náº·ng:</span> <strong class="pf-mono">${formatWeight(p.weight)}</strong></div>
            <div><span style="color:var(--pf-muted);">Tá»•ng BST:</span> <strong class="pf-mono" style="color:var(--pf-red);">${fmtNum(p.total)}</strong></div>
            <div><span style="color:var(--pf-muted);">Slug:</span> <span class="pf-mono" style="font-size:12px;">${esc(p.slug)}</span></div>
          </div>
        </div>
      </div>
      ${galleryHtml}
      <h4 style="margin:0 0 12px;font-size:13px;text-transform:uppercase;letter-spacing:0.05em;color:var(--pf-muted);">Base Stats</h4>
      ${barsHtml || '<p style="color:var(--pf-muted);">KhÃ´ng cÃ³ dá»¯ liá»‡u chá»‰ sá»‘.</p>'}
    `;

    const mainImg = document.getElementById("modalPokeMainImg");
    body.querySelectorAll(".pf-gallery-thumb").forEach((btn) => {
      btn.addEventListener("click", () => {
        body.querySelectorAll(".pf-gallery-thumb").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        if (mainImg) mainImg.src = btn.dataset.imgUrl;
      });
    });
  } catch (err) {
    body.innerHTML = `<div class="pf-state">KhÃ´ng táº£i Ä‘Æ°á»£c chi tiáº¿t: ${esc(err.message)}</div>`;
  }
}

// =========================================================================
// Moves CRUD
// =========================================================================

async function loadMoves() {
  const tbody = document.getElementById("movesTableBody");
  tbody.innerHTML = '<tr><td colspan="8" class="pf-state">Äang táº£i dá»¯ liá»‡u Moves...</td></tr>';

  const q = new URLSearchParams({ page: state.moves.page, per_page: state.moves.per_page, sort: "name", order: "asc" });
  if (state.moves.search) q.set("search", state.moves.search);
  if (state.moves.type) q.set("type", state.moves.type);
  if (state.moves.category) q.set("category", state.moves.category);

  try {
    const data = await apiGet(`/moves?${q.toString()}`);
    const items = data.items || [];
    state.cache.moves.clear();
    items.forEach((m) => state.cache.moves.set(String(m.id), m));

    if (!items.length) {
      tbody.innerHTML = '<tr><td colspan="8" class="pf-state">KhÃ´ng tÃ¬m tháº¥y chiÃªu thá»©c phÃ¹ há»£p.</td></tr>';
      renderPagination("movesPagination", data.pagination, () => {});
      return;
    }

    tbody.innerHTML = items.map((m) => `
      <tr>
        <td class="pf-name-strong">${esc(m.name)}</td>
        <td>${typePill(m.type)}</td>
        <td>${categoryPill(m.category)}</td>
        <td class="pf-mono">${m.power ?? "â€”"}</td>
        <td class="pf-mono">${m.accuracy ?? "â€”"}</td>
        <td class="pf-mono">${m.pp ?? "â€”"}</td>
        <td class="pf-desc-cell">${esc(m.description || "â€”")}</td>
        <td>
          <div class="pf-row-actions">
            <button type="button" class="pf-btn pf-btn-outline pf-btn-sm" data-edit-move="${m.id}">Sá»­a</button>
            <button type="button" class="pf-btn pf-btn-danger-outline pf-btn-sm" data-del-move="${m.id}">XoÃ¡</button>
          </div>
        </td>
      </tr>
    `).join("");

    tbody.querySelectorAll("[data-edit-move]").forEach((btn) => {
      btn.addEventListener("click", () => openMoveForm(state.cache.moves.get(btn.dataset.editMove)));
    });
    tbody.querySelectorAll("[data-del-move]").forEach((btn) => {
      btn.addEventListener("click", () => deleteEntity("moves", btn.dataset.delMove, "Move", () => {
        loadMoves();
        loadDashboardStats();
      }));
    });

    renderPagination("movesPagination", data.pagination, (page) => {
      state.moves.page = page;
      loadMoves();
    });
  } catch (err) {
    tbody.innerHTML = `<tr><td colspan="8" class="pf-state">Lá»—i táº£i dá»¯ liá»‡u: ${esc(err.message)}</td></tr>`;
  }
}

function openMoveForm(m = null) {
  const isEdit = Boolean(m);
  const typeOptions = state.types
    .map((t) => `<option value="${esc(t.name)}" ${m?.type?.name === t.name ? "selected" : ""}>${esc(t.name)}</option>`)
    .join("");

  openCrudModal(
    isEdit ? `Sá»­a Move: ${m.name}` : "ThÃªm Move má»›i",
    `
      <div class="pf-form-grid">
        <div class="pf-field full">
          <label>TÃªn chiÃªu thá»©c *</label>
          <input class="pf-input" name="name" required value="${esc(m?.name ?? "")}">
        </div>
        <div class="pf-field">
          <label>Há»‡ (Type)</label>
          <select class="pf-select" name="type_name" style="width:100%;">
            <option value="">-- Chá»n há»‡ --</option>${typeOptions}
          </select>
        </div>
        <div class="pf-field">
          <label>NhÃ³m (Category)</label>
          <select class="pf-select" name="category" style="width:100%;">
            <option value="Physical" ${m?.category === "Physical" ? "selected" : ""}>Physical</option>
            <option value="Special" ${m?.category === "Special" ? "selected" : ""}>Special</option>
            <option value="Status" ${m?.category === "Status" ? "selected" : ""}>Status</option>
          </select>
        </div>
        <div class="pf-field"><label>Power</label><input class="pf-input" name="power" type="number" value="${esc(m?.power ?? "")}"></div>
        <div class="pf-field"><label>Accuracy</label><input class="pf-input" name="accuracy" type="number" value="${esc(m?.accuracy ?? "")}"></div>
        <div class="pf-field"><label>PP</label><input class="pf-input" name="pp" type="number" value="${esc(m?.pp ?? "")}"></div>
        <div class="pf-field"><label>Priority</label><input class="pf-input" name="priority" type="number" value="${esc(m?.priority ?? 0)}"></div>
        <div class="pf-field full">
          <label>MÃ´ táº£</label>
          <textarea class="pf-textarea" name="description">${esc(m?.description ?? "")}</textarea>
        </div>
      </div>
    `,
    async (form) => {
      const fd = new FormData(form);
      const body = Object.fromEntries(fd.entries());
      await apiRequest(isEdit ? `/admin/moves/${m.id}` : "/admin/moves", {
        method: isEdit ? "PUT" : "POST",
        body,
        withAuth: true
      });
      showToast(isEdit ? "ÄÃ£ cáº­p nháº­t Move" : "ÄÃ£ thÃªm Move má»›i");
      closeCrudModal();
      loadMoves();
      loadDashboardStats();
    }
  );
}

// =========================================================================
// Abilities CRUD
// =========================================================================

async function loadAbilities() {
  const tbody = document.getElementById("abilitiesTableBody");
  tbody.innerHTML = '<tr><td colspan="5" class="pf-state">Äang táº£i dá»¯ liá»‡u Abilities...</td></tr>';

  const q = new URLSearchParams({ page: state.abilities.page, per_page: state.abilities.per_page, sort: "name", order: "asc" });
  if (state.abilities.search) q.set("search", state.abilities.search);

  try {
    const data = await apiGet(`/abilities?${q.toString()}`);
    const items = data.items || [];
    state.cache.abilities.clear();
    items.forEach((a) => state.cache.abilities.set(String(a.id), a));

    if (!items.length) {
      tbody.innerHTML = '<tr><td colspan="5" class="pf-state">KhÃ´ng tÃ¬m tháº¥y Ä‘áº·c tÃ­nh phÃ¹ há»£p.</td></tr>';
      renderPagination("abilitiesPagination", data.pagination, () => {});
      return;
    }

    tbody.innerHTML = items.map((a) => `
      <tr>
        <td class="pf-name-strong">${esc(a.name)}</td>
        <td class="pf-mono" style="font-size:12px;color:var(--pf-muted);">${esc(a.slug)}</td>
        <td class="pf-mono">${fmtNum(a.pokemon_count ?? 0)}</td>
        <td class="pf-desc-cell">${esc(a.description || "â€”")}</td>
        <td>
          <div class="pf-row-actions">
            <button type="button" class="pf-btn pf-btn-outline pf-btn-sm" data-edit-ability="${a.id}">Sá»­a</button>
            <button type="button" class="pf-btn pf-btn-danger-outline pf-btn-sm" data-del-ability="${a.id}">XoÃ¡</button>
          </div>
        </td>
      </tr>
    `).join("");

    tbody.querySelectorAll("[data-edit-ability]").forEach((btn) => {
      btn.addEventListener("click", () => openAbilityForm(state.cache.abilities.get(btn.dataset.editAbility)));
    });
    tbody.querySelectorAll("[data-del-ability]").forEach((btn) => {
      btn.addEventListener("click", () => deleteEntity("abilities", btn.dataset.delAbility, "Ability", () => {
        loadAbilities();
        loadDashboardStats();
      }));
    });

    renderPagination("abilitiesPagination", data.pagination, (page) => {
      state.abilities.page = page;
      loadAbilities();
    });
  } catch (err) {
    tbody.innerHTML = `<tr><td colspan="5" class="pf-state">Lá»—i táº£i dá»¯ liá»‡u: ${esc(err.message)}</td></tr>`;
  }
}

function openAbilityForm(a = null) {
  const isEdit = Boolean(a);
  openCrudModal(
    isEdit ? `Sá»­a Ability: ${a.name}` : "ThÃªm Ability má»›i",
    `
      <div class="pf-form-grid">
        <div class="pf-field">
          <label>TÃªn Ability *</label>
          <input class="pf-input" name="name" required value="${esc(a?.name ?? "")}">
        </div>
        <div class="pf-field">
          <label>Sá»‘ lÆ°á»£ng PokÃ©mon</label>
          <input class="pf-input" name="pokemon_count" type="number" value="${esc(a?.pokemon_count ?? "")}">
        </div>
        <div class="pf-field full">
          <label>MÃ´ táº£</label>
          <textarea class="pf-textarea" name="description">${esc(a?.description ?? "")}</textarea>
        </div>
      </div>
    `,
    async (form) => {
      const fd = new FormData(form);
      await apiRequest(isEdit ? `/admin/abilities/${a.id}` : "/admin/abilities", {
        method: isEdit ? "PUT" : "POST",
        body: Object.fromEntries(fd.entries()),
        withAuth: true
      });
      showToast(isEdit ? "ÄÃ£ cáº­p nháº­t Ability" : "ÄÃ£ thÃªm Ability má»›i");
      closeCrudModal();
      loadAbilities();
      loadDashboardStats();
    }
  );
}

// =========================================================================
// Items CRUD
// =========================================================================

async function loadItems() {
  const tbody = document.getElementById("itemsTableBody");
  tbody.innerHTML = '<tr><td colspan="5" class="pf-state">Äang táº£i dá»¯ liá»‡u Items...</td></tr>';

  const q = new URLSearchParams({ page: state.items.page, per_page: state.items.per_page, sort: "name", order: "asc" });
  if (state.items.search) q.set("search", state.items.search);

  try {
    const data = await apiGet(`/items?${q.toString()}`);
    const items = data.items || [];
    state.cache.items.clear();
    items.forEach((it) => state.cache.items.set(String(it.id), it));

    if (!items.length) {
      tbody.innerHTML = '<tr><td colspan="5" class="pf-state">KhÃ´ng tÃ¬m tháº¥y váº­t pháº©m phÃ¹ há»£p.</td></tr>';
      renderPagination("itemsPagination", data.pagination, () => {});
      return;
    }

    tbody.innerHTML = items.map((it) => `
      <tr>
        <td>
          <div class="pf-poke-cell">
            <img class="pf-sprite" style="width:36px;height:36px;" src="${esc(it.image_url || "./assets/images/pokeball-logo.svg")}" alt="${esc(it.name)}" loading="lazy" onerror="this.src='./assets/images/pokeball-logo.svg'">
            <span class="pf-name-strong">${esc(it.name)}</span>
          </div>
        </td>
        <td><span class="pf-badge pf-badge-gray">${esc(it.category || "â€”")}</span></td>
        <td class="pf-mono">${it.vp ?? "â€”"}</td>
        <td class="pf-desc-cell">${esc(it.description || "â€”")}</td>
        <td>
          <div class="pf-row-actions">
            <button type="button" class="pf-btn pf-btn-outline pf-btn-sm" data-edit-item="${it.id}">Sá»­a</button>
            <button type="button" class="pf-btn pf-btn-danger-outline pf-btn-sm" data-del-item="${it.id}">XoÃ¡</button>
          </div>
        </td>
      </tr>
    `).join("");

    tbody.querySelectorAll("[data-edit-item]").forEach((btn) => {
      btn.addEventListener("click", () => openItemForm(state.cache.items.get(btn.dataset.editItem)));
    });
    tbody.querySelectorAll("[data-del-item]").forEach((btn) => {
      btn.addEventListener("click", () => deleteEntity("items", btn.dataset.delItem, "Item", () => {
        loadItems();
        loadDashboardStats();
      }));
    });

    renderPagination("itemsPagination", data.pagination, (page) => {
      state.items.page = page;
      loadItems();
    });
  } catch (err) {
    tbody.innerHTML = `<tr><td colspan="5" class="pf-state">Lá»—i táº£i dá»¯ liá»‡u: ${esc(err.message)}</td></tr>`;
  }
}

function openItemForm(it = null) {
  const isEdit = Boolean(it);
  openCrudModal(
    isEdit ? `Sá»­a Item: ${it.name}` : "ThÃªm Item má»›i",
    `
      <div class="pf-form-grid">
        <div class="pf-field full">
          <label>TÃªn váº­t pháº©m *</label>
          <input class="pf-input" name="name" required value="${esc(it?.name ?? "")}">
        </div>
        <div class="pf-field">
          <label>NhÃ³m (Category)</label>
          <input class="pf-input" name="category" placeholder="Mega Stone, Held Item..." value="${esc(it?.category ?? "")}">
        </div>
        <div class="pf-field">
          <label>VP</label>
          <input class="pf-input" name="vp" type="number" value="${esc(it?.vp ?? "")}">
        </div>
        <div class="pf-field full">
          <label>Image URL</label>
          <input class="pf-input" name="image_url" placeholder="https://assets.pokechamp.gg/..." value="${esc(it?.image_url ?? "")}">
        </div>
        <div class="pf-field full">
          <label>MÃ´ táº£</label>
          <textarea class="pf-textarea" name="description">${esc(it?.description ?? "")}</textarea>
        </div>
      </div>
    `,
    async (form) => {
      const fd = new FormData(form);
      await apiRequest(isEdit ? `/admin/items/${it.id}` : "/admin/items", {
        method: isEdit ? "PUT" : "POST",
        body: Object.fromEntries(fd.entries()),
        withAuth: true
      });
      showToast(isEdit ? "ÄÃ£ cáº­p nháº­t Item" : "ÄÃ£ thÃªm Item má»›i");
      closeCrudModal();
      loadItems();
      loadDashboardStats();
    }
  );
}

// =========================================================================
// Types & Natures
// =========================================================================

async function loadMeta() {
  const typesGrid = document.getElementById("typesGrid");
  const naturesBody = document.getElementById("naturesTableBody");

  try {
    if (!state.types.length) await loadTypesCache();
    typesGrid.innerHTML = state.types.length
      ? state.types.map((t) => {
          const color = getTypeColor(t.name, t.color);
          const icon = getTypeIconUrl(t.name);
          return `
            <div class="pf-type-swatch" style="border-left:4px solid ${esc(color)};">
              ${icon ? `<img src="${esc(icon)}" alt="${esc(t.name)}" style="width:24px;height:24px;object-fit:contain;flex-shrink:0;" onerror="this.style.display='none'">` : `<span class="pf-swatch-dot" style="background:${esc(color)};"></span>`}
              <div style="min-width:0;">
                <div style="margin-bottom:3px;">${renderSingleTypePill(t.name, color, null)}</div>
                <div class="pf-mono" style="font-size:11px;color:var(--pf-muted);">${esc(color)}</div>
              </div>
            </div>
          `;
        }).join("")
      : '<div class="pf-state">ChÆ°a cÃ³ dá»¯ liá»‡u Types.</div>';
  } catch (err) {
    typesGrid.innerHTML = `<div class="pf-state">Lá»—i: ${esc(err.message)}</div>`;
  }

  try {
    const data = await apiGet("/natures?per_page=100");
    const items = data.items || [];
    naturesBody.innerHTML = items.length
      ? items.map((n) => `
          <tr>
            <td class="pf-name-strong">${esc(n.name)}</td>
            <td>${n.increased_stat ? `<span class="pf-badge pf-badge-green">+ ${esc(n.increased_stat)}</span>` : '<span style="color:var(--pf-muted);">Trung tÃ­nh</span>'}</td>
            <td>${n.decreased_stat ? `<span class="pf-badge pf-badge-red">âˆ’ ${esc(n.decreased_stat)}</span>` : '<span style="color:var(--pf-muted);">Trung tÃ­nh</span>'}</td>
          </tr>
        `).join("")
      : '<tr><td colspan="3" class="pf-state">ChÆ°a cÃ³ dá»¯ liá»‡u Natures.</td></tr>';
  } catch (err) {
    naturesBody.innerHTML = `<tr><td colspan="3" class="pf-state">Lá»—i: ${esc(err.message)}</td></tr>`;
  }
}

// =========================================================================
// Featured Teams (Clickable Lineup Modal + CRUD)
// =========================================================================

function parseTeamMembers(imageAlts = []) {
  // Pattern in pokechamp image_alts: [type1, (type2), PokemonName, ItemName, ...]
  const members = [];
  let pendingTypes = [];

  for (let i = 0; i < imageAlts.length; i++) {
    const label = String(imageAlts[i] || "").trim();
    if (!label) continue;
    if (CORE_TYPES.has(label.toLowerCase())) {
      pendingTypes.push(label);
    } else {
      const pokemonName = label;
      const next = i + 1 < imageAlts.length ? String(imageAlts[i + 1] || "").trim() : "";
      let itemName = null;
      if (next && !CORE_TYPES.has(next.toLowerCase())) {
        itemName = next;
        i++;
      }
      members.push({ name: pokemonName, types: pendingTypes, item: itemName });
      pendingTypes = [];
    }
  }
  return members;
}

function findSpriteForTeamMember(name) {
  const key = String(name || "").toLowerCase().trim();
  if (state.pokemonByName.has(key)) return state.pokemonByName.get(key);
  const stripped = key.replace(/\s*\(.*?\)\s*/g, "").trim();
  if (state.pokemonByName.has(stripped)) return state.pokemonByName.get(stripped);
  return "./assets/images/pokeball-logo.svg";
}

async function openTeamModal(teamId) {
  const modal = document.getElementById("teamModal");
  const body = document.getElementById("teamModalBody");
  const titleEl = document.getElementById("teamModalTitle");
  const codeEl = document.getElementById("teamModalCode");

  modal.classList.add("open");
  body.innerHTML = '<div class="pf-state">Äang táº£i thÃ´ng tin Ä‘á»™i hÃ¬nh...</div>';

  try {
    const team = await apiGet(`/featured-teams/${teamId}`);
    titleEl.textContent = team.title;
    codeEl.textContent = team.rental_code;

    const members = parseTeamMembers(team.image_alts || []);
    const slotsHtml = members.length
      ? `<div class="pf-team-slot-grid">${members.map((m) => `
          <div class="pf-team-slot">
            <img class="pf-team-slot-img" src="${esc(findSpriteForTeamMember(m.name))}" alt="${esc(m.name)}" onerror="this.src='./assets/images/pokeball-logo.svg'">
            <div style="min-width:0;flex:1;">
              <div style="font-weight:700;font-size:13.5px;color:var(--pf-ink);">${esc(m.name)}</div>
              <div class="pf-types-row" style="margin:4px 0;">
                ${m.types.map((tn) => renderSingleTypePill(tn)).join("")}
              </div>
              <div style="font-size:12px;color:var(--pf-muted);">Item: <strong style="color:var(--pf-ink-2);">${esc(m.item || "â€”")}</strong></div>
            </div>
          </div>
        `).join("")}</div>`
      : '<p style="color:var(--pf-muted);">ChÆ°a cÃ³ danh sÃ¡ch PokÃ©mon chi tiáº¿t.</p>';

    const linksHtml = (team.author_links || []).length
      ? `<div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:12px;">
          ${team.author_links.map((a) => `<a class="pf-btn pf-btn-outline pf-btn-sm" href="${esc(a.url || "#")}" target="_blank" rel="noopener noreferrer">${esc(a.text || a.url || "Link")}</a>`).join("")}
        </div>`
      : "";

    body.innerHTML = `
      <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:14px;">
        <span class="pf-badge pf-badge-red">${esc(team.source || "PokeChamp")}</span>
        <span style="font-size:12px;color:var(--pf-muted);">Cáº­p nháº­t: ${formatDateTime(team.updated_at)}</span>
      </div>
      ${slotsHtml}
      ${team.raw_text ? `<div style="font-size:12.5px;color:var(--pf-muted);background:var(--pf-bg);border:1px solid var(--pf-border);border-radius:8px;padding:10px 12px;">${esc(team.raw_text)}</div>` : ""}
      ${linksHtml}
    `;
  } catch (err) {
    body.innerHTML = `<div class="pf-state">KhÃ´ng táº£i Ä‘Æ°á»£c Ä‘á»™i hÃ¬nh: ${esc(err.message)}</div>`;
  }
}

async function loadFeaturedTeams() {
  const grid = document.getElementById("featuredTeamsGrid");
  grid.innerHTML = '<div class="pf-state">Äang táº£i Featured Teams...</div>';

  const q = new URLSearchParams({ page: state.teams.page, per_page: state.teams.per_page, sort: "title", order: "asc" });
  if (state.teams.search) q.set("search", state.teams.search);

  try {
    const data = await apiGet(`/featured-teams?${q.toString()}`);
    const items = data.items || [];
    state.cache.teams.clear();
    items.forEach((t) => state.cache.teams.set(String(t.id), t));

    if (!items.length) {
      grid.innerHTML = '<div class="pf-state">KhÃ´ng tÃ¬m tháº¥y Ä‘á»™i hÃ¬nh phÃ¹ há»£p.</div>';
      renderPagination("teamsPagination", data.pagination, () => {});
      return;
    }

    grid.innerHTML = items.map((team) => {
      const members = parseTeamMembers(team.image_alts || []);
      const previewChips = members.slice(0, 6).map((m) => `
        <span class="pf-team-member-chip">
          <img src="${esc(findSpriteForTeamMember(m.name))}" alt="" onerror="this.src='./assets/images/pokeball-logo.svg'">
          ${esc(m.name)}
        </span>
      `).join("");

      return `
        <div class="pf-team-card clickable" data-team-id="${team.id}">
          <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;">
            <span class="pf-rental-code">${esc(team.rental_code)}</span>
            <span class="pf-badge pf-badge-red">${esc(team.source || "PokeChamp")}</span>
          </div>
          <h4 style="margin:0;font-size:15px;font-weight:700;color:var(--pf-ink);">${esc(team.title)}</h4>
          ${previewChips ? `<div class="pf-team-members">${previewChips}</div>` : ""}
          <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;margin-top:auto;padding-top:6px;border-top:1px solid var(--pf-border);">
            <span style="font-size:11.5px;color:var(--pf-muted);">Nháº¥n Ä‘á»ƒ xem Ä‘á»™i hÃ¬nh</span>
            <div class="pf-row-actions no-row-click">
              <button type="button" class="pf-btn pf-btn-outline pf-btn-sm" data-edit-team="${team.id}">Sá»­a</button>
              <button type="button" class="pf-btn pf-btn-danger-outline pf-btn-sm" data-del-team="${team.id}">XoÃ¡</button>
            </div>
          </div>
        </div>
      `;
    }).join("");

    grid.querySelectorAll("[data-team-id]").forEach((card) => {
      card.addEventListener("click", (e) => {
        if (e.target.closest(".no-row-click")) return;
        openTeamModal(card.dataset.teamId);
      });
    });
    grid.querySelectorAll("[data-edit-team]").forEach((btn) => {
      btn.addEventListener("click", () => openTeamForm(state.cache.teams.get(btn.dataset.editTeam)));
    });
    grid.querySelectorAll("[data-del-team]").forEach((btn) => {
      btn.addEventListener("click", () => deleteEntity("featured-teams", btn.dataset.delTeam, "Featured Team", () => {
        loadFeaturedTeams();
        loadDashboardStats();
      }));
    });

    renderPagination("teamsPagination", data.pagination, (page) => {
      state.teams.page = page;
      loadFeaturedTeams();
    });
  } catch (err) {
    grid.innerHTML = `<div class="pf-state">Lá»—i táº£i dá»¯ liá»‡u: ${esc(err.message)}</div>`;
  }
}

function openTeamForm(team = null) {
  const isEdit = Boolean(team);
  openCrudModal(
    isEdit ? `Sá»­a Ä‘á»™i hÃ¬nh: ${team.rental_code}` : "ThÃªm Featured Team má»›i",
    `
      <div class="pf-form-grid">
        <div class="pf-field full">
          <label>TiÃªu Ä‘á» *</label>
          <input class="pf-input" name="title" required value="${esc(team?.title ?? "")}">
        </div>
        <div class="pf-field">
          <label>Rental Code *</label>
          <input class="pf-input pf-mono" name="rental_code" required value="${esc(team?.rental_code ?? "")}">
        </div>
        <div class="pf-field">
          <label>Nguá»“n</label>
          <input class="pf-input" name="source" value="${esc(team?.source ?? "PokeChamp")}">
        </div>
        <div class="pf-field full">
          <label>Image Alts (ngÄƒn cÃ¡ch báº±ng dáº¥u pháº©y)</label>
          <textarea class="pf-textarea" name="image_alts">${esc((team?.image_alts || []).join(", "))}</textarea>
        </div>
        <div class="pf-field full">
          <label>Ghi chÃº / Raw text</label>
          <textarea class="pf-textarea" name="raw_text">${esc(team?.raw_text ?? "")}</textarea>
        </div>
      </div>
    `,
    async (form) => {
      const fd = new FormData(form);
      await apiRequest(isEdit ? `/admin/featured-teams/${team.id}` : "/admin/featured-teams", {
        method: isEdit ? "PUT" : "POST",
        body: Object.fromEntries(fd.entries()),
        withAuth: true
      });
      showToast(isEdit ? "ÄÃ£ cáº­p nháº­t Ä‘á»™i hÃ¬nh" : "ÄÃ£ thÃªm Ä‘á»™i hÃ¬nh má»›i");
      closeCrudModal();
      loadFeaturedTeams();
      loadDashboardStats();
    }
  );
}

// =========================================================================
// Users & Role Management + Audit Logs
// =========================================================================

async function loadUsers() {
  const tbody = document.getElementById("usersTableBody");
  tbody.innerHTML = '<tr><td colspan="5" class="pf-state">Äang táº£i danh sÃ¡ch tÃ i khoáº£n...</td></tr>';

  const q = new URLSearchParams({ page: state.users.page, per_page: state.users.per_page });
  if (state.users.search) q.set("search", state.users.search);
  if (state.users.role) q.set("role", state.users.role);
  if (state.users.is_active !== "") q.set("is_active", state.users.is_active);

  try {
    const data = await apiGet(`/admin/users?${q.toString()}`, true);
    const items = data.items || [];
    state.cache.users.clear();
    items.forEach((u) => state.cache.users.set(String(u.id), u));

    if (!items.length) {
      tbody.innerHTML = '<tr><td colspan="5" class="pf-state">KhÃ´ng tÃ¬m tháº¥y tÃ i khoáº£n phÃ¹ há»£p.</td></tr>';
      renderPagination("usersPagination", data.pagination, () => {});
      return;
    }

    tbody.innerHTML = items.map((u) => {
      const isSelf = state.currentUser && state.currentUser.id === u.id;
      return `
        <tr>
          <td>
            <div style="font-weight:600;color:var(--pf-ink);">${esc(u.email)} ${isSelf ? '<span class="pf-badge pf-badge-blue">Báº¡n</span>' : ""}</div>
            <div style="font-size:11.5px;color:var(--pf-muted);">${esc(u.display_name || "ChÆ°a Ä‘áº·t tÃªn")}</div>
          </td>
          <td><span class="pf-badge ${u.role === "admin" ? "pf-badge-red" : "pf-badge-gray"}">${esc(u.role)}</span></td>
          <td><span class="pf-badge ${u.is_active ? "pf-badge-green" : "pf-badge-amber"}">${u.is_active ? "Hoáº¡t Ä‘á»™ng" : "ÄÃ£ khoÃ¡"}</span></td>
          <td style="font-size:12px;color:var(--pf-muted);">${formatDateTime(u.created_at)}</td>
          <td>
            <div class="pf-row-actions">
              <button type="button" class="pf-btn pf-btn-outline pf-btn-sm" data-edit-user="${u.id}">PhÃ¢n quyá»n / Sá»­a</button>
              <button type="button" class="pf-btn pf-btn-danger-outline pf-btn-sm" data-del-user="${u.id}" ${isSelf ? "disabled" : ""}>XoÃ¡</button>
            </div>
          </td>
        </tr>
      `;
    }).join("");

    tbody.querySelectorAll("[data-edit-user]").forEach((btn) => {
      btn.addEventListener("click", () => openUserForm(state.cache.users.get(btn.dataset.editUser)));
    });
    tbody.querySelectorAll("[data-del-user]").forEach((btn) => {
      btn.addEventListener("click", () => deleteEntity("users", btn.dataset.delUser, "tÃ i khoáº£n", () => {
        loadUsers();
        loadDashboardStats();
        loadAuditLogs();
      }));
    });

    renderPagination("usersPagination", data.pagination, (page) => {
      state.users.page = page;
      loadUsers();
    });
  } catch (err) {
    tbody.innerHTML = `<tr><td colspan="5" class="pf-state">Lá»—i táº£i users: ${esc(err.message)}</td></tr>`;
  }
}

function openUserForm(u) {
  if (!u) return;
  openCrudModal(
    `PhÃ¢n quyá»n & Sá»­a: ${u.email}`,
    `
      <div class="pf-form-grid">
        <div class="pf-field full">
          <label>Email</label>
          <input class="pf-input" disabled value="${esc(u.email)}">
        </div>
        <div class="pf-field full">
          <label>TÃªn hiá»ƒn thá»‹</label>
          <input class="pf-input" name="display_name" value="${esc(u.display_name ?? "")}">
        </div>
        <div class="pf-field">
          <label>Quyá»n (Role)</label>
          <select class="pf-select" name="role" style="width:100%;">
            <option value="user" ${u.role === "user" ? "selected" : ""}>user</option>
            <option value="admin" ${u.role === "admin" ? "selected" : ""}>admin</option>
          </select>
        </div>
        <div class="pf-field">
          <label>Tráº¡ng thÃ¡i</label>
          <select class="pf-select" name="is_active" style="width:100%;">
            <option value="true" ${u.is_active ? "selected" : ""}>Hoáº¡t Ä‘á»™ng</option>
            <option value="false" ${!u.is_active ? "selected" : ""}>KhoÃ¡ tÃ i khoáº£n</option>
          </select>
        </div>
      </div>
    `,
    async (form) => {
      const fd = new FormData(form);
      await apiRequest(`/admin/users/${u.id}`, {
        method: "PUT",
        body: {
          display_name: fd.get("display_name"),
          role: fd.get("role"),
          is_active: fd.get("is_active") === "true"
        },
        withAuth: true
      });
      showToast(`ÄÃ£ cáº­p nháº­t quyá»n cho ${u.email}`);
      closeCrudModal();
      loadUsers();
      loadDashboardStats();
      loadAuditLogs();
    }
  );
}

async function loadAuditLogs() {
  const tbody = document.getElementById("auditLogsTableBody");
  try {
    const data = await apiGet("/admin/audit-logs?per_page=10", true);
    const items = data.items || [];
    if (!items.length) {
      tbody.innerHTML = '<tr><td colspan="5" class="pf-state">ChÆ°a cÃ³ nháº­t kÃ½ thao tÃ¡c nÃ o.</td></tr>';
      return;
    }
    tbody.innerHTML = items.map((l) => `
      <tr>
        <td style="font-size:12px;white-space:nowrap;">${formatDateTime(l.created_at)}</td>
        <td><span class="pf-badge pf-badge-gray">${esc(l.action)}</span></td>
        <td class="pf-mono" style="font-size:12px;">${esc(l.entity_type || "â€”")}${l.entity_id ? ` #${l.entity_id}` : ""}</td>
        <td class="pf-desc-cell">${esc(l.description || "â€”")}</td>
        <td style="font-size:12px;color:var(--pf-muted);">${esc(l.user_email || "system")}</td>
      </tr>
    `).join("");
  } catch (err) {
    tbody.innerHTML = `<tr><td colspan="5" class="pf-state">Lá»—i táº£i nháº­t kÃ½: ${esc(err.message)}</td></tr>`;
  }
}

async function deleteEntity(resource, id, label, onSuccess) {
  if (!window.confirm(`Báº¡n cháº¯c cháº¯n muá»‘n xoÃ¡ ${label} nÃ y?`)) return;
  try {
    await apiRequest(`/admin/${resource}/${id}`, { method: "DELETE", withAuth: true });
    showToast(`ÄÃ£ xoÃ¡ ${label}`);
    onSuccess?.();
  } catch (err) {
    showToast(err.message || `KhÃ´ng thá»ƒ xoÃ¡ ${label}`, true);
  }
}

// =========================================================================
// Controls & Boot
// =========================================================================

function bindControls() {
  document.getElementById("btnRefreshDashboard")?.addEventListener("click", () => {
    loadDashboardStats();
    loadHealth();
    loadDashboardPreview();
  });

  document.getElementById("btnRecheckHealth")?.addEventListener("click", () => {
    loadHealth();
    loadDashboardStats();
    loadAuditLogs();
  });

  // Add buttons
  document.getElementById("btnAddPokemon")?.addEventListener("click", () => openPokemonForm(null));
  document.getElementById("btnAddMove")?.addEventListener("click", () => openMoveForm(null));
  document.getElementById("btnAddAbility")?.addEventListener("click", () => openAbilityForm(null));
  document.getElementById("btnAddItem")?.addEventListener("click", () => openItemForm(null));
  document.getElementById("btnAddTeam")?.addEventListener("click", () => openTeamForm(null));

  // CRUD Form submit
  document.getElementById("crudForm")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (!state.crudSubmitHandler) return;
    const saveBtn = document.getElementById("crudSaveBtn");
    saveBtn.disabled = true;
    try {
      await state.crudSubmitHandler(e.currentTarget);
    } catch (err) {
      showToast(err.message || "CÃ³ lá»—i xáº£y ra", true);
    } finally {
      saveBtn.disabled = false;
    }
  });

  // Pokemon controls
  document.getElementById("pokeSearch")?.addEventListener("input", debounce((e) => {
    state.pokemon.search = e.target.value.trim();
    state.pokemon.page = 1;
    loadPokemon();
  }));
  document.getElementById("pokeTypeFilter")?.addEventListener("change", (e) => {
    state.pokemon.type = e.target.value;
    state.pokemon.page = 1;
    loadPokemon();
  });
  document.getElementById("pokeRarityFilter")?.addEventListener("change", (e) => {
    state.pokemon.rarity = e.target.value;
    state.pokemon.page = 1;
    loadPokemon();
  });
  document.getElementById("pokeSort")?.addEventListener("change", (e) => {
    const [sort, order] = e.target.value.split(":");
    state.pokemon.sort = sort;
    state.pokemon.order = order;
    state.pokemon.page = 1;
    loadPokemon();
  });

  // Moves controls
  document.getElementById("moveSearch")?.addEventListener("input", debounce((e) => {
    state.moves.search = e.target.value.trim();
    state.moves.page = 1;
    loadMoves();
  }));
  document.getElementById("moveTypeFilter")?.addEventListener("change", (e) => {
    state.moves.type = e.target.value;
    state.moves.page = 1;
    loadMoves();
  });
  document.getElementById("moveCategoryFilter")?.addEventListener("change", (e) => {
    state.moves.category = e.target.value;
    state.moves.page = 1;
    loadMoves();
  });

  // Abilities, Items, Featured Teams
  document.getElementById("abilitySearch")?.addEventListener("input", debounce((e) => {
    state.abilities.search = e.target.value.trim();
    state.abilities.page = 1;
    loadAbilities();
  }));
  document.getElementById("itemSearch")?.addEventListener("input", debounce((e) => {
    state.items.search = e.target.value.trim();
    state.items.page = 1;
    loadItems();
  }));
  document.getElementById("teamSearch")?.addEventListener("input", debounce((e) => {
    state.teams.search = e.target.value.trim();
    state.teams.page = 1;
    loadFeaturedTeams();
  }));

  // Users filters
  document.getElementById("userSearch")?.addEventListener("input", debounce((e) => {
    state.users.search = e.target.value.trim();
    state.users.page = 1;
    loadUsers();
  }));
  document.getElementById("userRoleFilter")?.addEventListener("change", (e) => {
    state.users.role = e.target.value;
    state.users.page = 1;
    loadUsers();
  });
  document.getElementById("userActiveFilter")?.addEventListener("change", (e) => {
    state.users.is_active = e.target.value;
    state.users.page = 1;
    loadUsers();
  });

  // Modals close
  const pokeModal = document.getElementById("pokemonModal");
  const teamModal = document.getElementById("teamModal");
  const crudModal = document.getElementById("crudModal");

  document.getElementById("modalCloseBtn")?.addEventListener("click", () => pokeModal.classList.remove("open"));
  pokeModal?.addEventListener("click", (e) => { if (e.target === pokeModal) pokeModal.classList.remove("open"); });

  document.getElementById("teamModalCloseBtn")?.addEventListener("click", () => teamModal.classList.remove("open"));
  teamModal?.addEventListener("click", (e) => { if (e.target === teamModal) teamModal.classList.remove("open"); });

  document.getElementById("crudModalCloseBtn")?.addEventListener("click", closeCrudModal);
  document.getElementById("crudCancelBtn")?.addEventListener("click", closeCrudModal);
  crudModal?.addEventListener("click", (e) => { if (e.target === crudModal) closeCrudModal(); });

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      pokeModal?.classList.remove("open");
      teamModal?.classList.remove("open");
      closeCrudModal();
    }
  });

  document.getElementById("logoutButton")?.addEventListener("click", async () => {
    await logout();
  });
}

bindNavigation();
bindControls();
startLiveClock();

observeAuth(async (firebaseUser) => {
  if (!firebaseUser) {
    window.location.replace(LOGIN_PAGE);
    return;
  }

  try {
    state.firebaseUser = firebaseUser;
    const user = await getCurrentUser();

    if (!user || user.role !== "admin") {
      await logout();
      return;
    }

    state.currentUser = user;
    document.getElementById("adminEmail").textContent = user.email;
    document.getElementById("adminAvatar").textContent = (user.email || "A").charAt(0).toUpperCase();

    state.loaded.add("dashboard");
    await Promise.allSettled([
      loadDashboardStats(),
      loadHealth(),
      loadTypesCache(),
      loadDashboardPreview(),
      loadPokemonSpriteLookup()
    ]);
  } catch (err) {
    console.error("[ADMIN] Auth check failed:", err);
    await logout();
  }
});

