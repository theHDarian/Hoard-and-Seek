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
        Package("Assets/Scenes/Appraisal.unity","HoardAndSeek");
    }

    // An independently installable rehearsal. Leave the Festival scene list,
    // package and version intact in the working project.
    public static void Briefing()=>Standalone(false);
    public static void Colours()=>Standalone(true);
    static void Standalone(bool colours)
    {
        string path=colours?"Assets/Scenes/Colours.unity":"Assets/Scenes/Briefing.unity";
        var scene=EditorSceneManager.OpenScene("Assets/Scenes/SampleScene.unity");
        var camera=Camera.main;
        camera.clearFlags=CameraClearFlags.SolidColor;
        camera.backgroundColor=Color.clear;
        camera.nearClipPlane=.025f;
        if(colours)
        {
            var image=(TextureImporter)AssetImporter.GetAtPath("Assets/Resources/Finds.png");
            image.npotScale=TextureImporterNPOTScale.None;
            image.isReadable=true;
            image.alphaIsTransparency=true;
            image.mipmapEnabled=false;
            image.textureCompression=TextureImporterCompression.Uncompressed;
            image.SaveAndReimport();
            new GameObject("Treasure Hunter").AddComponent<Hoard.ColourVisit>();
        }
        else new GameObject("The tiny knight").AddComponent<Hoard.ShieldBriefing>();
        if(!EditorSceneManager.SaveScene(scene,path))throw new IOException("Cannot save briefing");
        var target=UnityEditor.Build.NamedBuildTarget.Android;
        var name=PlayerSettings.productName;
        var package=PlayerSettings.GetApplicationIdentifier(target);
        var version=PlayerSettings.bundleVersion;
        int code=PlayerSettings.Android.bundleVersionCode;
        try
        {
            PlayerSettings.productName=colours?"Hoard & Seek - Appraisal":"Hoard & Seek - Tiny Knight";
            PlayerSettings.SetApplicationIdentifier(target,colours?"com.hoardseek.colours":"com.hoardseek.briefing");
            PlayerSettings.bundleVersion=colours?"0.8.0":"0.5.0";
            PlayerSettings.Android.bundleVersionCode=colours?9:5;
            Package(path,colours?"HoardColours9":"HoardBriefing");
        }
        finally
        {
            PlayerSettings.productName=name;
            PlayerSettings.SetApplicationIdentifier(target,package);
            PlayerSettings.bundleVersion=version;
            PlayerSettings.Android.bundleVersionCode=code;
            AssetDatabase.SaveAssets();
        }
    }
    static void Package(string scene,string fallback)
    {
        var args=System.Environment.GetCommandLineArgs();
        int i=System.Array.IndexOf(args,"-buildOutput");
        string output=i>=0 ? args[i+1] : $"D:/SpaceProgram/Builds/{fallback}.apk";
        var result=BuildPipeline.BuildPlayer(new[]{scene},output,
            BuildTarget.Android, BuildOptions.None);
        if(result.summary.result!=UnityEditor.Build.Reporting.BuildResult.Succeeded)
            throw new System.Exception(scene+" build failed");
    }
}
