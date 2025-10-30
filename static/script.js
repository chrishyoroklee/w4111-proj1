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

  // Load playlists data from the DOM (keeps JS out of HTML). The template
  // sets a data-playlists attribute on the #playlist element with JSON.
  const playlistContainer = document.getElementById('playlist');
  if (playlistContainer) {
    const raw = playlistContainer.getAttribute('data-playlists');
    try {
      window.myPlaylists = raw ? JSON.parse(raw) : [];
    } catch (e) {
      console.error('Failed to parse playlists JSON from DOM', e);
      window.myPlaylists = [];
    }
  } else {
    window.myPlaylists = window.myPlaylists || [];
  }

  // Handler for "Add to playlist" buttons
  const songButtons = document.querySelectorAll('.song-btn');
  songButtons.forEach(btn => {
    btn.addEventListener('click', async (e) => {
      const songId = btn.dataset.songId;

      if (!window.myPlaylists || window.myPlaylists.length === 0) {
        alert('You have no playlists yet. Create one first.');
        return;
      }

      // Build a numbered menu of playlists
      const menu = window.myPlaylists.map((p, i) => `${i+1}: ${p.description || '(no description)'} ${p.is_public ? '(public)' : '(private)'}`).join('\n');
      const choice = prompt('Choose a playlist number to add "' + (btn.closest('.song-item')?.querySelector('.song-info')?.innerText || '') + '":\n\n' + menu);
      if (!choice) return;
      const idx = parseInt(choice, 10);
      if (isNaN(idx) || idx < 1 || idx > window.myPlaylists.length) {
        alert('Invalid selection.');
        return;
      }

      const playlist = window.myPlaylists[idx - 1];

      try {
        const response = await fetch('/add_to_playlist', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ playlist_id: playlist.playlist_id, song_id: songId })
        });

        if (response.ok) {
          const text = await response.text();
          alert('✅ ' + (text || 'Added to playlist'));
        } else {
          const err = await response.text();
          alert('❌ Failed to add to playlist.' + (err ? '\n' + err : ''));
        }
      } catch (err) {
        console.error(err);
        alert('⚠️ Network error');
      }
    });
  });
});