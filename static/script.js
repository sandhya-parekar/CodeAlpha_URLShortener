// Handle the shorten form (only exists on the home page).
const form = document.getElementById("shorten-form");
const byId = (id) => document.getElementById(id);

if (form) {
  form.addEventListener("submit", async (event) => {
    event.preventDefault(); // stop the page from reloading
    byId("error").hidden = true;
    byId("result").hidden = true;

    const url = byId("url").value.trim();
    if (!url) return showError("Please enter a URL.");

    byId("submit").disabled = true; // prevent double clicks
    try {
      const response = await fetch("/api/shorten", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url }),
      });
      const data = await response.json();
      if (!response.ok) return showError(data.error);

      // textContent is safe: user input is never treated as HTML.
      byId("message").textContent = data.message;
      byId("short-url").textContent = data.short_url;
      byId("short-url").href = data.short_url;
      byId("original").textContent = data.original_url;
      byId("open").href = data.original_url;
      byId("copy").dataset.copy = data.short_url;
      byId("copy").textContent = "Copy Short URL";
      byId("result").hidden = false;
    } catch {
      showError("Could not reach the server. Check that it is running.");
    } finally {
      byId("submit").disabled = false;
    }
  });
}

function showError(text) {
  byId("error").textContent = text;
  byId("error").hidden = false;
}

// One listener handles every Copy button on every page.
document.addEventListener("click", async (event) => {
  const button = event.target.closest("[data-copy]");
  if (!button) return;
  try {
    await navigator.clipboard.writeText(button.dataset.copy);
    button.textContent = "Copied!";
  } catch {
    button.textContent = "Copy failed, select the link";
  }
  setTimeout(() => (button.textContent = "Copy Short URL"), 2000);
});
