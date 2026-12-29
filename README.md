# Mice 桌面

基于 Debian 13 (trixie) + GNOME 48 的换皮方案：黑色线条老鼠 Logo、浅灰蓝壁纸、手绘蜡笔图标、磨砂顶栏和 Dock。

![桌面](docs/desktop.png)

**Ubuntu 24.04 / 26.04 LTS 用户**：安装命令改为 `bash ubuntu.sh`。更新已装版本：`git pull && bash ubuntu.sh`，然后注销重登。

## 一、准备 Debian
安装 Debian 13 时桌面选 **GNOME**。建议先用虚拟机（开启 3D 加速，磨砂效果依赖它），并做一个快照。
当前用户需要有 sudo 权限。如果安装系统时设置过 root 密码，普通用户默认没有 sudo：

    su -
    apt install sudo && usermod -aG sudo 你的用户名

然后注销再登录。

## 二、安装
在 GNOME 桌面里打开终端（不要用 SSH，不要加 sudo）：

    sudo apt update && sudo apt install -y git
    git clone https://github.com/bicdig/mice-debian.git
    cd mice-debian
    bash install.sh

装完**注销后重新登录**。

- `bash install.sh`：Dock 被窗口挡住时隐藏（默认）
- `bash install.sh --dock=hide`：Dock 总是自动隐藏

安装后可在应用列表打开 **Mice 桌面个性化**，集中调整程序坞透明度、目录位置、登录界面和聚焦搜索。聚焦搜索默认快捷键为 **Ctrl+Alt+Space**，支持搜索应用和常用目录里的文件。

## 三、卸载

    bash uninstall.sh

会恢复首次安装前的 GNOME 设置。apt 装的软件包会保留。

## 上传到 GitHub
在 GitHub 新建一个空仓库 `mice-debian`，解压后在文件夹里执行：

    git init -b main
    git add .
    git commit -m "Mice 桌面第一版"
    git remote add origin https://github.com/bicdig/mice-debian.git
    git push -u origin main

推送时要用 Personal Access Token 或 SSH 密钥，不能用账号密码。私有仓库在 clone 时同样需要。

## 常见问题
- **顶栏或 Dock 没变化**：注销重登；再运行 `gnome-extensions list --enabled`，应包含 mice、dash-to-dock、blur-my-shell、hidetopbar 四项。
- **扩展报错**：`journalctl --user -b | grep -i "JS ERROR"`，把输出发给我。
- **图标没换**：第一版只覆盖常用系统应用和文件夹，第三方软件保留原图标。
- **改颜色或图标**：编辑 `tools/build_assets.py`，运行 `sudo apt install librsvg2-bin && python3 tools/build_assets.py`，再重新安装。

## 测试情况
在无显示器的 Ubuntu 24.04 + GNOME 46 上实测，扩展用的是上游源码版本。Ubuntu 26.04 使用 GNOME 50 对应的扩展版本；**尚未在 Debian 13 / GNOME 48 或 Ubuntu 26.04 / GNOME 50 实机上验证。**
已验证：安装、卸载、Logo、壁纸、图标、Dock、应用网格、窗口最大化时隐藏顶栏和 Dock（Ubuntu 24.04）。
未验证：apt 安装步骤、鼠标移到边缘唤出、触控板手势、空格预览。截图见 `docs/`。

## 与预览图的差别
- 应用网格背景偏深、文字为白色（GNOME 自带样式）。
- 窗口侧边栏是纯浅灰，没有磨砂；没有全局菜单栏。
