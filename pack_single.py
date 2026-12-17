import os, json, base64, mimetypes

OUT = "/workspaces/PeglinWeb/00_VampireSurvivors.html"
vfs = {}
for dirpath, _, filenames in os.walk("assets"):
    for fn in filenames:
        full = os.path.join(dirpath, fn)
        rel = "./" + full.replace("\\", "/")
        mime, _ = mimetypes.guess_type(fn)
        if not mime:
            if fn.endswith(".ogg"): mime = "audio/ogg"
            elif fn.endswith(".glsl"): mime = "text/plain"
            elif fn.endswith(".woff2"): mime = "font/woff2"
            elif fn.endswith(".woff"): mime = "font/woff"
            elif fn.endswith(".ttf"): mime = "font/ttf"
            else: mime = "application/octet-stream"
        with open(full, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("ascii")
        vfs[rel] = f"data:{mime};base64,{b64}"

shim = open("browser-shim.js", encoding="utf-8").read()
vendors = open("vendors.bundle.js", encoding="utf-8").read().replace("</script>", "<\\/script>")
main_js = open("main.bundle.js", encoding="utf-8").read().replace("</script>", "<\\/script>")

vfs_js = """
(function() {
  const VFS = window.__VFS__ || {};
  function resolveVFS(url) {
    if (!url || typeof url !== 'string') return null;
    let clean = url.split('?')[0].split('#')[0];
    if (clean.startsWith('http://') || clean.startsWith('https://') || clean.startsWith('file://')) {
      const idx = clean.indexOf('/assets/');
      if (idx !== -1) clean = '.' + clean.slice(idx);
    }
    if (clean.startsWith('assets/')) clean = './' + clean;
    if (!clean.startsWith('./') && clean.startsWith('/assets/')) clean = '.' + clean;
    return VFS[clean] || null;
  }
  const origFetch = window.fetch;
  window.fetch = function(input, init) {
    const url = typeof input === 'string' ? input : (input && input.url);
    const dataUrl = resolveVFS(url);
    return dataUrl ? origFetch(dataUrl, init) : origFetch.apply(this, arguments);
  };
  const origOpen = XMLHttpRequest.prototype.open;
  XMLHttpRequest.prototype.open = function(method, url) {
    const dataUrl = resolveVFS(url);
    if (dataUrl) arguments[1] = dataUrl;
    return origOpen.apply(this, arguments);
  };
  const imgDesc = Object.getOwnPropertyDescriptor(Image.prototype, 'src') || Object.getOwnPropertyDescriptor(HTMLImageElement.prototype, 'src');
  if (imgDesc && imgDesc.set) {
    Object.defineProperty(HTMLImageElement.prototype, 'src', {
      get: imgDesc.get,
      set: function(val) { return imgDesc.set.call(this, resolveVFS(val) || val); }
    });
  }
})();
"""

parts = [
    '<!DOCTYPE html><html><head><meta charset="utf-8"/>',
    '<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no"/>',
    '<title>Vampire Survivors</title><style>html,body{height:100%;margin:0;background:#000;overflow:hidden;}',
    f"@font-face{{font-family:fontANY;src:url('{vfs.get('./assets/fonts/ANY.woff2','')}') format('woff2'),url('{vfs.get('./assets/fonts/ANY.ttf','')}') format('truetype');}}",
    f"@font-face{{font-family:fontKO;src:url('{vfs.get('./assets/fonts/KO.woff2','')}') format('woff2'),url('{vfs.get('./assets/fonts/KO.ttf','')}') format('truetype');}}",
    '</style></head><body>',
    '<div style="font-family:fontANY;position:absolute;left:-1000px;visibility:hidden;">.</div>',
    '<div style="font-family:fontKO;position:absolute;left:-1000px;visibility:hidden;">.</div>',
    '<div id="phaser-game"></div>',
    f'<script>window.__VFS__ = {json.dumps(vfs)};</script>',
    f'<script>{vfs_js}</script>',
    f'<script>{shim}</script>',
    f'<script>{vendors}</script>',
    f'<script>{main_js}</script>',
    '<script>window.__BOOT_VS__();</script></body></html>'
]
with open(OUT, "w", encoding="utf-8") as f: f.write("\n".join(parts))
print("DONE! Size (MB):", round(os.path.getsize(OUT) / (1024 * 1024), 2))
