(function (global) {
  'use strict';
  const registry = new Map();
  function register(id, adapter) {
    if (registry.has(id) || !adapter || typeof adapter.mount !== 'function' || typeof adapter.seek !== 'function') throw new Error('Invalid or duplicate style: ' + id);
    registry.set(id, adapter);
  }
  function mount(root, id, data) {
    const adapter = registry.get(id);
    if (!adapter) throw new Error('Unregistered style: ' + id);
    root.replaceChildren();
    root.className = 'ms-stage ms-' + id;
    root.dataset.style = id;
    adapter.mount(root, data || {});
  }
  function seek(root, time) {
    const adapter = registry.get(root.dataset.style);
    if (!adapter || !Number.isFinite(time)) throw new Error('Invalid style or time');
    adapter.seek(root, Math.max(0, time));
  }
  function text(parent, cls, value, reveal) {
    if (typeof value !== 'string' || !value.trim()) return null;
    if (typeof reveal !== 'number' || !Number.isFinite(reveal) || reveal < 0) throw new Error('Each text field needs a real reveal time: ' + cls);
    const el = document.createElement('div');
    el.className = cls; el.textContent = value; el.dataset.reveal = String(reveal); parent.append(el); return el;
  }
  function reveal(root, time) {
    root.querySelectorAll('[data-reveal]').forEach(el => {
      const p = Math.max(0, Math.min(1, (time - Number(el.dataset.reveal)) / 0.35));
      el.style.opacity = String(p); el.style.transform = `translateY(${(1-p)*20}px)`;
    });
  }
  function timeline(root, scenes) {
    if (!Array.isArray(scenes) || !scenes.length) throw new Error('A non-empty timeline is required');
    scenes.forEach((scene, i) => {
      if (!registry.has(scene.style) || !Number.isFinite(scene.start) || !Number.isFinite(scene.end) || scene.end <= scene.start || scene.start < 0 || (i && scene.start < scenes[i-1].end)) throw new Error('Invalid or overlapping scene at ' + i);
    });
    let current = -1;
    return function (time) {
      if (!Number.isFinite(time)) throw new Error('Invalid seek time');
      const index = scenes.findIndex(s => time >= s.start && time < s.end);
      if (index < 0) { root.style.display = 'none'; current = -1; return false; }
      root.style.display = '';
      if (index !== current) { mount(root, scenes[index].style, scenes[index].data); current = index; }
      seek(root, time - scenes[index].start); return true;
    };
  }
  function resolve(episode, segment) {
    const config = episode && episode.video_style;
    if (!config || !Array.isArray(config.available_presets)) throw new Error('Missing style configuration');
    const matches = (config.segment_overrides || []).filter(x => x.segment === segment);
    if (matches.length > 1) throw new Error('Duplicate segment override: ' + segment);
    const override = matches[0];
    const ids = override ? (override.mode === 'multi-clip' ? override.styles : [override.style]) : [config.primary];
    if (!Array.isArray(ids) || !ids.length || ids.some(id => !config.available_presets.includes(id))) throw new Error('Invalid style selection');
    return ids.slice();
  }
  global.MultiStyle = {register, mount, seek, timeline, resolve, text, reveal, list: () => Array.from(registry.keys())};
})(window);
