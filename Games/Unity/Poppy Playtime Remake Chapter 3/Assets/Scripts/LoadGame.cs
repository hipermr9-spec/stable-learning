using UnityEngine;
using UnityEngine.UI;

public class LoadGame : MonoBehaviour
{
    [Header("Assign Your Load Game Button Here")]
    public Button loadGameButton;

    private void Start()
    {
        if (SaveGame.Instance.HasSave())
            loadGameButton.interactable = true;
        else
            loadGameButton.interactable = false;
    }

    public void Load()
    {
        SaveGame.Instance.LoadAndGoToLevel();
    }
}