
"""
Columbia's COMS W4111.001 Introduction to Databases
Example Webserver
To run locally:
    python server.py
Go to http://localhost:8111 in your browser.
A debugger such as "pdb" may be helpful for debugging.
Read about it online.
"""
import os
# accessible as a variable in index.html:
from sqlalchemy import *
from sqlalchemy.pool import NullPool
from sqlalchemy.exc import IntegrityError
from flask import Flask, request, render_template, g, redirect, Response, abort, jsonify, session

tmpl_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates')
app = Flask(__name__, template_folder=tmpl_dir)

# Needed for sessions
app.secret_key = "secret_key" 

#
# The following is a dummy URI that does not connect to a valid database. You will need to modify it to connect to your Part 2 database in order to use the data.
#
# XXX: The URI should be in the format of: 
#
#     postgresql://USER:PASSWORD@34.139.8.30/proj1part2
#
# For example, if you had username ab1234 and password 123123, then the following line would be:
#
#     DATABASEURI = "postgresql://ab1234:123123@34.139.8.30/proj1part2"
#
# Modify these with your own credentials you received from TA!
# Credentials come from environment variables so they are never committed:
#     export DATABASE_USERNAME=your_uni
#     export DATABASE_PASSWORD=your_password
DATABASE_USERNAME = os.environ.get("DATABASE_USERNAME", "")
DATABASE_PASSWRD = os.environ.get("DATABASE_PASSWORD", "")
DATABASE_HOST = os.environ.get("DATABASE_HOST", "34.139.8.30")
DATABASEURI = f"postgresql://{DATABASE_USERNAME}:{DATABASE_PASSWRD}@{DATABASE_HOST}/proj1part2"


#
# This line creates a database engine that knows how to connect to the URI above.
#
engine = create_engine(DATABASEURI, poolclass=NullPool)

#
# Example of running queries in your database
# Note that this will probably not work if you already have a table named 'test' in your database, containing meaningful data. This is only an example showing you how to run queries in your database using SQLAlchemy.
#
# with engine.connect() as conn:
#     create_table_command = """
#     CREATE TABLE IF NOT EXISTS test (
#         id serial,
#         name text
#     )
#     """
#     res = conn.execute(text(create_table_command))
#     insert_table_command = """INSERT INTO test(name) VALUES ('grace hopper'), ('alan turing'), ('ada lovelace')"""
#     res = conn.execute(text(insert_table_command))
#     # you need to commit for create, insert, update queries to reflect
#     conn.commit()


@app.before_request
def before_request():
    """
    This function is run at the beginning of every web request 
    (every time you enter an address in the web browser).
    We use it to setup a database connection that can be used throughout the request.

    The variable g is globally accessible.
    """
    try:
        g.conn = engine.connect()
    except:
        print("uh oh, problem connecting to database")
        import traceback; traceback.print_exc()
        g.conn = None

@app.teardown_request
def teardown_request(exception):
    """
    At the end of the web request, this makes sure to close the database connection.
    If you don't, the database could run out of memory!
    """
    try:
        g.conn.close()
    except Exception as e:
        pass


