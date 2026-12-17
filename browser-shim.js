(function () {
  const SAVE_KEY = 'vs_1_0_108_save_data';
  const memFS = {};
  const existing = localStorage.getItem(SAVE_KEY);
  if (existing) memFS['/SaveData.sav'] = existing;

  function normPath(p) {
    if (!p) return '/SaveData.sav';
    const str = String(p).replace(/\\/g, '/');
    return str.includes('SaveData') ? '/SaveData.sav' : str;
  }

  const fsShim = {
    existsSync: (p) => normPath(p) === '/SaveData.sav' ? localStorage.getItem(SAVE_KEY) !== null : Object.prototype.hasOwnProperty.call(memFS, normPath(p)),
    readFileSync: (p) => {
      const k = normPath(p);
      if (k === '/SaveData.sav') {
        const val = localStorage.getItem(SAVE_KEY);
        if (val === null) throw new Error('ENOENT');
        return val;
      }
      if (Object.prototype.hasOwnProperty.call(memFS, k)) return memFS[k];
      throw new Error('ENOENT');
    },
    writeFileSync: (p, data) => {
      const k = normPath(p);
      const str = typeof data === 'string' ? data : String(data);
      if (k === '/SaveData.sav') localStorage.setItem(SAVE_KEY, str);
      memFS[k] = str;
    },
    mkdirSync: () => {},
    unlinkSync: (p) => { if (normPath(p) === '/SaveData.sav') localStorage.removeItem(SAVE_KEY); },
    statSync: () => ({ isDirectory: () => false, isFile: () => true, size: 1024 }),
    readdirSync: () => [],
    promises: {
      readFile: async (p) => fsShim.readFileSync(p),
      writeFile: async (p, d) => fsShim.writeFileSync(p, d),
      mkdir: async () => {},
      access: async (p) => { if (!fsShim.existsSync(p)) throw new Error('ENOENT'); }
    }
  };

  const pathShim = {
    join: (...a) => a.filter(Boolean).join('/').replace(/\/+/g, '/'),
    resolve: (...a) => '/' + a.filter(Boolean).join('/').replace(/\/+/g, '/'),
    dirname: (p) => String(p).split('/').slice(0, -1).join('/') || '/',
    basename: (p) => String(p).split('/').pop() || '',
    extname: (p) => (String(p).match(/\.[^.]+$/) || [''])[0],
    sep: '/'
  };

  const electronShim = {
    app: { getPath: () => '/userData', quit: () => {} },
    ipcRenderer: {
      send: (c) => {
        if (c === 'fullscreen' || c === 'toggle-fullscreen') {
          if (!document.fullscreenElement) document.documentElement.requestFullscreen().catch(() => {});
          else document.exitFullscreen().catch(() => {});
        }
      },
      sendSync: (c) => (c === 'get-user-data-path' || c === 'userData') ? '/userData' : (c === 'is-dlc-installed' || c === 'check-dlc'),
      on: () => {}, once: () => {}, removeListener: () => {},
      invoke: async (c) => (c === 'get-user-data-path' || c === 'userData') ? '/userData' : true
    },
    remote: {
      app: { getPath: () => '/userData', quit: () => {} },
      getCurrentWindow: () => ({
        setFullScreen: (f) => {
          if (f && !document.fullscreenElement) document.documentElement.requestFullscreen().catch(() => {});
          else if (!f && document.fullscreenElement) document.exitFullscreen().catch(() => {});
        },
        isFullScreen: () => Boolean(document.fullscreenElement),
        close: () => {}
      })
    },
    shell: { openExternal: (u) => window.open(u, '_blank') }
  };

  const modules = {
    fs: fsShim, path: pathShim, electron: electronShim,
    os: { platform: () => 'win32', homedir: () => '/userData', tmpdir: () => '/tmp', EOL: '\n' },
    crypto: { createHash: () => ({ update: function () { return this; }, digest: () => '00000000000000000000000000000000' }) },
    events: { EventEmitter: function () { this.on = () => this; this.emit = () => false; this.removeListener = () => this; } },
    util: { inherits: () => {}, promisify: (fn) => fn }, assert: () => {}, constants: {}, stream: {},
    url: { parse: (u) => new URL(u, window.location.href) }, querystring: { parse: () => ({}), stringify: () => '' }, http: {}, https: {}
  };

  window.process = window.process || { platform: 'win32', env: { NODE_ENV: 'production' }, versions: { node: '16.0.0', electron: '18.0.0' }, cwd: () => '/', nextTick: (fn, ...a) => Promise.resolve().then(() => fn(...a)) };
  window.global = window;
  window.require = (n) => Object.prototype.hasOwnProperty.call(modules, n) ? modules[n] : {};
})();
