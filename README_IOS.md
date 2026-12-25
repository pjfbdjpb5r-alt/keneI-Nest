# keneI Nest（原 kerneIsu）iOS 版（v1.4 · Build 5）

## v1.4 更新（小更新 +0.1）

- **红蓝图标**：图标配色换成红 → 蓝渐变底 + 红蓝芯片棋盘格（左上红 / 右下蓝 / 另两格白，上左引脚红、下右引脚蓝），中心白色内核圆环核点；iPhone / iPad 全部尺寸重绘
- **应用改名 keneI Nest**
- 其余功能同 v1.3

## v1.3 更新（小更新 +0.1）

- **全新「内核感」图标**：金色渐变底 + 白色圆角方块 + 黑色芯片棋盘格（四边金色引脚、中心金色内核圆环核点），iPhone / iPad 全部尺寸（20/29/40/57/60/76/83.5/1024）重绘
- **应用改名 keneI Nest**：`CFBundleDisplayName` / `CFBundleName` 改为 `keneI Nest`（可执行文件与 Bundle ID `com.fangge.kernelisu` 不变）
- 同步共享界面：Root 授权校验为安卓专属，iOS 不显示
- 其余功能同 v1.2

## v1.2 更新（小更新 +0.1）

- **更新公告**：标题右侧新增「更新公告 ›」入口（弹层，按 Android / iOS 分组列出更新记录）
- 本次公告：「本次更新了 iPad 和苹果版本，APK 和 IPA 版本已隔离」——APK 与 IPA 各自独立版本号（安卓 v4.2 / iOS v1.2）
- 其余功能同 v1.1

## v1.1 更新（小更新 +0.1）

- **支持 iPad**：`UIDeviceFamily` 加 2（1+2 通用 App），补 iPad 图标（76/152/167），iPad 支持竖屏 + 横屏（iPhone 仍只竖屏），新增 50 款 iPad 机型对照表（iPad Pro 11/12.9/M2/M4、iPad Air 4/5/M2、iPad 8/9/10/11 代、iPad mini 6/A17 Pro）
- **大屏视角放大**：屏幕宽度 ≥ 700pt 时内容居中（最大 960pt，带左右描边与阴影）、字号整体放大（标题 28→38px、正文字号 13.5→16px）、四宫格指标变四列并排；iPad 横竖屏、Split View 窄窗都能自适应（<700pt 自动回落手机版式）
- WKWebView 强制 `WKContentModeMobile`，避免 iPad 被当桌面站点渲染
- iPhone 版式不变；共享的 `index.html` 改动对所有端生效（安卓平板 ≥700dp 也会用大屏版式）

用 **Linux 交叉编译** 出的 iOS 版 keneI Nest，界面与安卓版同一套（同一份 `index.html`），
原生壳换成 Objective-C + WKWebView。当前产物：

- `dist/keneINest-ios-v1.4-unsigned.ipa`（约 262 KB，arm64，最低 iOS 14.0，iPhone + iPad 通用）
- Bundle ID：`com.fangge.kernelisu`
- 已用 `ldid` 做过 ad-hoc 签名（越狱机可直接装）；**普通 iPhone 需要在自己电脑上用自己的 Apple ID 重签**，见下文。

## 和安卓版的功能差别

iOS 沙盒只公开很少的设备信息，所以 iOS 版能读的和读不到的如下：

| 能读 | 读不到 |
| --- | --- |
| 机型（hw.machine → iPhone 15 Pro 等，含芯片/屏幕英寸对照表）| CPU 频率、当前频率 |
| 系统版本 + 内部版本号（如 17.6 · 21G93）| 电池温度、电压、健康度、实时电流/功率 |
| `uname` 内核版本（Darwin 23.x）| SELinux（iOS 没有）、安全补丁号 |
| 核心数、总内存 / 可用内存、存储总量 / 可用 | 动画缩放、屏幕休眠、开发者选项、USB 调试等系统设置 |
| 电量、充电状态、屏幕分辨率 / 缩放 / 刷新率、热状态、低电量模式、减弱动态效果 | 传感器数量、屏幕物理英寸（内置表可查的机型除外） |
| 只读「越狱检测」（9 项，见下）| Root / KernelSU / Magisk 等概念（对应改成越狱检测）|

