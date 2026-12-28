(function () {
  const M = window.MultiStyle;
  M.register('paper-collage', {
    mount(root, data) {
      ['primary','secondary'].forEach((kind, i) => {
        const card = document.createElement('div'); card.className = 'paper-card ' + kind; root.append(card);
        const item = (data.cards || [])[i] || {};
        M.text(card, 'paper-label', item.label, item.label_at);
        M.text(card, 'paper-title', item.value, item.value_at);
        M.text(card, 'paper-note', item.note, item.note_at);
      });
      M.text(root, 'paper-sticker', data.sticker, data.sticker_at);
    },
    seek(root, t) {
      root.querySelectorAll('.paper-card').forEach((card, i) => {
        const p = Math.max(0, Math.min(1, (t-i*.4)/.8));
        const eased = 1-Math.pow(1-p, 4);
        card.style.transform = `translateY(${(1-eased)*-120}px) scale(${1+(1-eased)*.06})`;
        card.style.opacity = String(i === 0 ? 1 : p);
      });
      M.reveal(root, t);
    }
  });
})();