#
# @app.route is a decorator around index() that means:
#   run index() whenever the user tries to access the "/" path using a GET request
#
# If you wanted the user to go to, for example, localhost:8111/foobar/ with POST or GET then you could use:
#
#       @app.route("/foobar/", methods=["POST", "GET"])
#
# PROTIP: (the trailing / in the path is important)
# 
# see for routing: https://flask.palletsprojects.com/en/1.1.x/quickstart/#routing
# see for decorators: http://simeonfranklin.com/blog/2012/jul/1/python-decorators-in-12-steps/
#
@app.route('/')
def index():
    """
    request is a special object that Flask provides to access web request information:

    request.method:   "GET" or "POST"
    request.form:     if the browser submitted a form, this contains the data in the form
    request.args:     dictionary of URL arguments, e.g., {a:1, b:2} for http://localhost?a=1&b=2

    See its API: https://flask.palletsprojects.com/en/1.1.x/api/#incoming-request-data
    """

    # DEBUG: this is debugging code to see what request looks like
    print(request.args)

    search_query = request.args.get("query", "").strip()

    query = """
    SELECT s.song_id, s.title, ar.name AS artist, al.album_name AS album,
               COALESCE(string_agg(g.name, ', '), '') AS genre
        FROM songs s
        JOIN artists ar ON s.artist_id = ar.artist_id
        JOIN albums al ON s.album_id = al.album_id
        LEFT JOIN song_genres sg ON s.song_id = sg.song_id
        LEFT JOIN genre g ON sg.genre_id = g.genre_id
    """

    # Add filtering if there is a search query - filter by title, artist, or genre
    params = {}
    if search_query:
        query += " WHERE s.title ILIKE :search_query OR ar.name ILIKE :search_query OR g.name ILIKE :search_query OR al.album_name ILIKE :search_query"
        params["search_query"] = f"%{search_query}%"

    # Aggregate requires GROUP BY before ordering
    query += " GROUP BY s.song_id, s.title, ar.name, al.album_name"
    query += " ORDER BY s.title"

    cursor = g.conn.execute(text(query), params)
    # Use mappings() to get dict-like rows so templates can access fields by name
    songs = [dict(row) for row in cursor.mappings()]
    cursor.close()

 
    # --- Fetch playlists for logged-in user ---
    user_playlists = []
    if "user_id" in session:
        cursor = g.conn.execute(text("""
            SELECT playlist_id, description, is_public, date_created
            FROM playlists
            WHERE user_id = :uid
            ORDER BY date_created DESC
        """), {"uid": session["user_id"]})
        user_playlists = [dict(row) for row in cursor.mappings()]  # use mappings() for dicts
        cursor.close()

        # For each playlist, fetch its songs (position ordered)
        for pl in user_playlists:
            pid = pl.get("playlist_id")
            song_cursor = g.conn.execute(text("""
                SELECT ps.position, s.song_id, s.title, ar.name AS artist, al.album_name
                FROM playlist_songs ps
                JOIN songs s ON ps.song_id = s.song_id
                LEFT JOIN artists ar ON s.artist_id = ar.artist_id
                LEFT JOIN albums al ON s.album_id = al.album_id
                WHERE ps.playlist_id = :pid
                ORDER BY ps.position
            """), {"pid": pid})
            pl_songs = [dict(r) for r in song_cursor.mappings()]
            song_cursor.close()
            pl["songs"] = pl_songs

    return render_template(
        "index.html",
        songs=songs,
        playlists=user_playlists,
        username=session.get("username")
    )

# @app.route('/get_all', methods=['GET'])
# def get_all():
#   cursor = g.conn.execute(text('SELECT title FROM songs'))
#   songs = [row[0] for row in cursor]
#   cursor.close()
#   return jsonify({"songs": songs})

# Example of adding new data to the database
@app.route('/add', methods=['POST'])
def add():
    # accessing form inputs from user
    name = request.form['name']
    
    # passing params in for each variable into query
    params = {}
    params["new_name"] = name
    g.conn.execute(text('INSERT INTO test(name) VALUES (:new_name)'), params)
    g.conn.commit()
    return redirect('/')


# User log in
@app.route("/login", methods=["POST"])
def login():
    try:
        username = request.form.get("username", "").strip()

        if not username:
            return "Username required", 400

        print(f"Login attempt for: {username}")

        # Use a fresh connection for this query to avoid lock issues
        cursor = g.conn.execute(
            text("SELECT user_id FROM users WHERE username = :username"),
            {"username": username}
        )
        user = cursor.fetchone()
        cursor.close()
        
        # Commit the read transaction to release any locks
        g.conn.commit()

        if user:
            session["user_id"] = user[0]
            session["username"] = username
            print(f"Login successful for: {username}")
            return redirect("/")
        else:
            print(f"User not found: {username}")
            return "User not found. Please sign up first.", 404
            
    except Exception as e:
        print(f"Login error: {e}")
        import traceback
        traceback.print_exc()
        # Rollback on error
        try:
            g.conn.rollback()
        except:
            pass
        return f"Login error: {str(e)}", 500

# User log out
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# User sign up
@app.route("/signup", methods=["POST"])
def signup():
    try:
        username = request.form.get("username", "").strip()
        location = request.form.get("location", "").strip()
        
        if not username:
            return "Username is required", 400
        
        subscription = "Free"

        print(f"Signup attempt for: {username}")

        g.conn.execute(text("""
            INSERT INTO users (username, join_date, location, pfp_url, subscription_type, status)
            VALUES (:username, CURRENT_DATE, :location, NULL, :subscription, TRUE)
        """), {"username": username, "location": location, "subscription": subscription})
        g.conn.commit()
        
        print(f"Signup successful for: {username}")
        return redirect("/users")
        
    except Exception as e:
        print(f"Signup error: {e}")
        import traceback
        traceback.print_exc()
        try:
            g.conn.rollback()
        except:
            pass
        return f"Error creating user: {str(e)}", 500

