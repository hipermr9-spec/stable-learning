using System.Collections;
using UnityEngine;
using UnityEngine.UI;

public class HideBackground : MonoBehaviour
{
    [Header("Fade Settings")]
    public float fadeDuration = 2.0f; // Change this to control how slow the fade is

    private Graphic bg;

    void Start()
    {
        bg = GetComponent<Graphic>();
        if (bg != null)
        {
            // Make sure it starts fully visible
            Color c = bg.color;
            c.a = 1f;
            bg.color = c;

            StartCoroutine(FadeOut());
        }
    }

    IEnumerator FadeOut()
    {
        float elapsed = 0f;

        while (elapsed < fadeDuration)
        {
            elapsed += Time.deltaTime;
            float alpha = Mathf.Lerp(1f, 0f, elapsed / fadeDuration); // Slowly goes 1 → 0
            Color c = bg.color;
            c.a = alpha;
            bg.color = c;
            yield return null;
        }

        // Fully hidden after fade
        Color final = bg.color;
        final.a = 0f;
        bg.color = final;
        bg.enabled = false;
    }
}