# SakuraFrp Headless for macOS

让 Mac 重启后即可连接 SakuraFrp 隧道，无需先登录桌面。本工具通过系统 LaunchDaemon 运行 SakuraFrp 核心，日常可通过 Remote Management V2 管理隧道。

**[下载 v1.1.0](https://github.com/2kclo3/sakurafrp-headless-macos-unofficial/releases/tag/v1.1.0)** · [首次安装](#使用前准备) · [从核心 3.1.8 升级](#升级现有-apple-silicon-服务)

从发布页下载 `sakurafrp-headless-macos-v1.1.0.zip`，完整解压后在终端进入脚本所在目录。发布包提供管理脚本和文档，核心程序取自用户自行下载的官方 SakuraLauncher。

> [!IMPORTANT]
> 本项目与 SakuraFrp、iDea Leaper / Idea Leaper Innovation Inc. 或 NYA Labs LLC
> 没有关联，也未获其认可或支持。SakuraFrp 和 natfrp 名称仅用于说明兼容性。
> 请勿向 SakuraFrp 官方客服寻求本项目的安装或故障支持。

它不重写、不破解 Remote V2 协议，也不重新分发 SakuraFrp 二进制。安装时从官方 `SakuraLauncher.app` 中提取已签名的核心服务，因此核心能力与官方 Linux 无头版基本相同：

- Remote Management V2
- Web UI（建议只监听 localhost）
- 多隧道管理和自动启动
- 官方 `frpc`
- 核心服务日志和更新检查

GitHub 源码仓库和 Release 只应包含本项目脚本与文档，不得加入
`SakuraLauncher.app`、`natfrp-service.app`、`natfrp-service`、`frpc`、用户配置、
日志、token 或 Remote V2 密钥。用户必须自行从 SakuraFrp 官方渠道取得启动器。

官方兼容性依据：

- [启动器 3.0 用户手册](https://doc.natfrp.com/launcher/manual) 明确说明可以单独提取 macOS 核心，但官方不推荐这种运行方式。
- [极客用户相关说明](https://doc.natfrp.com/geek.html) 允许高级用户自行实现启动器，并列出了第三方启动器项目。
- 使用 SakuraFrp 服务仍须遵守其最新的[服务条款](https://www.natfrp.com/policy/tos)和内容策略。

## 已验证的版本

| Apple Silicon 实机测试 | 核心服务 | frpc | 验证结果 |
| --- | --- | --- | --- |
| v1.1.0 就地升级 | 3.1.8 → 3.1.9 | 0.51.0-sakura-15.1 | 新核心运行、隧道启动、Remote V2 连接成功 |
| 首次安装与冷启动（macOS 27.0） | 3.1.8 | 0.51.0-sakura-14 | 重启后停在登录界面，服务和隧道自动上线 |

两份官方启动器均标为 3.2.0，判断是否需要升级请看「核心服务」版本。Intel Mac 尚未实机验证。

## 升级现有 Apple Silicon 服务

如果无头服务已经运行核心 3.1.9，可以跳过本节。运行 3.1.8 的用户请在 Mac 旁操作，切换核心时 SSH 会短暂断开。

解压完整的项目发布包，在 Mac 本机终端进入脚本目录。打开从 SakuraFrp 官网下载的 Apple Silicon DMG，再执行：

```bash
app='/Volumes/SakuraFrp 启动器 (Apple Silicon)/SakuraLauncher.app'
bash ./sakurafrp-headless upgrade-check "$app" &&
  sudo bash ./sakurafrp-headless upgrade "$app"
```

可按需替换 app 路径。升级工具验证官方签名和 Team ID，保留运行配置，短暂停服后替换核心。请在另一台设备上重新连接 Remote V2 并新建 SSH 连接。若需撤回，请在本机执行：

```bash
sudo bash ./sakurafrp-headless rollback
```

回滚会恢复升级前的配置，升级后在 Remote V2 做的设置将被覆盖。恢复成功后，工具会归档备份，再次升级可使用同一组命令。

## 安全设计

- 默认命令不修改旧 `/Library/LaunchDaemons/com.sakurafrp.daemon.plist`；只有用户显式执行 `retire-legacy` 才会将其停用并归档。
- 新服务使用独立 Label：`com.natfrp.service.headless`。
- 核心服务以指定的普通用户身份运行，不以 root 身份运行。
- 不把 token 或远程管理密钥放进 plist、命令行参数或日志。
- 安装前检查官方 Developer ID、Bundle ID、核心可执行文件和配置文件权限。
- 如果 macOS 的代码签名工具异常，则仅对官方 arm64 核心 3.1.8 使用固定 SHA-256 后备校验；其他版本仍会拒绝安装。
- 如果 Remote V2 配置自动启动了救援 daemon 使用的同一个隧道，安装器会拒绝继续。
- `install` 只安装文件，不自动启动；必须显式运行 `start`。

## 使用前准备

1. 安装官方启动器：

   ```bash
   brew install --cask sakura
   ```

2. 至少用官方 GUI 启动一次，并配置：

   - SakuraFrp 访问密钥
   - Remote Management V2 密码
   - 需要自动启动的隧道

3. 不要把现有 SSH 救援隧道加入核心服务的自动启动列表。

4. 初始化完成后，从菜单栏彻底退出 SakuraLauncher。安装器检测到 GUI 或官方核心仍在运行时会拒绝安装或启动，防止双实例冲突。

配置文件应出现在：

```text
~/Library/Containers/com.natfrp.launcher/Data/Library/Application Support/natfrp-service/config.json
```

## 安装与测试

先运行只读诊断：

```bash
./sakurafrp-headless doctor
```

可以在安装前审计最终会生成的 plist：

```bash
./sakurafrp-headless render-plist
```

安装文件但暂不启动：

```bash
sudo ./sakurafrp-headless install
```

安装成功后，启动服务并查看状态：

```bash
sudo ./sakurafrp-headless start && ./sakurafrp-headless status
```

在 Remote V2 确认设备上线后，从外网新建连接测试隧道。

安装时会把配置以 `600` 权限复制到无头服务自己的私有目录。LaunchDaemon
之后不会继续依赖受 macOS 隐私保护的 SakuraLauncher 容器目录。

安装器会先验证官方核心的签名身份和固定哈希，再仅对提取出的私有副本进行
本机临时签名并移除 App Sandbox。原因是 Apple 明确说明 App Sandbox 不适合
LaunchDaemon；这样可以让核心继续以普通用户而不是 root 身份运行。官方启动器
内的原始副本不会被修改。

私有运行目录会保留 macOS 核心所要求的 `Library/Containers/.../Data` 形状，
以及 `Library/Group Containers/com.natfrp/Library/Caches` 共享缓存目录，并通过
`HOME` 环境变量传给核心；启动参数使用核心内置的 `--daemon` 模式。
私有用户目录使用较短的 `/Library/NatFrp/UserHome`，以避免超过 macOS Unix
socket 路径长度限制。

安装完成后，`start` 和系统开机启动都只读取私有运行配置，不再需要终端访问
官方 SakuraLauncher 容器；可以撤销终端的“完全磁盘访问权限”。

如果旧版本已经安装并出现 `secinitd uid` 或 `Trace/BPT trap: 5`，先执行：

```bash
sudo ./sakurafrp-headless repair
```

## 日常配置

隧道的启动、停止和自动启动设置优先通过 Remote Management V2 完成，修改会由
正在运行的核心写入私有配置。

如果需要更换访问密钥或 Remote V2 密码：

1. 停止无头服务：

   ```bash
   sudo ./sakurafrp-headless stop
   ```

2. 打开官方 SakuraLauncher，完成修改后从菜单栏彻底退出。
3. 同步配置并重新启动：

   ```bash
   ./sakurafrp-headless doctor
   sudo ./sakurafrp-headless sync-config
   sudo ./sakurafrp-headless start
   ```

`sync-config` 不会显示密钥，也不会自动启动服务。

## 从旧 natfrpc 救援链路迁移

先确认同一条 SSH 隧道已经加入无头服务的自动启动列表，然后执行：

```bash
sudo ./sakurafrp-headless retire-legacy
```

此命令会停止并持久禁用 `com.sakurafrp.daemon`，然后把旧 plist、仅由它使用的
`natfrpc` 和旧日志移入 `/Users/Shared` 下仅 root 可读的时间戳归档目录。它不会
删除 SakuraFrp 账户中的隧道，也不会停止新无头服务。

再次检查，然后显式启动：

```bash
./sakurafrp-headless doctor
sudo ./sakurafrp-headless start
./sakurafrp-headless status
./sakurafrp-headless logs
```

停止实验服务不会影响救援 daemon：

```bash
sudo ./sakurafrp-headless stop
```

卸载会把本工具安装的文件移动到 `/Users/Shared` 下的时间戳备份目录，不删除用户配置，也不触碰救援 daemon：

```bash
sudo ./sakurafrp-headless uninstall
```

## 重要限制

SakuraFrp 官方不支持在 macOS 上独立运行核心服务。官方核心服务启用了 App Sandbox，GUI 使用 LaunchServices 打开内嵌的 `natfrp-service.app`；本项目则由系统 launchd 直接启动其真实可执行文件。

因此，首次实际启用后必须进行一次“重启但不登录桌面”的冷启动验证。在验证成功并确认新服务已接管 SSH 隧道前，应保留现有 SSH 救援 daemon。

如果出现持续重启，立即执行：

```bash
sudo ./sakurafrp-headless stop
./sakurafrp-headless logs
```

## 文件位置

安装后只新增：

```text
/Library/Application Support/SakuraFrpHeadless/natfrp-service.app
/Library/NatFrp/UserHome/
/Library/LaunchDaemons/com.natfrp.service.headless.plist
```

运行配置和服务自身的日志保存在 `/Library/NatFrp/UserHome` 的私有沙箱形状目录中，所有秘密配置文件权限均为 `600`。LaunchDaemon 不配置额外的标准输出日志路径，避免系统更新清理 `/Library/Logs` 下的自定义目录后阻止服务启动。
