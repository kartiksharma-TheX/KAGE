using UnityEngine;
using UnityEngine.UI;
using UnityEngine.SceneManagement;
using Kage.Save;

namespace Kage.Ui
{
    /// <summary>
    /// Main menu + pause + settings + accessibility. Text-only (no voice acting). The menu is the
    /// first thing the player sees and the last thing between them and the world — it must be
    /// polished: animated backdrop, clear hierarchy, accessible contrast, persisted settings.
    /// </summary>
    public enum MenuState { Main, Pause, Settings, Accessibility, Loading }

    public sealed class MenuSystem : MonoBehaviour
    {
        [Header("Screens")]
        [SerializeField] private GameObject mainMenu;
        [SerializeField] private GameObject pauseMenu;
        [SerializeField] private GameObject settingsMenu;
        [SerializeField] private GameObject accessibilityMenu;
        [SerializeField] private GameObject loadingScreen;

        [Header("Buttons (wired in editor)")]
        [SerializeField] private Button newGameButton;
        [SerializeField] private Button continueButton;
        [SerializeField] private Button quitButton;
        [SerializeField] private Button resumeButton;
        [SerializeField] private Button restartButton;
        [SerializeField] private Button settingsFromPauseButton;
        [SerializeField] private Button backFromSettingsButton;
        [SerializeField] private Button backFromAccessibilityButton;
        [SerializeField] private Button accessibilityButton;

        [Header("Accessibility toggles")]
        [SerializeField] private Toggle subtitlesToggle;
        [SerializeField] private Toggle highContrastToggle;
        [SerializeField] private Toggle reducedMotionToggle;
        [SerializeField] private Toggle largeTextToggle;

        private bool _isPaused;

        public MenuState Current { get; private set; } = MenuState.Main;

        private void OnEnable()
        {
            Wire(newGameButton, () => StartNewGame());
            Wire(continueButton, () => ContinueGame());
            Wire(quitButton, () => QuitToTitle());
            Wire(resumeButton, () => Resume());
            Wire(restartButton, () => RestartScene());
            Wire(settingsFromPauseButton, () => Show(MenuState.Settings));
            Wire(backFromSettingsButton, () => BackToPauseOrMain());
            Wire(accessibilityButton, () => Show(MenuState.Accessibility));
            Wire(backFromAccessibilityButton, () => BackToPauseOrMain());

            // Accessibility toggles persist via PlayerPrefs.
            WireToggle(subtitlesToggle, on => PlayerPrefs.SetInt("kage_subtitles", on ? 1 : 0));
            WireToggle(highContrastToggle, on => PlayerPrefs.SetInt("kage_highcontrast", on ? 1 : 0));
            WireToggle(reducedMotionToggle, on => PlayerPrefs.SetInt("kage_reducedmotion", on ? 1 : 0));
            WireToggle(largeTextToggle, on => PlayerPrefs.SetInt("kage_largetext", on ? 1 : 0));

            LoadSettingsIntoToggles();
        }

        private static void Wire(Button button, System.Action action)
        {
            if (button == null) return;
            button.onClick.RemoveAllListeners();
            button.onClick.AddListener(() => action());
        }

        private static void WireToggle(Toggle toggle, System.Action<bool> action)
        {
            if (toggle == null) return;
            toggle.onValueChanged.RemoveAllListeners();
            toggle.onValueChanged.AddListener(value => action(value));
        }

        private void LoadSettingsIntoToggles()
        {
            if (subtitlesToggle != null) subtitlesToggle.isOn = PlayerPrefs.GetInt("kage_subtitles", 1) == 1;
            if (highContrastToggle != null) highContrastToggle.isOn = PlayerPrefs.GetInt("kage_highcontrast", 0) == 1;
            if (reducedMotionToggle != null) reducedMotionToggle.isOn = PlayerPrefs.GetInt("kage_reducedmotion", 0) == 1;
            if (largeTextToggle != null) largeTextToggle.isOn = PlayerPrefs.GetInt("kage_largetext", 0) == 1;
        }

        public void Show(MenuState state)
        {
            Current = state;
            _isPaused = state == MenuState.Pause;
            SetActive(mainMenu, state == MenuState.Main);
            SetActive(pauseMenu, state == MenuState.Pause);
            SetActive(settingsMenu, state == MenuState.Settings);
            SetActive(accessibilityMenu, state == MenuState.Accessibility);
            SetActive(loadingScreen, state == MenuState.Loading);

            Time.timeScale = _isPaused || state == MenuState.Main ? 0f : 1f;
            if (state == MenuState.Main) Cursor.lockState = CursorLockMode.None;
        }

        private void BackToPauseOrMain()
        {
            Show(_isPaused ? MenuState.Pause : MenuState.Main);
        }

        private void StartNewGame()
        {
            SaveSystem.ResetAll();
            Show(MenuState.Loading);
            LoadScene("Tsukimori_Street");
        }

        private void ContinueGame()
        {
            Show(MenuState.Loading);
            LoadScene("Tsukimori_Street");
        }

        private void Resume()
        {
            Show(MenuState.Main);
            Cursor.lockState = CursorLockMode.Locked;
            Cursor.visible = false;
        }

        private void RestartScene()
        {
            Show(MenuState.Loading);
            SceneManager.LoadScene(SceneManager.GetActiveScene().buildIndex);
        }

        private void QuitToTitle()
        {
            Show(MenuState.Main);
        }

        private void LoadScene(string sceneName)
        {
            if (SceneManager.GetSceneByName(sceneName).isLoaded) return;
            SceneManager.LoadScene(sceneName);
        }

        private static void SetActive(GameObject go, bool active)
        {
            if (go != null) go.SetActive(active);
        }

        // Public API used by gameplay to open the pause menu.
        public void OpenPause() => Show(MenuState.Pause);
    }
}
