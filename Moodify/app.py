import base64
from datetime import datetime, timedelta 
import re
from flask import Flask, render_template, request, redirect, flash, session, url_for, Response
import cv2
import threading
from flask_cors import CORS
from flask_mysqldb import MySQL
import numpy as np
import requests
from werkzeug.utils import secure_filename
import os
from bcrypt import hashpw, gensalt, checkpw
from spotipy import Spotify
from spotipy.oauth2 import SpotifyClientCredentials
from deepface import DeepFace
import time
import spotipy
from flask import Flask, render_template, request, jsonify
from transformers import pipeline
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
from deepface import DeepFace
import cv2

app = Flask(__name__)
CORS(app)
app.secret_key = 'your_secure_secret_key'  

UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''
app.config['MYSQL_DB'] = 'music_recommender'


mysql = MySQL(app)


SPOTIFY_CLIENT_ID = "Enter_client_id"  
SPOTIFY_CLIENT_SECRET = "Enter_client_secret" 

sp = spotipy.Spotify(auth_manager=SpotifyClientCredentials(
    client_id=SPOTIFY_CLIENT_ID,
    client_secret=SPOTIFY_CLIENT_SECRET
))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'logged_in' in session:
        return redirect('/dashboard')

    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        dob = request.form['dob']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        language_preference = request.form['language_preference']  

        if not re.match(r'^[A-Za-z0-9_]{3,}$', username):
            flash('Username must be at least 3 characters and contain only letters, numbers, and underscores.', 'error')
            return redirect('/register')
        if not re.match(r'^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$', email):
            flash('Invalid email address.', 'error')
            return redirect('/register')
        if password != confirm_password:
            flash('Passwords do not match.', 'error')
            return redirect('/register')

        if not re.match(r'^[a-zA-Z, ]+$', language_preference) or ',' not in language_preference:
            flash('Please provide a valid comma-separated list of languages (e.g., "English, Hindi").', 'error')
            return redirect('/register')

        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE username = %s", (username,))
        user = cur.fetchone()
        if user:
            flash('Username already exists.', 'error')
            cur.close()
            return redirect('/register')

        hashed_password = hashpw(password.encode('utf-8'), gensalt()).decode('utf-8')

        cur.execute(
            "INSERT INTO users (username, email, dob, password, language_preference) VALUES (%s, %s, %s, %s, %s)",
            (username, email, dob, hashed_password, language_preference)
        )
        mysql.connection.commit()
        cur.close()
        flash('Registration successful! Please log in.', 'success')
        return redirect('/login')

    return render_template('register.html')




@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'logged_in' in session:
        return redirect('/dashboard')

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        cur = mysql.connection.cursor()
        cur.execute("SELECT id, password FROM users WHERE username = %s", (username,))
        user = cur.fetchone()
        cur.close()

        if user and checkpw(password.encode('utf-8'), user[1].encode('utf-8')):
            session['logged_in'] = True
            session['username'] = username
            session['user_id'] = user[0]
            flash('Login successful!', 'success')
            return redirect('/dashboard')
        else:
            flash('Invalid username or password.', 'error')
            return redirect('/login')

    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'logged_in' in session:
        username = session.get('username')
        return render_template('music.html', username=username)
    else:
        flash('Please log in to access your dashboard.', 'error')
        return redirect('/login')

@app.route('/')
def home():
    return redirect('/login')


@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out successfully.', 'success')
    return redirect('/login')












def get_playlist(mood, language):
    """
    Fetch an embedded Spotify playlist link based on mood and language.
    
    Args:
        mood (str): The mood for which the playlist is needed (e.g., "happy", "relaxing").
        language (str): The preferred language of the playlist (e.g., "English", "Hindi").

    Returns:
        str: The embedded Spotify player iframe or an error message.
    """
    try:
        search_query = f"{mood} {language} playlist"
        results = sp.search(q=search_query, type='playlist', limit=1)

        playlists = results.get('playlists', {}).get('items', [])
        if playlists:
            playlist_id = playlists[0]['id']
            embed_link = (
                f'<iframe style="border-radius:12px" '
                f'src="https://open.spotify.com/embed/playlist/{playlist_id}?utm_source=generator" '
                f'width="100%" height="352" frameborder="0" allowfullscreen="" '
                f'allow="autoplay; clipboard-write; encrypted-media; fullscreen; picture-in-picture" loading="lazy">'
                f'</iframe>'
            )
            return embed_link
        else:
            return "No playlist found. Try a different mood or language."
    except Exception as e:
        return f"Error fetching playlist: {str(e)}"









