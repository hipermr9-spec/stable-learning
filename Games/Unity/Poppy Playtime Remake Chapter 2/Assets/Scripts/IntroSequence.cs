using System.Collections;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.SceneManagement;
using TMPro;

public class IntroSequence : MonoBehaviour
{
    [Header("UI References")]
    public Graphic titleText;      // Drag your "Title" Text or TMP here
    public Graphic subtitleText;   // Drag your "Subtitle" Text or TMP here

    [Header("Timing Settings")]
    public float fadeInDuration  = 1.5f;   // How long the fade-IN takes
    public float holdDuration    = 5.0f;   // How long texts stay visible
    public float fadeOutDuration = 1.5f;   // How long the fade-OUT takes

    [Header("Scene Settings")]
    public int targetSceneIndex  = 1;      // Scene to load after sequence

    // ---------------------------------------------------------------
    void Start()
    {
        // Make sure both texts start fully invisible
        SetAlpha(titleText,    0f);
        SetAlpha(subtitleText, 0f);

        StartCoroutine(PlayIntroSequence());
    }

    // ---------------------------------------------------------------
    IEnumerator PlayIntroSequence()
    {
        // --- FADE IN (both texts at the same time) ---
        yield return StartCoroutine(FadeBoth(0f, 1f, fadeInDuration));

        // --- HOLD for holdDuration seconds ---
        yield return new WaitForSeconds(holdDuration);

        // --- FADE OUT (both texts at the same time) ---
        yield return StartCoroutine(FadeBoth(1f, 0f, fadeOutDuration));

        // --- LOAD SCENE ---
        SceneManager.LoadScene(targetSceneIndex);
    }

    // ---------------------------------------------------------------
    IEnumerator FadeBoth(float from, float to, float duration)
    {
        float elapsed = 0f;

        while (elapsed < duration)
        {
            elapsed += Time.deltaTime;
            float t     = Mathf.Clamp01(elapsed / duration);
            float alpha = Mathf.Lerp(from, to, t);

            SetAlpha(titleText,    alpha);
            SetAlpha(subtitleText, alpha);

            yield return null; // wait one frame
        }

        // Ensure we hit exactly the target value
        SetAlpha(titleText,    to);
        SetAlpha(subtitleText, to);
    }

    // ---------------------------------------------------------------
    // Works for both legacy UI Text/Image AND TextMeshProUGUI
    void SetAlpha(Graphic graphic, float alpha)
    {
        if (graphic == null) return;
        Color c = graphic.color;
        c.a = alpha;
        graphic.color = c;
    }
}