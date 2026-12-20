
import { useState, useEffect, useRef } from "react";
import "./index.css";
import { createCapsule, generateWrap } from "./api";

const snowflakes = Array.from({ length: 24 }, (_, i) => ({
  id: i,
  left: `${(i * 37 + 7) % 100}%`,
  delay: `${(i % 8) * -1.7}s`,
  duration: `${9 + (i % 7)}s`,
  size: `${12 + (i % 4) * 5}px`,
}));

function App() {
  const [showForm, setShowForm] = useState(false);
  const [capsule, setCapsule] = useState(null);
  const [memories, setMemories] = useState([]);
  const [story, setStory] = useState("");
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");

  const [currentSlide, setCurrentSlide] = useState(0);
  const [isPlaying, setIsPlaying] = useState(false);
  const [isMusicPlaying, setIsMusicPlaying] = useState(false);

  const audioRef = useRef(null);

  const [form, setForm] = useState({
    name: "",
    description: "",
    start_date: "",
    end_date: "",
  });

  useEffect(() => {
    document.title = "Little Moments | Christmas Memories";
  }, []);

  // Automatic slideshow
  useEffect(() => {
    if (!isPlaying || memories.length <= 1) return;

    const timer = setInterval(() => {
      setCurrentSlide((previous) =>
        (previous + 1) % memories.length
      );
    }, 3000);

    return () => clearInterval(timer);
  }, [isPlaying, memories.length]);

  function updateForm(e) {
    setForm({
      ...form,
      [e.target.name]: e.target.value,
    });
  }

  // Create capsule
  async function handleCreate(e) {
    e.preventDefault();
    setLoading(true);
    setMessage("");

    try {
      const result = await createCapsule(form);
      setCapsule(result);
      setShowForm(false);
      setMessage("Your Christmas capsule is ready! 🎄");
    } catch (error) {
      setMessage(error.message);
    } finally {
      setLoading(false);
    }
  }

  // Select photos
  function handlePhotos(e) {
    const files = Array.from(e.target.files || []);

    const newMemories = files.map((file) => ({
      id: crypto.randomUUID(),
      file,
      url: URL.createObjectURL(file),
      name: file.name,
      caption: "",
    }));

    setMemories((previous) => [...previous, ...newMemories]);
    e.target.value = "";
  }

  // Update photo captions
  function updateCaption(id, value) {
    setMemories((previous) =>
      previous.map((memory) =>
        memory.id === id
          ? { ...memory, caption: value }
          : memory
      )
    );
  }

  // Slideshow navigation
  function nextSlide() {
    if (memories.length <= 1) return;

    setCurrentSlide((previous) =>
      (previous + 1) % memories.length
    );
  }

  function previousSlide() {
    if (memories.length <= 1) return;

    setCurrentSlide((previous) =>
      (previous - 1 + memories.length) % memories.length
    );
  }

  // Background music
  async function toggleMusic() {
    const audio = audioRef.current;

    if (!audio) return;

    if (audio.paused) {
      try {
        await audio.play();
        setIsMusicPlaying(true);
      } catch (error) {
        console.error("Music could not play:", error);
        setMessage(
          "Could not play the music. Please check your audio file."
        );
      }
    } else {
      audio.pause();
      setIsMusicPlaying(false);
    }
  }

  // Generate AI story
  async function handleWrap() {
    if (!capsule?.capsule_id) {
      setMessage("Create a capsule first!");
      return;
    }

    const payload = memories
      .map((memory) => ({
        caption: memory.caption.trim(),
      }))
      .filter((memory) => memory.caption);

    if (payload.length === 0) {
      setMessage("Add at least one caption to your photos first!");
      return;
    }

    setLoading(true);
    setMessage("");

    try {
      const result = await generateWrap(
        capsule.capsule_id,
        payload
      );

      setStory(
        typeof result === "string"
          ? result
          : result.story || result.wrap || JSON.stringify(result)
      );
    } catch (error) {
      setMessage(error.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app">

      {/* Background music */}
      <audio
        ref={audioRef}
        src="/audio/christmas.mp3"
        loop
        preload="auto"
        onPause={() => setIsMusicPlaying(false)}
        onPlay={() => setIsMusicPlaying(true)}
      />

      {/* Falling snow */}
      <div className="snow-container" aria-hidden="true">
        {snowflakes.map((flake) => (
          <span
            key={flake.id}
            className="snowflake"
            style={{
              left: flake.left,
              animationDelay: flake.delay,
              animationDuration: flake.duration,
              fontSize: flake.size,
            }}
          >
            ❄
          </span>
        ))}
      </div>

      {/* Navigation */}
      <nav className="navbar">
        <div className="logo">
          <span>🎄</span> Little Moments
        </div>

        <div className="nav-links">
          <a href="#home">Home</a>
          <a href="#memories">Memories</a>
          <a href="#reveal">Our Story</a>
        </div>

        <button
          className="nav-button"
          onClick={() => setShowForm(true)}
        >
          + New Capsule
        </button>
      </nav>

      <main>

        {/* Hero section */}
        <section className="hero" id="home">
          <div className="hero-content">
            <span className="eyebrow">
              ✨ THE MAGIC OF TOGETHERNESS ✨
            </span>

            <h1>
              This Christmas,
              <br />
              <span>make memories</span>
              <br />
              that last forever.
            </h1>

            <p>
              A little space for the people you love.
              Share pictures, collect moments and
              create a beautiful story together.
            </p>

            <button
              className="primary-button"
              onClick={() => setShowForm(true)}
            >
              Create your capsule 🎁
            </button>

            <div className="hero-decoration">
              <span>🦌</span>
              <span>❄️</span>
              <span>🎄</span>
              <span>✨</span>
            </div>
          </div>

          <div className="hero-art">
            <div className="photo-frame">
              <div className="photo-placeholder">
                <span>🎄</span>
                <h3>Our Little Christmas</h3>
                <p>Memories made with love ❤️</p>
              </div>
            </div>

            <div className="floating-deer">🦌</div>
            <div className="floating-gift">🎁</div>
            <div className="floating-star">⭐</div>
          </div>
        </section>

        {/* Notifications */}
        {message && (
          <div className="message">
            {message}
            <button onClick={() => setMessage("")}>×</button>
          </div>
        )}

        {/* Capsule creation form */}
        {showForm && (
          <section className="form-section">
            <div className="section-heading">
              <span>🎁</span>
              <h2>Create your Christmas capsule</h2>
              <p>Every beautiful story starts somewhere.</p>
            </div>

            <form onSubmit={handleCreate} className="capsule-form">
              <label>
                Capsule name
                <input
                  name="name"
                  value={form.name}
                  onChange={updateForm}
                  placeholder="e.g. Christmas with my favourite people"
                  required
                />
              </label>

              <label>
                Description
                <textarea
                  name="description"
                  value={form.description}
                  onChange={updateForm}
                  placeholder="What makes this capsule special?"
                />
              </label>

              <div className="date-grid">
                <label>
                  Starting date
                  <input
                    type="datetime-local"
                    name="start_date"
                    value={form.start_date}
                    onChange={updateForm}
                    required
                  />
                </label>

                <label>
                  Closing date
                  <input
                    type="datetime-local"
                    name="end_date"
                    value={form.end_date}
                    onChange={updateForm}
                    required
                  />
                </label>
              </div>

              <button
                className="primary-button"
                disabled={loading}
              >
                {loading ? "Creating..." : "Create capsule ✨"}
              </button>

              <button
                type="button"
                className="cancel-button"
                onClick={() => setShowForm(false)}
              >
                Cancel
              </button>
            </form>
          </section>
        )}

        {/* Created capsule */}
        {capsule && (
          <section className="created-capsule">
            <span>🎄 YOUR CAPSULE IS READY</span>
            <h2>{capsule.name || form.name}</h2>
            <p>{capsule.description || form.description}</p>
            <small>Capsule ID: {capsule.capsule_id}</small>
          </section>
        )}

        {/* Memories gallery */}
        <section className="memories-section" id="memories">
          <div className="section-heading">
            <span>📸</span>
            <h2>Our little memories</h2>
            <p>Collect the moments that make life beautiful.</p>
          </div>

          <label className="upload-box">
            <span>📷</span>
            <h3>Add your memories</h3>
            <p>Choose pictures from your device</p>

            <input
              type="file"
              accept="image/*"
              multiple
              onChange={handlePhotos}
            />
          </label>

          <div className="memory-grid">
            {memories.map((memory) => (
              <div className="memory-card" key={memory.id}>
                <img src={memory.url} alt={memory.name} />
                <p>{memory.name}</p>

                <input
                  type="text"
                  placeholder="Write a caption..."
                  value={memory.caption}
                  onChange={(e) =>
                    updateCaption(memory.id, e.target.value)
                  }
                />
              </div>
            ))}
          </div>
        </section>

        {/* Final reveal: slideshow LEFT, story RIGHT */}
        <div className="reveal-workspace" id="reveal">

          {/* Slideshow */}
          <section className="slideshow-section" id="slideshow">
            <div className="section-heading">
              <span>🎞️</span>
              <h2>Relive our little moments</h2>
              <p>Every picture holds a beautiful memory.</p>
            </div>

            {memories.length > 0 ? (
              <div className="slideshow-container">

                <div className="slideshow-image-container">
                  <img
                    src={memories[currentSlide].url}
                    alt={
                      memories[currentSlide].caption ||
                      memories[currentSlide].name
                    }
                    className="slideshow-image"
                  />

                  <button
                    className="slide-arrow previous"
                    onClick={previousSlide}
                    aria-label="Previous picture"
                  >
                    ❮
                  </button>

                  <button
                    className="slide-arrow next"
                    onClick={nextSlide}
                    aria-label="Next picture"
                  >
                    ❯
                  </button>
                </div>

                <div className="slideshow-details">
                  <p>
                    {memories[currentSlide].caption ||
                      memories[currentSlide].name}
                  </p>

                  <span>
                    {currentSlide + 1} / {memories.length}
                  </span>
                </div>

                <button
                  className="music-button"
                  onClick={toggleMusic}
                >
                  {isMusicPlaying
                    ? "⏸ Pause Music"
                    : "🎵 Play Music"}
                </button>

                <div className="slideshow-controls">
                  <button
                    onClick={previousSlide}
                    disabled={memories.length <= 1}
                  >
                    Previous
                  </button>

                  <button
                    onClick={() => setIsPlaying(!isPlaying)}
                    disabled={memories.length <= 1}
                  >
                    {isPlaying ? "Pause ⏸" : "Play ▶"}
                  </button>

                  <button
                    onClick={nextSlide}
                    disabled={memories.length <= 1}
                  >
                    Next
                  </button>
                </div>

              </div>
            ) : (
              <p className="empty-slideshow">
                Upload some pictures to start your slideshow. 📸
              </p>
            )}
          </section>

          {/* AI story */}
          <section className="wrap-section" id="wrap">
            <div className="wrap-content">
              <span>✨ THE GRAND FINALE ✨</span>

              <h2>Your memories, one beautiful story.</h2>

              <p>
                When the celebrations are over,
                turn all those little moments into
                one unforgettable Christmas story.
              </p>

              <button
                className="wrap-button"
                onClick={handleWrap}
                disabled={loading || !capsule}
              >
                {loading
                  ? "Creating your story..."
                  : "Create our story 🎀"}
              </button>

              {story && (
                <div className="story-card">
                  <h3>❤️ Our Christmas Story ❤️</h3>
                  <p>{story}</p>
                </div>
              )}
            </div>

            <div className="wrap-decoration">🦌🎄❄️</div>
          </section>

        </div>

      </main>

      {/* Footer */}
      <footer>
        <div>🎄 Little Moments</div>
        <p>
          Made with love, memories and a little Christmas magic. ❤️
        </p>
        <span>❄️ 🦌 ❄️</span>
      </footer>

    </div>
  );
}

export default App;
