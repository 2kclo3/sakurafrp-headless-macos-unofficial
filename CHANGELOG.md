# Changelog

## 1.1.0 — 2026-12-08

- Apple Silicon 上支持现有核心 3.1.8 就地升级至 3.1.9，包含只读检查、签名验证、配置备份和回滚。
- 回滚成功后可再次升级，也能识别早期本机升级脚本留下的备份。
- 新生成的 LaunchDaemon 不再依赖系统日志目录中的自定义子目录，核心继续写入自身日志。

## 1.0.0 — 2026-08-26

- 实机验证 macOS 重启后无需用户登录即可运行。
- 支持 SakuraFrp Remote Management V2 和隧道自动启动。
- 提取并验证官方 `natfrp-service` 3.1.8 与 `frpc`。
- 以普通用户身份运行，不以 root 身份运行网络核心。
- 使用私有、短路径的 macOS 沙箱形状运行目录。
- 修复 App Sandbox 与 LaunchDaemon `secinitd` 上下文冲突。
- 增加配置同步、旧 natfrpc 链路安全退役、日志、状态及可恢复卸载命令。
