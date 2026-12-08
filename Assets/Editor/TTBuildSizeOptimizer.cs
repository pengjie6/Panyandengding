// TTBuildSizeOptimizer.cs —— 抖音小游戏包体积优化工具（独立新文件，不修改任何现有代码）
// 菜单：TT优化
//  ① 备份并压缩贴图(WebGL ASTC)
//  ② 降低背景音乐码率
//  ③ 恢复上次备份的 meta
//  ④ 一键执行 ①+②
//
// 原理：给进包纹理添加 WebGL 平台覆盖 (ASTC 压缩)，
//       把 72MB 未压缩天空盒 Cubemap 和所有 RGBA32/DXT UI 贴图大幅缩小。
//       修改前会把涉及的 .meta 备份到 <工程根>/_ui_backup/size_opt_<时间戳>/
using System.Collections.Generic;
using System.IO;
using System.Text;
using UnityEditor;
using UnityEngine;

public static class TTBuildSizeOptimizer
{
    const string BackupRoot = "_ui_backup";
    const string WebGL = "WebGL";

    static string BackupDir()
    {
        string ts = System.DateTime.Now.ToString("yyyyMMdd_HHmmss");
        string dir = Path.Combine(Path.GetDirectoryName(Application.dataPath), BackupRoot, "size_opt_" + ts);
        if (!Directory.Exists(dir)) Directory.CreateDirectory(dir);
        return dir;
    }

    // 需要排除的资源：TMP 字体图集、SMAA 查找表等（压缩会坏功能或没必要）
    static bool ShouldSkip(string path)
    {
        string name = Path.GetFileNameWithoutExtension(path).ToLowerInvariant();
        string lower = path.ToLowerInvariant().Replace("\\", "/");
        if (lower.Contains("/fonts/")) return true;
        if (name.Contains("sdf")) return true;              // DroidSansFallback SDF 等
        if (name.Contains("areatex") || name.Contains("searchtex")) return true; // SMAA
        if (name.Contains("noise")) return true;            // 程序化噪声
        if (lower.EndsWith(".psd") || lower.EndsWith(".blend") || lower.EndsWith(".blend1")) return true; // 源文件
        if (lower.Contains("/editor/")) return true;
        return false;
    }

    [MenuItem("TT优化/① 备份并压缩贴图(WebGL ASTC)")]
    public static void CompressTextures()
    {
        string backup = BackupDir();
        var targets = new List<string>();
        // 扫描范围：游戏内容 + 已确认进包的第三方贴图目录
        string[] roots = {
            "Assets/_Content",
            "Assets/ThirdParty/HC_StarterPack",
        };
        foreach (string root in roots)
        {
            string full = Path.Combine(Path.GetDirectoryName(Application.dataPath), root.Replace('/', Path.DirectorySeparatorChar));
            if (!Directory.Exists(full)) continue;
            foreach (string f in Directory.GetFiles(full, "*.png", SearchOption.AllDirectories)) targets.Add(f);
            foreach (string f in Directory.GetFiles(full, "*.jpg", SearchOption.AllDirectories)) targets.Add(f);
            foreach (string f in Directory.GetFiles(full, "*.tga", SearchOption.AllDirectories)) targets.Add(f);
            foreach (string f in Directory.GetFiles(full, "*.tif", SearchOption.AllDirectories)) targets.Add(f);
        }

        int changed = 0, skipped = 0;
        var log = new StringBuilder();
        AssetDatabase.StartAssetEditing();
        try
        {
            foreach (string file in targets)
            {
                string path = file.Replace('\\', '/');
                if (ShouldSkip(path)) { skipped++; continue; }

                TextureImporter imp = AssetImporter.GetAtPath(path) as TextureImporter;
                if (imp == null) continue;

                var cur = imp.GetPlatformTextureSettings(WebGL);
                var def = imp.GetDefaultPlatformTextureSettings();
                bool isSkyboxCube = path.Contains("HC_SkyBox_03");
                if (cur.overridden && cur.format == TextureImporterFormat.ASTC_6x6 && !isSkyboxCube) continue;

                // 备份 meta
                string meta = file + ".meta";
                string rel = path.Substring("Assets/".Length).Replace('/', Path.DirectorySeparatorChar);
                string dst = Path.Combine(backup, rel + ".meta");
                Directory.CreateDirectory(Path.GetDirectoryName(dst));
                if (File.Exists(meta)) File.Copy(meta, dst, true);

                var s = new TextureImporterSettings();
                imp.ReadTextureSettings(s);
                var plat = new TextureImporterPlatformSettings
                {
                    name = WebGL,
                    overridden = true,
                    maxTextureSize = isSkyboxCube ? 1024 : Mathf.Min(def.maxTextureSize, 2048),
                    compressionQuality = 50,
                    crunchedCompression = false,
                    allowsAlphaSplitting = false,
                    androidETC2FallbackOverride = AndroidETC2FallbackOverride.UseBuildSettings,
                };
                plat.textureCompression = TextureImporterCompression.Compressed;
                plat.format = TextureImporterFormat.ASTC_6x6;   // 最后显式指定，确保生效
                imp.SetPlatformTextureSettings(plat);
                imp.SaveAndReimport();
                changed++;
                log.AppendLine($"{(isSkyboxCube ? "[天空盒]" : "")}{path}");
            }
        }
        finally
        {
            AssetDatabase.StopAssetEditing();
            AssetDatabase.SaveAssets();
            AssetDatabase.Refresh();
        }

        string report = Path.Combine(backup, "changed_list.txt");
        File.WriteAllText(report, $"压缩 {changed} 个, 跳过 {skipped} 个\n备份目录: {backup}\n" + log.ToString());
        Debug.Log($"[TT优化] 贴图压缩完成: 修改 {changed} 个 / 跳过 {skipped} 个。meta 已备份到 {backup}\n清单: {report}");
    }

