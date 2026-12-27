using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using ByteDance.PICO.XR;
using System.IO;

public static class HoardBuild
{
    public static void Prepare()
    {
        var scene=EditorSceneManager.OpenScene("Assets/Scenes/SampleScene.unity");
        var camera=Camera.main;
        camera.clearFlags=CameraClearFlags.SolidColor;
        camera.backgroundColor=Color.clear;
        camera.nearClipPlane=.025f;
        var settings=PXR_ProjectSetting.GetProjectConfig();
        settings.handTracking=true;
        settings.handTrackingSupportType=HandTrackingSupport.HandsOnly;
        settings.videoSeeThrough=true;
        EditorUtility.SetDirty(settings);
        var game=new GameObject("Treasure Hunter").AddComponent<Hoard.Hunt>();
        game.font=Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
        const string art="Assets/Art/Hunter.png";
        var importer=(TextureImporter)AssetImporter.GetAtPath(art);
        if(importer.maxTextureSize!=4096 || importer.mipmapEnabled || importer.textureCompression!=TextureImporterCompression.Uncompressed)
        {
            importer.maxTextureSize=4096;
            importer.mipmapEnabled=false;
            importer.textureCompression=TextureImporterCompression.Uncompressed;
            importer.SaveAndReimport();
        }
        game.hunter=AssetDatabase.LoadAssetAtPath<Texture2D>(art);
        game.coin=AssetDatabase.LoadAssetAtPath<Material>("Assets/CupPaint.mat");
        if(!game.font || !game.hunter || !game.coin)throw new IOException("Missing appraisal art or font");
        PlayerSettings.productName="Hoard & Seek";
        PlayerSettings.bundleVersion="0.4.0";
        PlayerSettings.Android.bundleVersionCode=4;
        PlayerSettings.SetApplicationIdentifier(UnityEditor.Build.NamedBuildTarget.Android,"com.hoardseek.appraisal");
        PlayerSettings.Android.targetArchitectures=AndroidArchitecture.ARM64;
        PlayerSettings.Android.targetSdkVersion=(AndroidSdkVersions)36;
        PlayerSettings.Android.forceInternetPermission=true;
        EditorUserBuildSettings.buildAppBundle=false;
        if(!EditorSceneManager.SaveScene(scene,"Assets/Scenes/Appraisal.unity")) throw new IOException("Save scene");
        EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(scene.path,true)};
        AssetDatabase.SaveAssets();
    }
    public static void Build()
    {
        Prepare();
        var args=System.Environment.GetCommandLineArgs();
        int i=System.Array.IndexOf(args,"-buildOutput");
        string output=i>=0 ? args[i+1] : "D:/SpaceProgram/Builds/HoardAndSeek.apk";
        var result=BuildPipeline.BuildPlayer(new[]{"Assets/Scenes/Appraisal.unity"},output,
            BuildTarget.Android, BuildOptions.None);
        if(result.summary.result!=UnityEditor.Build.Reporting.BuildResult.Succeeded)
            throw new System.Exception("Appraisal build failed");
    }
}
