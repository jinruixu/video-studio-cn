(function () {
  const M = window.MultiStyle;
  M.register('ink-wash', {
    mount(root, data) {
      const bloom = document.createElement('div'); bloom.className = 'ink-bloom'; root.append(bloom);
      M.text(root, 'ink-vertical', data.quote, data.quote_at);
      M.text(root, 'ink-title', data.title, data.title_at);
      M.text(root, 'ink-note', data.note, data.note_at);
      M.text(root, 'ink-seal', data.seal, data.seal_at);
    },
    seek(root, t) {
      const p = Math.max(0, Math.min(1, t/1.75));
      root.querySelector('.ink-bloom').style.transform = `scale(${.25+.87*(1-Math.pow(1-p,3))})`;
      M.reveal(root, t);
    }
  });
})();