越狱检测（只读，不提权、不改设置）：Cydia/Sileo/Zebra 路径、`/var/jb`、frida-server、ssh/bash、
`/etc/apt`、MobileSubstrate 注入库、`cydia://` 等 URL Scheme、`/private/` 沙盒逃逸写入、
`DYLD_INSERT_LIBRARIES` 环境变量。

「开发者权限（点击开启）→ 手机测试 → 该功能正在测试阶段暂时不开放」在 iOS 版里同样保留。
iOS 版的「打开系统设置」跳到本 App 的系统设置页（`UIApplicationOpenSettingsURLString`），
`battery_saver` / `storage` 之类的系统页深链在 iOS 上不允许，所以 iOS 版推荐优化条目不显示「去设置」按钮。

## 目录结构

```
ios/
  Makefile               # Theos 工程定义（APPLICATION_NAME = kerneIsu，arm64，iOS 14.0+）
  main.m                 # UIApplicationMain
  AppDelegate.h/.m       # 创建 UIWindow + RootViewController
  RootViewController.m   # WKWebView 壳 + 信息采集 collectInfo + JS 桥（window.Sys）+ 越狱检测
  Resources/
    Info.plist           # 显示名 kerneIsu、bundle id com.fangge.kernelisu、竖屏、LSApplicationQueriesSchemes
    index.html           # 与安卓共用（构建时从 app/src/main/assets/index.html 复制）
    AppIcon*.png         # 图标（由 tools/make_icons_ios.py 生成，不透明金色底 1024 + iPhone/iPad 各尺寸）
build_ios.sh             # 一键编译 + 打包 IPA（Linux）
tools/make_icons_ios.py  # iOS 图标生成
tools/screenshot_ios.py  # 无头 Chromium + 模拟 iOS 数据自检：iPhone / iPad 竖屏 / iPad 横屏（截图在 tools/shots_ios/）
```

## 它是怎么在 Linux 上编译出来的（没有 Mac 的原理）

iOS 的 `.app` 本质是一个 arm64 Mach-O 可执行文件 + Info.plist + 资源，不一定非得 Xcode 才能编译：

1. **clang 18 + ld64.lld**（LLVM 官方 Linux 预编译包）：clang 支持 `-target arm64-apple-ios14.0`，
   链接器用 lld 的 Mach-O 模式 `ld64.lld`（Theos 通过 `-fuse-ld=` 调它；`-iphoneos_version_min` 由包装脚本
   转成 `-platform_version ios`）。
2. **iPhoneOS 16.5 SDK**（theos/sdks 仓库稀疏检出，含 UIKit / WebKit / Foundation 的 tbd 存根）。
3. **Theos** 构建系统（`make FINALPACKAGE=1` 生成 `.theos/obj/kerneIsu.app`）。
4. **ldid** 做 ad-hoc 签名（`ldid -S`），Theos 自动完成。
5. 把 `.app` 放进 `Payload/` 后 `zip` 成 `.ipa`。

工具链位置（本机）：`/home/user/iosbuild/`（`theos/`、`sdks/iPhoneOS16.5.sdk`、
`clang+llvm-18.1.8-.../`、`bin/ldid`）。重装方法见 `build_ios.sh` 顶部变量，可参考：

