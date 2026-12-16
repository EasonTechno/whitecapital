# 白都 · 桌面与 Android 构建

Windows、Linux 和 Android 共用 Godot 4.5.1 stable 标准版项目。桌面与手机分开构建，一条流水线失败时，另一条仍可独立完成。桌面版请完整解压，保留与程序同目录的 PCK 文件。

| 产物 | 用途 |
| --- | --- |
| `dist/WhiteCapital-Windows-x86_64.zip` | Windows 64 位，运行 `WhiteCapital.exe` |
| `dist/WhiteCapital-Linux-x86_64.zip` | Linux 64 位，运行 `./WhiteCapital.x86_64` |
| `dist/WhiteCapital-Android-arm64-v8a.apk` | Android 7.0 及以上 ARM64 设备的横屏试玩包 |
| `dist/SHA256SUMS` | 桌面版校验清单 |
| `dist/WhiteCapital-Android-arm64-v8a.apk.sha256` | Android 版校验清单 |

## 自动构建

1. 进入[本仓库的流水线开通页](https://gitee.com/EasonZYC/whitecapital/gitee_go/open?qt=path)，开通 Gitee Go。确认出现「白都桌面版」和「白都 Android 试玩版」。如果平台没有自动读取文件，请在代码视图中分别导入 [whitecapital.yml](../.workflow/whitecapital.yml) 和 [whitecapital-android.yml](../.workflow/whitecapital-android.yml)，保存到主分支。若平台另存为新文件名，每种构建只需启用一个副本。
2. 首次可以手动执行并查看构建历史。此后推送到 `main` 或 `master` 会触发已启用的流水线。使用 Python 构建环境，无需在仓库中配置个人令牌。
3. 成功后在构建记录查看 `BUILD_ARTIFACT` 或 `ANDROID_ARTIFACT`，也可在默认制品库查看 `whitecapital-desktop` 和 `whitecapital-android`。存储受账户额度限制，按需清理旧构建。此流程不创建公开发行版。

GitHub 镜像可以使用 [desktop.yml](../.github/workflows/desktop.yml) 和 [android.yml](../.github/workflows/android.yml)。推送到主分支、推送 `v*` 标签或手动运行后，在该次 Actions 运行的 Artifacts 区下载。以上配置不会主动同步或公开仓库。

## 本地复现

在 Linux x86_64 上使用 Python 3.9 及以上版本，从仓库根目录运行所需目标的命令。

```sh
python3 ci/build.py
python3 ci/android.py
```

两条命令都先检查三维模型、动作参数和图鉴缩略图，再导入工程，再执行 [冒烟测试](../tests/smoke.gd)、计划核算、蓝图、城市工程、[生产流程](../tests/production.gd)、十二章通关、桌面交互和移动端交互测试。测试使用临时存档目录。Godot 进程失败或日志报错会中止构建。

- 桌面版导出两个 Release 程序，校验可执行文件架构和 PCK 文件头，无窗口启动 Linux 程序并校验两份 ZIP。Windows 程序需要在 Windows 上另做运行验证。
- Android 版使用官方 Release 模板，导出后签名。脚本用 Android SDK 的 `zipalign` 检查对齐、`apksigner` 核验签名、`aapt` 检查包名和 ARM64 架构，再校验 APK 数据完整性。自动测试在 Linux 上模拟输入，设备性能、系统手势和安全区仍需实机验证。
- 校验下载文件时，请保留原文件名，在产物所在目录执行 `sha256sum -c SHA256SUMS` 或 `sha256sum -c WhiteCapital-Android-arm64-v8a.apk.sha256`。

脚本从 Godot 官方存储下载编辑器及所需模板，失败时尝试官方 GitHub Releases。网络需支持 HTTP Range。桌面构建下载约 130 MB。未配置工具链时，Android 构建还会下载 Temurin 17 运行环境和 Google Android SDK 工具，总下载量约 285 MB，解包需要 `tar`。下载均校验 SHA-256，临时工具会在任务结束后清理。

### 离线构建

安装同版本 Godot 标准版和导出模板后设置 `GODOT_BIN`。Android 另需包含 Java 与 keytool 的 OpenJDK 17、SDK Platform-Tools 和 Build-Tools 35.0.0。以下路径请按本机安装位置修改。

```sh
export GODOT_BIN=/opt/godot/godot
python3 ci/build.py
export ANDROID_HOME=/opt/android-sdk
export JAVA_HOME=/opt/jdk-17
python3 ci/android.py
```

## Android 签名与升级

应用 ID 为 `com.gitee.easonzyc.whitecapital`，目标 API 35，最低 API 24。APK 仅声明 `android.permission.VIBRATE`，供长按时的 18 毫秒振动反馈使用。版本名跟随项目版本。发布新版本前请递增 [export_presets.cfg](../export_presets.cfg) 的 `version/code`。在编辑器直接导出只会得到未签名 APK，请使用 `ci/android.py` 生成可安装包。

**默认每次构建使用新的临时测试证书，后续包无法覆盖安装。** 卸载会清除应用本地存档。若想保留玩家存档并支持覆盖升级，请从首次分发起使用同一个由项目方保管的签名密钥。将密钥库放在仓库外，通过本地环境或 CI 保密变量传入以下值。请勿将密钥、口令或带有真实值的配置提交到仓库。

| 环境变量 | 含义 |
| --- | --- |
| `GODOT_ANDROID_KEYSTORE_RELEASE_PATH` | 签名密钥库在构建机上的绝对路径 |
| `GODOT_ANDROID_KEYSTORE_RELEASE_USER` | 密钥别名 |
| `GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD` | 密钥库口令 |
| `GODOT_ANDROID_KEYSTORE_RELEASE_KEY_PASSWORD` | 可选，密钥口令不同时提供 |

提供前三项后，脚本使用指定证书。传入不完整的配置会中止构建。

## 维护

升级引擎时同步更新编辑器版本、归档校验值、模板范围和模板校验值。模板来自 [Godot 4.5.1 官方构建](https://github.com/godotengine/godot-builds/releases/tag/4.5.1-stable) 的 `Godot_v4.5.1-stable_export_templates.tpz`。完整文件的 SHA-256 为 `1998af37f1387684e2c211cdb483daf492fc64dc6b12096bddcdca25b6910c86`。模板范围从 ZIP 条目本地头及文件名、扩展字段之后的首字节开始，长度等于条目的压缩大小。

参考 [Gitee Go 触发事件](https://help.gitee.com/gitee-go/pipeline/trigger)、[云端编译](https://help.gitee.com/gitee-go/plugin/ci-build)、[发布部署](https://help.gitee.com/gitee-go/plugin/deploy)、[Godot 命令行导出](https://docs.godotengine.org/en/4.5/tutorials/editor/command_line_tutorial.html#exporting)、[Android 导出](https://docs.godotengine.org/en/4.5/tutorials/export/exporting_for_android.html) 和 [APK 签名](https://developer.android.com/tools/apksigner)。
