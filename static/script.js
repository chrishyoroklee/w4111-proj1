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
          credentials: 'same-origin'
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
          credentials: 'same-origin',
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

  // Handler for audio features button: fetch features and show a simple popup
  const afButtons = document.querySelectorAll('.audio-features-btn');
  afButtons.forEach(btn => {
    btn.addEventListener('click', async () => {
      const songId = btn.dataset.songId;
      if (!songId) {
        alert('Song id not found');
        return;
      }

      try {
        const resp = await fetch(`/audio_features?song_id=${encodeURIComponent(songId)}`);
        if (!resp.ok) {
          const text = await resp.text();
          alert('Failed to load audio features' + (text ? '\n' + text : ''));
          return;
        }
        const data = await resp.json();

        // Format a small summary for the user
        const parts = [];
        if (data.song_key !== undefined) parts.push(`Key: ${data.song_key}`);
        if (data.duration !== undefined) parts.push(`Duration: ${Math.round(data.duration)} ms`);
        if (data.tempo !== undefined) parts.push(`Tempo: ${data.tempo}`);
        if (data.explicit !== undefined) parts.push(`Explicit: ${data.explicit ? 'Yes' : 'No'}`);
        if (data.danceability !== undefined) parts.push(`Danceability: ${data.danceability}`);
        if (data.valence !== undefined) parts.push(`Valence: ${data.valence}`);
        if (data.energy !== undefined) parts.push(`Energy: ${data.energy}`);

        alert('Audio features:\n' + parts.join('\n'));
      } catch (err) {
        console.error('Audio features fetch error', err);
        alert('Error fetching audio features');
      }
    });
  });

  // Artist login form handler
  const artistLoginForm = document.getElementById('artist-login-form');
  if (artistLoginForm) {
    artistLoginForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const formData = new FormData(artistLoginForm);
      const payload = { artist_name: formData.get('artist_name') };
      try {
  const resp = await fetch('/artist_login', { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) });
        if (resp.ok) {
          alert('✅ Artist logged in');
          location.reload();
        } else {
          const txt = await resp.text();
          alert('❌ ' + txt);
        }
      } catch (err) {
        console.error(err);
        alert('Error logging in');
      }
    });
  }

  // Artist signup form handler
  const artistSignupForm = document.getElementById('artist-signup-form');
  if (artistSignupForm) {
    artistSignupForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const formData = new FormData(artistSignupForm);
      const payload = {
        artist_name: formData.get('artist_name'),
        bio: formData.get('bio'),
        pfp_url: formData.get('pfp_url')
      };
      try {
  const resp = await fetch('/artist_signup', { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) });
        if (resp.ok) {
          alert('✅ Artist created and logged in');
          location.reload();
        } else {
          const txt = await resp.text();
          alert('❌ ' + txt);
        }
      } catch (err) {
        console.error(err);
        alert('Error signing up');
      }
    });
  }

  // Artist add song handler
  const artistAddSongForm = document.getElementById('artist-add-song-form');
  if (artistAddSongForm) {
    artistAddSongForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const formData = new FormData(artistAddSongForm);
      const payload = {
        title: formData.get('title'),
        release_date: formData.get('release_date'),
        track_num: formData.get('track_num'),
        album_name: formData.get('album_name'),
        album_release_date: formData.get('album_release_date'),
        album_type: formData.get('album_type'),
        cover_url: formData.get('cover_url')
      };
      try {
  const resp = await fetch('/artist_add_song', { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) });
        if (resp.ok) {
          const data = await resp.json();
          alert('✅ Song added (id: ' + data.song_id + ')');
          location.reload();
        } else {
          const txt = await resp.text();
          alert('❌ ' + txt);
        }
      } catch (err) {
        console.error(err);
        alert('Error adding song');
      }
    });
  }
});