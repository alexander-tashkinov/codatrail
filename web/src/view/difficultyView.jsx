import { defineComponent } from "vue";

export const DifficultyView = defineComponent({
  name: "DifficultyView",

  props: {
    difficulties: Array,

    // NYTT:
    // Dessa kommer från DifficultyPresenter.
    levelId: String,
    profileKey: String,
    isLoading: Boolean,
    errorMessage: String,
    successMessage: String,

    onSelectDifficulty: Function,
    onGoLevels: Function,
    onGoHome: Function,
    levelName: String,
  },

  setup(props) {
    return () => (
      <div className="difficulty-wrap">
        <div className="bubble bubble1"></div>
        <div className="bubble bubble2"></div>
        <div className="bubble bubble3"></div>
        <div className="bubble bubble4"></div>

        <header className="difficulty-header">
          <img
          className="page-logo-img"
            src="/CODATRAIL_TEXT.png"
            alt="CodaTrail "
          />

          <div className="back-stack">
            <span className="back-text">Back To Levels</span>
            <button className="difficulty-back" onClick={props.onGoLevels}>
              ←
            </button>
          </div>
        </header>

        <h1 className="difficulty-title">
          Choose <span>Difficulty</span>
        </h1>

        <p className="difficulty-subtitle">
          Pick how hard the level should be.
        </p>

        {/* NYTT:
            Visar vilken level användaren valde.
        */}
        <p className="difficulty-subtitle">
          Selected Level: <strong>{props.levelName}</strong>
        </p>

        {/* NYTT:
            Visar Game Code så användaren vet vad som ska skrivas i spelet.
        */}
        <p className="difficulty-subtitle">
          Game Code: <strong>{props.profileKey || "Loading..."}</strong>
        </p>

        {/* NYTT:
            Visar error från presentern.
        */}
        {props.errorMessage && (
          <div className="error-message">
            {props.errorMessage}
          </div>
        )}

        {/* NYTT:
            Visar success när sessionen är skapad.
        */}
        {props.successMessage && (
          <div className="success-message">
            {props.successMessage}
          </div>
        )}

        <div className="difficulty-grid">
          {props.difficulties.map((difficulty) => (
            <button
              key={difficulty.id}
              className="difficulty-card"
              disabled={props.isLoading}
              onClick={() => props.onSelectDifficulty(difficulty.id)}
            >
              {props.isLoading ? "Creating..." : difficulty.name}
            </button>
          ))}
        </div>

        {/* NYTT:
            Knapp tillbaka hem efter sessionen är skapad.
        */}
        <button
          className="auth-button"
          onClick={props.onGoHome}
          style={{ marginTop: "24px", maxWidth: "260px" }}
        >
          Back To Home
        </button>
      </div>
    );
  }
});