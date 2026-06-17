using UnityEngine;
using Steamworks;

public class SteamValve : MonoBehaviour
{
    public static SteamValve Instance;

    void Awake()
    {
        if (Instance != null)
        {
            Destroy(gameObject);
            return;
        }

        Instance = this;
        DontDestroyOnLoad(gameObject);

        if (SteamAPI.Init())
        {
            Debug.Log("Steam شغال 🔥");

            string playerName = SteamFriends.GetPersonaName();
            Debug.Log("اسم اللاعب: " + playerName);
        }
        else
        {
            Debug.LogError("فشل تشغيل Steam");
        }
    }

    void Update()
    {
        SteamAPI.RunCallbacks();
    }

    void OnApplicationQuit()
    {
        SteamAPI.Shutdown();
    }
}