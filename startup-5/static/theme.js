// --------------- THEME LOADING ON PAGE START ---------------
document.addEventListener("DOMContentLoaded", () => {

    // Check saved theme, else use default dark
    const savedTheme = localStorage.getItem("theme") || "dark";

    // Apply saved/default theme to the body
    document.body.classList.add(savedTheme + "-theme");

    // Find theme toggle button (if exists on this page)
    const toggleButton = document.getElementById("themeToggle");
    if (toggleButton) {
        toggleButton.textContent = savedTheme === "light" ? "🌞" : "🌙";
    }

    // --------------- THEME TOGGLE LOGIC ---------------
    if (toggleButton) {
        toggleButton.addEventListener("click", () => {

            // Determine current theme
            const isLight = document.body.classList.contains("light-theme");
            const newTheme = isLight ? "dark" : "light";

            // Remove old theme and apply new theme
            document.body.classList.remove(isLight ? "light-theme" : "dark-theme");
            document.body.classList.add(newTheme + "-theme");

            // Save to localStorage for all pages
            localStorage.setItem("theme", newTheme);

            // Update icon
            toggleButton.textContent = newTheme === "light" ? "🌞" : "🌙";
        });
    }
});