@app.route('/analyze-face-frame', methods=['POST'])
def analyze_face_frame():
    """Analyze face from the received image frame and recommend a playlist based on mood and language."""
    
    mood_map = {
        "Sad": "Happy",        
        "Angry": "Calm",       
        "Happy": "Happy",      
        "Neutral": "Neutral", 
        "Fear": "Calm"      
    }

    mood_to_number = {
        "Happy": 1,
        "Calm": 2,
        "Neutral": 3
    }

    try:
        if 'user_id' not in session:
            return jsonify({"error": "User not logged in."}), 401

        user_id = session['user_id']
        data = request.json.get('image')

        if not data:
            return jsonify({"error": "No image data provided"}), 400

        image_data = base64.b64decode(data.split(",")[1])
        np_image = np.frombuffer(image_data, np.uint8)
        frame = cv2.imdecode(np_image, cv2.IMREAD_COLOR)

        analysis = DeepFace.analyze(frame, actions=['emotion'], enforce_detection=False)
        emotions = analysis[0]['emotion']
        dominant_emotion = max(emotions, key=emotions.get)
        detected_emotion = dominant_emotion.capitalize()

        mood = mood_map.get(detected_emotion, "Neutral")
        mood_number = mood_to_number.get(mood, 3) 

        cursor = mysql.connection.cursor()
        cursor.execute("SELECT language_preference FROM users WHERE id = %s", (user_id,))
        user_language = cursor.fetchone()

        user_languages = user_language[0].split(',') if user_language else ['English']

        playlist_urls = []
        for language in user_languages:
            language = language.strip()
            playlist_url = get_playlist(mood, language)
            if playlist_url:
                playlist_urls.append({'language': language, 'playlist_url': playlist_url})

        detected_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        query = """
            INSERT INTO moods (user_id, mood, playlist_url, detected_at)
            VALUES (%s, %s, %s, %s)
        """
        for playlist in playlist_urls:
            cursor.execute(query, (user_id, mood_number, playlist['playlist_url'], detected_at))

        mysql.connection.commit()
        cursor.close()

        return jsonify({
            "detected_emotion": detected_emotion,
            "recommended_mood": mood,
            "playlists": playlist_urls
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/mood')
def index():
    return render_template('mood.html')


@app.route('/about')
def About():
    return render_template('AboutUs.html')


@app.route('/mood-graph')
def mood_graph():
    try:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=7)

        cursor = mysql.connection.cursor()

        cursor.execute("""
            SELECT mood, DATE(detected_at) as detected_date
            FROM moods
            WHERE detected_at >= %s
            ORDER BY detected_at ASC
        """, (start_date,))

        rows = cursor.fetchall()

        mood_data = {}
        for row in rows:
            detected_date = row[1].strftime('%Y-%m-%d')
            try:
                mood = float(row[0])
            except ValueError:
                mood = 0 

            if detected_date in mood_data:
                mood_data[detected_date].append(mood)
            else:
                mood_data[detected_date] = [mood]

        daily_averages = {date: sum(moods) / len(moods) for date, moods in mood_data.items()}

        return jsonify(daily_averages)

    except Exception as e:
        print(f"Error fetching mood data: {e}")
        return jsonify({'error': 'Error fetching mood data'}), 500

    finally:
        cursor.close()


@app.route('/graph')
def graph():
    """Render the graph page."""
    return render_template('graph.html')

@app.route('/recommendation', methods=['GET'])
def recommendation():
    if 'user_id' not in session:
        return redirect(url_for('login'))  

    user_id = session['user_id']

    cursor = mysql.connection.cursor()
    
    cursor.execute("""
        SELECT stress_level, heart_rate, o2_level FROM vitals
        WHERE user_id = %s ORDER BY timestamp DESC LIMIT 1
    """, (user_id,))
    vitals_data = cursor.fetchone()

    cursor.execute("""
        SELECT language_preference FROM users WHERE id = %s
    """, (user_id,))
    language_preference = cursor.fetchone()

    language = language_preference[0] if language_preference else "English"

    if vitals_data:
        stress_level, heart_rate, o2_level = vitals_data
        recommendation, spotify_link = recommend_playlist(stress_level, heart_rate, o2_level, language)
    else:
        recommendation = "No vitals data available. Please update your vitals."
        spotify_link = None

    cursor.execute("""
        SELECT name, description FROM playlists
        WHERE user_id = %s
    """, (user_id,))
    playlists = cursor.fetchall()

    return render_template('recommendation.html', recommendation=recommendation,
                           spotify_link=spotify_link,
                           stress_level=stress_level if vitals_data else None,
                           heart_rate=heart_rate if vitals_data else None,
                           o2_level=o2_level if vitals_data else None, playlists=playlists)

def recommend_playlist(stress_level, heart_rate, o2_level, language):
    """
    Determine mood based on vitals and fetch a playlist URL based on mood and language.
    """
    if int(stress_level) > 70:
        mood = "relaxing"
    elif int(heart_rate) > 100:
        mood = "upbeat"
    elif int(o2_level) < 90:
        mood = "chill"
    else:
        mood = "mixed"

    playlist_url = get_playlist(mood, language)
    
    return f"{mood.capitalize()} Music", playlist_url


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
