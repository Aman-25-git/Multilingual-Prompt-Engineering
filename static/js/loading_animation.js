let _loaderStepTimer = null;

function showLoading(msg, subtext) {
  const el = document.getElementById('globalLoadingOverlay');
  const txt = document.getElementById('loadingText');
  const sub = document.getElementById('loadingSubtext');
  if (txt && msg) txt.textContent = msg;
  if (sub && subtext) sub.textContent = subtext;
  if (!el) return;

  el.style.display = 'flex';
  const items = Array.from(document.querySelectorAll('#loaderStepsList .loader-step-item'));
  let stepIdx = 0;

  const renderStep = (idx) => {
    items.forEach((item, i) => {
      const icon = item.querySelector('i');
      item.classList.remove('active', 'done');
      if (i < idx) {
        item.classList.add('done');
        if (icon) icon.className = 'bi bi-check-circle-fill';
      } else if (i === idx) {
        item.classList.add('active');
        if (icon) icon.className = 'bi bi-arrow-repeat';
      } else {
        if (icon) icon.className = 'bi bi-circle';
      }
    });
  };

  renderStep(0);
  if (_loaderStepTimer) clearInterval(_loaderStepTimer);
  _loaderStepTimer = setInterval(() => {
    stepIdx = (stepIdx + 1) % items.length;
    renderStep(stepIdx);
  }, 650);
}

function hideLoading() {
  if (_loaderStepTimer) {
    clearInterval(_loaderStepTimer);
    _loaderStepTimer = null;
  }
  const el = document.getElementById('globalLoadingOverlay');
  if (el) el.style.display = 'none';
}

window.addEventListener('pageshow', () => hideLoading());
