#import "RootViewController.h"
#import <UIKit/UIKit.h>
#import <WebKit/WebKit.h>
#import <sys/utsname.h>
#import <sys/sysctl.h>
#import <mach/mach.h>
#import <sys/mount.h>
#import <unistd.h>

@interface RootViewController () <WKScriptMessageHandler, WKNavigationDelegate>
@property (nonatomic, strong) WKWebView *webView;
@property (nonatomic, strong) NSTimer *timer;
@end

@implementation RootViewController

#pragma mark - 工具函数

static NSString *SysctlString(const char *name) {
    size_t size = 0;
    if (sysctlbyname(name, NULL, &size, NULL, 0) != 0 || size == 0) return @"";
    char *buf = calloc(1, size + 1);
    if (!buf) return @"";
    NSString *out = @"";
    if (sysctlbyname(name, buf, &size, NULL, 0) == 0) {
        NSString *s = [NSString stringWithUTF8String:buf];
        if (s) out = s;
    }
    free(buf);
    return out;
}

static NSArray *DeviceProfile(NSString *machine) {
    static NSDictionary *map = nil;
    static dispatch_once_t once;
    dispatch_once(&once, ^{
        map = @{
            @"iPhone12,1": @[@"iPhone 11", @"A13 仿生", @6.1],
            @"iPhone12,3": @[@"iPhone 11 Pro", @"A13 仿生", @5.8],
            @"iPhone12,5": @[@"iPhone 11 Pro Max", @"A13 仿生", @6.5],
            @"iPhone12,8": @[@"iPhone SE（第 2 代）", @"A13 仿生", @4.7],
            @"iPhone13,1": @[@"iPhone 12 mini", @"A14 仿生", @5.4],
            @"iPhone13,2": @[@"iPhone 12", @"A14 仿生", @6.1],
            @"iPhone13,3": @[@"iPhone 12 Pro", @"A14 仿生", @6.1],
            @"iPhone13,4": @[@"iPhone 12 Pro Max", @"A14 仿生", @6.7],
            @"iPhone14,2": @[@"iPhone 13 Pro", @"A15 仿生", @6.1],
            @"iPhone14,3": @[@"iPhone 13 Pro Max", @"A15 仿生", @6.7],
            @"iPhone14,4": @[@"iPhone 13 mini", @"A15 仿生", @5.4],
            @"iPhone14,5": @[@"iPhone 13", @"A15 仿生", @6.1],
            @"iPhone14,6": @[@"iPhone SE（第 3 代）", @"A15 仿生", @4.7],
            @"iPhone14,7": @[@"iPhone 14", @"A15 仿生", @6.1],
            @"iPhone14,8": @[@"iPhone 14 Plus", @"A15 仿生", @6.7],
            @"iPhone15,2": @[@"iPhone 14 Pro", @"A16 仿生", @6.1],
            @"iPhone15,3": @[@"iPhone 14 Pro Max", @"A16 仿生", @6.7],
            @"iPhone15,4": @[@"iPhone 15", @"A16 仿生", @6.1],
            @"iPhone15,5": @[@"iPhone 15 Plus", @"A16 仿生", @6.7],
            @"iPhone16,1": @[@"iPhone 15 Pro", @"A17 Pro", @6.1],
            @"iPhone16,2": @[@"iPhone 15 Pro Max", @"A17 Pro", @6.7],
            @"iPhone17,1": @[@"iPhone 16 Pro", @"A18 Pro", @6.3],
            @"iPhone17,2": @[@"iPhone 16 Pro Max", @"A18 Pro", @6.9],
            @"iPhone17,3": @[@"iPhone 16", @"A18", @6.1],
            @"iPhone17,4": @[@"iPhone 16 Plus", @"A18", @6.7],
            @"iPhone17,5": @[@"iPhone 16e", @"A18", @6.1],
            @"iPhone18,1": @[@"iPhone 17 Pro", @"A19 Pro", @6.3],
            @"iPhone18,2": @[@"iPhone 17 Pro Max", @"A19 Pro", @6.9],
            @"iPhone18,3": @[@"iPhone 17", @"A19", @6.3],
            @"iPhone18,4": @[@"iPhone Air", @"A19 Pro", @6.5],
            @"iPad8,1": @[@"iPad Pro 11 英寸（第 1 代）", @"A12X 仿生", @11.0],
            @"iPad8,2": @[@"iPad Pro 11 英寸（第 1 代）", @"A12X 仿生", @11.0],
            @"iPad8,3": @[@"iPad Pro 11 英寸（第 1 代）", @"A12X 仿生", @11.0],
            @"iPad8,4": @[@"iPad Pro 11 英寸（第 1 代）", @"A12X 仿生", @11.0],
            @"iPad8,5": @[@"iPad Pro 12.9 英寸（第 3 代）", @"A12X 仿生", @12.9],
            @"iPad8,6": @[@"iPad Pro 12.9 英寸（第 3 代）", @"A12X 仿生", @12.9],
            @"iPad8,7": @[@"iPad Pro 12.9 英寸（第 3 代）", @"A12X 仿生", @12.9],
            @"iPad8,8": @[@"iPad Pro 12.9 英寸（第 3 代）", @"A12X 仿生", @12.9],
            @"iPad8,9": @[@"iPad Pro 11 英寸（第 2 代）", @"A12Z 仿生", @11.0],
            @"iPad8,10": @[@"iPad Pro 11 英寸（第 2 代）", @"A12Z 仿生", @11.0],
            @"iPad8,11": @[@"iPad Pro 12.9 英寸（第 4 代）", @"A12Z 仿生", @12.9],
            @"iPad8,12": @[@"iPad Pro 12.9 英寸（第 4 代）", @"A12Z 仿生", @12.9],
            @"iPad11,6": @[@"iPad（第 8 代）", @"A12 仿生", @10.2],
            @"iPad11,7": @[@"iPad（第 8 代）", @"A12 仿生", @10.2],
            @"iPad12,1": @[@"iPad（第 9 代）", @"A13 仿生", @10.2],
            @"iPad12,2": @[@"iPad（第 9 代）", @"A13 仿生", @10.2],
            @"iPad13,1": @[@"iPad Air（第 4 代）", @"A14 仿生", @10.9],
            @"iPad13,2": @[@"iPad Air（第 4 代）", @"A14 仿生", @10.9],
            @"iPad13,4": @[@"iPad Pro 11 英寸（第 3 代）", @"M1", @11.0],
            @"iPad13,5": @[@"iPad Pro 11 英寸（第 3 代）", @"M1", @11.0],
            @"iPad13,6": @[@"iPad Pro 11 英寸（第 3 代）", @"M1", @11.0],
            @"iPad13,7": @[@"iPad Pro 11 英寸（第 3 代）", @"M1", @11.0],
            @"iPad13,8": @[@"iPad Pro 12.9 英寸（第 5 代）", @"M1", @12.9],
            @"iPad13,9": @[@"iPad Pro 12.9 英寸（第 5 代）", @"M1", @12.9],
            @"iPad13,10": @[@"iPad Pro 12.9 英寸（第 5 代）", @"M1", @12.9],
            @"iPad13,11": @[@"iPad Pro 12.9 英寸（第 5 代）", @"M1", @12.9],
            @"iPad13,16": @[@"iPad Air（第 5 代）", @"M1", @10.9],
            @"iPad13,17": @[@"iPad Air（第 5 代）", @"M1", @10.9],
            @"iPad13,18": @[@"iPad（第 10 代）", @"A14 仿生", @10.9],
            @"iPad13,19": @[@"iPad（第 10 代）", @"A14 仿生", @10.9],
            @"iPad14,1": @[@"iPad mini（第 6 代）", @"A15 仿生", @8.3],
            @"iPad14,2": @[@"iPad mini（第 6 代）", @"A15 仿生", @8.3],
            @"iPad14,3": @[@"iPad Pro 11 英寸（第 4 代）", @"M2", @11.0],
            @"iPad14,4": @[@"iPad Pro 11 英寸（第 4 代）", @"M2", @11.0],
            @"iPad14,5": @[@"iPad Pro 12.9 英寸（第 6 代）", @"M2", @12.9],
            @"iPad14,6": @[@"iPad Pro 12.9 英寸（第 6 代）", @"M2", @12.9],
            @"iPad14,8": @[@"iPad Air 11 英寸（M2）", @"M2", @11.0],
            @"iPad14,9": @[@"iPad Air 11 英寸（M2）", @"M2", @11.0],
            @"iPad14,10": @[@"iPad Air 13 英寸（M2）", @"M2", @13.0],
            @"iPad14,11": @[@"iPad Air 13 英寸（M2）", @"M2", @13.0],
            @"iPad15,7": @[@"iPad（第 11 代）", @"A16 仿生", @11.0],
            @"iPad15,8": @[@"iPad（第 11 代）", @"A16 仿生", @11.0],
            @"iPad16,1": @[@"iPad mini（A17 Pro）", @"A17 Pro", @8.3],
            @"iPad16,2": @[@"iPad mini（A17 Pro）", @"A17 Pro", @8.3],
            @"iPad16,3": @[@"iPad Pro 11 英寸（M4）", @"M4", @11.0],
            @"iPad16,4": @[@"iPad Pro 11 英寸（M4）", @"M4", @11.0],
            @"iPad16,5": @[@"iPad Pro 13 英寸（M4）", @"M4", @13.0],
            @"iPad16,6": @[@"iPad Pro 13 英寸（M4）", @"M4", @13.0]
        };
    });
    return map[machine];
}

