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
          // The server redirects after creating a playlist, which fetch() will
          // follow and return the final HTML. Instead of showing that HTML in
          // an alert, show a simple success message and reload to display the
          // new playlists.
          alert("✅ Playlist created.");
          location.reload(); // refresh to show new playlists
        } else {
          // On error, read the response body (if any) and show it to the user.
          const errText = await response.text();
          alert("❌ Failed to create playlist." + (errText ? '\n' + errText : ''));
        }
      } catch (error) {
        console.error("Error:", error);
        alert("⚠️ Something went wrong.");
      }
    });
  }
});