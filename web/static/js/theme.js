const themeToggle = document.getElementById("themeToggle");

const sunIcon = `
  <svg
    xmlns="http://www.w3.org/2000/svg"
    width="20"
    height="20"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    stroke-width="1.8"
    stroke-linecap="round"
    stroke-linejoin="round"
    aria-hidden="true"
  >
    <circle cx="12" cy="12" r="4" fill="white" />
    <path d="M12 2v2" />
    <path d="M12 20v2" />
    <path d="M4.93 4.93l1.41 1.41" />
    <path d="M17.66 17.66l1.41 1.41" />
    <path d="M2 12h2" />
    <path d="M20 12h2" />
    <path d="M4.93 19.07l1.41-1.41" />
    <path d="M17.66 6.34l1.41-1.41" />
  </svg>
`;

const moonIcon = `
  <svg
    xmlns="http://www.w3.org/2000/svg"
    viewBox="0 0 64 64"
    width="20"
    height="20"
    fill="none"
    aria-hidden="true"
  >
    <path
      d="M42.5 50.5C27.9 50.5 16 38.6 16 24c0-4.6 1.2-8.9 3.3-12.7C11.1 16 6 24.2 6 33.5 6 48.1 17.9 60 32.5 60c9.3 0 17.5-5.1 22.2-13.3-3.8 2.1-8.1 3.8-12.2 3.8Z"
      fill="white"
      stroke="currentColor"
      stroke-width="3"
      stroke-linejoin="round"
    />
  </svg>
`;

function updateThemeButton() {
  if (!themeToggle) return;

  const isDarkMode = document.body.classList.contains("dark-mode");

  if (isDarkMode) {
    themeToggle.innerHTML = `
      ${sunIcon}
      <span>Light Mode</span>
    `;

    themeToggle.setAttribute("aria-label", "Switch to light mode");
  } else {
    themeToggle.innerHTML = `
      ${moonIcon}
      <span>Dark Mode</span>
    `;

    themeToggle.setAttribute("aria-label", "Switch to dark mode");
  }
}

function applySavedTheme() {
  const savedTheme = localStorage.getItem("theme");

  if (savedTheme === "dark") {
    document.body.classList.add("dark-mode");
  } else {
    document.body.classList.remove("dark-mode");
  }

  updateThemeButton();
}

if (themeToggle) {
  applySavedTheme();

  themeToggle.addEventListener("click", function () {
    document.body.classList.toggle("dark-mode");

    const isDarkMode = document.body.classList.contains("dark-mode");

    localStorage.setItem("theme", isDarkMode ? "dark" : "light");

    updateThemeButton();
  });
}
