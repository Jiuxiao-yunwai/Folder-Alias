# Windows文件夹别名管理器 (Folder Alias Manager)

一个 Windows 文件夹别名修改工具。允许您快速修改文件夹在资源管理器中显示的名称（本地化名称），而不改变其实际物理路径。

> 想叫什么就叫什么！

<p align="center">
  <img src="assets/before.png" width="48%" />
  <img src="assets/after.png" width="48%" />
</p>
<!-- ![修改前](assets/before.png) ![修改后](assets/after.png) -->

使用前后对比，文件夹的实际路径没有变化，但是显示名称已经改变。

## 🛠️ 安装与运行

### 方式一：直接运行源码

1. 克隆或下载本项目。
2. 安装依赖：
   ```bash
   pip install -r requirements.txt
   ```
3. 运行程序：
   ```bash
   python main.py
   ```

### 方式二：运行可执行文件

如果您已经编译可执行文件，直接运行 `dist/FolderAliasManager.exe` 即可。

或者可以在 release 中下载。

## 📖 使用指南

![应用截图](assets/image.png)

1. **选择文件夹**：点击 "选择文件夹" 按钮，选中目标目录。
2. **输入名称**：在 "显示名称" 输入框中填入您想要显示的别名（例如 "我的项目"）。
3. **应用更改**：点击 "应用更改"。
4. **刷新视图**：如果修改未立即生效，点击底部的红色按钮 "重启资源管理器"。
5. **恢复默认**：选中文件夹后点击 "恢复默认" 即可清除别名。

## ✨ 主要功能

- **现代化界面**：基于 CustomTkinter 构建，支持明/暗 (Light/Dark) 主题自适应。
- **即时生效**：内置 "重启资源管理器" 功能，无需手动注销或重启即可看到修改结果。
- **安全可靠**：通过修改 `desktop.ini` 实现，支持一键恢复默认名称。
- **任务栏图标**：完全支持 Windows 任务栏图标显示 (AppUserModelID)。

## 🎨 开发

本项目使用 [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) 进行 UI 开发。

- 图标文件位于 `assets/` 目录。
- 构建 EXE 请运行 `python build_exe.py`。

## 📄 许可证

MIT License
