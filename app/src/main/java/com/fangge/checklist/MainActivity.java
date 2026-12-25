package com.fangge.checklist;

import android.annotation.SuppressLint;
import android.app.Activity;
import android.app.ActivityManager;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.graphics.Color;
import android.hardware.Sensor;
import android.hardware.SensorManager;
import android.os.BatteryManager;
import android.os.Build;
import android.os.Bundle;
import android.os.PowerManager;
import android.os.StatFs;
import android.os.SystemClock;
import android.provider.Settings;
import android.util.DisplayMetrics;
import android.view.Display;
import android.view.HapticFeedbackConstants;
import android.view.View;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.File;
import java.io.FileReader;
import java.io.InputStreamReader;

/**
 * kerneIsu —— 设备内核工具箱
 * 单 Activity + WebView 界面；所有系统数据由 Java 侧读取后以 JSON 交给页面渲染。
 */
public class MainActivity extends Activity {

    private static final String BG = "#F6F2E9";
    private WebView webView;

    @SuppressLint({"SetJavaScriptEnabled", "ClickableViewAccessibility"})
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        webView = new WebView(this);
        webView.setBackgroundColor(Color.parseColor(BG));
        webView.setOverScrollMode(View.OVER_SCROLL_NEVER);
        webView.setVerticalScrollBarEnabled(false);
        webView.setHorizontalScrollBarEnabled(false);
        webView.setOnLongClickListener(new View.OnLongClickListener() {
            @Override
            public boolean onLongClick(View v) {
                return true;
            }
        });
        webView.setLongClickable(false);

        WebSettings s = webView.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(true);
        s.setSupportZoom(false);
        s.setBuiltInZoomControls(false);
        s.setDisplayZoomControls(false);
        s.setTextZoom(100);
        s.setDefaultTextEncodingName("utf-8");
        s.setCacheMode(WebSettings.LOAD_NO_CACHE);

        webView.setWebViewClient(new WebViewClient());
        webView.addJavascriptInterface(new Sys(), "Sys");

