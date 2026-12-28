(function () {
  const M = window.MultiStyle;
  M.register('bento-grid', {
    mount(root, data) {
      const grid = document.createElement('div'); grid.className = 'bento-grid'; root.append(grid);
      ['hero','stat','stat','wide'].forEach((kind, i) => {
        const card = document.createElement('div'); card.className = 'bento-card ' + kind; grid.append(card);
        const item = (data.cards || [])[i] || {};
        M.text(card, 'bento-label', item.label, item.label_at);
        M.text(card, 'bento-value', item.value, item.value_at);
        M.text(card, 'bento-note', item.note, item.note_at);
      });
    },
    seek(root, t) {
      root.querySelectorAll('.bento-card').forEach((card, i) => {
        const p = Math.max(0, Math.min(1, (t - i * .18) / .7));
        const eased = 1 - Math.pow(1-p, 4);
        card.style.transform = `translateY(${(1-eased)*64}px) scale(${.95+eased*.05})`;
        card.style.opacity = String(i === 0 ? 1 : p);
      });
      M.reveal(root, t);
    }
  });
})();
