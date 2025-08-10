import os
import tkinter as tk
from tkinter import filedialog, messagebox
import pygame
import mysql.connector
from mysql.connector import Error

class MP3PlayerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("MP3 Player")
        self.root.geometry("500x400")
        
        self.current_song = None  # Track the currently playing song
        
        # Initialize pygame mixer for playing MP3 files
        pygame.mixer.init()

        # Connect to MySQL database
        self.db_connection = self.connect_to_db()
        self.cursor = self.db_connection.cursor()

        # Create a default playlist if not exists
        self.create_playlist()

        # GUI Components
        self.play_button = tk.Button(root, text="Play", command=self.play_song)
        self.play_button.pack(pady=10)

        self.pause_button = tk.Button(root, text="Pause", command=self.pause_song)
        self.pause_button.pack(pady=10)

        self.stop_button = tk.Button(root, text="Stop", command=self.stop_song)
        self.stop_button.pack(pady=10)

        self.load_playlist_button = tk.Button(root, text="Load Playlist", command=self.load_playlist)
        self.load_playlist_button.pack(pady=10)

        self.playlist_listbox = tk.Listbox(root, width=50, height=10)
        self.playlist_listbox.pack(pady=10)

        self.load_songs_button = tk.Button(root, text="Load Songs", command=self.load_songs)
        self.load_songs_button.pack(pady=10)

        self.song_listbox = tk.Listbox(root, width=50, height=10)
        self.song_listbox.pack(pady=10)

    # Connect to MySQL Database
    def connect_to_db(self):
        try:
            connection = mysql.connector.connect(
                host='localhost',
                database='mp3_player',
                user='root',  # Change this to your MySQL username
                password=''  # Change this to your MySQL password
            )
            if connection.is_connected():
                print("Connected to MySQL database")
            return connection
        except Error as e:
            print(f"Error connecting to MySQL: {e}")
            return None

    # Create a default playlist if it doesn't exist
    def create_playlist(self):
        self.cursor.execute("INSERT INTO playlists (playlist_name) VALUES ('Default Playlist')")
        self.db_connection.commit()

    # Play the selected song from the list
    def play_song(self):
        selected_song_index = self.song_listbox.curselection()
        if selected_song_index:
            song_path = self.song_listbox.get(selected_song_index)
            self.current_song = pygame.mixer.Sound(song_path)
            self.current_song.play()

    # Pause the current song
    def pause_song(self):
        if self.current_song:
            pygame.mixer.pause()

    # Stop the current song
    def stop_song(self):
        if self.current_song:
            pygame.mixer.stop()

    # Load all available playlists from the database
    def load_playlist(self):
        self.playlist_listbox.delete(0, tk.END)  # Clear current playlist
        self.cursor.execute("SELECT playlist_name FROM playlists")
        playlists = self.cursor.fetchall()
        for playlist in playlists:
            self.playlist_listbox.insert(tk.END, playlist[0])

    # Load songs from the selected playlist
    def load_songs(self):
        self.song_listbox.delete(0, tk.END)  # Clear the song list
        selected_playlist_index = self.playlist_listbox.curselection()
        if selected_playlist_index:
            playlist_name = self.playlist_listbox.get(selected_playlist_index)
            self.cursor.execute("SELECT song_title, song_artist, song_file_path FROM songs "
                                "JOIN playlists ON songs.playlist_id = playlists.playlist_id "
                                "WHERE playlists.playlist_name = %s", (playlist_name,))
            songs = self.cursor.fetchall()
            for song in songs:
                # Display song name in the listbox
                self.song_listbox.insert(tk.END, song[0] + " - " + song[1])

    # Add a song to the playlist in the database
    def add_song_to_playlist(self, song_path, title, artist):
        playlist_name = "Default Playlist"  # Always add to the default playlist for simplicity
        self.cursor.execute("SELECT playlist_id FROM playlists WHERE playlist_name = %s", (playlist_name,))
        playlist_id = self.cursor.fetchone()[0]

        # Insert song metadata into the database
        self.cursor.execute("INSERT INTO songs (playlist_id, song_title, song_artist, song_file_path) "
                            "VALUES (%s, %s, %s, %s)", (playlist_id, title, artist, song_path))
        self.db_connection.commit()

    # Open file dialog to choose a song and add it to the database
    def upload_song(self):
        song_path = filedialog.askopenfilename(filetypes=[("MP3 Files", "*.mp3")])
        if song_path:
            title = os.path.basename(song_path)
            artist = "Unknown Artist"  # You can customize to get artist name
            self.add_song_to_playlist(song_path, title, artist)
            messagebox.showinfo("Success", f"Song '{title}' added to playlist!")


if __name__ == "__main__":
    root = tk.Tk()
    app = MP3PlayerApp(root)
    root.mainloop()