static uint64_t AvailableMemory(void) {
    mach_port_t host = mach_host_self();
    vm_size_t pageSize = 0;
    host_page_size(host, &pageSize);
    vm_statistics64_data_t vmstat;
    mach_msg_type_number_t count = HOST_VM_INFO64_COUNT;
    kern_return_t kr = host_statistics64(host, HOST_VM_INFO64, (host_info64_t)&vmstat, &count);
    if (kr == KERN_SUCCESS && pageSize > 0) {
        uint64_t pages = (uint64_t)vmstat.free_count + (uint64_t)vmstat.inactive_count + (uint64_t)vmstat.speculative_count;
        return pages * (uint64_t)pageSize;
    }
    return 0;
}

static BOOL AnyPathExists(NSArray<NSString *> *paths) {
    NSFileManager *fm = [NSFileManager defaultManager];
    for (NSString *p in paths) {
        if ([fm fileExistsAtPath:p]) return YES;
    }
    return NO;
}

/* 把任意字符串安全地变成 JS 字符串字面量（借助 JSON 序列化） */
static NSString *JSStringLiteral(NSString *s) {
    NSData *d = [NSJSONSerialization dataWithJSONObject:@[s] options:0 error:nil];
    if (!d) return @"\"\"";
    NSString *arr = [[NSString alloc] initWithData:d encoding:NSUTF8StringEncoding] ?: @"[\"\"]";
    return [arr substringWithRange:NSMakeRange(1, arr.length - 2)];
}

