Music Streaming Database Web App

Overview

This project is a simple web application built as part of Columbia University’s COMS W4111 – Introduction to Databases course. The goal was to design a relational database schema, implement it in PostgreSQL, and build a Python backend that allows users to interact with the data through a web interface.

The application models a simplified music streaming platform, where users can browse songs, search by metadata, manage playlists, and where artists can log in and add new music. The backend is implemented using Flask and SQLAlchemy, with a PostgreSQL database deployed on a Google Cloud VM.

⸻

Features
	•	Relational database schema for a music streaming application
	•	Song browsing and search by title, artist, album, or genre
	•	User authentication (login, signup, logout)
	•	Playlist creation and song management
	•	Artist login and artist song upload
	•	Audio feature lookup for songs
	•	Server-side rendering with Flask templates

⸻

Tech Stack
	•	Backend: Python, Flask
	•	Database: PostgreSQL
	•	ORM / DB Access: SQLAlchemy (raw SQL + parameterized queries)
	•	Frontend: HTML templates (Flask/Jinja)
	•	Deployment: Google Cloud VM

⸻

Database Design

The database schema was designed from scratch and includes multiple normalized tables with primary keys, foreign keys, and constraints. Core entities include:
	•	users
	•	artists
	•	albums
	•	songs
	•	genres
	•	song_genres
	•	playlists
	•	playlist_songs
	•	audio_features

Relationships were carefully modeled to support many-to-many associations (e.g., songs and genres, playlists and songs) and to enforce data integrity through constraints.

⸻

Backend Architecture

The Flask application serves as a REST-style backend that handles:
	•	Incoming HTTP requests (GET / POST)
	•	Input validation
	•	Database queries and transactions
	•	JSON responses and HTML rendering

A database connection is established at the start of each request and properly closed afterward to avoid resource leaks. SQLAlchemy is used to execute parameterized SQL queries safely.

⸻

Example Endpoints
	•	GET / – Browse and search songs
	•	POST /login – User login
	•	POST /signup – User registration
	•	POST /create_playlist – Create a new playlist
	•	POST /add_to_playlist – Add a song to a playlist
	•	GET /audio_features?song_id=<id> – Fetch audio features for a song
	•	POST /artist_login – Artist login
	•	POST /artist_add_song – Artist uploads a new song

⸻

Running the Project Locally
	1.	Clone the repository
	2.	Install dependencies
	3.	Configure the PostgreSQL connection string in server.py
	4.	Run the server:

python server.py


	5.	Open a browser and navigate to:

http://localhost:8111


⸻

What I Learned
	•	Designing and normalizing a relational database schema
	•	Writing complex SQL queries involving joins and aggregation
	•	Building a Python backend that connects HTTP requests to database operations
	•	Handling user sessions, authentication
