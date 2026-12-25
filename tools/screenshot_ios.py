#!/usr/bin/env python3
"""用无头 Chromium + 模拟 iOS 版 Sys 桥接，自检 kerneIsu iOS 界面（iPhone 竖屏 + iPad 竖屏/横屏）。"""
import os, threading, http.server, socketserver, functools, json, copy
from playwright.sync_api import sync_playwright

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(PROJ, "ios", "Resources")
OUT = os.path.join(PROJ, "tools", "shots_ios")
os.makedirs(OUT, exist_ok=True)

MOCK = {
    "ios": True,
    "model": "iPhone 15 Pro",
    "manufacturer": "Apple",
    "brand": "Apple",
    "device": "iPhone16,1",
    "board": "iPhone16,1",
    "hardware": "arm64e",
    "android": "17.6",
    "sdk": "iOS",
    "buildId": "21G93",
    "display": "iOS 17.6（21G93）",
    "securityPatch": "",
    "abis": "arm64",
    "arch": "arm64",
    "soc": "A17 Pro",
    "socMfr": "Apple",
    "kernel": "23.6.0",
    "procVersion": "Darwin iPhone 23.6.0 Darwin Kernel Version 23.6.0: Fri Jul  5 17:54:20 PDT 2024; root:xnu-10063.141.2~1/RELEASE_ARM64_T8132 arm64",
    "selinux": "",
    "ksu": False,
    "magisk": False,
    "su": False,
    "rootChecks": [
        {"name": "Cydia / Sileo", "detail": "/Applications/Cydia.app 等", "found": False},
        {"name": "越狱根目录", "detail": "/var/jb（rootless 越狱）", "found": False},
        {"name": "Frida", "detail": "/usr/sbin/frida-server", "found": False},
        {"name": "SSH / shell", "detail": "/usr/bin/ssh、/bin/bash", "found": False},
        {"name": "APT 包管理", "detail": "/etc/apt、/private/var/lib/apt", "found": False},
        {"name": "注入库", "detail": "/Library/MobileSubstrate 等", "found": False},
        {"name": "越狱商店 URL", "detail": "cydia://、sileo:// 可打开", "found": False},
        {"name": "沙盒逃逸写入", "detail": "/private/ 目录可写", "found": False},
        {"name": "DYLD 注入", "detail": "DYLD_INSERT_LIBRARIES", "found": False},
    ],
    "tags": "iOS",
    "cores": 6,
    "freqMax": 0,
    "freqMin": 0,
    "freqNow": 0,
    "cpuName": "A17 Pro",
    "memTotal": 8589934592,
    "memAvail": 2254857830,
    "memThreshold": -1,
    "lowRam": False,
    "stoTotal": 255000000000,
    "stoAvail": 130000000000,
    "battPct": 78,
    "battStatus": 3,
    "battPlugged": 0,
    "battTemp": -1000,
    "battVolt": 0,
    "battHealth": 0,
    "battTech": "",
    "chargeCounter": 0,
    "battCurrent": 0,
    "screenW": 1179,
    "screenH": 2556,
    "screenScale": 3,
    "dpi": 0,
    "screenInchRaw": 6.1,
    "refreshRate": 120,
    "sensors": 0,
    "devOptions": False,
    "adb": False,
    "animScale": -1,
    "screenTimeout": -1,
    "powerSave": False,
    "reduceMotion": False,
    "thermal": 1,
    "elapsed": 86400000,
    "uptime": 86400000,
    "profile": {"matched": False},
}

IPAD_MOCK = copy.deepcopy(MOCK)
IPAD_MOCK.update({
    "model": "iPad Pro 13 英寸（M4）",
    "device": "iPad16,5",
    "board": "iPad16,5",
    "android": "18.1",
    "buildId": "22B83",
    "display": "iOS 18.1（22B83）",
    "soc": "M4",
    "cpuName": "M4",
    "kernel": "24.1.0",
    "procVersion": "Darwin iPad 24.1.0 Darwin Kernel Version 24.1.0: Thu Oct 10 21:02:32 PDT 2024; root:xnu-11215.42.1~1/RELEASE_ARM64_T8132 arm64",
    "cores": 9,
    "memTotal": 17179869184,
    "memAvail": 6442450944,
    "stoTotal": 512000000000,
    "stoAvail": 301000000000,
    "battPct": 86,
    "battStatus": 5,
    "screenW": 2064,
    "screenH": 2752,
    "screenScale": 2,
    "screenInchRaw": 13.0,
    "refreshRate": 120,
})

Handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=RES)
srv = socketserver.TCPServer(("127.0.0.1", 0), Handler)
port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{port}/index.html"

SHOTS = [
    ("phone", MOCK, {"width": 393, "height": 852}, 2, "ios"),
    ("ipad", IPAD_MOCK, {"width": 1024, "height": 1366}, 1, "ipad"),
    ("ipad_land", IPAD_MOCK, {"width": 1366, "height": 1024}, 1, "ipad_land"),
]

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/local/bin/chromium", args=["--no-sandbox"])
    for tag, mock, vp, dsf, prefix in SHOTS:
        ctx = b.new_context(viewport=vp, device_scale_factor=dsf, locale="zh-CN")
        page = ctx.new_page()
        errs = []
        page.on("pageerror", lambda e: errs.append("PAGEERROR: " + str(e)))
        page.on("console", lambda m: errs.append("CONSOLE: " + m.text) if m.type == "error" else None)
        page.add_init_script("""
            window.__copied = null; window.__settings = 0; window.__haptic = 0; window.__settingKey = null;
            window.Sys = {
              getInfo: function(){ return JSON.stringify(%s); },
              copy: function(t){ window.__copied = t; },
              openSettings: function(){ window.__settings++; },
              openSetting: function(k){ window.__settingKey = k; },
              haptic: function(){ window.__haptic++; }
            };
        """ % json.dumps(mock, ensure_ascii=False))
        page.goto(url)
        page.wait_for_timeout(400)

        metrics = page.evaluate("""() => {
            const app = document.querySelector('.app').getBoundingClientRect();
            const tiles = getComputedStyle(document.querySelector('.tiles')).gridTemplateColumns.split(' ').length;
            return {appW: Math.round(app.width), appLeft: Math.round(app.left), tiles: tiles,
                    heroFont: getComputedStyle(document.querySelector('.hero')).fontSize,
                    vFont: getComputedStyle(document.querySelector('.v')).fontSize};
        }""")
        print(f"[{tag}] layout:", metrics)

        page.screenshot(path=os.path.join(OUT, f"{prefix}_01_top.png"))
        scrolls = (620, 1300, 1950, 2600, 3250) if tag == "phone" else (700, 1400, 2100)
        for i, y in enumerate(scrolls):
            page.evaluate(f"document.getElementById('scroll').scrollTop = {y}")
            page.wait_for_timeout(150)
            page.screenshot(path=os.path.join(OUT, f"{prefix}_0{i+2}_scroll{i+1}.png"))
        page.evaluate("document.getElementById('scroll').scrollTop = 99999")
        page.wait_for_timeout(150)
        page.screenshot(path=os.path.join(OUT, f"{prefix}_07_bottom.png"))

        # 更新公告弹层
        page.evaluate("document.getElementById('scroll').scrollTop = 0")
        page.click("#noticeBtn")
        page.wait_for_timeout(250)
        page.screenshot(path=os.path.join(OUT, f"{prefix}_08_notice.png"))
        print(f"[{tag}] notice cards:", page.locator(".rel").count(), "| first:", page.locator(".rel-ver").first.inner_text())
        page.click("#noticeClose")
        page.wait_for_timeout(150)
        print(f"[{tag}] notice closed:", page.evaluate("document.getElementById('noticeMask').hidden"))

        print(f"[{tag}] subline:", page.inner_text("#subline"))
        print(f"[{tag}] hero:", page.inner_text(".hero-card").replace("\n", " | ")[:140])
        print(f"[{tag}] sections:", [t.strip() for t in page.locator(".sec-title").all_inner_texts()])
        print(f"[{tag}] JS errors:", [e for e in errs if "favicon" not in e and "404" not in e] or "none")
        ctx.close()
    b.close()

srv.shutdown()