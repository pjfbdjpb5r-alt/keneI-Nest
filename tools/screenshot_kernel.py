#!/usr/bin/env python3
"""用无头 Chromium + 模拟 Sys 桥接，自检「我的手机 + 设备内核 + Root 检测 + 推荐优化」界面与按钮。"""
import os, threading, http.server, socketserver, functools, json
from playwright.sync_api import sync_playwright

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(PROJ, "app", "src", "main", "assets")
OUT = os.path.join(PROJ, "tools", "shots_kernel")
os.makedirs(OUT, exist_ok=True)

MOCK = {
    "model": "PLT140",
    "manufacturer": "OPPO",
    "brand": "OPPO",
    "device": "PLT140",
    "board": "k6835v1_64",
    "hardware": "mt6835",
    "android": "16",
    "sdk": 36,
    "buildId": "PLT140_16.0.5.1300(CN01)",
    "display": "PLT140_16.0.5.1300(CN01)",
    "securityPatch": "2026-11-05",
    "abis": "arm64-v8a, armeabi-v7a, armeabi",
    "arch": "aarch64",
    "soc": "MT6835",
    "socMfr": "MediaTek",
    "kernel": "6.6.56-android16-8-g8c1f9a2e",
    "procVersion": "Linux version 6.6.56-android16-8-g8c1f9a2e (build-user@build-host) (Android (12291301, +pgo, +bolt, +lto, -mlgo, based on r547379) clang version 19.0.1 (https://android.googlesource.com/toolchain/llvm-project 5c2d1a7f9e3b4c6d8e0f1a2b3c4d5e6f) #1 SMP PREEMPT Wed Dec 10 03:21:09 UTC 2026",
    "selinux": "Enforcing",
    "ksu": False,
    "magisk": False,
    "apatch": False,
    "su": False,
    "rootGranted": False,
    "rootProbe": "",
    "rootGrantDetail": "",
    "tags": "release-keys",
    "rootChecks": [
        {
            "name": "KernelSU",
            "detail": "/data/adb/ksu",
            "found": False
        },
        {
            "name": "Magisk",
            "detail": "/data/adb/magisk",
            "found": False
        },
        {
            "name": "APatch",
            "detail": "/data/adb/ap",
            "found": False
        },
        {
            "name": "su 二进制",
            "detail": "已检查 10 个路径及 PATH",
            "found": False
        },
        {
            "name": "系统签名",
            "detail": "Build.TAGS = release-keys",
            "found": False
        },
        {
            "name": "su 授权校验",
            "detail": "未校验（点下方按钮）",
            "found": False
        }
    ],
    "cores": 8,
    "freqMax": 2400000,
    "freqMin": 500000,
    "freqNow": 1180000,
    "cpuName": "MT6835",
    "memTotal": 6120328704,
    "memAvail": 3113851289,
    "memThreshold": 268435456,
    "lowRam": False,
    "stoTotal": 127926223616,
    "stoAvail": 19327352832,
    "battPct": 64,
    "battStatus": 3,
    "battPlugged": 0,
    "battTemp": 331,
    "battVolt": 3980,
    "battHealth": 2,
    "battTech": "Li-ion",
    "chargeCounter": 4120000,
    "battCurrent": -450000,
    "screenW": 720,
    "screenH": 1574,
    "dpi": 260,
    "refreshRate": 120.0,
    "sensors": 28,
    "screenInchRaw": 6.65,
    "devOptions": True,
    "adb": False,
    "animScale": 1.0,
    "screenTimeout": 60000,
    "powerSave": False,
    "elapsed": 320145000,
    "uptime": 240800000,
    "profile": {
        "matched": True,
        "name": "OPPO A6x 5G",
        "model": "PLT140",
        "soc": "MediaTek 天玑 6300",
        "batteryMah": 6500,
        "ramGB": 6.0,
        "storageGB": 128,
        "software": "PLT140_16.0.5.1300（CN01）",
        "platform": "潮汐引擎",
        "charge": "45W 超级闪充",
        "screenInch": 6.75
    }
}

Handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ASSETS)
srv = socketserver.TCPServer(("127.0.0.1", 0), Handler)
port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{port}/index.html"


