using UnityEngine;
using UnityEngine.UI;
using TMPro;

public class FPSCounter : MonoBehaviour
{
    [Header("UI Reference")]
    [Tooltip("Drag your TextMeshPro or Text UI element here")]
    public TextMeshProUGUI fpsText;

    [Header("Update Settings")]
    [Tooltip("How often the FPS display refreshes (in seconds)")]
    public float updateInterval = 0.5f;

    [Header("Color Thresholds")]
    [Tooltip("FPS at or above this = Good color")]
    public int goodFPS = 60;

    [Tooltip("FPS at or above this (but below good) = Medium color")]
    public int mediumFPS = 30;

    [Header("Colors")]
    public Color goodColor    = new Color(0.0f, 1.0f, 0.2f);   // Green
    public Color mediumColor  = new Color(1.0f, 0.8f, 0.0f);   // Yellow
    public Color badColor     = new Color(1.0f, 0.2f, 0.1f);   // Red

    [Header("Display Options")]
    public bool showMS = true;
    public string prefix = "FPS: ";

    // ── Private state ──────────────────────────────────────────
    private float timer;
    private float fps;
    private float ms;

    void Update()
    {
        timer += Time.unscaledDeltaTime;

        if (timer >= updateInterval)
        {
            fps = 1f / Time.unscaledDeltaTime;
            ms  = Time.unscaledDeltaTime * 1000f;
            timer = 0f;
            UpdateDisplay();
        }
    }

    void UpdateDisplay()
    {
        if (fpsText == null) return;

        // Pick color based on thresholds
        if (fps >= goodFPS)
            fpsText.color = goodColor;
        else if (fps >= mediumFPS)
            fpsText.color = mediumColor;
        else
            fpsText.color = badColor;

        // Build display string
        string display = showMS
            ? $"{prefix}{Mathf.RoundToInt(fps)} ({ms:F1}ms)"
            : $"{prefix}{Mathf.RoundToInt(fps)}";

        fpsText.text = display;
    }
}