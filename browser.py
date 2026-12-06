import os, sys, time, shutil, threading, urllib.request, webview

main_win, bar_win = None, None
SYS_DL = os.path.join(os.path.expanduser('~'), 'Downloads')

def get_dl_dir():
    base = os.path.dirname(sys.executable if getattr(sys, 'frozen', False) else os.path.abspath(__file__))
    d = os.path.join(base, 'Downloads')
    os.makedirs(d, exist_ok=True)
    return d

class BrowserAPI:
    def navigate(self, q):
        q = q.strip()
        if not q: return
        url = f'https://google.com{q}' if ('.' not in q or ' ' in q) else (q if q.startswith(('http://', 'https://')) else 'https://' + q)
        main_win.load_url(url)
    def go_back(self): main_win.evaluate_js('history.back()')
    def go_forward(self): main_win.evaluate_js('history.forward()')
    def reload(self): main_win.reload()
    def check_downloads(self):
        try: os.startfile(get_dl_dir()); return "Папка открыта"
        except Exception: return "Ошибка"
    def start_direct_download(self, url):
        fn = url.split('/')[-1].split('?')[0] or "file"
        threading.Thread(target=direct_dl, args=(url, fn), daemon=True).start()

def monitor_dl():
    p_dir = get_dl_dir()
    active = {}
    known = set(os.listdir(SYS_DL)) if os.path.exists(SYS_DL) else set()
    while True:
        time.sleep(1)
        if not bar_win or not os.path.exists(SYS_DL): continue
        try:
            files = os.listdir(SYS_DL)
            temps = [f for f in files if f.endswith(('.crdownload', '.tmp'))]
            if temps:
                tf = temps[0]
                fp = os.path.join(SYS_DL, tf)
                if not os.path.exists(fp): continue
                sz = os.path.getsize(fp)
                if tf not in active: active[tf] = time.time()
                el = time.time() - active[tf]
                if el > 0 and sz > 0:
                    mb, spd = sz / 1048576, (sz / el) / 1048576
                    bar_win.evaluate_js(f'updUI("⬇ {mb:.1f} МБ ({spd:.1f} МБ/с)", 50)')
            elif active:
                active.clear()
                bar_win.evaluate_js('updUI("✅ Готово!", 100)'); time.sleep(3); bar_win.evaluate_js('hideUI()')
            for f in files:
                if f not in known and not f.endswith(('.crdownload', '.tmp', '.ini')):
                    src, dst = os.path.join(SYS_DL, f), os.path.join(p_dir, f)
                    if os.path.isfile(src):
                        try:
                            if os.path.exists(dst):
                                n, e = os.path.splitext(f)
                                dst = os.path.join(p_dir, f"{n}_{int(time.time())}{e}")
                            shutil.move(src, dst); known.add(f)
                            bar_win.evaluate_js('updUI("✅ В папке Downloads!", 100)'); time.sleep(3); bar_win.evaluate_js('hideUI()')
                        except Exception: pass
        except Exception: pass

def direct_dl(url, fn):
    save = os.path.join(get_dl_dir(), fn)
    st = time.time()
    def hook(b, bs, ts):
        if ts > 0 and bar_win:
            dl = b * bs
            pct = min(100, int(dl * 100 / ts))
            el = time.time() - st
            if el > 0 and dl > 0:
                sec = int(max(0, ts - dl) / (dl / el))
                t_str = f"~{sec//60}м {sec%60}с" if sec >= 60 else f"~{sec}с"
                bar_win.evaluate_js(f'updUI("⬇ {pct}% | {t_str}", {pct})')
    try:
        urllib.request.urlretrieve(url, save, reporthook=hook)
        if bar_win: bar_win.evaluate_js('updUI("✅ 100% Готово!", 100)'); time.sleep(3); bar_win.evaluate_js('hideUI()')
    except Exception:
        if bar_win: bar_win.evaluate_js('updUI("❌ Ошибка", 0)')

bar_html = '<!DOCTYPE html><html><head><style>body{margin:0;padding:0 8px;background:#202124;color:#fff;font-family:sans-serif;display:flex;align-items:center;height:100vh;overflow:hidden}button{background:#303134;color:#fff;border:none;border-radius:4px;padding:5px 10px;margin-right:5px;cursor:pointer}input{flex-grow:1;background:#303134;color:#fff;border:1px solid #5f6368;border-radius:16px;padding:5px 14px;margin:0 8px;outline:none}.dl{background:#1a73e8;font-weight:bold}#box{display:none;align-items:center;background:#292a2d;border-radius:12px;padding:3px 10px;margin-right:8px;font-size:12px;color:#8ab4f8}#wrap{width:50px;height:6px;background:#3c4043;margin-left:6px}#bar{width:0%;height:100%;background:#34a853}#st{font-size:11px;color:#8ab4f8;margin-right:8px}</style></head><body><button onclick="pywebview.api.go_back()">⬅</button><button onclick="pywebview.api.go_forward()">➡</button><button onclick="pywebview.api.reload()">↻</button><input id="url" value="https://youtube.com" onkeydown="if(event.key===\'Enter\')pywebview.api.navigate(this.value)"><div id="box"><span id="txt"></span><div id="wrap"><div id="bar"></div></div></div><span id="st"></span><button onclick="pywebview.api.navigate(\'https://youtube.com\')">YouTube</button><button onclick="pywebview.api.navigate(\'https://wikipedia.org\')">Вики</button><button class="dl" onclick="pywebview.api.check_downloads().then(r=>{document.getElementById(\'st\').innerText=r;setTimeout(()=>document.getElementById(\'st\').innerText=\'\',3000)})">📥 Загрузки</button><script>function updUI(t,p){document.getElementById("box").style.display="flex";document.getElementById("txt").innerText=t;document.getElementById("bar").style.width=p+"%"}function hideUI(){document.getElementById("box").style.display="none"}</script></body></html>'

def on_loaded(w):
    u = w.get_current_url()
    if u and bar_win: bar_win.evaluate_js(f'document.getElementById("url").value="{u}"')
    w.evaluate_js('window.open=function(u){if(u)location.href=u;return window};setInterval(()=>document.querySelectorAll("a[target=\'_blank\']").forEach(a=>a.removeAttribute("target")),500);document.addEventListener("click",function(e){let a=e.target.closest("a");if(a&&a.href){a.removeAttribute("target");if([".zip",".rar",".7z",".exe",".mp4",".mp3",".pdf",".apk",".iso"].some(x=>a.href.toLowerCase().endsWith(x))){e.preventDefault();pywebview.api.start_direct_download(a.href)}}},true);')

webview.settings['OPEN_EXTERNAL_LINKS_IN_BROWSER'] = False
webview.settings['ALLOW_DOWNLOADS'] = True
api = BrowserAPI()
threading.Thread(target=monitor_dl, daemon=True).start()
bar_win = webview.create_window('Панель', html=bar_html, js_api=api, x=100, y=30, width=1150, height=82, resizable=False, on_top=True)
main_win = webview.create_window('Браузер', 'https://youtube.com', js_api=api, x=100, y=112, width=1150, height=720)
main_win.events.loaded += on_loaded
webview.start(gui='edgechromium', user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36')