@app.route("/users")
def users():
    try:
        cursor = g.conn.execute(text("SELECT username, join_date, location FROM users")).mappings()
        users_list = [dict(row) for row in cursor]
        cursor.close()
        return render_template("users.html", users_list=users_list)
    except Exception as e:
        print(f"Users error: {e}")
        return f"Error loading users: {str(e)}", 500


@app.route("/add_to_playlist", methods=["POST"])
def add_to_playlist():
    try:
        if "user_id" not in session:
            return "Must be logged in", 403

        data = request.get_json() or {}
        playlist_id = data.get("playlist_id")
        song_id = data.get("song_id")

        if not playlist_id or not song_id:
            return "playlist_id and song_id required", 400

        # Ensure playlist belongs to the logged-in user
        cursor = g.conn.execute(text("SELECT user_id FROM playlists WHERE playlist_id = :pid"), {"pid": playlist_id})
        row = cursor.fetchone()
        cursor.close()
        if not row or row[0] != session["user_id"]:
            return "Playlist not found or not owned by user", 403

        # Check if song already in playlist
        cursor = g.conn.execute(text("SELECT 1 FROM playlist_songs WHERE playlist_id = :pid AND song_id = :sid"), {"pid": playlist_id, "sid": song_id})
        if cursor.fetchone():
            cursor.close()
            return "Song already in playlist", 409
        cursor.close()

        # Determine next position
        cursor = g.conn.execute(text("SELECT COALESCE(MAX(position), 0) + 1 FROM playlist_songs WHERE playlist_id = :pid"), {"pid": playlist_id})
        pos = cursor.fetchone()[0]
        cursor.close()

        g.conn.execute(text("INSERT INTO playlist_songs (playlist_id, song_id, position) VALUES (:pid, :sid, :pos)"), {"pid": playlist_id, "sid": song_id, "pos": pos})
        g.conn.commit()

        return "Added to playlist", 200

    except Exception as e:
        print(f"Add to playlist error: {e}")
        import traceback; traceback.print_exc()
        try:
            g.conn.rollback()
        except:
            pass
        return f"Error adding to playlist: {str(e)}", 500


@app.route('/audio_features')
def audio_features():
    """Return JSON audio features for a song_id passed as query param `song_id`.
    Example: /audio_features?song_id=123
    """
    song_id = request.args.get('song_id')
    if not song_id:
        return "song_id required", 400

    try:
        cursor = g.conn.execute(text("SELECT song_id, song_key, duration, explicit, tempo, danceability, valence, energy FROM audio_features WHERE song_id = :sid"), {"sid": song_id})
        row = cursor.fetchone()
        cursor.close()
        if not row:
            return "Audio features not found", 404

        # Use mapping for nicer keys
        cursor = g.conn.execute(text("SELECT song_id, song_key, duration, explicit, tempo, danceability, valence, energy FROM audio_features WHERE song_id = :sid"), {"sid": song_id})
        data = dict(cursor.mappings().first()) if hasattr(cursor, 'mappings') else dict(row)
        cursor.close()
        return jsonify(data)
    except Exception as e:
        print(f"Audio features error: {e}")
        import traceback; traceback.print_exc()
        return f"Error fetching audio features: {str(e)}", 500


@app.route('/artist')
def artist_page():
    # Render artist page. session may contain artist_name and artist_id
    return render_template('artist.html', username=session.get('username'))


@app.route('/artist_login', methods=['POST'])
def artist_login():
    try:
        # Accept either form data or JSON
        artist_name = None
        if request.is_json:
            artist_name = request.get_json().get('artist_name', '').strip()
        else:
            artist_name = request.form.get('artist_name', '').strip()

        if not artist_name:
            return 'Artist name required', 400

        cursor = g.conn.execute(text('SELECT artist_id FROM artists WHERE name = :name'), {'name': artist_name})
        row = cursor.fetchone()
        cursor.close()
        if row:
            session['artist_id'] = row[0]
            session['artist_name'] = artist_name
            return jsonify({'status': 'ok', 'artist_id': row[0]})
        else:
            return 'Artist not found', 404
    except Exception as e:
        print(f'Artist login error: {e}')
        import traceback; traceback.print_exc()
        return f'Artist login error: {str(e)}', 500


