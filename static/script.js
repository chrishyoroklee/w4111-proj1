document.addEventListener("DOMContentLoaded", () => {
  const playlistForm = document.getElementById("create-playlist-form");

  if (playlistForm) {
    playlistForm.addEventListener("submit", async (e) => {
      e.preventDefault();

      const formData = new FormData(playlistForm);

      try {
        const response = await fetch("/create_playlist", {
          method: "POST",
          body: formData,
        });

        if (response.ok) {
          const message = await response.text();
          alert("✅ " + message);
          location.reload(); // refresh to show new playlists
        } else {
          alert("❌ Failed to create playlist.");
        }
      } catch (error) {
        console.error("Error:", error);
        alert("⚠️ Something went wrong.");
      }
    });
  }
});