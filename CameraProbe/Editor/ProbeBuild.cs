using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using ByteDance.PICO.XR;

public static class ProbeBuild
{
    public static void Build()
    {
        var scene = EditorSceneManager.OpenScene("Assets/Scenes/SampleScene.unity");
        Camera.main.clearFlags = CameraClearFlags.SolidColor;
        Camera.main.backgroundColor = new Color(.02f,.04f,.09f);
        Camera.main.nearClipPlane = .04f;
        var settings = PXR_ProjectSetting.GetProjectConfig();
        settings.handTracking = true;
        settings.handTrackingSupportType = HandTrackingSupport.HandsOnly;
        settings.videoSeeThrough = true;
        EditorUtility.SetDirty(settings);
        var probe = new GameObject("V01").AddComponent<CameraProbe>();
        probe.font = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
        probe.surface = AssetDatabase.LoadAssetAtPath<Material>("Assets/CupPaint.mat");
        PlayerSettings.productName = "Hoard Camera Probe";
        PlayerSettings.SetApplicationIdentifier(UnityEditor.Build.NamedBuildTarget.Android,"com.hoardseek.probe");
        PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64;
        PlayerSettings.Android.forceInternetPermission = true; // Android requires this for loopback too.
        PlayerSettings.Android.targetSdkVersion = (AndroidSdkVersions)36;
        EditorUserBuildSettings.buildAppBundle = false;
        if (!EditorSceneManager.SaveScene(scene, "Assets/Scenes/CameraProbe.unity"))
            throw new System.Exception("Scene save failed");
        EditorBuildSettings.scenes = new[]{new EditorBuildSettingsScene(scene.path, true)};
        AssetDatabase.SaveAssets();
        var result = BuildPipeline.BuildPlayer(new[]{scene.path},
            "D:/SpaceProgram/Builds/HoardCameraProbe.apk", BuildTarget.Android, BuildOptions.None);
        Debug.Log("V01 build " + result.summary.result + " errors=" + result.summary.totalErrors);
        if (result.summary.result != UnityEditor.Build.Reporting.BuildResult.Succeeded)
            throw new System.Exception("V01 build failed");
    }
}
