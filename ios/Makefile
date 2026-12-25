export ARCHS = arm64
export TARGET = iphone:clang:16.5:14.0
include $(THEOS)/makefiles/common.mk

APPLICATION_NAME = kerneIsu

kerneIsu_FILES = main.m AppDelegate.m RootViewController.m
kerneIsu_FRAMEWORKS = UIKit Foundation WebKit
kerneIsu_CFLAGS = -fobjc-arc -O2

include $(THEOS_MAKE_PATH)/application.mk