#pragma mark - 信息采集

- (NSArray *)jailbreakChecks {
    NSMutableArray *rows = [NSMutableArray array];

    NSArray *defs = @[
        @[@"Cydia / Sileo", @"/Applications/Cydia.app 等", @[@"/Applications/Cydia.app", @"/Applications/Sileo.app", @"/Applications/Zebra.app"]],
        @[@"越狱根目录", @"/var/jb（rootless 越狱）", @[@"/var/jb"]],
        @[@"Frida", @"/usr/sbin/frida-server", @[@"/usr/sbin/frida-server", @"/usr/sbin/frida-server-16", @"/usr/sbin/frida-server-17"]],
        @[@"SSH / shell", @"/usr/bin/ssh、/bin/bash", @[@"/usr/bin/ssh", @"/bin/bash", @"/bin/sh"]],
        @[@"APT 包管理", @"/etc/apt、/private/var/lib/apt", @[@"/etc/apt", @"/private/var/lib/apt", @"/etc/cydia"]],
        @[@"注入库", @"/Library/MobileSubstrate 等", @[@"/Library/MobileSubstrate/MobileSubstrate.dylib", @"/usr/lib/libsubstrate.dylib", @"/usr/lib/libhooker.dylib"]]
    ];
    for (NSArray *def in defs) {
        [rows addObject:@{@"name": def[0], @"detail": def[1], @"found": @(AnyPathExists(def[2]))}];
    }

    /* URL Scheme 检查（Info.plist 已声明 LSApplicationQueriesSchemes） */
    BOOL urlHit = NO;
    NSArray *schemes = @[@"cydia://", @"sileo://", @"zebra://"];
    for (NSString *s in schemes) {
        NSURL *u = [NSURL URLWithString:s];
        if (u && [[UIApplication sharedApplication] canOpenURL:u]) { urlHit = YES; break; }
    }
    [rows addObject:@{@"name": @"越狱商店 URL", @"detail": @"cydia://、sileo:// 可打开", @"found": @(urlHit)}];

    /* 沙盒逃逸写入检查：能写到 /private/ 说明沙盒已被突破 */
    BOOL writeHit = NO;
    NSString *probe = @"/private/kerneisu_jb_probe";
    if (![[NSFileManager defaultManager] fileExistsAtPath:probe]) {
        writeHit = [[NSData data] writeToFile:probe atomically:YES];
        if (writeHit) [[NSFileManager defaultManager] removeItemAtPath:probe error:nil];
    } else {
        writeHit = YES;
    }
    [rows addObject:@{@"name": @"沙盒逃逸写入", @"detail": @"/private/ 目录可写", @"found": @(writeHit)}];

    /* 注入环境变量 */
    const char *dyld = getenv("DYLD_INSERT_LIBRARIES");
    [rows addObject:@{@"name": @"DYLD 注入", @"detail": @"DYLD_INSERT_LIBRARIES", @"found": @(dyld != NULL && dyld[0] != 0)}];

    return rows;
}

