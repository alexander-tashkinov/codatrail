import { defineComponent } from "vue";

/* I denna fil finns difficulty för tutorials*/
export const TutorialDifficultyView = defineComponent({
  name: "TutorialDifficultyView",

  props: {
    tutorialDifficulties: Array,
    tutorialId: String,
    profileKey: String,
    isLoading: Boolean,
    errorMessage: String,
    successMessage: String,

    onSelectTutorialDifficulty: Function,
    onGoTutorials: Function,
    onGoHome: Function,
    tutorialName: String,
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
            <span className="back-text">Back To Tutorials</span>
            <button className="difficulty-back" onClick={props.onGoTutorials}>
              ←
            </button>
          </div>
        </header>

        <h1 className="difficulty-title">
          Choose <span>Difficulty</span>
        </h1>

        <p className="difficulty-subtitle">
          <strong>{props.tutorialName}</strong>
        </p>

        <p className="difficulty-subtitle">
          Game Code: <strong>{props.profileKey || "Loading..."}</strong>
        </p>

        {props.errorMessage && (
          <div className="error-message">
            {props.errorMessage}
          </div>
        )}

        {props.successMessage && (
          <div className="success-message">
            {props.successMessage}
          </div>
        )}

        <div className="difficulty-grid">
          {props.tutorialDifficulties.map((difficulty) => (
            <button
              key={difficulty.id}
              className="difficulty-card"
              disabled={props.isLoading}
              onClick={() => props.onSelectTutorialDifficulty(difficulty.id)}
            >
              <div>
                <div>{props.isLoading ? "Creating..." : difficulty.name}</div>
                <small>{difficulty.description}</small>
              </div>
            </button>
          ))}
        </div>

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

export default TutorialDifficultyView;