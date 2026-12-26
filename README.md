# diy

自用代理分流规则、sing-box 规则集与 IPTV / 图标资源仓库。

> **维护方式（改一处、全平台自动同步）**  
> 平时只需要编辑 `clash/clashmate/*.list`；提交到 `main` 后，GitHub Actions（`.github/workflows/build-rules.yml`）会自动完成语法校验，并同步生成 **`Nikki/*.list`**、**`singbox/rules/*.json`** 及官方二进制 **`singbox/rules/*.srs`**。

---

## 目录结构

| 路径 | 用途说明 |
| :--- | :--- |
| `clash/clashmate/` | **唯一数据源**（Mihomo / OpenClash `behavior: domain` 格式） |
| `Nikki/` | 由 Actions 自动生成的 Classical 规则（`extra_proxy.list` 为 Nikki 附加 DNS 规则） |
| `singbox/rules/` | 由 Actions 自动生成的 `sing-box` 规则集（含 `.json` 源码与 `.srs` 二进制） |
| `scripts/build_rules.py` | 规则校验与多端转换构建脚本 |
| `IPTV/` | 自用 IPTV 播放列表（`iptv.m3u`）与频道台标（`IPTV/tb/`），保持原路径不动 |
| `tb/`、`tubiao/` | 自用图标资源（外链引用，保持原路径不动） |
| `archive/clash-legacy/` | 历史旧版 Clash `.ini` 与早期规则归档 |

---

## 各客户端 Raw 直链速查

### 1. Mihomo / OpenClash（`behavior: domain`）
- **自用直连**：`https://raw.githubusercontent.com/feng1992/diy/main/clash/clashmate/SelfDirect.list`
- **自用代理**：`https://raw.githubusercontent.com/feng1992/diy/main/clash/clashmate/SelfProxy.list`
- **Emby 影音**：`https://raw.githubusercontent.com/feng1992/diy/main/clash/clashmate/Emby.list`

### 2. Nikki / Classical 格式
- **自用直连**：`https://raw.githubusercontent.com/feng1992/diy/main/Nikki/SelfDirect.list`
- **自用代理**：`https://raw.githubusercontent.com/feng1992/diy/main/Nikki/SelfProxy.list`
- **Emby 影音**：`https://raw.githubusercontent.com/feng1992/diy/main/Nikki/Emby.list`

### 3. sing-box 原生规则集（`.srs` 二进制 / `.json`）
- **自用直连**：`https://raw.githubusercontent.com/feng1992/diy/main/singbox/rules/self_direct.srs`
- **自用代理**：`https://raw.githubusercontent.com/feng1992/diy/main/singbox/rules/self_proxy.srs`
- **Emby 影音**：`https://raw.githubusercontent.com/feng1992/diy/main/singbox/rules/self_emby.srs`
