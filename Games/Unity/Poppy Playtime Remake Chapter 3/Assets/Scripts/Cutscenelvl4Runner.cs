using UnityEngine;
using System.Collections;

public class Cutscenelvl4Runner : MonoBehaviour
{
    [Header("Lights")]
    public Light[] sceneLights;

    [Header("Cutscene Camera")]
    public Camera cutsceneCamera;

    [Header("Audio")]
    public AudioSource playCutsceneAudio;

    [Header("Huggy Wuggy")]
    public MonoBehaviour huggyWuggyScript;
    public MonoBehaviour huggyWuggy1Script;
    public MeshRenderer huggyWuggyMesh;
    public MeshRenderer huggyWuggy1Mesh;

    [Header("Player Camera")]
    public Camera playerCamera;

    private Camera mainCamera;

    private void OnEnable()
    {
        mainCamera = Camera.main;
        StartCoroutine(RunCutscene());
    }

    private IEnumerator RunCutscene()
    {
        // ✅ 0s: Disable Huggy + Hide Mesh immediately
        SetHuggyWuggy(false);

        // ✅ 0s: Lights ON
        SetLights(true);

        // ✅ 0s: Switch to Cutscene Camera
        if (mainCamera != null)
            mainCamera.gameObject.SetActive(false);

        if (cutsceneCamera != null)
            cutsceneCamera.gameObject.SetActive(true);

        // ✅ 0s: Play Audio
        if (playCutsceneAudio != null)
            playCutsceneAudio.Play();

        // ✅ Wait 5 seconds
        yield return new WaitForSeconds(5f);

        // ✅ 5s: Lights OFF
        SetLights(false);

        // ✅ 5s: Stop Audio
        if (playCutsceneAudio != null)
            playCutsceneAudio.Stop();

        // ✅ 5s: Cutscene Camera OFF
        if (cutsceneCamera != null)
            cutsceneCamera.gameObject.SetActive(false);

        // ✅ 5s: Restore Player Camera
        if (playerCamera != null)
            playerCamera.gameObject.SetActive(true);
        else if (mainCamera != null)
            mainCamera.gameObject.SetActive(true);

        // ✅ 5s: Enable Huggy + Show MeshRenderer
        SetHuggyWuggy(true);

        // ✅ 5s: Disable this cutscene object
        gameObject.SetActive(false);
    }

    private void SetLights(bool state)
    {
        if (sceneLights == null) return;
        foreach (Light light in sceneLights)
        {
            if (light != null)
                light.gameObject.SetActive(state);
        }
    }

    private void SetHuggyWuggy(bool state)
    {
        if (huggyWuggyScript != null)
            huggyWuggyScript.enabled = state;

        if (huggyWuggy1Script != null)
            huggyWuggy1Script.enabled = state;

        if (huggyWuggyMesh != null)
            huggyWuggyMesh.enabled = state;

        if (huggyWuggy1Mesh != null)
            huggyWuggy1Mesh.enabled = state;
    }
}