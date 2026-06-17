using UnityEngine;
using UnityEngine.Events;
using Steamworks; // هذي هي المكتبة اللي حملتها من الرابط

public class SteamManagerA : MonoBehaviour
{
    public UnityEvent OnSteamFailed;

    private void Awake()
    {
        // نمنع حذف الأوبجكت عند انتقال المشاهد
        DontDestroyOnLoad(this.gameObject);

        // التأكد من تشغيل SteamAPI
        if (!Packsize.Test()) {
            Debug.LogError("[Steamworks.NET] Packsize Test failed!");
            OnSteamFailed.Invoke();
            return;
        }

        if (!DllCheck.Test()) {
            Debug.LogError("[Steamworks.NET] DllCheck Test failed!");
            OnSteamFailed.Invoke();
            return;
        }

        if (!SteamAPI.Init()) {
            Debug.LogError("[Steamworks.NET] SteamAPI_Init() failed!");
            OnSteamFailed.Invoke();
        }
        else {
            Debug.Log("Steam is up and running!");
        }
    }

    private void Update()
    {
        // ضروري جداً لتحديث البيانات مع ستيم في كل فريم
        if (SteamManager.Initialized) {
            SteamAPI.RunCallbacks();
        }
    }

    private void OnDestroy()
    {
        // إغلاق الاتصال عند قفل اللعبة
        SteamAPI.Shutdown();
    }
}