def run(mode="normal"):
    """mode: normal（未 Root，放电）| charging（未 Root，充电中）| rooted（已 Root）"""
    mock = json.loads(json.dumps(MOCK))
    if mode == "charging":
        mock.update({"battPct": 46, "battStatus": 2, "battPlugged": 2, "battTemp": 352,
                     "battVolt": 4230, "battCurrent": 2400000, "chargeCounter": 2990000})
    elif mode == "rooted":
        mock.update({
            "ksu": True, "selinux": "Permissive", "tags": "test-keys",
            "rootChecks": [
                {"name": "KernelSU", "detail": "/data/adb/ksu", "found": True},
                {"name": "Magisk", "detail": "/data/adb/magisk", "found": False},
                {"name": "su 二进制", "detail": "/system/bin/su", "found": True},
                {"name": "系统签名", "detail": "Build.TAGS = test-keys", "found": True},
            ],
            "battTemp": 425, "adb": True, "animScale": 0.5, "screenTimeout": 30000,
            "powerSave": True,
        })
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/local/bin/chromium", args=["--no-sandbox"])
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="zh-CN")
        page = ctx.new_page()
        errs = []
        page.on("pageerror", lambda e: errs.append("PAGEERROR: " + str(e)))
        page.on("console", lambda m: errs.append("CONSOLE: " + m.text) if m.type == "error" else None)
        page.add_init_script("""
            window.__copied = null; window.__settings = 0; window.__haptic = 0; window.__settingKey = null;
            window.__probeCalls = 0;
            window.Sys = {
              getInfo: function(){ return JSON.stringify(%s); },
              checkRootGrant: function(){
                window.__probeCalls++;
                setTimeout(function(){
                  window.__onRootProbe({granted: %s, detail: %s});
                }, 300);
              },
              copy: function(t){ window.__copied = t; },
              openSettings: function(){ window.__settings++; },
              openSetting: function(k){ window.__settingKey = k; },
              haptic: function(){ window.__haptic++; }
            };
        """ % (json.dumps(mock, ensure_ascii=False), "true" if mode == "grant" else "false",
               json.dumps("uid=0(root) gid=0(root) groups=0(root) context=u:r:su:s0" if mode == "grant" else "未获得 su 授权（未 Root 或已拒绝）", ensure_ascii=False)))
        page.goto(url)
        page.wait_for_timeout(500)
        sfx = "" if mode == "normal" else ("_" + mode)
        page.screenshot(path=os.path.join(OUT, f"01_top{sfx}.png"))
        for i, y in enumerate((620, 1300, 2000, 2700, 3400)):
            page.evaluate(f"document.getElementById('scroll').scrollTop = {y}")
            page.wait_for_timeout(200)
            page.screenshot(path=os.path.join(OUT, f"0{i+2}_scroll{i+1}{sfx}.png"))
        page.evaluate("document.getElementById('scroll').scrollTop = 99999")
        page.wait_for_timeout(200)
        page.screenshot(path=os.path.join(OUT, f"07_bottom{sfx}.png"))

        if mode != "rooted":
            print("subline:", page.inner_text("#subline"))
            print("hero name:", page.inner_text(".hc-name"))
            print("hero meta:", page.inner_text(".hero-card").replace("\n", " | "))
            print("tiles:", " / ".join(t.strip().replace("\n", " ") for t in page.locator(".tile").all_inner_texts()))
            print("sections:", [t.strip() for t in page.locator(".sec-title").all_inner_texts()])
            phone = page.locator('.sec-title:has-text("本机信息") + .card').inner_text().replace("\n", " / ")
            print("phone card:", phone[:420])
            batt = page.locator('.sec-title:has-text("电池") + .card').inner_text().replace("\n", " / ")
            print("battery card:", batt)
            if mode == "normal":
                acts = page.locator(".opt-act")
                print("action buttons:", acts.count())
                if acts.count():
                    acts.first.click(); page.wait_for_timeout(150)
                    print("setting key clicked:", page.evaluate("window.__settingKey"))
                page.click("#copyBtn"); page.wait_for_timeout(150)
                cp = page.evaluate("window.__copied") or ""
                print("report head:", " | ".join(cp.split("\n")[:5]))
        else:
            print("[rooted] banner count:", page.locator(".root-banner").count(), "| chip:", page.inner_text(".hc-chip"))
            print("[rooted] score:", page.locator(".score-card").inner_text().replace("\n", " "))

        if mode == "grant":
            page.evaluate("document.getElementById('rootProbeBtn').scrollIntoView({block:'center'})")
            page.wait_for_timeout(200)
            print("[grant] before: chip =", page.inner_text(".hc-chip"), "| banner =", page.locator(".root-banner").count())
            page.click("#rootProbeBtn")
            page.wait_for_timeout(120)
            print("[grant] pending btn:", page.inner_text("#rootProbeBtn") if page.locator("#rootProbeBtn").count() else "(gone)")
            page.wait_for_timeout(900)
            print("[grant] probe calls:", page.evaluate("window.__probeCalls"))
            print("[grant] after: chip =", page.inner_text(".hc-chip"), "| banner =", page.locator(".root-banner").count())
            rc = page.locator('.sec-title:has-text("Root 检测") + .card').inner_text().replace("\n", " / ")
            print("[grant] root card:", rc[:420])
            page.evaluate("document.getElementById('rootProbeBtn').scrollIntoView({block:'center'})")
            page.wait_for_timeout(200)
            page.screenshot(path=os.path.join(OUT, "08_root_granted.png"))
            page.evaluate("document.getElementById('scroll').scrollTop = 0")
            page.wait_for_timeout(1800)
            page.screenshot(path=os.path.join(OUT, "09_root_granted_top.png"))
            page.click("#copyBtn"); page.wait_for_timeout(150)
            cp = page.evaluate("window.__copied") or ""
            print("[grant] report root line:", [l for l in cp.split("\n") if l.startswith("Root:")])
        print("JS errors:", [e for e in errs if "favicon" not in e and "404" not in e] or "none")
        b.close()


run("normal")
run("charging")
run("rooted")
run("grant")
srv.shutdown()
