s = open("pack_single.py", encoding="utf-8").read()
old_tail = """    f'<script type="text/plain" id="vs-vendors">{vendors}</script>',
    f'<script type="text/plain" id="vs-main">{main_js}</script>',
    '<script>window.__BOOT_VS__(function(){',
    'var s1=document.createElement("script");s1.textContent=document.getElementById("vs-vendors").textContent;document.body.appendChild(s1);',
    'var s2=document.createElement("script");s2.textContent=document.getElementById("vs-main").textContent;document.body.appendChild(s2);',
    '});</script></body></html>'"""

new_tail = """    '<script>window.__BOOT_VS__(function(){});</script>',
    f'<script>{vendors}</script>',
    f'<script>{main_js}</script>',
    '</body></html>'"""

assert old_tail in s, "old_tail not found"
s = s.replace(old_tail, new_tail)
open("pack_single.py", "w", encoding="utf-8").write(s)