- (NSDictionary *)collectInfo {
    UIDevice *dev = [UIDevice currentDevice];
    NSProcessInfo *pi = [NSProcessInfo processInfo];

    struct utsname uts;
    memset(&uts, 0, sizeof(uts));
    uname(&uts);

    NSString *machine = SysctlString("hw.machine");
    if (machine.length == 0) machine = [NSString stringWithUTF8String:uts.machine] ?: @"iPhone";
    NSArray *prof = DeviceProfile(machine);
    NSString *modelName = prof.count > 0 ? prof[0] : machine;
    NSString *soc = prof.count > 1 ? prof[1] : @"Apple 自研芯片";
    double screenInch = prof.count > 2 ? [prof[2] doubleValue] : 0;

    NSString *kernel = [NSString stringWithUTF8String:uts.release] ?: @"";
    NSString *procVersion = [NSString stringWithFormat:@"%s %s %s %s %s", uts.sysname, uts.nodename, uts.release, uts.version, uts.machine];
    NSString *osVersion = dev.systemVersion ?: @"";
    NSString *buildId = SysctlString("kern.osversion");

    /* 内存 */
    unsigned long long memTotal = pi.physicalMemory;
    unsigned long long memAvail = AvailableMemory();

    /* 存储 */
    NSURL *home = [NSURL fileURLWithPath:NSHomeDirectory()];
    NSNumber *stoTotal = nil, *stoAvail = nil;
    [home getResourceValue:&stoTotal forKey:NSURLVolumeTotalCapacityKey error:nil];
    if (![home getResourceValue:&stoAvail forKey:NSURLVolumeAvailableCapacityForImportantUsageKey error:nil] || !stoAvail) {
        [home getResourceValue:&stoAvail forKey:NSURLVolumeAvailableCapacityKey error:nil];
    }

    /* 电池 */
    dev.batteryMonitoringEnabled = YES;
    float level = dev.batteryLevel;
    NSInteger battPct = (level >= 0.0f) ? (NSInteger)lroundf(level * 100.0f) : -1;
    NSInteger battStatus = 1;
    switch (dev.batteryState) {
        case UIDeviceBatteryStateUnplugged: battStatus = 3; break;
        case UIDeviceBatteryStateCharging:  battStatus = 2; break;
        case UIDeviceBatteryStateFull:      battStatus = 5; break;
        default: battStatus = 1; break;
    }

    /* 屏幕 */
    UIScreen *sc = [UIScreen mainScreen];
    CGRect nb = sc.nativeBounds;
    NSInteger sw = (NSInteger)lroundf(nb.size.width);
    NSInteger sh = (NSInteger)lroundf(nb.size.height);
    CGFloat nativeScale = (sc.nativeScale > 0) ? sc.nativeScale : sc.scale;
    NSInteger refresh = 60;
    if (@available(iOS 10.0, *)) refresh = (NSInteger)lroundf(sc.maximumFramesPerSecond);

    /* 越狱检查 */
    NSArray *checks = [self jailbreakChecks];
    BOOL jailed = NO;
    for (NSDictionary *c in checks) {
        if ([c[@"found"] boolValue]) { jailed = YES; break; }
    }

    NSTimeInterval uptime = pi.systemUptime;

    NSNumber *memThreshold = @(-1);
    NSNumber *freq = @0;

    NSDictionary *info = @{
        @"ios": @YES,
        @"model": modelName ?: @"iPhone",
        @"manufacturer": @"Apple",
        @"brand": @"Apple",
        @"device": machine,
        @"board": machine,
        @"hardware": @"arm64e",
        @"android": osVersion,
        @"sdk": @"iOS",
        @"buildId": buildId,
        @"display": [NSString stringWithFormat:@"iOS %@（%@）", osVersion, buildId.length ? buildId : @"-"],
        @"securityPatch": @"",
        @"abis": @"arm64",
        @"arch": [NSString stringWithUTF8String:uts.machine] ?: @"arm64",
        @"soc": soc,
        @"socMfr": @"Apple",
        @"kernel": kernel,
        @"procVersion": procVersion,
        @"selinux": @"",
        @"ksu": @NO,
        @"magisk": @NO,
        @"su": @(jailed),
        @"rootChecks": checks,
        @"tags": @"iOS",
        @"cores": @(pi.processorCount),
        @"freqMax": freq,
        @"freqMin": freq,
        @"freqNow": freq,
        @"cpuName": soc,
        @"memTotal": @(memTotal),
        @"memAvail": @(memAvail),
        @"memThreshold": memThreshold,
        @"lowRam": @NO,
        @"stoTotal": stoTotal ?: @0,
        @"stoAvail": stoAvail ?: @0,
        @"battPct": @(battPct),
        @"battStatus": @(battStatus),
        @"battPlugged": @0,
        @"battTemp": @(-1000),
        @"battVolt": @0,
        @"battHealth": @0,
        @"battTech": @"",
        @"chargeCounter": @0,
        @"battCurrent": @0,
        @"screenW": @(sw),
        @"screenH": @(sh),
        @"screenScale": @((NSInteger)lround(nativeScale)),
        @"dpi": @0,
        @"screenInchRaw": @(screenInch),
        @"refreshRate": @(refresh),
        @"sensors": @0,
        @"devOptions": @NO,
        @"adb": @NO,
        @"animScale": @(-1),
        @"screenTimeout": @(-1),
        @"powerSave": @(pi.isLowPowerModeEnabled),
        @"reduceMotion": @(UIAccessibilityIsReduceMotionEnabled()),
        @"thermal": @(pi.thermalState),
        @"elapsed": @(uptime * 1000.0),
        @"uptime": @(uptime * 1000.0),
        @"profile": @{@"matched": @NO}
    };
    return info;
}

