<p align="center">
  <img src="App/Resources/icon-1024.png" width="108" alt="Cider app icon">
</p>

<h1 align="center">Cider</h1>

<p align="center">
  Run Windows games and apps on an Apple silicon Mac.
</p>

<p align="center">
  <a href="#install-cider">Install Cider</a> ·
  <a href="#play-a-game">Play a game</a> ·
  <a href="#troubleshooting">Troubleshooting</a> ·
  <a href="README.md">简体中文</a>
</p>

Cider uses Wine to run Windows software without installing Windows. Download games through the Windows Steam client, then launch them from Cider’s library. You can also install standalone games and choose a different Windows locale for each one.

> **Developer preview** · Requires an Apple silicon Mac, macOS 14 or later, and Rosetta. Compatibility varies by game and version. Try a game you already own and check graphics, sound, saving and loading before moving your library.

## Install Cider

**Already have Cider.app?** Skip to [first launch](#first-launch). Keep your existing bottle to keep using the games installed in it.

The Mac app currently requires a source build. The [engine archive on GitHub Releases](https://github.com/CervantesHallo/Cider/releases/tag/engine-cider-cx26.3-r1) is a runtime that Cider can import. You can download it from inside Cider after building the app. You don’t need to compile Wine.

1. Install the full version of Xcode with Swift 6 support. Open it once to finish setup. The commands below use [Homebrew](https://brew.sh/) to install the compilers for Cider’s Windows helpers.
2. In Terminal, go to the directory where you want to keep the source and run the following commands.

```sh
brew install mingw-w64
git clone https://github.com/CervantesHallo/Cider.git
cd Cider
./scripts/build-app.sh
open out/Cider.app
```

3. The built app is at `out/Cider.app`. To keep it in Applications, quit Cider and drag the app there.

### First launch

On the welcome screen, install Rosetta if prompted, then choose **下载引擎** (Download Engine). Cider checks the roughly 249 MB download before installing it. You can check the setup again under **运行环境** (Runtime).

The public download currently uses **CX 26.3**. **Engine R v1** is still in testing and has no public download. Updating the app source leaves the engine selection of existing bottles in place.

## Play a game

### Steam games

1. Choose **安装 Steam** on the welcome screen. If you skipped it, open **安装软件** (Install Software), find Steam in the catalog and install it in a new bottle.
2. Open the Windows Steam client, let it update, sign in and install a game from your Steam library.
3. Return to **资料库** (Library) in Cider to launch the game. Press **⌘R** in Cider to refresh if the game hasn’t appeared yet.

### Standalone installers

A **bottle** is a Windows environment with its own C drive, registry, locale and runtimes. You can keep Steam games together and create a separate Japanese bottle for an older visual novel.

1. Go to **瓶子** (Bottles) and choose **新建瓶子** (New Bottle). Choose the appropriate locale before installing. For an older Japanese game, try **日本語**.
2. Under **安装软件**, select the bottle in **安装到** and drop the `.exe` or `.msi` installer into the window.
3. Look for the app in **资料库**. If the installer didn’t create a shortcut, click **选择程序…** under **运行** in the bottle, select the installed `.exe` and save it as a launcher with **另存为启动器…**.

### Game patches

Save your progress and quit every program in the bottle, including Steam in the background. On the game’s details page, find **游戏目录与补丁** (Game Folder and Patches).

- **Files or ZIP archives** can be dropped directly into the patch area. Cider backs up files it overwrites. Click **撤销** to undo the patch.
- **Patch installers** run inside the bottle. Take a snapshot first, then drop in a single `.exe` or `.msi` on its own.

## Protect saves and settings

| Goal | Steps |
| --- | --- |
| Try a patch or setting | Quit the programs in the bottle. In **瓶子**, select the bottle and click **立即快照** to take a snapshot. |
| Switch installed engines | Quit the game and Steam. Choose **设置 → 引擎** in the bottle. Cider takes a snapshot before switching. |
| Restore a working setup | Copy out any newer saves first. Choose a snapshot and click **恢复**. This restores the bottle’s files, registry and engine selection together. |
| Set up another Steam environment | Install Steam in a new bottle. Cider blocks Steam in duplicated or imported bottles to protect the original sign-in. |

Snapshots live on the same Mac as the bottle. Keep a separate copy of important saves, especially before deleting a bottle or moving to another computer.

## Troubleshooting

**Garbled text or filenames**

Check **瓶子 → 设置 → 区域** (Locale). Older installers may write filenames using the locale active at installation. If changing the locale doesn’t fix them, keep the original bottle and reinstall in a new one with the correct locale.

**Missing Visual C++ runtime**

Under **安装软件**, find the **VC++ 2015–2022 运行库** card. On that card, use the menu to the left of **安装** to select the game’s bottle, then click **安装**. The separate **安装到** menu further down the page only applies to manual installers.

**Steam is running but has no visible window**

Launching a game from Cider can start Steam in the background. To browse the store or manage downloads, click Steam in Cider’s library and check other desktops and full-screen Spaces. If the window still doesn’t appear, save your progress and let downloads or updates finish before quitting and reopening Steam.

**Will every game work?**

Games that require specific Windows drivers or incompatible anti-cheat software may fail to launch. Some DirectX 12 games require a separate import of Apple’s D3DMetal. A working installer or launcher alone doesn’t establish that the game is playable.

## Report a problem

Open a [GitHub issue](https://github.com/CervantesHallo/Cider/issues) with the app or game version, your Mac chip, macOS version, the engine listed for the bottle and the steps that reproduce the problem. For audio issues, mention the scene, whether music and speech cut out together, and the output device.

If logs would help, select **生成诊断包** in the bottle. Review the diagnostic archive for account details, personal paths and other private information before sharing it. Please keep your bottle, game files and saves private.
