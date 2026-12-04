# 科研工作台：安卓独立构建包

保留 v0.5.14 全部功能，仅构建 Android ARM64 APK，适用于荣耀 GT Pro 等 ARM64 安卓手机。

## 使用
1. 解压，将本包中的文件和文件夹放到 GitHub 仓库根目录。注意包含 `.github` 文件夹。
2. Commit、Push 后，打开 Actions → Build Android APK → Run workflow。
3. 运行成功后，在 Artifacts 下载 Research-workbench-Android-APK，解压后将 APK 发送到手机安装。

本包不是已编译的 APK。当前环境缺少 Android SDK/Rust，尚未执行完整打包或手机安装测试。

## 本次修复
- 仅有 Android 一个构建任务，不再同时构建 Windows。
- 使用 GitHub 官方 ubuntu-24.04 x64 环境自带的完整 NDK，验证 source.properties 与 clang，去掉固定版本 NDK 的下载和解压。
- 已安装的 Android API 35 和 Build Tools 35 不再重复下载；确实缺少时才安装并有限重试。
- 保留 Gradle 缓存、降低并发及 HTTP 429 的延迟重试；失败时上传 Android-build-logs。
- 不清除任何手机数据；应用包名继续为 com.yibo.researchworkbench。

## 更新安装
测试 APK 使用构建环境的调试签名，不同构建间可能签名不一致。如果手机提示签名冲突，请先导出工作台数据备份，不要直接卸载原软件。

## 已有仓库
覆盖本包同名文件即可，build.yml 将改为安卓专用。若仓库另有旧版构建工作流，只运行 Build Android APK。
