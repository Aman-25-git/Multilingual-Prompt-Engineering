document.addEventListener('DOMContentLoaded', () => {
  // Attach global quantum loader to annotated forms
  document.querySelectorAll('form[data-loading]').forEach(form => {
    form.addEventListener('submit', () => {
      showLoading(form.getAttribute('data-loading'));
    });
  });

  // Animated count-up for KPI values with [data-count-to]
  document.querySelectorAll('[data-count-to]').forEach(el => {
    const target = parseFloat(el.getAttribute('data-count-to'));
    if (Number.isNaN(target)) return;
    const suffix = el.getAttribute('data-suffix') || '';
    const decimals = parseInt(el.getAttribute('data-decimals') || '0', 10);
    const duration = 900;
    const start = performance.now();

    const step = (now) => {
      const progress = Math.min(1, (now - start) / duration);
      const eased = 1 - Math.pow(1 - progress, 3);
      const val = (target * eased).toFixed(decimals);
      el.textContent = `${val}${suffix}`;
      if (progress < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  });

  // Animated golden neural particle canvas on hero banner
  const canvas = document.getElementById('heroNeuralCanvas');
  if (canvas) {
    const ctx = canvas.getContext('2d');
    const glyphs = ['అ', 'अ', 'த', 'অ', 'ع', 'ñ', 'é', 'A'];
    let particles = [];

    const resize = () => {
      canvas.width = canvas.offsetWidth || 900;
      canvas.height = canvas.offsetHeight || 320;
    };
    resize();
    window.addEventListener('resize', resize);

    for (let i = 0; i < 28; i++) {
      particles.push({
        x: Math.random() * canvas.width,
        y: Math.random() * canvas.height,
        vx: (Math.random() - 0.5) * 0.45,
        vy: (Math.random() - 0.5) * 0.45,
        r: 1.8 + Math.random() * 2.2,
        glyph: i % 4 === 0 ? glyphs[i % glyphs.length] : null,
      });
    }

    const draw = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      for (let i = 0; i < particles.length; i++) {
        const p = particles[i];
        p.x += p.vx;
        p.y += p.vy;
        if (p.x < 0 || p.x > canvas.width) p.vx *= -1;
        if (p.y < 0 || p.y > canvas.height) p.vy *= -1;

        for (let j = i + 1; j < particles.length; j++) {
          const q = particles[j];
          const dx = p.x - q.x;
          const dy = p.y - q.y;
          const dist = Math.hypot(dx, dy);
          if (dist < 115) {
            ctx.strokeStyle = `rgba(181, 124, 10, ${0.18 * (1 - dist / 115)})`;
            ctx.lineWidth = 1;
            ctx.beginPath();
            ctx.moveTo(p.x, p.y);
            ctx.lineTo(q.x, q.y);
            ctx.stroke();
          }
        }

        if (p.glyph) {
          ctx.font = '600 13px "Plus Jakarta Sans", sans-serif';
          ctx.fillStyle = 'rgba(154, 109, 9, 0.34)';
          ctx.fillText(p.glyph, p.x, p.y);
        } else {
          ctx.fillStyle = 'rgba(212, 160, 36, 0.45)';
          ctx.beginPath();
          ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
          ctx.fill();
        }
      }
      requestAnimationFrame(draw);
    };
    requestAnimationFrame(draw);
  }
});
