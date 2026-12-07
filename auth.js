'use strict';

(function (global) {
  const CONFIG_KEY = 'loraSiteConfigOverride';
  const AUTH_KEY = 'loraSiteAuth';
  const ADMIN_KEY = 'loraSiteAdminAuth';

  const DEFAULTS = {
    accessSalt: 'vvm_access_2026',
    accessHash: '62e02aa77aecee32cebcee5230e2b570c246da844421458677f942d6a827e41a',
    adminSalt: 'vvm_admin_2026',
    adminHash: '054cda3cedca4a84d226f50f0f8d80d8960c8685b8c30d19a7a79261b1f54377',
    validityHours: 24
  };

  function getConfig() {
    let cfg = { ...DEFAULTS, ...(global.LORA_SITE_CONFIG || {}) };
    try {
      const override = JSON.parse(localStorage.getItem(CONFIG_KEY) || 'null');
      if (override && typeof override === 'object') cfg = { ...cfg, ...override };
    } catch (e) {}
    cfg.validityHours = Number(cfg.validityHours) || 24;
    return cfg;
  }

  async function hashPassword(password, salt) {
    const data = new TextEncoder().encode(String(salt || '') + String(password || ''));
    const buf = await crypto.subtle.digest('SHA-256', data);
    return Array.from(new Uint8Array(buf)).map(b => b.toString(16).padStart(2, '0')).join('');
  }

  function isAuthorized() {
    const cfg = getConfig();
    let rec;
    try { rec = JSON.parse(localStorage.getItem(AUTH_KEY) || 'null'); } catch (e) { return false; }
    if (!rec || !rec.hash || !rec.ts) return false;
    if (rec.hash !== cfg.accessHash) {
      localStorage.removeItem(AUTH_KEY);
      return false;
    }
    const max = Math.max(0.1, cfg.validityHours) * 3600 * 1000;
    if (Date.now() - Number(rec.ts) > max) {
      localStorage.removeItem(AUTH_KEY);
      return false;
    }
    return true;
  }

  async function login(password) {
    const cfg = getConfig();
    const hash = await hashPassword(password, cfg.accessSalt);
    if (hash !== cfg.accessHash) return false;
    localStorage.setItem(AUTH_KEY, JSON.stringify({ hash, ts: Date.now() }));
    return true;
  }

  function logout() {
    localStorage.removeItem(AUTH_KEY);
  }

  function remainingMs() {
    const cfg = getConfig();
    let rec;
    try { rec = JSON.parse(localStorage.getItem(AUTH_KEY) || 'null'); } catch (e) { return 0; }
    if (!rec || rec.hash !== cfg.accessHash) return 0;
    const max = Math.max(0.1, cfg.validityHours) * 3600 * 1000;
    return Math.max(0, max - (Date.now() - Number(rec.ts)));
  }

  async function adminLogin(password) {
    const cfg = getConfig();
    const hash = await hashPassword(password, cfg.adminSalt);
    if (hash !== cfg.adminHash) return false;
    sessionStorage.setItem(ADMIN_KEY, '1');
    return true;
  }

  function isAdmin() {
    return sessionStorage.getItem(ADMIN_KEY) === '1';
  }

  function adminLogout() {
    sessionStorage.removeItem(ADMIN_KEY);
  }

  function saveOverride(cfg) {
    localStorage.setItem(CONFIG_KEY, JSON.stringify(cfg));
  }

  function clearOverride() {
    localStorage.removeItem(CONFIG_KEY);
  }

  function hasOverride() {
    return !!localStorage.getItem(CONFIG_KEY);
  }

  function configText(cfg) {
    return '// 站点访问控制配置。admin.html 可修改并导出本文件。\n' +
      'window.LORA_SITE_CONFIG = ' + JSON.stringify(cfg, null, 2) + ';\n';
  }

  global.LoraAuth = {
    getConfig, hashPassword, isAuthorized, login, logout, remainingMs,
    adminLogin, isAdmin, adminLogout,
    saveOverride, clearOverride, hasOverride, configText
  };
})(window);
