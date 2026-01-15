# Moodify 🎵

**Moodify** is a mood-based music recommendation system that uses AI to detect emotions from facial expressions and text sentiment to curate personalized Spotify playlists.

---

## 🚀 Features
- **Facial Emotion Detection**: Uses DeepFace and OpenCV to analyze emotions from a live webcam feed.
- **Spotify Integration**: Recommends curated playlists based on the detected mood using the Spotify API.
- **Mood Analytics**: View weekly mood analysis with graphs.
- **Vitals-Based Recommendation**: Heart rate and stress level-based song recommendations.
- **User-Friendly Pages**: Includes pages like Home, About, Face Scanner, Graph of Mood, and Logout.

---

## 🛠️ Tech Stack
### Backend
- **Flask**: Serves as the web framework.
- **Spotify**: Interfaces with the Spotify API.
- **DeepFace**: For emotion recognition.
- **Transformers**: For sentiment analysis.
- **OpenCV**: Processes webcam input.
- **NumPy**: Handles numerical data for image processing.

### Frontend
- **HTML5, CSS3, JavaScript**: The foundational web technologies.

---

## 📋 Prerequisites
1. **Python 3.7+**: Ensure you have Python installed.
2. **Spotify Developer Account**: Obtain a Client ID and Client Secret from the [Spotify Developer Dashboard](https://developer.spotify.com/).
3. **MySQL Server**: Install and configure MySQL for storing user, mood, and vital data.
4. **Webcam**: Required for facial emotion detection.

---

## ⚙️ Setup Guide

### Step 1: Clone the Repository
```bash
git clone https://github.com/yourusername/moodify.git
cd moodify
```

### Step 2: Install Dependencies
Create a virtual environment (optional but recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

Install the required Python modules:
```bash
pip install -r requirements.txt
```

### Step 3: Set Up the Database
1. Start your MySQL server.
2. Log in to your MySQL client:
   ```bash
   mysql -u root -p
   ```
3. Create the database and tables using the `music_recommender.sql` file:
   ```sql
   SOURCE /path/to/music_recommender.sql;
   ```
   Replace `/path/to/music_recommender.sql` with the actual path to the file.

4. Update your `app.py` with the correct MySQL database credentials:
   ```python
   app.config['MYSQL_HOST'] = 'localhost'
   app.config['MYSQL_USER'] = 'your_mysql_user'
   app.config['MYSQL_PASSWORD'] = 'your_mysql_password'
   app.config['MYSQL_DB'] = 'music_recommender'
   ```

### Step 5: Run the Flask Application
Start the Flask development server:
```bash
python app.py
```

You'll see output in the terminal with a URL like this:
```
 * Running on http://127.0.0.1:5000/ (Press CTRL+C to quit)
```
Click the URL or open it in your browser to access Moodify.

---

## 🌐 Navigate the Website
- **Home**: Introduction to Moodify.
- **About**: Learn about the project and its features.
- **Mood**: Use your webcam to scan your mood and get a personalized playlist.
- **Graph**: Analyze weekly mood trends.
- **Vital Recommendation**: Get music suggestions based on stress level, heart rate, and other vitals.
- **Logout**: Securely log out from the application.

---

## 📈 Data and Analytics
The `music_recommender.sql` file sets up the following tables:
1. **Users**: Stores user data such as username, email, and language preference.
2. **Moods**: Logs detected moods with a timestamp and playlist URL.
3. **Playlists**: Allows users to save playlists manually.
4. **Vitals**: Tracks health data like stress level and heart rate.

---

## 🎉 You're Ready!
Enjoy using **Moodify**, where music meets AI to elevate your listening experience. If you encounter any issues, feel free to raise an issue or contribute to the project!