- (NSString *)infoJSONString {
    NSDictionary *info = [self collectInfo];
    NSData *d = [NSJSONSerialization dataWithJSONObject:info options:0 error:nil];
    if (!d) return @"{}";
    return [[NSString alloc] initWithData:d encoding:NSUTF8StringEncoding] ?: @"{}";
}

#pragma mark - 生命周期

- (UIStatusBarStyle)preferredStatusBarStyle {
    return UIStatusBarStyleDarkContent;
}

- (void)viewDidLoad {
    [super viewDidLoad];

    UIColor *bg = [UIColor colorWithRed:0.965 green:0.949 blue:0.914 alpha:1.0];
    self.view.backgroundColor = bg;

    WKWebViewConfiguration *cfg = [[WKWebViewConfiguration alloc] init];
    cfg.allowsInlineMediaPlayback = YES;
    if (@available(iOS 13.0, *)) {
        WKWebpagePreferences *wp = [[WKWebpagePreferences alloc] init];
        wp.preferredContentMode = WKContentModeMobile;
        cfg.defaultWebpagePreferences = wp;
    }
    [cfg.userContentController addScriptMessageHandler:self name:@"sys"];

    WKWebView *wv = [[WKWebView alloc] initWithFrame:self.view.bounds configuration:cfg];
    wv.autoresizingMask = UIViewAutoresizingFlexibleWidth | UIViewAutoresizingFlexibleHeight;
    wv.navigationDelegate = self;
    wv.opaque = NO;
    wv.backgroundColor = bg;
    wv.scrollView.backgroundColor = bg;
    wv.scrollView.contentInsetAdjustmentBehavior = UIScrollViewContentInsetAdjustmentNever;
    self.webView = wv;
    [self.view addSubview:wv];

    /* 注入 window.Sys 桥（在页面脚本运行前） */
    NSString *json = [self infoJSONString];
    NSString *js = [NSString stringWithFormat:
        @"window.__KERNEISU_RAW__ = %@;\n"
         "window.Sys = {\n"
         "  getInfo: function(){ return window.__KERNEISU_RAW__ || ''; },\n"
         "  haptic: function(){ try{ window.webkit.messageHandlers.sys.postMessage({cmd:'haptic'}); }catch(e){} },\n"
         "  copy: function(t){ try{ window.webkit.messageHandlers.sys.postMessage({cmd:'copy', text: String(t == null ? '' : t)}); }catch(e){} },\n"
         "  openSettings: function(){ try{ window.webkit.messageHandlers.sys.postMessage({cmd:'settings', key:''}); }catch(e){} },\n"
         "  openSetting: function(k){ try{ window.webkit.messageHandlers.sys.postMessage({cmd:'settings', key: String(k == null ? '' : k)}); }catch(e){} }\n"
         "};", JSStringLiteral(json)];
    WKUserScript *us = [[WKUserScript alloc] initWithSource:js
                                               injectionTime:WKUserScriptInjectionTimeAtDocumentStart
                                            forMainFrameOnly:YES];
    [wv.configuration.userContentController addUserScript:us];

    NSURL *url = [[NSBundle mainBundle] URLForResource:@"index" withExtension:@"html"];
    if (url) {
        [wv loadFileURL:url allowingReadAccessToURL:[url URLByDeletingLastPathComponent]];
    }

    __weak typeof(self) weakSelf = self;
    self.timer = [NSTimer scheduledTimerWithTimeInterval:3.0 repeats:YES block:^(NSTimer *t) {
        [weakSelf pushData];
    }];
    [[NSNotificationCenter defaultCenter] addObserver:self
                                             selector:@selector(pushData)
                                                 name:UIApplicationDidBecomeActiveNotification
                                               object:nil];
}

