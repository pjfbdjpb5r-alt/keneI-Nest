# keneI Nest（原 kerneIsu）—— 设备内核工具箱

## 下载（GitHub Releases）
- 安卓 APK（v4.5，已签名）：https://github.com/pjfbdjpb5r-alt/keneI-Nest/releases/tag/v4.5
- iOS 未签名 IPA（v1.4，需自签）：https://github.com/pjfbdjpb5r-alt/keneI-Nest/releases/tag/ios-v1.4

一个纯离线的安卓系统信息面板：打开就能看到内核版本、CPU、内存、存储、电池、SELinux / Root 状态等设备「内核级」数据。图标由用户提供的棋盘格图案重制。

- 包名：`com.fangge.checklist`（沿用首版，保证可覆盖安装）
- 版本：4.5（versionCode 10）
- 最低系统：Android 5.0（API 21），目标 API 34
- 体积：约 122 KB，零第三方依赖、不申请网络权限

> **iOS 版**：同一套界面也做了 iOS 版（工程 `ios/`，产物 `dist/kerneIsu-ios-v1.1-unsigned.ipa`）。
> 在 Linux 上用 Theos + clang/ld64.lld + iPhoneOS 16.5 SDK + ldid 交叉编译，未签名；
> 在 Windows 10 上用 Sideloadly + 免费 Apple ID 自签安装，完整步骤见 [README_IOS.md](README_IOS.md)。

## 功能

**红蓝图标（4.5 新增）**
- 图标配色换成红蓝：红 → 蓝对角渐变底、白色圆角方块、深蓝黑芯片；棋盘格左上红 / 右下蓝 / 另两格白，上左引脚红、下右引脚蓝，黑格内带浅色电路走线，中心为白色内核圆环 + 核点
- Android adaptive 背景同步为红蓝渐变 drawable（`ic_launcher_bg.xml`）；App 顶部品牌小标志的内核圆环也改为红蓝渐变

**图标与改名（4.4 新增，4.5 起换红蓝配色）**
- 全新「内核感」图标（4.4 为金色渐变底，4.5 已换红蓝渐变底）：白色圆角方块 + 芯片棋盘格，四边 16 根引脚，中心内核圆环 + 核点；提供 legacy 全密度图标与 adaptive 前景
- 应用显示名改为 **keneI Nest**：桌面图标名（`app_name`）、App 顶部标题与品牌标志、复制报告抬头、页脚同步更新；包名 `com.fangge.checklist` 不变，可直接覆盖安装

**Root 授权校验（4.3 新增）**
- 「Root 检测」卡片底部新增「校验 Root 授权（只读） ›」按钮：点击后弹出 Root 管理器（KernelSU / Magisk / APatch）的授权窗口，点「允许」即识别为已 Root（徽标变「已 Root」、提示条消失、检测结论显示「检测到 su 授权（uid=0）」）
- 只执行只读命令 `su -c id` 判断是否拿到 uid=0，不修改任何系统设置；授权结果记在本地，之后再打开 App 或点「刷新数据」会静默复查，不再弹窗
- 修复：旧版只扫描 `/data/adb/ksu` 等路径，普通 App 权限读不到该目录，真机已 Root 也可能显示「未 Root」；现在被动扫描新增 APatch、PATH 中的 su、`/debug_ramdisk/su` 等路径作为补充

**更新公告（4.2 新增）**
- 标题右侧「更新公告 ›」按钮，点开是弹层：按 Android / iOS 两端分组列出历次版本更新（最新在前，带「最新」标记与日期）
- 本次公告：「本次更新了 iPad 和苹果版本，APK 和 IPA 版本已隔离」
- 弹层可点「关闭」或点空白处收起；平板/大屏下居中显示

**开发者权限（App 内开关，4.1 新增）**
- 标题下方一行「开发者权限（点击开启）」，点一下变为「（已开启）」，状态记录在本地
- 开启后右侧多出「手机测试 ›」入口，点击弹出提示：该功能正在测试阶段暂时不开放
- 这是 App 内部的开关，不会去改系统设置里的开发者选项

**首页（以「我的手机」为主）**
- 深色手机名片：手机名称（如 OPPO A6x 5G）、型号、软件版本、处理器 / 屏幕 / 电池容量一行摘要、Root 徽标
- 未 Root 时名片下方出现提示条；已 Root 时仅显示徽标
- 四宫格指标：CPU 核数 / 最高频率、内存（已用百分比进度条）、存储（已用百分比进度条）、电量（琥珀色进度条 + 状态与温度）
- 「本机信息」分区（对照系统「关于本机」）：手机名称、型号、处理器、电池容量、运行内存、存储空间、软件版本、性能平台、充电、屏幕、Android 版本
  - 内置机型匹配：型号 `PLT140`（OPPO A6x 5G）会补全系统 API 拿不到的规格（天玑 6300 / 6500 mAh / 6.00 GB / 128 GB / PLT140_16.0.5.1300（CN01）/ 潮汐引擎 / 45W 超级闪充 / 6.75 英寸）；其他机型回落到实时读取的数据

