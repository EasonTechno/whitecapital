# 白都 · 桌面构建

两个平台都从同一份源码构建，使用 Godot 4.5.1 stable 标准版和分离式 PCK。解压后请保留整个目录，运行对应平台的程序。

| 产物 | 用途 |
| --- | --- |
| `dist/WhiteCapital-Windows-x86_64.zip` | Windows 64 位，运行 `WhiteCapital.exe` |
| `dist/WhiteCapital-Linux-x86_64.zip` | Linux 64 位，运行 `./WhiteCapital.x86_64` |
| `dist/SHA256SUMS` | 在产物目录内执行 `sha256sum -c SHA256SUMS` 校验完整性 |

## Gitee Go

1. 进入[本仓库的流水线开通页](https://gitee.com/EasonZYC/whitecapital/gitee_go/open?qt=path)，开通 Gitee Go。确认出现「白都桌面版」。如果平台没有自动读取文件，请新建流水线，在代码视图中使用 [whitecapital.yml](../.workflow/whitecapital.yml) 的内容，保存到主分支。若平台生成新文件名，请只启用一个副本，以免重复构建。
2. 首次可以手动执行并查看构建历史。此后向 `main` 或 `master` 推送会触发流水线。使用 Python 构建环境，无需在仓库中配置个人令牌。
3. 成功后在构建记录查看 `BUILD_ARTIFACT`，或在默认制品库查看 `whitecapital-desktop`。外层归档的 `dist` 目录含两个平台的压缩包和校验清单。存储受账户额度限制，按需清理旧构建。此流程不创建公开发行版。

若仓库另有 GitHub 镜像，[desktop.yml](../.github/workflows/desktop.yml) 提供同一套构建。推送到主分支、推送 `v*` 标签或手动运行后，在该次 Actions 运行的 Artifacts 区下载。此配置不会主动同步或公开仓库。

## 本地复现

在 Linux x86_64 工作站或构建机上使用 Python 3.9 及以上版本，从仓库根目录执行下列命令。

```sh
python3 ci/build.py
```

默认从 Godot 官方存储下载编辑器和两份桌面导出模板所需的数据，失败时尝试官方 GitHub Releases。构建过程需要支持 HTTP Range 的网络，下载量约 130 MB。脚本对每一段下载内容验证 SHA-256，工具写入临时目录，任务结束后清理。只使用 Python 标准库。

网络受限时，先安装同版本 Godot 标准版和对应的官方导出模板，再指定编辑器的绝对路径即可离线构建。

```sh
GODOT_BIN=/opt/godot/godot python3 ci/build.py
```

脚本依次导入项目、运行 [冒烟测试](../tests/smoke.gd)、计划核算测试、蓝图测试、界面交互测试和十二章通关测试，再执行两个 Release 导出、检查可执行文件和资源包文件头、以无窗口模式启动 Linux 导出程序、压缩并读回校验。测试存档与游戏存档分开。Godot 进程返回失败或日志出现错误均会中止构建。Windows 版本需要在 Windows 主机上另做运行验证。

## 维护

升级引擎时同步更新编辑器版本、归档校验值、模板范围和模板校验值。模板来自 [Godot 4.5.1 官方构建](https://github.com/godotengine/godot-builds/releases/tag/4.5.1-stable) 的 `Godot_v4.5.1-stable_export_templates.tpz`。完整文件的 SHA-256 为 `1998af37f1387684e2c211cdb483daf492fc64dc6b12096bddcdca25b6910c86`。模板范围从 ZIP 条目本地头及文件名、扩展字段之后的首字节开始，长度等于条目的压缩大小。

参考 [Gitee Go 触发事件](https://help.gitee.com/gitee-go/pipeline/trigger)、[云端编译](https://help.gitee.com/gitee-go/plugin/ci-build)、[发布部署](https://help.gitee.com/gitee-go/plugin/deploy) 和 [Godot 命令行导出](https://docs.godotengine.org/en/4.5/tutorials/editor/command_line_tutorial.html#exporting)。
