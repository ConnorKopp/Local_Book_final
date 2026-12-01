const darkToggle = document.querySelector("#dark-toggle");
const darkModeEnabled = localStorage.getItem("darkMode") === "enabled";

document.body.classList.toggle("dark", darkModeEnabled);

if (darkToggle) {
  darkToggle.textContent = darkModeEnabled ? "Light Mode" : "Dark Mode";
  darkToggle.addEventListener("click", () => {
    const isDarkMode = document.body.classList.toggle("dark");
    localStorage.setItem("darkMode", isDarkMode ? "enabled" : "disabled");
    darkToggle.textContent = isDarkMode ? "Light Mode" : "Dark Mode";
  });
}
