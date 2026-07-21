/* ============================================================
   CodeMentor AI — Utilidades JavaScript globales
   ============================================================ */

// ── Toast notifications ──────────────────────────────────────
function showToast(message, type = 'info', duration = 3500) {
  const container = document.getElementById('toastContainer');
  if (!container) return;
  const toast = document.createElement('div');
  toast.className = `toast toast-${type}`;
  toast.textContent = message;
  container.appendChild(toast);
  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateX(20px)';
    toast.style.transition = 'opacity 0.3s, transform 0.3s';
    setTimeout(() => toast.remove(), 300);
  }, duration);
}

// ── Loading state on buttons ─────────────────────────────────
function setLoading(btn, loading, text = null) {
  if (!btn) return;
  if (loading) {
    btn._original = btn.innerHTML;
    btn.innerHTML = `<span class="spinner-sm"></span> ${text || 'Cargando...'}`;
    btn.disabled = true;
  } else {
    btn.innerHTML = text || btn._original || btn.innerHTML;
    btn.disabled = false;
  }
}

// ── Inline spinner CSS ───────────────────────────────────────
const _spinStyle = document.createElement('style');
_spinStyle.textContent = `
  .spinner-sm {
    display: inline-block;
    width: 14px; height: 14px;
    border: 2px solid rgba(255,255,255,0.15);
    border-top-color: rgba(255,255,255,0.9);
    border-right-color: rgba(139,92,246,0.8);
    border-radius: 50%;
    animation: spin 0.65s linear infinite;
    vertical-align: middle;
  }
`;
document.head.appendChild(_spinStyle);

// ── XP counter animation ─────────────────────────────────────
/**
 * Animates a numeric element from its current text value to `target`.
 * @param {HTMLElement} el  - element whose textContent will be animated
 * @param {number} target   - end value
 * @param {number} duration - ms
 */
function animateCounter(el, target, duration = 1200) {
  if (!el) return;
  const start    = parseInt(el.textContent.replace(/\D/g, '')) || 0;
  const diff     = target - start;
  const startTime = performance.now();

  function step(now) {
    const elapsed  = now - startTime;
    const progress = Math.min(elapsed / duration, 1);
    // Ease-out cubic
    const ease     = 1 - Math.pow(1 - progress, 3);
    el.textContent = Math.round(start + diff * ease).toLocaleString();
    if (progress < 1) requestAnimationFrame(step);
  }
  requestAnimationFrame(step);
}

// Auto-animate any .xp-val element on page load
window.addEventListener('DOMContentLoaded', () => {
  const xpEl = document.querySelector('.xp-val[data-xp]');
  if (xpEl) {
    const target = parseInt(xpEl.dataset.xp, 10);
    xpEl.textContent = '0';
    setTimeout(() => animateCounter(xpEl, target, 1400), 400);
  }

  // Animate progress bars on scroll into view
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const fill = entry.target;
        const width = fill.dataset.width;
        if (width) { fill.style.width = width; observer.unobserve(fill); }
      }
    });
  }, { threshold: 0.1 });
  document.querySelectorAll('.progress-fill[data-width]').forEach(el => {
    el.style.width = '0%';
    observer.observe(el);
  });

  // Module ring animations
  document.querySelectorAll('.ring-fill[data-pct]').forEach(ring => {
    const pct = parseFloat(ring.dataset.pct) || 0;
    const r   = 17; // radius matching ring SVG
    const circ = 2 * Math.PI * r;
    ring.style.strokeDasharray  = circ;
    ring.style.strokeDashoffset = circ;
    setTimeout(() => {
      ring.style.strokeDashoffset = circ * (1 - pct / 100);
    }, 200);
  });

  hljs_highlight_all();
});

function hljs_highlight_all() {
  if (typeof hljs !== 'undefined') hljs.highlightAll();
}

// ── Confetti burst ────────────────────────────────────────────
/**
 * Fires CSS confetti from the top of the viewport.
 * @param {number} count - number of pieces
 */
function launchConfetti(count = 60) {
  const colors = ['#8b5cf6','#06b6d4','#ec4899','#10b981','#f59e0b','#a78bfa','#34d399'];
  for (let i = 0; i < count; i++) {
    const piece = document.createElement('div');
    piece.className = 'confetti-piece';
    piece.style.left        = `${Math.random() * 100}vw`;
    piece.style.background  = colors[Math.floor(Math.random() * colors.length)];
    piece.style.width       = `${6 + Math.random() * 8}px`;
    piece.style.height      = `${6 + Math.random() * 8}px`;
    piece.style.borderRadius= Math.random() > 0.5 ? '50%' : '2px';
    piece.style.setProperty('--tx', `${(Math.random() - 0.5) * 200}px`);
    piece.style.setProperty('--rot', `${360 + Math.random() * 720}deg`);
    const duration = 1200 + Math.random() * 1800;
    piece.style.animationDuration = `${duration}ms`;
    piece.style.animationDelay   = `${Math.random() * 400}ms`;
    document.body.appendChild(piece);
    setTimeout(() => piece.remove(), duration + 500);
  }
}

// ── Keyboard shortcuts ───────────────────────────────────────
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') {
    document.querySelectorAll('.modal.open').forEach(m => m.classList.remove('open'));
  }
});

// ── Auto-dismiss flash messages ──────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.alert').forEach(el => {
    setTimeout(() => {
      el.style.opacity = '0';
      el.style.transition = 'opacity 0.4s';
      setTimeout(() => el.remove(), 400);
    }, 4000);
  });
});

// ── Smooth anchor scrolling ──────────────────────────────────
document.querySelectorAll('a[href^="#"]').forEach(a => {
  a.addEventListener('click', e => {
    const target = document.querySelector(a.getAttribute('href'));
    if (target) { e.preventDefault(); target.scrollIntoView({ behavior: 'smooth' }); }
  });
});