- (void)dealloc {
    [self.timer invalidate];
    [[NSNotificationCenter defaultCenter] removeObserver:self];
    @try {
        [self.webView.configuration.userContentController removeScriptMessageHandlerForName:@"sys"];
    } @catch (NSException *e) {
    }
}

/* 定时把最新采集的数据写进页面全局变量；页面每 10 秒自动重新读取，点「刷新数据」也能拿到最新值 */
- (void)pushData {
    if (!self.webView || self.webView.isLoading) return;
    NSString *json = [self infoJSONString];
    NSString *js = [NSString stringWithFormat:@"window.__KERNEISU_RAW__ = %@;", JSStringLiteral(json)];
    dispatch_async(dispatch_get_main_queue(), ^{
        [self.webView evaluateJavaScript:js completionHandler:nil];
    });
}

#pragma mark - WKScriptMessageHandler

- (void)userContentController:(WKUserContentController *)userContentController didReceiveScriptMessage:(WKScriptMessage *)message {
    if (![message.name isEqualToString:@"sys"]) return;
    id body = message.body;
    if (![body isKindOfClass:[NSDictionary class]]) return;
    NSString *cmd = body[@"cmd"];
    if ([cmd isEqualToString:@"haptic"]) {
        UIImpactFeedbackGenerator *gen = [[UIImpactFeedbackGenerator alloc] initWithStyle:UIImpactFeedbackStyleMedium];
        [gen prepare];
        [gen impactOccurred];
    } else if ([cmd isEqualToString:@"copy"]) {
        NSString *text = body[@"text"];
        if ([text isKindOfClass:[NSString class]]) {
            [UIPasteboard generalPasteboard].string = text;
        }
    } else if ([cmd isEqualToString:@"settings"]) {
        NSURL *u = [NSURL URLWithString:UIApplicationOpenSettingsURLString];
        if (u) {
            dispatch_async(dispatch_get_main_queue(), ^{
                [[UIApplication sharedApplication] openURL:u options:@{} completionHandler:nil];
            });
        }
    }
}

#pragma mark - WKNavigationDelegate

- (void)webView:(WKWebView *)webView didFailProvisionalNavigation:(WKNavigation *)navigation withError:(NSError *)error {
    NSLog(@"[kerneIsu] load failed: %@", error);
}

@end
// @@done