@app.route('/artist_signup', methods=['POST'])
def artist_signup():
    try:
        data = request.get_json() if request.is_json else request.form
        name = data.get('artist_name', '').strip()
        bio = data.get('bio', '').strip() if data.get('bio') else ''
        pfp_url = data.get('pfp_url', '').strip() if data.get('pfp_url') else None

        if not name:
            return 'Artist name required', 400

        # Insert artist and return id
        # Some DB schemas don't auto-generate primary keys. Use a safe
        # INSERT that computes the next id if artist_id is not auto-assigned.
        res = g.conn.execute(text(
            """
            INSERT INTO artists (artist_id, name, bio, pfp_url)
            VALUES ((SELECT COALESCE(MAX(artist_id), 0) + 1 FROM artists), :name, :bio, :pfp)
            RETURNING artist_id
            """
        ), {'name': name, 'bio': bio or '', 'pfp': pfp_url})
        new_id = res.fetchone()[0]
        res.close()
        g.conn.commit()

        session['artist_id'] = new_id
        session['artist_name'] = name
        return jsonify({'status': 'ok', 'artist_id': new_id})
    except Exception as e:
        print(f'Artist signup error: {e}')
        import traceback; traceback.print_exc()
        try:
            g.conn.rollback()
        except:
            pass
        return f'Error creating artist: {str(e)}', 500


@app.route('/artist_add_song', methods=['POST'])
def artist_add_song():
    if 'artist_id' not in session:
        return 'Artist must be logged in', 403

    data = request.get_json() or request.form
    title = data.get('title', '').strip()
    release_date = data.get('release_date')
    track_num = data.get('track_num')
    album_name = data.get('album_name', '').strip()
    album_release_date = data.get('album_release_date')
    album_type = data.get('album_type') or None
    cover_url = data.get('cover_url') or None

    if not title or not release_date or not track_num or not album_name or not album_release_date:
        return 'Missing required song/album fields', 400

    try:
        track_num = int(track_num)
        if track_num <= 0:
            return 'track_num must be > 0', 400
    except ValueError:
        return 'track_num must be an integer', 400

    try:
        # Find album
        result = g.conn.execute(
            text("SELECT album_id FROM albums WHERE album_name = :name AND release_date = :rdate"),
            {"name": album_name, "rdate": album_release_date}
        ).fetchone()

        if result:
            album_id = result[0]
        else:
            # Insert album (auto ID)
            album_id = g.conn.execute(
                text("""
                    INSERT INTO albums (album_name, release_date, album_type, cover_url)
                    VALUES (:name, :rdate, :type, :cover)
                    RETURNING album_id
                """),
                {"name": album_name, "rdate": album_release_date, "type": album_type, "cover": cover_url}
            ).fetchone()[0]

        # Insert song (auto ID)
        song_id = g.conn.execute(
            text("""
                INSERT INTO songs (title, release_date, track_num, album_id, artist_id)
                VALUES (:title, :rdate, :tnum, :aid, :arid)
                RETURNING song_id
            """),
            {
                "title": title,
                "rdate": release_date,
                "tnum": track_num,
                "aid": album_id,
                "arid": session['artist_id']
            }
        ).fetchone()[0]

        g.conn.commit()
        return jsonify({"status": "ok", "song_id": song_id})

    except Exception as e:
        g.conn.rollback()
        print("Artist add song error:", e)
        return f"Error: {e}", 500


@app.route('/artist_logout')
def artist_logout():
    # Clear only artist-related session keys (leave normal user session intact)
    session.pop('artist_id', None)
    session.pop('artist_name', None)
    return redirect('/artist')

# Create Playlist
@app.route("/create_playlist", methods=["POST"])
def create_playlist():
    try:
        if "user_id" not in session:
            return "Must be logged in", 403

        user_id = session["user_id"]
        description = request.form.get("description", "").strip()
        is_public = request.form.get("is_public") == "on"

        g.conn.execute(text("""
            INSERT INTO playlists (user_id, date_created, description, is_public)
            VALUES (:uid, CURRENT_DATE, :desc, :is_public)
        """), {"uid": user_id, "desc": description or None, "is_public": is_public})
        g.conn.commit()

        return redirect("/")
        
    except Exception as e:
        print(f"Create playlist error: {e}")
        try:
            g.conn.rollback()
        except:
            pass
        return f"Error creating playlist: {str(e)}", 500

if __name__ == "__main__":
    import click

    @click.command()
    @click.option('--debug', is_flag=True)
    @click.option('--threaded', is_flag=True)
    @click.argument('HOST', default='0.0.0.0')
    @click.argument('PORT', default=8111, type=int)
    def run(debug, threaded, host, port):
        """
        This function handles command line parameters.
        Run the server using:

            python server.py

        Show the help text using:

            python server.py --help

        """

        HOST, PORT = host, port
        print("running on %s:%d" % (HOST, PORT))
        app.run(host=HOST, port=PORT, debug=debug, threaded=threaded)

run()