        setContentView(webView);
        webView.loadUrl("file:///android_asset/index.html");
    }

    /* ====================== 系统信息采集 ====================== */

    private static String readText(String path) {
        StringBuilder sb = new StringBuilder();
        try (BufferedReader br = new BufferedReader(new FileReader(path))) {
            String line;
            int n = 0;
            while ((line = br.readLine()) != null && n < 200) {
                if (sb.length() > 0) sb.append('\n');
                sb.append(line);
                n++;
            }
            return sb.toString();
        } catch (Throwable t) {
            return null;
        }
    }

    private static long readLong(String path) {
        String s = readText(path);
        if (s == null) return -1;
        try {
            return Long.parseLong(s.trim());
        } catch (Throwable t) {
            return -1;
        }
    }

    private static String join(String[] arr, String sep) {
        if (arr == null) return "";
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < arr.length; i++) {
            if (i > 0) sb.append(sep);
            sb.append(arr[i]);
        }
        return sb.toString();
    }

    private static void addCheck(JSONArray arr, String name, String detail, boolean found) {
        try {
            JSONObject c = new JSONObject();
            c.put("name", name);
            c.put("detail", detail);
            c.put("found", found);
            arr.put(c);
        } catch (Throwable ignore) {}
    }

    /* ====================== Root 校验（只读命令，不修改任何系统设置） ====================== */

    private static final String PREF_NAME = "kerneisu";
    private static final String PREF_ROOT_GRANTED = "root_granted";
    private static final String ROOT_CHECK_NAME = "su 授权校验";
    private static final String ROOT_FAIL_DETAIL = "未获得 su 授权（未 Root 或已拒绝）";

    /** 执行只读命令并读取 stdout，超时即销毁进程返回 null；不涉及任何写操作 */
    private static String execRead(String[] cmd, int timeoutMs) {
        Process p = null;
        try {
            p = Runtime.getRuntime().exec(cmd);
            final Process fp = p;
            final StringBuilder sb = new StringBuilder();
            Thread rt = new Thread(new Runnable() {
                @Override
                public void run() {
                    BufferedReader br = null;
                    try {
                        br = new BufferedReader(new InputStreamReader(fp.getInputStream()));
                        String line;
                        while ((line = br.readLine()) != null && sb.length() < 400) {
                            if (sb.length() > 0) sb.append(' ');
                            sb.append(line);
                        }
                    } catch (Throwable ignore) {
                    } finally {
                        try { if (br != null) br.close(); } catch (Throwable ignore) {}
                    }
                }
            });
            rt.setDaemon(true);
            rt.start();
            final Process wp = p;
            Thread wt = new Thread(new Runnable() {
                @Override
                public void run() {
                    try { wp.waitFor(); } catch (Throwable ignore) {}
                }
            });
            wt.setDaemon(true);
            wt.start();
            wt.join(timeoutMs);
            if (wt.isAlive()) {
                try { p.destroy(); } catch (Throwable ignore) {}
                return null;
            }
            rt.join(500);
            String out = sb.toString().trim();
            return out.length() == 0 ? null : out;
        } catch (Throwable t) {
            return null;
        } finally {
            if (p != null) {
                try { p.destroy(); } catch (Throwable ignore) {}
            }
        }
    }

    /** 只读校验 su 授权：su -c id。只有用户点「校验 Root 授权」或此前已授权过才会调用 */
    private static String probeSuGrant(int timeoutMs) {
        String out = execRead(new String[]{"su", "-c", "id"}, timeoutMs);
        if (out != null && out.contains("uid=0")) return out;
        return null;
    }

    private static String shortDetail(String s) {
        if (s == null) return "";
        String t = s.replace('\n', ' ').trim();
        return t.length() > 90 ? t.substring(0, 90) + "…" : t;
    }

    /** 用 sh（普通 App 权限，不提权）在 PATH 中查找 su，用于被动发现 */
    private static String whichSu() {
        String out = execRead(new String[]{"sh", "-c", "command -v su 2>/dev/null"}, 800);
        if (out == null) return null;
        String first = out.split("\\s+")[0].trim();
        return first.startsWith("/") ? first : null;
    }

    private String collectInfo() {
        JSONObject o = new JSONObject();
        try {
            /* ---------- 设备 ---------- */
            o.put("model", Build.MODEL == null ? "" : Build.MODEL);
            o.put("manufacturer", Build.MANUFACTURER == null ? "" : Build.MANUFACTURER);
            o.put("brand", Build.BRAND == null ? "" : Build.BRAND);
            o.put("device", Build.DEVICE == null ? "" : Build.DEVICE);
            o.put("board", Build.BOARD == null ? "" : Build.BOARD);
            o.put("hardware", Build.HARDWARE == null ? "" : Build.HARDWARE);
            o.put("android", Build.VERSION.RELEASE == null ? "" : Build.VERSION.RELEASE);
            o.put("sdk", Build.VERSION.SDK_INT);
            o.put("buildId", Build.ID == null ? "" : Build.ID);
            o.put("display", Build.DISPLAY == null ? "" : Build.DISPLAY);
            o.put("securityPatch", Build.VERSION.SDK_INT >= 23 ? Build.VERSION.SECURITY_PATCH : "");
            o.put("abis", join(Build.SUPPORTED_ABIS, ", "));
            o.put("arch", System.getProperty("os.arch", ""));
            if (Build.VERSION.SDK_INT >= 31) {
                o.put("soc", Build.SOC_MODEL == null ? "" : Build.SOC_MODEL);
                o.put("socMfr", Build.SOC_MANUFACTURER == null ? "" : Build.SOC_MANUFACTURER);
            } else {
                o.put("soc", "");
                o.put("socMfr", "");
            }

            /* ---------- 内核 ---------- */
            o.put("kernel", System.getProperty("os.version", ""));
            String pv = readText("/proc/version");
            o.put("procVersion", pv == null ? "" : pv);

            // SELinux（反射调用隐藏接口，失败则回退读 sysfs）
            String selinux = "";
            try {
                Class<?> cls = Class.forName("android.os.SELinux");
                Object r = cls.getMethod("isSELinuxEnforced").invoke(null);
                selinux = Boolean.TRUE.equals(r) ? "Enforcing" : "Permissive";
            } catch (Throwable t) {
                String sf = readText("/sys/fs/selinux/enforce");
                if (sf != null) selinux = "1".equals(sf.trim()) ? "Enforcing" : "Permissive";
            }
            o.put("selinux", selinux);

            // Root / KernelSU / Magisk / APatch 痕迹检测（被动扫描，不执行 su）
            JSONArray rootChecks = new JSONArray();
            boolean ksu = false, magisk = false, su = false;
            try { ksu = new File("/data/adb/ksu").exists(); } catch (Throwable ignore) {}
            addCheck(rootChecks, "KernelSU", "/data/adb/ksu", ksu);
            try { magisk = new File("/data/adb/magisk").exists(); } catch (Throwable ignore) {}
            addCheck(rootChecks, "Magisk", "/data/adb/magisk", magisk);
            boolean apatch = false;
            try { apatch = new File("/data/adb/ap").exists() || new File("/data/adb/apd").exists(); } catch (Throwable ignore) {}
            addCheck(rootChecks, "APatch", "/data/adb/ap", apatch);

            StringBuilder suHit = new StringBuilder();
            String[] suPaths = {
                    "/system/bin/su", "/system/xbin/su", "/sbin/su", "/su/bin/su",
                    "/system/sbin/su", "/vendor/bin/su", "/data/adb/su",
                    "/debug_ramdisk/su", "/magisk/.core/bin/su", "/system/usr/we-need-root/su-backup"
            };
            for (String p : suPaths) {
                boolean f = false;
                try { f = new File(p).exists(); } catch (Throwable ignore) {}
                if (f) {
                    su = true;
                    if (suHit.length() > 0) suHit.append(", ");
                    suHit.append(p);
                }
            }
            String suInPath = whichSu();
            if (suInPath != null && suHit.indexOf(suInPath) < 0) {
                su = true;
                if (suHit.length() > 0) suHit.append(", ");
                suHit.append(suInPath + "（PATH）");
            }
            addCheck(rootChecks, "su 二进制", su ? suHit.toString() : "已检查 " + suPaths.length + " 个路径及 PATH", su);

            String tags = Build.TAGS == null ? "" : Build.TAGS;
            boolean testKeys = tags.contains("test-keys");
            addCheck(rootChecks, "系统签名", "Build.TAGS = " + tags, testKeys);

            // su 授权校验：只有此前已授权过才自动静默复查（不弹窗）；否则需用户手动点「校验 Root 授权」
            boolean rootGranted = false;
            String rootProbe = "";
            String rootGrantDetail = "";
            boolean wasGranted = false;
            try {
                wasGranted = getSharedPreferences(PREF_NAME, MODE_PRIVATE).getBoolean(PREF_ROOT_GRANTED, false);
            } catch (Throwable ignore) {}
            if (wasGranted) {
                String out = probeSuGrant(4000);
                if (out != null) {
                    rootGranted = true;
                    rootProbe = "granted";
                    rootGrantDetail = shortDetail(out);
                    addCheck(rootChecks, ROOT_CHECK_NAME, "su -c id → " + rootGrantDetail, true);
                } else {
                    rootProbe = "failed";
                    rootGrantDetail = ROOT_FAIL_DETAIL;
                    addCheck(rootChecks, ROOT_CHECK_NAME, ROOT_FAIL_DETAIL, false);
                    try {
                        getSharedPreferences(PREF_NAME, MODE_PRIVATE).edit().putBoolean(PREF_ROOT_GRANTED, false).apply();
                    } catch (Throwable ignore) {}
                }
            } else {
                addCheck(rootChecks, ROOT_CHECK_NAME, "未校验（点下方按钮）", false);
            }

            o.put("tags", tags);
            o.put("ksu", ksu);
            o.put("magisk", magisk);
            o.put("apatch", apatch);
            o.put("su", su);
            o.put("rootGranted", rootGranted);
            o.put("rootProbe", rootProbe);
            o.put("rootGrantDetail", rootGrantDetail);
            o.put("rootChecks", rootChecks);

            /* ---------- 处理器 ---------- */
            int cores = Runtime.getRuntime().availableProcessors();
            o.put("cores", cores);
            long fmax = -1, fmin = -1, curSum = 0;
            int curCnt = 0;
            for (int i = 0; i < cores; i++) {
                String base = "/sys/devices/system/cpu/cpu" + i + "/cpufreq/";
                long mx = readLong(base + "cpuinfo_max_freq");
                if (mx > 0 && mx > fmax) fmax = mx;
                long mn = readLong(base + "cpuinfo_min_freq");
                if (mn > 0 && (fmin < 0 || mn < fmin)) fmin = mn;
                long cur = readLong(base + "scaling_cur_freq");
                if (cur > 0) { curSum += cur; curCnt++; }
            }
            o.put("freqMax", fmax);
            o.put("freqMin", fmin);
            o.put("freqNow", curCnt > 0 ? Math.round((double) curSum / curCnt) : -1);

            String cpuInfo = readText("/proc/cpuinfo");
            String cpuName = "";
            if (cpuInfo != null) {
                String[] keys = {"Hardware", "model name", "Processor"};
                for (int k = 0; k < keys.length && cpuName.isEmpty(); k++) {
                    for (String line : cpuInfo.split("\n")) {
                        int idx = line.indexOf(':');
                        if (idx <= 0) continue;
                        if (line.substring(0, idx).trim().equalsIgnoreCase(keys[k])) {
                            cpuName = line.substring(idx + 1).trim();
                            break;
                        }
                    }
                }
            }
            o.put("cpuName", cpuName);

            /* ---------- 内存 ---------- */
            ActivityManager am = (ActivityManager) getSystemService(Context.ACTIVITY_SERVICE);
            if (am != null) {
                ActivityManager.MemoryInfo mi = new ActivityManager.MemoryInfo();
                am.getMemoryInfo(mi);
                o.put("memTotal", mi.totalMem);
                o.put("memAvail", mi.availMem);
                o.put("memThreshold", mi.threshold);
                o.put("lowRam", am.isLowRamDevice());
            }

            /* ---------- 存储（数据分区） ---------- */
            try {
                StatFs sf = new StatFs(getFilesDir().getAbsolutePath());
                o.put("stoTotal", sf.getTotalBytes());
                o.put("stoAvail", sf.getAvailableBytes());
            } catch (Throwable t) {
                o.put("stoTotal", -1);
                o.put("stoAvail", -1);
            }

            /* ---------- 电池 ---------- */
            try {
                Intent b = registerReceiver(null, new IntentFilter(Intent.ACTION_BATTERY_CHANGED));
                if (b != null) {
                    int level = b.getIntExtra(BatteryManager.EXTRA_LEVEL, -1);
                    int scale = b.getIntExtra(BatteryManager.EXTRA_SCALE, -1);
                    o.put("battPct", (level >= 0 && scale > 0) ? Math.round(level * 100f / scale) : -1);
                    o.put("battStatus", b.getIntExtra(BatteryManager.EXTRA_STATUS, -1));
                    o.put("battPlugged", b.getIntExtra(BatteryManager.EXTRA_PLUGGED, 0));
                    o.put("battTemp", b.getIntExtra(BatteryManager.EXTRA_TEMPERATURE, Integer.MIN_VALUE));
                    o.put("battVolt", b.getIntExtra(BatteryManager.EXTRA_VOLTAGE, -1));
                    o.put("battHealth", b.getIntExtra(BatteryManager.EXTRA_HEALTH, -1));
                    String tech = b.getStringExtra(BatteryManager.EXTRA_TECHNOLOGY);
                    o.put("battTech", tech == null ? "" : tech);
                    try {
                        BatteryManager bm = (BatteryManager) getSystemService(Context.BATTERY_SERVICE);
                        if (bm != null) {
                            o.put("chargeCounter", bm.getIntProperty(BatteryManager.BATTERY_PROPERTY_CHARGE_COUNTER));
                            o.put("battCurrent", bm.getIntProperty(BatteryManager.BATTERY_PROPERTY_CURRENT_NOW));
                        }
                    } catch (Throwable ignore) {}
                } else {
                    o.put("battPct", -1);
                }
            } catch (Throwable t) {
                o.put("battPct", -1);
            }

            /* ---------- 屏幕 / 传感器 ---------- */
            try {
                DisplayMetrics dm = getResources().getDisplayMetrics();
                o.put("screenW", dm.widthPixels);
                o.put("screenH", dm.heightPixels);
                o.put("dpi", dm.densityDpi);
                try {
                    double xi = dm.widthPixels / (double) dm.xdpi;
                    double yi = dm.heightPixels / (double) dm.ydpi;
                    o.put("screenInchRaw", Math.round(Math.sqrt(xi * xi + yi * yi) * 100) / 100.0);
                } catch (Throwable ignore) {}
                WindowManager wm = (WindowManager) getSystemService(Context.WINDOW_SERVICE);
                if (wm != null) {
                    Display d = wm.getDefaultDisplay();
                    float rr = d.getRefreshRate();
                    o.put("refreshRate", Math.round(rr * 10) / 10.0);
                }
                SensorManager sm = (SensorManager) getSystemService(Context.SENSOR_SERVICE);
                if (sm != null) {
                    o.put("sensors", sm.getSensorList(Sensor.TYPE_ALL).size());
                }
            } catch (Throwable ignore) {}

            /* ---------- 系统设置（只读，不修改） ---------- */
            try {
                boolean dev = Settings.Global.getInt(getContentResolver(), Settings.Global.DEVELOPMENT_SETTINGS_ENABLED, 0) != 0;
                o.put("devOptions", dev);
            } catch (Throwable t) { o.put("devOptions", false); }
            try {
                boolean adb = Settings.Global.getInt(getContentResolver(), Settings.Global.ADB_ENABLED, 0) != 0;
                o.put("adb", adb);
            } catch (Throwable t) { o.put("adb", false); }
            try {
                float anim = Settings.Global.getFloat(getContentResolver(), Settings.Global.ANIMATOR_DURATION_SCALE, 1f);
                o.put("animScale", anim);
            } catch (Throwable t) { o.put("animScale", -1); }
            try {
                long timeout = Settings.System.getLong(getContentResolver(), Settings.System.SCREEN_OFF_TIMEOUT, -1);
                o.put("screenTimeout", timeout);
            } catch (Throwable t) { o.put("screenTimeout", -1); }
            try {
                PowerManager pm = (PowerManager) getSystemService(Context.POWER_SERVICE);
                o.put("powerSave", pm != null && pm.isPowerSaveMode());
            } catch (Throwable t) { o.put("powerSave", false); }

            /* ---------- 本机资料（按机型匹配的规格；未匹配则留空，由实时数据展示） ---------- */
            JSONObject pf = new JSONObject();
            boolean matched = false;
            String um = Build.MODEL == null ? "" : Build.MODEL.toUpperCase();
            String ud = Build.DEVICE == null ? "" : Build.DEVICE.toUpperCase();
            if (um.contains("PLT140") || ud.contains("PLT140")) {
                matched = true;
                pf.put("name", "OPPO A6x 5G");
                pf.put("model", "PLT140");
                pf.put("soc", "MediaTek 天玑 6300");
                pf.put("batteryMah", 6500);
                pf.put("ramGB", 6.0);
                pf.put("storageGB", 128);
                pf.put("software", "PLT140_16.0.5.1300（CN01）");
                pf.put("platform", "潮汐引擎");
                pf.put("charge", "45W 超级闪充");
                pf.put("screenInch", 6.75);
            }
            pf.put("matched", matched);
            o.put("profile", pf);

            /* ---------- 时间 ---------- */
            o.put("elapsed", SystemClock.elapsedRealtime());
            o.put("uptime", SystemClock.uptimeMillis());

        } catch (Throwable t) {
            try { o.put("error", t.toString()); } catch (Throwable ignore) {}
        }
        return o.toString();
    }

    /* ====================== JS 桥接 ====================== */

    public class Sys {

        @JavascriptInterface
        public String getInfo() {
            return collectInfo();
        }

        /**
         * 用户点「校验 Root 授权」时调用：后台线程执行只读 su -c id（会弹出 Root 管理器的授权弹窗），
         * 结果通过 window.__onRootProbe(json) 回调页面；不修改任何系统设置。
         */
        @JavascriptInterface
        public void checkRootGrant() {
            new Thread(new Runnable() {
                @Override
                public void run() {
                    String out = probeSuGrant(15000);
                    final boolean ok = out != null;
                    final String det = ok ? shortDetail(out) : ROOT_FAIL_DETAIL;
                    try {
                        getSharedPreferences(PREF_NAME, MODE_PRIVATE).edit()
                                .putBoolean(PREF_ROOT_GRANTED, ok).apply();
                    } catch (Throwable ignore) {}
                    final String js = "window.__onRootProbe && window.__onRootProbe({granted:" + (ok ? "true" : "false")
                            + ",detail:" + JSONObject.quote(det) + "});";
                    runOnUiThread(new Runnable() {
                        @Override
                        public void run() {
                            try {
                                if (webView != null) webView.evaluateJavascript(js, null);
                            } catch (Throwable ignore) {}
                        }
                    });
                }
            }, "kerneisu-root-probe").start();
        }

        @JavascriptInterface
        public void haptic() {
            runOnUiThread(new Runnable() {
                @Override
                public void run() {
                    if (webView != null) {
                        webView.performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY);
                    }
                }
            });
        }

        @JavascriptInterface
        public void copy(final String text) {
            runOnUiThread(new Runnable() {
                @Override
                public void run() {
                    try {
                        ClipboardManager cm = (ClipboardManager) getSystemService(Context.CLIPBOARD_SERVICE);
                        if (cm != null) {
                            cm.setPrimaryClip(ClipData.newPlainText("kerneIsu", text));
                        }
                    } catch (Throwable ignore) {}
                }
            });
        }

        @JavascriptInterface
        public void openSetting(final String key) {
            runOnUiThread(new Runnable() {
                @Override
                public void run() {
                    try {
                        String action;
                        if ("battery_saver".equals(key)) {
                            action = Settings.ACTION_BATTERY_SAVER_SETTINGS;
                        } else if ("storage".equals(key)) {
                            action = Build.VERSION.SDK_INT >= 26
                                    ? Settings.ACTION_INTERNAL_STORAGE_SETTINGS
                                    : Settings.ACTION_SETTINGS;
                        } else if ("dev".equals(key)) {
                            action = Settings.ACTION_APPLICATION_DEVELOPMENT_SETTINGS;
                        } else if ("display".equals(key)) {
                            action = Settings.ACTION_DISPLAY_SETTINGS;
                        } else if ("security".equals(key)) {
                            action = Settings.ACTION_SECURITY_SETTINGS;
                        } else {
                            action = Settings.ACTION_SETTINGS;
                        }
                        Intent i = new Intent(action);
                        i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                        startActivity(i);
                    } catch (Throwable ignore) {
                        try {
                            Intent i = new Intent(Settings.ACTION_SETTINGS);
                            i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                            startActivity(i);
                        } catch (Throwable ignore2) {}
                    }
                }
            });
        }

        @JavascriptInterface
        public void openSettings() {
            runOnUiThread(new Runnable() {
                @Override
                public void run() {
                    try {
                        Intent i = new Intent(android.provider.Settings.ACTION_DEVICE_INFO_SETTINGS);
                        i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                        startActivity(i);
                    } catch (Throwable ignore) {}
                }
            });
        }
    }

    @Override
    public void onBackPressed() {
        if (webView != null && webView.canGoBack()) {
            webView.goBack();
        } else {
            super.onBackPressed();
        }
    }

    @Override
    protected void onDestroy() {
        if (webView != null) {
            webView.removeJavascriptInterface("Sys");
            webView.destroy();
            webView = null;
        }
        super.onDestroy();
    }
}