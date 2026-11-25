// homepageView.jsx
/*
  från Alex :)
  TODO:
  - Ta emot props: onStartLevel, isStartingGame, gameError, gameStatus, (inte prio nu: score, stars, success, lastLevel).
  - Lägg till knappar för varje level som anropar onStartLevel("level1"), onStartLevel("level2") etc.
  - Visa gameStatus, score och stars när Pi skickat tillbaka resultat.
*/
// homepageView.jsx
// homepageView.jsx
import { defineComponent } from "vue";

export const HomepageView = defineComponent({
  name: "HomepageView",

  props: {
    onChooseLevel: Function,
    onChooseTutorial: Function,
    onProfile: Function,
    onLeaderboard: Function,
    onSignOut: Function,
    onChooseColor: Function,
    onHowToPlay: Function,

    user: Object,

    gameStatus: String,
    score: Number,
    stars: Number,
    success: Boolean,
    lastLevel: String,
    levelName: String,
    gameError: String
  },

  setup(props) {
    return () => (
      <div className="home-wrap">
        <div className="home-bubble home-bubble-pink"></div>
        <div className="home-bubble home-bubble-blue"></div>

        <header className="home-header">
          <div className="home-header-buttons">
            <button className="home-logout-btn" onClick={props.onSignOut}>
              Log Out
            </button>
          </div>
        </header>

        <main className="home-main">
          <section className="home-hero">
            <div className="home-logo-center-box">
              <img
                className="home-logo-center-img"
                src="/codatrail-logo.png"
                alt="CodaTrail"
              />
            </div>

            <div className="home-info-row">
              <p className="home-badge">🎮 Learn to code!</p>

              <p className="home-subtitle">
                Place tiles, solve puzzles and guide your character to the goal! 🌟
              </p>
            </div>

            {props.gameError && (
              <div className="home-error-box">
                {props.gameError}
              </div>
            )}

            {props.gameStatus === "finished" && (
              <div className="result-card">
                <h2 className="result-title">
                  {props.success ? "Level Complete!" : "Try Again!"}
                </h2>

                <div className="result-item">
                  Level: <span>{props.levelName}</span>
                </div>

                <div className="result-item">
                  Score: <span>{props.score}</span>
                </div>

                <div className="result-item result-stars">
                  {"⭐".repeat(props.stars || 0)}
                </div>

                <div className="result-success">
                  {props.success ? "Great job!" : "You can do it!"}
                </div>
              </div>
            )}
          </section>

          <section className="home-cards">
            <button className="home-card tutorial-card" onClick={props.onChooseTutorial}>
              <span className="home-card-emoji">📘</span>
              <span className="home-card-title">Tutorials</span>
              <span className="home-card-desc">Learn the basics</span>
            </button>

            <button className="home-card level-card-home" onClick={props.onChooseLevel}>
              <span className="home-card-emoji">🗺️</span>
              <span className="home-card-title">Levels</span>
              <span className="home-card-desc">Start playing</span>
            </button>

            <button className="home-card leaderboard-card" onClick={props.onLeaderboard}>
              <span className="home-card-emoji">🏆</span>
              <span className="home-card-title">Leaderboard</span>
              <span className="home-card-desc">See scores</span>
            </button>

            <button className="home-card profile-card-home" onClick={props.onProfile}>
              <span className="home-card-emoji">👤</span>
              <span className="home-card-title">Profile</span>
              <span className="home-card-desc">Track progress</span>
            </button>

            <button className="home-card robot-card" onClick={props.onChooseColor}>
              <span className="home-card-emoji">🎨</span>
              <span className="home-card-title">Color</span>
              <span className="home-card-desc">Choose robot color</span>
            </button>

            <button className="home-card how-card-home" onClick={props.onHowToPlay}>
              <span className="home-card-emoji">❓</span>
              <span className="home-card-title">How to Play</span>
              <span className="home-card-desc">Learn the rules</span>
            </button>
          </section>
        </main>

        <footer className="home-footer">
          <span>CodaTrail © 2026 · Group 10</span>
        </footer>
      </div>
    );
  }
});

export default HomepageView;