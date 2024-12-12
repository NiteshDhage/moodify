# Moodify 🎵

**Moodify** is a mood-based music recommendation system that uses AI to detect emotions from facial expressions and text sentiment to curate personalized Spotify playlists.

---

## 🚀 Features
- **Facial Emotion Detection**: Uses DeepFace and OpenCV to analyze emotions from a live webcam feed.
- **Text Sentiment Analysis**: Utilizes Hugging Face Transformers for analyzing text to determine sentiment.
- **Spotify Integration**: Recommends curated playlists based on the detected mood using the Spotify API.

---

## 🛠️ Tech Stack
### Backend
- **Flask**: Serves as the web framework.
- **Spotipy**: Interfaces with the Spotify API.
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
3. **Webcam**: Required for facial emotion detection.
