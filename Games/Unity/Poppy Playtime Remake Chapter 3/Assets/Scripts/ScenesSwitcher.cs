using UnityEngine;
using UnityEngine.SceneManagement;

public class ScenesSwitcher : MonoBehaviour
{
    public void GoToMainMenu()
    {
        if (SaveGame.Instance != null)
            SaveGame.Instance.SaveLevel(SceneManager.GetActiveScene().buildIndex);

        SceneManager.LoadScene(0);
    }
}