    [MenuItem("TT优化/② 降低背景音乐码率")]
    public static void CompressMusic()
    {
        string backup = BackupDir();
        string musicPath = "Assets/_Content/Sounds/Casual Level LOOP.wav";
        AudioImporter imp = AssetImporter.GetAtPath(musicPath) as AudioImporter;
        if (imp == null) { Debug.LogError($"[TT优化] 找不到 {musicPath}"); return; }

        string meta = musicPath + ".meta";
        string dst = Path.Combine(backup, "_Content" + Path.DirectorySeparatorChar + "Sounds" + Path.DirectorySeparatorChar + Path.GetFileName(meta));
        Directory.CreateDirectory(Path.GetDirectoryName(dst));
        File.Copy(meta, dst, true);

        var s = imp.defaultSampleSettings;
        s.compressionFormat = AudioCompressionFormat.Vorbis;
        s.quality = 0.45f;              // 背景音乐 45% 码率，几乎听不出差别
        imp.defaultSampleSettings = s;
        imp.SaveAndReimport();
        Debug.Log($"[TT优化] 背景音乐已改为 Vorbis q0.45 (原 q1.0)。meta 备份: {dst}");
    }

    [MenuItem("TT优化/③ 恢复上次备份的 meta")]
    public static void RestoreBackup()
    {
        string root = Path.Combine(Path.GetDirectoryName(Application.dataPath), BackupRoot);
        var dirs = Directory.GetDirectories(root, "size_opt_*");
        if (dirs.Length == 0) { Debug.LogWarning("[TT优化] 没有找到 size_opt_* 备份目录"); return; }
        string backup = dirs[dirs.Length - 1];
        int n = 0;
        foreach (string f in Directory.GetFiles(backup, "*.meta", SearchOption.AllDirectories))
        {
            string rel = f.Substring(backup.Length + 1);
            if (rel.EndsWith(".meta.meta")) rel = rel.Substring(0, rel.Length - 5);
            string dst = Path.Combine(Path.GetDirectoryName(Application.dataPath), "Assets", rel);
            Directory.CreateDirectory(Path.GetDirectoryName(dst));
            File.Copy(f, dst, true);
            n++;
        }
        AssetDatabase.Refresh();
        Debug.Log($"[TT优化] 已从 {backup} 恢复 {n} 个 meta。");
    }

    [MenuItem("TT优化/④ 一键执行全部(①+②)")]
    public static void RunAll()
    {
        CompressTextures();
        CompressMusic();
    }
}
