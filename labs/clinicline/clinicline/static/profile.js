const form = document.getElementById("profile");
const status = document.getElementById("profile-status");

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  status.textContent = "Saving...";
  try {
    const response = await fetch(form.dataset.endpoint, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(Object.fromEntries(new FormData(form))),
    });
    const result = await response.json();
    status.textContent = response.ok ? "Profile saved." : result.error;
  } catch {
    status.textContent = "We couldn't reach the portal. Check that the lab is still running.";
  }
});
