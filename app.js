'use strict';

let allModels = [];
let activeCategory = '全部';
let searchTerm = '';

const $ = (s) => document.querySelector(s);
const gallery = $('#gallery');
const filters = $('#filters');
const search = $('#search');
const resultInfo = $('#resultInfo');
const emptyState = $('#emptyState');
const modal = $('#modal');
const modalBody = $('#modalBody');

function esc(s) {
  return String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}

function fmtSize(b) {
  if (!b) return '—';
  return (b / 1024 / 1024).toFixed(1) + ' MB';
}

function renderCards(models) {
  gallery.innerHTML = models.map(m => `
    <a class="card" href="#" data-id="${esc(m.id)}" aria-label="查看 ${esc(m.name)} 详情">
      <div class="card-img-wrap">
        <span class="card-badge">${esc(m.category)}</span>
        <img src="${esc(m.images[0])}" alt="${esc(m.name)} 预览" loading="lazy" decoding="async">
      </div>
      <div class="card-title">${esc(m.name)}</div>
      <div class="card-meta">触发词：<span class="card-trigger">${esc(m.trigger)}</span></div>
      <span class="card-tag">推荐权重 ${esc(m.weight)}</span>
    </a>
  `).join('');

  gallery.querySelectorAll('.card').forEach(el => {
    el.addEventListener('click', e => {
      e.preventDefault();
      const m = allModels.find(x => x.id === el.dataset.id);
      if (m) openModal(m);
    });
  });
}

function renderFilters() {
  const counts = {};
  allModels.forEach(m => counts[m.category] = (counts[m.category] || 0) + 1);
  const cats = ['全部', ...Object.keys(counts).sort((a,b) => counts[b]-counts[a])];
  filters.innerHTML = cats.map(c => `
    <button class="pill ${c === activeCategory ? 'active' : ''}" data-cat="${esc(c)}">
      ${esc(c)}<span class="count">${c === '全部' ? allModels.length : counts[c]}</span>
    </button>
  `).join('');
  filters.querySelectorAll('.pill').forEach(b => {
    b.addEventListener('click', () => {
      activeCategory = b.dataset.cat;
      renderFilters();
      applyFilters();
    });
  });
}

function applyFilters() {
  const t = searchTerm.toLowerCase().trim();
  const list = allModels.filter(m => {
    const catOk = activeCategory === '全部' || m.category === activeCategory;
    const hay = [m.name, m.folder, m.trigger, m.modelFile, m.category, m.trainBase].join(' ').toLowerCase();
    return catOk && (!t || hay.includes(t));
  });
  resultInfo.textContent = `显示 ${list.length} / ${allModels.length} 款模型`;
  emptyState.hidden = list.length > 0;
  renderCards(list);
}

function openModal(m) {
  const info = [
    ['触发词', m.trigger], ['推荐权重', m.weight], ['出图权重', m.outWeight],
    ['训练底模', m.trainBase], ['推理底模', m.inferBase], ['文本编码器', m.textEncoder],
    ['VAE', m.vae], ['采样参数', m.sampler], ['画面尺寸', m.size],
    ['模型文件', m.modelFile], ['文件大小', fmtSize(m.modelSize)],
  ].filter(([,v]) => v).map(([k,v]) => `
    <div class="info-item"><div class="k">${esc(k)}</div><div class="v">${esc(v)}</div></div>
  `).join('');

  const imgs = m.images.map(src => `<img src="${esc(src)}" alt="${esc(m.name)} 预览" loading="lazy" data-zoom="${esc(src)}">`).join('');
  const prompts = m.prompts.map((p, i) => `
    <div class="prompt-item">
      <div class="prompt-head"><span class="prompt-num">提示词 ${String(i+1).padStart(2,'0')}</span><button class="copy-btn" data-text="${esc(p)}">复制</button></div>
      <p>${esc(p)}</p>
    </div>
  `).join('');

  modalBody.innerHTML = `
    <div class="modal-head">
      <h2 id="modalTitle">${esc(m.name)}</h2>
      <div class="subtitle">${esc(m.category)} · ${esc(m.modelFile)}</div>
    </div>
    <div class="info-grid">${info}</div>
    <h3 class="section-title">效果预览（${m.images.length} 张）</h3>
    <div class="gallery-grid">${imgs}</div>
    <h3 class="section-title">生图提示词（${m.prompts.length} 条）</h3>
    <div class="prompt-list">${prompts}</div>
  `;

  modalBody.querySelectorAll('.copy-btn').forEach(btn => {
    btn.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(btn.dataset.text);
      } catch {
        const ta = document.createElement('textarea');
        ta.value = btn.dataset.text; document.body.appendChild(ta); ta.select();
        document.execCommand('copy'); ta.remove();
      }
      btn.textContent = '已复制';
      setTimeout(() => btn.textContent = '复制', 1500);
    });
  });
  modalBody.querySelectorAll('[data-zoom]').forEach(img => {
    img.addEventListener('click', () => openLightbox(img.dataset.zoom));
  });

  modal.hidden = false;
  document.body.style.overflow = 'hidden';
  modal.querySelector('.modal-body').scrollTop = 0;
  modal.querySelector('.modal-close').focus();
}

function closeModal() {
  modal.hidden = true;
  document.body.style.overflow = '';
}

function openLightbox(src) {
  const lb = document.createElement('div');
  lb.className = 'lightbox';
  lb.innerHTML = `<button class="lightbox-close" aria-label="关闭">&times;</button><img src="${esc(src)}" alt="大图预览">`;
  lb.addEventListener('click', () => lb.remove());
  document.body.appendChild(lb);
}

document.addEventListener('keydown', e => {
  if (e.key === 'Escape') {
    const lb = document.querySelector('.lightbox');
    if (lb) lb.remove();
    else if (!modal.hidden) closeModal();
  }
});

document.querySelectorAll('[data-close]').forEach(el => el.addEventListener('click', closeModal));
search.addEventListener('input', () => { searchTerm = search.value; applyFilters(); });
$('#resetBtn').addEventListener('click', () => {
  search.value = ''; searchTerm = ''; activeCategory = '全部';
  renderFilters(); applyFilters();
});

fetch('data/models.json')
  .then(r => r.json())
  .then(data => {
    allModels = data;
    $('#totalCount').textContent = allModels.length;
    renderFilters();
    applyFilters();
  })
  .catch(err => {
    resultInfo.textContent = '数据加载失败，请通过本地服务器打开页面。';
    console.error(err);
  });
