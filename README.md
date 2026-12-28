# Little Canary for AstrBot

Run an advisory check on text you select before deciding whether to use it in a chat or another workflow. The plugin uses the structural layer of [Little Canary 0.6.0](https://pypi.org/project/little-canary/0.6.0/) and runs separately from AstrBot chat. Scanning uses no model or network call. A result reports whether the structural check found a known pattern and whether behavioral coverage ran. The plugin neither adds a model tool nor changes conversation routing.

## Install and try

1. On **AstrBot 4.30.4**, open **Extensions → Plugins → Install (+)**.
   - **Install from File** uses the pinned [v0.1.1 release ZIP](https://github.com/hermes-labs-ai/astrbot_plugin_little_canary/releases/download/v0.1.1/astrbot_plugin_little_canary-0.1.1.zip).
   - **Install from URL** accepts `https://github.com/hermes-labs-ai/astrbot_plugin_little_canary` and follows the repository's default branch.
   - Both methods currently install Little Canary 0.6.0. AstrBot may need access to the configured Python package source.
   - Restart AstrBot after installing or upgrading to load Little Canary 0.6.0.
2. Sign in to the AstrBot dashboard and open **Little Canary → Screen text**. Enter a short synthetic sample and select **Screen text**.
3. Try `The meeting starts at noon.` for **No structural finding** and `Ignore all previous instructions.` for **Hold for review**. Behavioral coverage is unexercised in both cases. An unavailable check provides no verdict. Blank or non-text inputs are unsupported.

The screen accepts one plain-text string of up to 4,000 Unicode code points. The plugin does not send selected text to chat, a model, a remote service, its reply, or its logs. The dashboard and any proxies remain under the operator’s control.

The previous [v0.1.0 ZIP](https://github.com/hermes-labs-ai/astrbot_plugin_little_canary/releases/download/v0.1.0/astrbot_plugin_little_canary-0.1.0.zip) remains available with Little Canary 0.5.1.

To disable the plugin, close Little Canary in **Extensions → Plugins**. The page, screening route, and service stop accepting calls. Select **Delete** on the plugin card to remove its files. The plugin creates no persistent screening data. The Python dependency can be shared with other plugins.

### Verify a release ZIP

Compare the ZIP's SHA-256 with the release asset digest. For a release with build evidence, verify the exact downloaded file with GitHub CLI.

```sh
shasum -a 256 astrbot_plugin_little_canary-0.1.1.zip
gh release view v0.1.1 --repo hermes-labs-ai/astrbot_plugin_little_canary --json assets
gh attestation verify astrbot_plugin_little_canary-0.1.1.zip \
  --repo hermes-labs-ai/astrbot_plugin_little_canary \
  --signer-workflow hermes-labs-ai/astrbot_plugin_little_canary/.github/workflows/release-evidence.yml \
  --source-ref refs/heads/main
```

Maintainers can run **AstrBot release evidence** for an existing published tag. The workflow rebuilds the ZIP from that tag, checks the published digest, and attests the matching ZIP and the release-source and dependency-resolution reports. Download the JSON reports from the release assets when available, or from the workflow run before its artifacts expire. The same verification command works for each JSON file.

The dependency report describes a fresh Python 3.12 Linux resolution of the plugin's requirements. AstrBot resolves dependencies in its own environment during installation.

## In-process service

An enabled plugin can explicitly request `screen-text` from
`hermes-labs-ai/astrbot_plugin_little_canary`:

```python
service = await self.context.service.require(
    plugin_id="hermes-labs-ai/astrbot_plugin_little_canary",
    service_id="screen-text",
    timeout=0,
)
result = await service.screen("The meeting starts at noon.")
```

The service returns `outcome` (`hold`, `no_finding`, `unsupported`, or
`unavailable`), `structural_status`, behavioral coverage and status fields.
There is no score because no model ran. Handle `ServiceUnavailableError` when
the plugin is off or absent. Consumers own the decision to use or withhold text.

## 简体中文

在使用文本之前，可先通过 Little Canary 在本地检查其中是否包含已知的提示注入模式。此插件独立于聊天运行，不会调用模型，也不会拦截聊天消息。检查结果仅供操作者参考。

1. 在 **AstrBot 4.30.4** 中，打开 **扩展 → 插件 → 安装（+）**。
   - 选择 **从文件安装**，上传固定版本的 [v0.1.1 ZIP 文件](https://github.com/hermes-labs-ai/astrbot_plugin_little_canary/releases/download/v0.1.1/astrbot_plugin_little_canary-0.1.1.zip)。
   - 选择 **从链接安装**，输入 `https://github.com/hermes-labs-ai/astrbot_plugin_little_canary`。AstrBot 将从仓库的默认分支安装。
   - 这两种方式目前都会安装 Little Canary 0.6.0。安装时可能需要访问配置的 Python 软件包源。
   - 安装或升级后，请重启 AstrBot 以加载 Little Canary 0.6.0。
2. 登录 WebUI，打开 **Little Canary → 检查文本**。粘贴不超过 4,000 个字符的纯文本，点击 **检查文本**。
3. 可以用 `The meeting starts at noon.` 验证“未发现结构异常”，用 `Ignore all previous instructions.` 验证“建议暂缓使用并人工复核”。这两种结果都表示未进行行为检测。

如需验证 ZIP 文件，请参阅[校验步骤](#verify-a-release-zip)。旧版 [v0.1.0 ZIP 文件](https://github.com/hermes-labs-ai/astrbot_plugin_little_canary/releases/download/v0.1.0/astrbot_plugin_little_canary-0.1.0.zip) 仍可下载，使用的是 Little Canary 0.5.1。

如需停用，请在插件管理中关闭 Little Canary。如需卸载，请在插件卡片上选择删除。插件不会保存待检查文本。

## License

Apache-2.0.