```bash
# 1) 依赖：libtinfo5（Ubuntu 22 没有，从镜像下 libtinfo5_6.3-2ubuntu0.4_amd64.deb 解出 libtinfo.so.5）
# 2) LLVM 18：clang+llvm-18.1.8-x86_64-linux-gnu-ubuntu-18.04.tar.xz（GitHub llvm/llvm-project releases）
# 3) ldid：ProcursusTeam/ldid releases 的 ldid_linux_x86_64
# 4) theos：git clone --recursive https://github.com/theos/theos
# 5) SDK：git clone --depth=1 --filter=blob:none --sparse https://github.com/theos/sdks
#    cd sdks && git sparse-checkout set iPhoneOS16.5.sdk 并软链进 theos/sdks/
# 6) theos/toolchain/linux/iphone/bin/ 里放 clang、clang++、lipo、strip、ar、ldid 软链，
#    再加一组 arm64-apple-darwin14-<tool> 前缀软链；其中 arm64-apple-darwin14-ld 是一个脚本：
#    exec .../ld64.lld "$@"（并把 -iphoneos_version_min X 改写为 -platform_version ios X 16.5）
```

每次改完代码重新出包：`./build_ios.sh`（它会先把安卓的 `index.html` 同步进 `ios/Resources/`）。

## Windows 10 上安装（Sideloadly + 免费 Apple ID 签名）

> 前提：一台 Windows 10 电脑、一根能传数据的 iPhone 数据线、你的 Apple ID（免费账号即可，不需要开发者账号）。
> IPA 是「未签名」的：Sideloadly 会用你的 Apple ID 在电脑上给它签名再装进手机。

1. **装苹果驱动**：Microsoft Store 里搜并安装 **Apple Devices**（就是新版 iTunes 驱动集合）；
   装完把 iPhone 插上电脑，手机弹「要信任此电脑吗」点 **信任**。若电脑不认手机，再装一遍 iTunes。
2. **下载 Sideloadly**：官网 `https://sideloadly.io`，下 Windows 版并安装。
3. 打开 Sideloadly：
   - **IPA**：把本目录 `dist/keneINest-ios-v1.4-unsigned.ipa` 拖进窗口（或点 IPA 框选择）；
   - 顶部的 **Apple ID**：填你的 Apple ID 邮箱（不是密码）；
   - 手机连好后下拉设备里会显示你的 iPhone。
4. 点 **Start**，弹窗输入 Apple ID 密码；开了双重认证的会再要 6 位验证码。
   等待进度条走完，日志出现安装成功即可。
5. **信任开发者证书**（第一次装必须做）：
   iPhone → 设置 → 通用 → **VPN 与设备管理** → 开发者 App → 点你的 Apple ID → **信任**。
6. **iOS 16 及以上还要开开发者模式**：设置 → 隐私与安全性 → 滑到最底 **开发者模式** → 打开 → 按提示重启手机 → 重启后再确认一次。
7. 回桌面点 **kerneIsu** 图标即可打开（图标是金色底棋盘格，和安卓版一样）。

### 注意事项

- **7 天有效期**：免费 Apple ID 签出来的 App 7 天后打不开。到期后用数据线连电脑、Sideloadly 再点一次 Start
  重新签一遍即可（覆盖安装，本地开关状态可能重置）。想免手动续签可以再装 **AltStore**（同一台 Windows 电脑自动续签）。
- **免费账号限制**：一台设备最多同时 3 个自签 App；7 天内最多 10 个 App ID。
- **Bundle ID 冲突**：若报错提示 `com.fangge.kernelisu` 已被占用，在 Sideloadly 里把 Bundle ID 改成
  `com.fangge.kernelisu.你的名字` 之类再试（或勾选 Modify Bundle ID）。
- **不能上架 App Store**：自签证书只能自己装；如要上架需 99 美元/年的 Apple 开发者账号并用 Xcode 打包。
- 另有工具 **爱思助手** 的「IPA 签名」也能用 Apple ID 签名安装，流程类似（可选）。
- App 数据全部本机读取，不联网、不上传；「开发者权限」是 App 内开关，不改系统设置。