**信息分区**
- 内核信息：内核版本、架构与 ABI、内核编译器、构建主机、SELinux（Enforcing / Permissive）、Root 状态（KernelSU / Magisk / su 检测）、安全补丁、开机时长、深度睡眠、`/proc/version` 原文
- 处理器：SoC、SoC 厂商、核心数、频率范围（读 `cpufreq`）、当前各核平均频率、`/proc/cpuinfo` 型号
- 内存：总内存、已用 / 可用、低内存阈值、低内存模式
- 存储 · 数据分区：总容量、已使用、可用空间
- 电池：额定容量、当前电量（mAh）、电量、充电状态（交流 / USB / 无线）、实时充电功率、温度、电压、健康状态、电池技术
- 系统：Android 版本与 API、型号、制造商、品牌 / 代号、Build ID、分辨率与 DPI、刷新率、传感器数量、支持的 ABI

**Root 检测（只读，不提权）**
- 未检测到 Root 时，首页内核卡下方会出现提示条：「未检测到 Root · 本软件需要 Root 来读取手机信息进行优化」
- 「Root 检测」分区逐项列出：KernelSU（`/data/adb/ksu`）、Magisk（`/data/adb/magisk`）、APatch（`/data/adb/ap`）、10 个常见 `su` 路径 + PATH / `sh -c command -v su`、系统签名（`Build.TAGS` 是 `release-keys` 还是 `test-keys`）、`su 授权校验`、SELinux 模式，以及「权限使用：仅只读 su -c id · 不改系统」
- 被动扫描只读文件 / 路径，不触发授权弹窗；只有点「校验 Root 授权」才会调用 `su -c id`（只读），不修改任何系统设置

**推荐优化（建议 + 可跳转设置页，绝不代改）**
- 顶部给出 0–100 的综合评分与「状态优秀 / 良好 / 一般 / 建议优化」结论
- 依据当前状态生成条目：未 Root、SELinux 宽容模式、电池温度偏高 / 过高、USB 调试开启、开发者选项开启、动画缩放偏高或已调低、屏幕休眠偏长、存储 ≥ 85%、可用内存 ≤ 15%、低电量 / 可开省电模式、充电 ≥ 90%
- 带「去设置 ›」的条目点击后只会跳到对应系统设置页（开发者选项 / 电池省电 / 存储 / 显示 / 安全），是否修改由用户自己在系统里决定

**系统设置 · 只读**
- 读取并展示：开发者选项、USB 调试、动画缩放、屏幕休眠、省电模式

**操作**
- 「刷新数据」：重新采集（另有 10 秒自动静默刷新）
- 「复制报告」：把关键信息拼成纯文本复制到剪贴板
- 「打开系统设置 ›」：跳到系统「设备信息」页
- 按钮带轻微触感反馈

## 目录结构

```
FanggeList/
├── app/src/main/
│   ├── AndroidManifest.xml
│   ├── java/com/fangge/checklist/MainActivity.java   # 单 Activity + WebView + Sys 桥接（信息采集/复制/设置跳转）
│   ├── assets/index.html                             # 界面与渲染（HTML/CSS/JS 单文件）
│   └── res/                                          # 图标（mipmap + adaptive-icon）、主题、字符串
├── tools/
│   ├── make_icons.py                                 # 由用户图标生成各密度图标
│   ├── screenshot_kernel.py                          # 无头 Chromium + 模拟 Sys 桥接的界面自检
│   ├── shots_kernel/                                 # 自检截图
│   └── icon_preview.png
├── build.sh                                          # 无需 Gradle 的打包脚本
└── dist/keneINest-v4.5.apk                             # 已签名成品
```

## 构建

依赖：JDK 17（`/home/user/jdk17`）、Android SDK platform 34 与 build-tools 34.0.0（`/home/user/android-sdk`）。

```bash
./build.sh
```

流程：`aapt2 compile` → `aapt2 link`（含 `-A assets`）→ `javac` → `d8` → 塞入 `classes.dex` → `zipalign` → `apksigner`（v1+v2+v3 签名）。

> 签名沿用首版的本地自签名密钥（`build/release.keystore`，别名 `fangge`，口令 `fangge123`），仅用于个人安装测试，不能上架应用商店。

## 关于数据读取的说明

- 所有信息都来自 Android 公开 API 或 `/proc`、`/sys` 只读节点；不联网、不上传、不需要特殊权限（仅 `VIBRATE` 用于触感）。
- 部分厂商系统会限制 `cpufreq` 等 sysfs 节点读取，读不到时对应项显示「—」或「系统限制，不可读」，不影响其他信息。
- Root 检测的被动扫描只读文件 / 路径（`/data/adb/ksu`、`/data/adb/magisk`、`/data/adb/ap`、常见 `su` 路径与 PATH），不触发授权弹窗；只有用户点「校验 Root 授权」按钮时才会调用只读命令 `su -c id`，不会修改任何系统设置。

## 安装

把 `dist/keneINest-v4.5.apk` 发到安卓手机，点击安装并按提示允许「安装未知来源应用」；可直接覆盖 1.x～4.4 版本。