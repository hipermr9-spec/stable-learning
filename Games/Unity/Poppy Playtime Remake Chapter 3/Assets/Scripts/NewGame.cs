using UnityEngine;
using UnityEngine.SceneManagement;

public class NewGame : MonoBehaviour
{
    public void StartNewGame()
    {
        if (SaveGame.Instance != null)
            SaveGame.Instance.SaveLevel(1);
        else
            Debug.LogError("[NewGame] SaveGame instance not found! Add SaveGame to your scene!");

        SceneManager.LoadScene(1);
    }
}