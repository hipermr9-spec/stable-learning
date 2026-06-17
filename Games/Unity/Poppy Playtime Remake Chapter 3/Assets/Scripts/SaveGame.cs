using System;
using System.IO;
using System.Text;
using UnityEngine;
using UnityEngine.SceneManagement;

public class SaveGame : MonoBehaviour
{
    private static SaveGame _instance;
    public static SaveGame Instance
    {
        get
        {
            if (_instance == null)
            {
                GameObject go = new GameObject("SaveGame");
                _instance = go.AddComponent<SaveGame>();
                DontDestroyOnLoad(go);
            }
            return _instance;
        }
    }

    private void Awake()
    {
        if (_instance != null && _instance != this) { Destroy(gameObject); return; }
        _instance = this;
        DontDestroyOnLoad(gameObject);
    }

    private const string SaveFileName = "save1.bin";
    private const string FileHeader   = "PPT";
    private const byte   FileVersion  = 1;

    private static readonly char[] SymbolAlphabet =
    {
        '*', '%', '^', '@',
        '$', '&', '(', ')',
        '#', '!', '~', '+',
        '=', '-', '?', '/'
    };

    private static readonly int[] NibbleFromSymbol = BuildReverseLookup();

    public void SaveLevel(int sceneIndex)
    {
        try
        {
            string encoded      = EncodeInt(sceneIndex);
            byte[] encodedBytes = Encoding.ASCII.GetBytes(encoded);

            using (BinaryWriter writer = new BinaryWriter(
                File.Open(GetSavePath(), FileMode.Create)))
            {
                writer.Write(Encoding.ASCII.GetBytes(FileHeader));
                writer.Write(FileVersion);
                writer.Write((ushort)encodedBytes.Length);
                writer.Write(encodedBytes);
            }

            Debug.Log($"[SaveGame] Saved level {sceneIndex} -> \"{encoded}\" at {GetSavePath()}");
        }
        catch (Exception ex)
        {
            Debug.LogError($"[SaveGame] Failed to save: {ex.Message}");
        }
    }

    public int LoadLevel()
    {
        string path = GetSavePath();
        if (!File.Exists(path)) { Debug.Log("[SaveGame] No save file found."); return -1; }

        try
        {
            using (BinaryReader reader = new BinaryReader(File.Open(path, FileMode.Open)))
            {
                string magic = Encoding.ASCII.GetString(reader.ReadBytes(3));
                if (magic != FileHeader) { Debug.LogWarning("[SaveGame] Invalid header."); return -1; }

                reader.ReadByte();
                ushort encodedLen = reader.ReadUInt16();
                string encoded    = Encoding.ASCII.GetString(reader.ReadBytes(encodedLen));
                int    sceneIndex = DecodeInt(encoded);

                Debug.Log($"[SaveGame] Loaded \"{encoded}\" -> level {sceneIndex}");
                return sceneIndex;
            }
        }
        catch (Exception ex) { Debug.LogError($"[SaveGame] Failed to load: {ex.Message}"); return -1; }
    }

    public void LoadAndGoToLevel()
    {
        int sceneIndex = LoadLevel();
        if (sceneIndex >= 0 && sceneIndex < SceneManager.sceneCountInBuildSettings)
            SceneManager.LoadScene(sceneIndex);
        else
            SceneManager.LoadScene(0);
    }

    public bool HasSave() => File.Exists(GetSavePath());

    public void DeleteSave()
    {
        if (File.Exists(GetSavePath())) File.Delete(GetSavePath());
    }

    public static string EncodeInt(int value)
    {
        byte[] bytes = BitConverter.GetBytes(value);
        StringBuilder sb = new StringBuilder(bytes.Length * 2);
        foreach (byte b in bytes)
        {
            sb.Append(SymbolAlphabet[(b >> 4) & 0xF]);
            sb.Append(SymbolAlphabet[b & 0xF]);
        }
        return sb.ToString();
    }

    public static int DecodeInt(string encoded)
    {
        byte[] bytes = new byte[encoded.Length / 2];
        for (int i = 0; i < bytes.Length; i++)
        {
            int hi = NibbleFromSymbol[(int)encoded[i * 2]];
            int lo = NibbleFromSymbol[(int)encoded[i * 2 + 1]];
            bytes[i] = (byte)((hi << 4) | lo);
        }
        return BitConverter.ToInt32(bytes, 0);
    }

    private static string GetSavePath()
        => Path.Combine(Application.persistentDataPath, SaveFileName);

    private static int[] BuildReverseLookup()
    {
        int[] table = new int[128];
        for (int i = 0; i < table.Length; i++) table[i] = -1;
        for (int n = 0; n < SymbolAlphabet.Length; n++)
        {
            char c = SymbolAlphabet[n];
            if (c < table.Length) table[(int)c] = n;
        }
        return table;
    }
}